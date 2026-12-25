"""Đóng gói bản giao Spine khi máy KHÔNG cài Spine: atlas theo setting team + JSON có skeleton.hash, rồi so từng frame với bản đã duyệt.
Bình thường không gọi thẳng: tools/spine/export_spine.py tự chuyển sang nhánh này khi máy không có Spine (hoặc --no-spine).

Khác bản xuất từ Spine editor: không xoay vùng trong atlas, không bỏ key thừa (cleanUp), không có file .spine. Hình chạy ra như nhau.
Atlas: cắt viền trong suốt (alpha > 3), padding 2, trang vuông luỹ thừa 2, tối đa 2048, ảnh trùng dùng chung một vùng.
"""
import base64
import hashlib
import io
import json
import os
import re

import cv2
import numpy as np
from PIL import Image

# setting Texture Packer người dùng chốt 2026-12-07 (bảng ở skill exportspine mục 0)
TEAM = {"extension": ".json", "nonessential": True, "cleanUp": False, "packTarget": "perskeleton",
        "packAtlas": {"atlasExtension": ".atlas.txt", "scale": [0.5], "premultiplyAlpha": True, "pot": True, "square": True,
                      "maxWidth": 2048, "maxHeight": 2048, "paddingX": 2, "paddingY": 2, "alphaThreshold": 3}}


def load(p, scale, pma=True, thr=3):
    """ảnh đã thu theo scale + cắt viền trong suốt -> (mảng RGBA, lệch x, lệch y tính từ đáy, rộng gốc, cao gốc). Thu ảnh luôn làm trên màu đã nhân alpha."""
    a = np.asarray(Image.open(p).convert("RGBA")).astype(np.float32)
    raw = a.copy()
    a[..., :3] *= a[..., 3:] / 255
    h, w = a.shape[:2]
    W, H = max(1, round(w * scale)), max(1, round(h * scale))
    if scale != 1:
        a = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)
    if not pma:
        a = raw if scale == 1 else np.dstack([np.where(a[..., 3:] > 0, a[..., :3] * 255 / np.maximum(a[..., 3:], 1e-3), 0), a[..., 3]])
    a = a.round().clip(0, 255).astype(np.uint8)
    ys, xs = np.nonzero(a[..., 3] > thr)
    if not len(xs):
        return a[:1, :1], 0, 0, W, H
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    return a[y0:y1, x0:x1], int(x0), int(H - y1), W, H


class Bin:
    """MaxRects, chọn chỗ có cạnh ngắn dư ít nhất."""

    def __init__(self, n):
        self.free = [(0, 0, n, n)]

    def put(self, w, h):
        b = min(((min(fw - w, fh - h), max(fw - w, fh - h), x, y) for x, y, fw, fh in self.free if fw >= w and fh >= h), default=None)
        if b is None:
            return None
        x, y = b[2:]
        nf = []
        for fx, fy, fw, fh in self.free:
            if x >= fx + fw or x + w <= fx or y >= fy + fh or y + h <= fy:
                nf.append((fx, fy, fw, fh))
                continue
            if x > fx:
                nf.append((fx, fy, x - fx, fh))
            if x + w < fx + fw:
                nf.append((x + w, fy, fx + fw - x - w, fh))
            if y > fy:
                nf.append((fx, fy, fw, y - fy))
            if y + h < fy + fh:
                nf.append((fx, y + h, fw, fy + fh - y - h))
        inside = lambda a, b: a[0] >= b[0] and a[1] >= b[1] and a[0] + a[2] <= b[0] + b[2] and a[1] + a[3] <= b[1] + b[3]
        self.free = [a for i, a in enumerate(nf) if not any(i != j and inside(a, q) and (a != q or i > j) for j, q in enumerate(nf))]
        return x, y


def place(it, n, pages, pad=2):
    """{tên: (trang, x, y)} hoặc None khi không vừa."""
    bins, out = [Bin(n - pad)], {}
    for k in sorted(it, key=lambda k: -max(it[k][0].shape[:2]) * 1e4 - it[k][0].size):
        h, w = it[k][0].shape[:2]
        for i in range(pages):
            if i == len(bins):
                bins.append(Bin(n - pad))
            p = bins[i].put(w + pad, h + pad)
            if p:
                out[k] = (i, p[0] + pad, p[1] + pad)
                break
        else:
            return None
    return out


def names_of(sk, images):
    """mọi ảnh các skin dùng (path, linkedmesh, sequence)."""
    o = set()
    for s in sk.get("skins", []):
        for sl in s.get("attachments", {}).values():
            for k, a in sl.items():
                if a.get("type", "region") not in ("region", "mesh", "linkedmesh"):
                    continue
                p = a.get("path") or a.get("name") or k
                if "sequence" in a:
                    q = a["sequence"]
                    o |= {p + str(q.get("start", 1) + i).zfill(q.get("digits", 0)) for i in range(q["count"])}
                else:
                    o.add(p)
    miss = [k for k in sorted(o) if not os.path.isfile(os.path.join(images, k + ".png"))]
    if miss:
        raise SystemExit("Thiếu ảnh trong %s: %s" % (images, ", ".join(miss[:12])))
    return sorted(o)


def drop_slots(sk, drop):
    """bỏ hẳn slot không dùng trong bản giao (vd mí mắt đã tắt)."""
    have = {s["name"] for s in sk["slots"]}
    bad = [d for d in drop if d not in have]
    if bad:
        raise SystemExit("--drop: không có slot %s" % bad)
    sk["slots"] = [s for s in sk["slots"] if s["name"] not in drop]
    for s in sk.get("skins", []):
        for d in drop:
            s.get("attachments", {}).pop(d, None)
    for a in sk.get("animations", {}).values():
        for d in drop:
            a.get("slots", {}).pop(d, None)
            for v in a.get("attachments", {}).values():
                v.pop(d, None)
        for t in a.get("drawOrder", []):
            if any(o["slot"] in drop for o in t.get("offsets", [])):
                raise SystemExit("--drop: anim có đổi thứ tự lớp chạm slot bị bỏ, phải sửa tay trong nguồn")


def slim(sk):
    """JSON gọn: bỏ edges / width / height của lưới (chỉ editor dùng), làm tròn số. Tổng weight mỗi đỉnh giữ đúng 1, không thì hình trôi ~1 px (2026-12-24)."""
    def weights(v):
        o, i = [], 0
        while i < len(v):
            n = int(v[i])
            q = [v[i + 1 + 4 * j:i + 5 + 4 * j] for j in range(n)]
            i += 1 + 4 * n
            w = [round(x[3], 4) for x in q]
            b = max(range(n), key=lambda j: w[j])
            w[b] = round(1 - sum(w[:b] + w[b + 1:]), 4)
            o.append(n)
            for x, k in zip(q, w):
                o += [int(x[0]), round(x[1], 2), round(x[2], 2), k]
        return o

    def rnd(o, k):
        if isinstance(o, float):
            v = round(o, k)
            return int(v) if v == int(v) else v
        if isinstance(o, list):
            return [rnd(i, k) for i in o]
        return {a: rnd(b, 5 if a in ("time", "curve") else k) for a, b in o.items()} if isinstance(o, dict) else o
    sk = json.loads(json.dumps(sk))
    for s in sk.get("skins", []):
        for sl in s.get("attachments", {}).values():
            for a in sl.values():
                if a.get("type") == "mesh":
                    for k in ("edges", "width", "height"):
                        a.pop(k, None)
                    if len(a["vertices"]) != len(a["uvs"]):
                        a["vertices"] = weights(a["vertices"])
    for k, n in (("skins", 4), ("bones", 3), ("animations", 4)):
        if k in sk:
            sk[k] = rnd(sk[k], n)
    return sk


def add_hash(sk):
    """thiếu skeleton.hash thì Unity không đọc được file (2026-12-24)."""
    h = {k: v for k, v in sk["skeleton"].items() if k != "hash"}
    h.setdefault("fps", 30)
    h.setdefault("spine", "4.2.43")
    d = dict(sk, skeleton=h)
    sk["skeleton"] = dict(hash=base64.b64encode(hashlib.sha1(json.dumps(d, sort_keys=True).encode()).digest()).decode()[:11], **h)
    return sk


def build(sk, images, name, scale, pa, pages=1, slimmed=False):
    """-> {tên file: bytes} hoặc None nếu ảnh không vừa số trang."""
    pma, pad = bool(pa.get("premultiplyAlpha")), int(pa.get("paddingX", 2))
    top = int(min(pa.get("maxWidth", 2048), pa.get("maxHeight", 2048)))
    names = names_of(sk, images)
    it = {k: load(os.path.join(images, k + ".png"), scale, pma, int(pa.get("alphaThreshold", 3))) for k in names}
    same, first = {}, {}
    for k in names:
        same[k] = first.setdefault((it[k][0].shape, it[k][0].tobytes()), k)
    uniq = {k: it[k] for k in names if same[k] == k}
    n = 256
    while True:
        pos = place(uniq, n, pages if n >= top else 1, pad)
        if pos or n >= top:
            break
        n *= 2
    if not pos:
        return None
    ext = pa.get("atlasExtension", ".atlas.txt")
    out, tx = {}, ""
    for i in range(max(p[0] for p in pos.values()) + 1):
        pg, fn = np.zeros((n, n, 4), np.uint8), name + ("" if i == 0 else "_%d" % (i + 1)) + ".png"
        tx += ("\n" if i else "") + "%s\nsize:%d,%d\nfilter:Linear,Linear\n%s%s" % (fn, n, n, "pma:true\n" if pma else "", "scale:%s\n" % scale if scale != 1 else "")
        for k in names:
            p = pos[same[k]]
            if p[0] != i:
                continue
            a, ox, oy, W, H = it[k]
            h, w = a.shape[:2]
            pg[p[2]:p[2] + h, p[1]:p[1] + w] = a
            tx += "%s\nbounds:%d,%d,%d,%d\noffsets:%d,%d,%d,%d\n" % (k, p[1], p[2], w, h, ox, oy, W, H)
        b = io.BytesIO()
        Image.fromarray(pg).save(b, "PNG", optimize=True)
        out[fn] = b.getvalue()
    out[name + ext] = tx.encode()
    j = add_hash(slim(sk) if slimmed else json.loads(json.dumps(sk)))
    j["skeleton"]["images"] = "./images/"
    out[name + ".json"] = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode()
    return out


def pack(sk, images, name, scale, pa, pages=1, max_mb=None):
    """gói vừa max_mb (1 MB = 1.000.000 byte, tính cả JSON + atlas + PNG): thử JSON gọn trước, còn nặng mới giảm scale. -> (file, scale, đã gọn)."""
    size = lambda f: sum(map(len, f.values())) / 1e6
    f = build(sk, images, name, scale, pa, pages)
    if f is None:
        s = scale
        while s > .1 and build(sk, images, name, round(s, 3), pa, pages) is None:
            s *= .95
        raise SystemExit("Ảnh không vừa %d trang %s ở scale %g. Vừa từ khoảng --scale %.2f trở xuống (hoặc --pages)." % (pages, pa.get("maxWidth"), scale, int(s * 100) / 100))
    if not max_mb or size(f) <= max_mb:
        return f, scale, False
    print("  %.2f MB > %g MB: làm gọn JSON" % (size(f), max_mb))
    f = build(sk, images, name, scale, pa, pages, True)
    lo = scale
    while size(f) > max_mb:
        js = len(f[name + ".json"]) / 1e6
        if js > max_mb * .9 or lo < .15:
            raise SystemExit("Riêng JSON đã %.2f MB, không xuống nổi %g MB. Giảm key / lưới trước (key_reduce.py)." % (js, max_mb))
        lo = round(min(lo - .01, lo * max(.8, ((max_mb - js) / max(size(f) - js, 1e-6)) ** .5)), 2)
        f = build(sk, images, name, lo, pa, pages, True)
        print("  thử scale %g: %.2f MB" % (lo, size(f)))
    return f, lo, True


def compare(ref, new, pairs, scale, out_img=None, **kw):
    """so từng frame bản mới với bản đã duyệt, vẽ bằng runtime thật ở đúng cỡ ảnh trong atlas. pairs: [(anim duyệt, anim giao)]. -> đạt?
    Đo sau khi làm mờ 3x3: bỏ qua nét mềm hơn do thu ảnh, vẫn thấy mất mảng / lệch chỗ; bỏ 3 px viền ngoài cùng của hình. Ngưỡng: một mảng > 40/255 rộng quá 0,02 % khung thì không đạt."""
    import render_runtime as R
    ok, worst, bg, k7 = True, None, np.array([153, 178.5, 204], np.float32), np.ones((7, 7), np.uint8)
    for a, b in pairs:
        sa, sb = R.scene_of(ref, a, once=True, bg=[.6, .7, .8], **kw), R.scene_of(new, b, once=True, bg=[.6, .7, .8])
        n = sa["frames"]
        with R.Stage(sa) as st:
            v = st.frame_view(list(range(n)))
        z = min(scale, 1400 / max(v[2] - v[0], v[3] - v[1]))
        size = [max(16, round((v[i + 2] - v[i]) * z / 2) * 2) for i in (0, 1)]
        v = [v[0], v[1], v[0] + size[0] / z, v[1] + size[1] / z]
        for s in (sa, sb):
            s["view"], s["size"] = v, size
        sb["frames"] = n
        A, B = R.render(sa), R.render(sb)
        m = []
        for i, (x, y) in enumerate(zip(A, B)):
            x, y = np.asarray(x).astype(np.float32), np.asarray(y).astype(np.float32)
            d = cv2.blur(np.abs(cv2.blur(x, (3, 3)) - cv2.blur(y, (3, 3))).max(2), (3, 3))
            for q in (x, y):   # viền ngoài cùng: ảnh cắt vuông sát mép bị kéo màu 1-2 px khi vẽ từ ảnh rời, từ atlas thì không
                on = (np.abs(q - bg).max(2) > 2).astype(np.uint8)
                d[(cv2.dilate(on, k7) > 0) & (cv2.erode(on, k7, borderValue=1) == 0)] = 0
            m.append((int((d > 40).sum()), float(d.max()), i))
        q = max(m)
        good = q[0] <= max(6, size[0] * size[1] * 2e-4)
        ok &= good
        print("  so bản duyệt · %s: %d frame, lệch nhiều nhất F%d (%d px, mức %.0f/255)  %s" % (b, n, q[2], q[0], q[1], "OK" if good else "KHÁC"))
        if worst is None or q[:2] > worst[0]:
            worst = (q[:2], A[q[2]], B[q[2]])
    if out_img and worst:
        x, y = worst[1], worst[2]
        d = np.clip(np.abs(np.asarray(x).astype(int) - np.asarray(y)).max(2) * 4, 0, 255).astype(np.uint8)
        S = Image.new("RGB", (x.width * 3, x.height))
        for i, im in enumerate((x, y, Image.fromarray(d).convert("RGB"))):
            S.paste(im, (i * x.width, 0))
        S.save(out_img)
        print("  ảnh so frame lệch nhất (duyệt | giao | phần lệch x4):", out_img)
    return ok
