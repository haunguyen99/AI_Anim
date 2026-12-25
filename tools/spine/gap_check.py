"""Soi khe hở giữa các lớp Spine: chỗ hai lớp đang liền nhau, khi diễn thì hé ra, lộ lớp nằm dưới hoặc nền trống thành vệt / lỗ nhỏ.
mesh_check.py không thấy lỗi này (lưới không lật mà mép ảnh vẫn rời nhau).

  python -I tools/spine/gap_check.py <json> --anim idle --out kiem/khe     soi các frame lệch nhau nhất, ghi ảnh soi từng khe
  python -I tools/spine/gap_check.py <json>                                mọi anim (trừ setup, rig_demo, test_*)
Tuỳ chọn: --frames 0,30,60 (tự chọn frame) · --count 20 (số frame tự chọn) · --max-width 16 (đơn vị skeleton; rộng hơn là hai bộ phận tách nhau thật)
  · --contrast 75 (lệch màu tối thiểu, 0-255) · --ignore slotA,slotB (hai lớp cố ý rời) · --all (in cả chỗ yếu: thoáng qua, màu gần giống)
  · --skin / --atlas / --images như render_runtime.py

Cách soi: vẽ từng lớp bằng runtime thật để biết mỗi điểm ảnh thuộc lớp nào; vệt mỏng của lớp dưới kẹp giữa hai lớp trên là nghi; lần hai mép đó
theo lưới sang các frame khác. Chỉ báo khi đủ ba điều:
  - KHE: ở pose gốc hai mép liền nhau, chưa bao giờ chồng sâu hay xa hẳn nhau, vệt dài. LỖ: nền trống bị bịt kín bốn phía,
    rộng vài đơn vị, cũng phải kín ở pose gốc.
  - màu lộ ra khác hẳn cả hai bên, và không tối hơn cả hai (vệt tối đọc là bóng / lòng trong);
  - còn đó ít nhất 3 frame liền (ngắn hơn thì mắt không kịp thấy).
KHÔNG bắt: khe đã hở sẵn ở pose gốc, vệt gần cùng màu, lòng ống tay áo tối lộ ra, lớp cộng sáng, clipping.
Thoát 1 khi có khe. Frame đếm từ 0. Công cụ chỉ chỗ để nhìn: mở ảnh soi rồi mới kết luận.
Hiệu chỉnh 2026-12-24 trên 2 bản bị trả (dựng lại đúng từng điểm ảnh) và 10 anim đã duyệt.
"""
import argparse
import io
import json
import os
import re
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_runtime as R  # noqa: E402

EMPTY = "nền trống"
SKIP = re.compile(r"^(setup|rig_demo|rig_test|test_.*|_.*)$")


def pick(geo, n):
    """n frame có dáng khác nhau nhất (chọn dần frame xa mọi frame đã chọn). Đo bằng vị trí tương đối giữa các lớp, không tính cả người cùng dời."""
    fr = sorted(geo)
    keys = sorted(set.intersection(*[{(g["slot"], g["att"], len(g["v"])) for g in geo[f]} for f in fr]))
    if not keys:
        return fr[::max(1, len(fr) // n)][:n]
    X = []
    for f in fr:
        d = {(g["slot"], g["att"], len(g["v"])): np.array(g["v"]).reshape(-1, 2) for g in geo[f]}
        P = np.concatenate([d[k][::max(1, len(d[k]) // 8)] for k in keys])
        X.append((P - P.mean(0)).ravel())
    X = np.array(X)
    dist = lambda i: np.abs(X - X[i]).max(1) + np.abs(X - X[i]).mean(1)
    sel = [0]
    D = dist(0)
    while len(sel) < min(n, len(fr)):
        i = int(D.argmax())
        if D[i] < .5:
            break
        sel.append(i)
        D = np.minimum(D, dist(i))
    return sorted(fr[i] for i in sel)


class Frame:
    """một frame đã vẽ tách lớp: own = số thứ tự slot trên cùng ở mỗi điểm ảnh (0 = trống), rank = thứ tự vẽ."""

    def __init__(self, own, cov, geo, rgb):
        self.own, self.cov, self.rgb = own, cov, rgb
        self.geo = {g["i"]: g for g in geo}
        n = max([g["i"] for g in geo] + [0]) + 1
        self.rank = np.full(max(n, int(own.max()) + 1), -1)
        for g in geo:
            self.rank[g["i"]] = g["z"]
        self.z = self.rank[own]


def track(a, b, i, pts):
    """điểm pts (toạ độ skeleton) nằm trên slot i ở frame a -> toạ độ ở frame b; None nếu slot tắt / đổi ảnh."""
    g, h = a.geo.get(i), b.geo.get(i)
    if not g or not h or g["att"] != h["att"] or len(g["v"]) != len(h["v"]):
        return None
    P, Q = np.array(g["v"]).reshape(-1, 2), np.array(h["v"]).reshape(-1, 2)
    T = np.array(g["t"]).reshape(-1, 3)
    A, U, V = P[T[:, 0]], P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]
    det = U[:, 0] * V[:, 1] - U[:, 1] * V[:, 0]
    ok = np.abs(det) > 1e-6
    A, U, V, T, det = A[ok], U[ok], V[ok], T[ok], det[ok]
    if not len(T):
        return None
    d = pts[:, None] - A[None]
    u = (d[..., 0] * V[:, 1] - d[..., 1] * V[:, 0]) / det
    v = (U[:, 0] * d[..., 1] - U[:, 1] * d[..., 0]) / det
    k = np.minimum(np.minimum(u, v), 1 - u - v).argmax(1)   # tam giác chứa điểm (hoặc gần nhất)
    n = np.arange(len(pts))
    u, v = u[n, k][:, None], v[n, k][:, None]
    return Q[T[k, 0]] * (1 - u - v) + Q[T[k, 1]] * u + Q[T[k, 2]] * v


def disk(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def cracks(fs, f, view, z, W, ignore, only=None, gate=None):
    """mọi khe ở frame f. fs: {frame: Frame}. z = điểm ảnh / đơn vị skeleton, W = bề rộng tối đa tính bằng điểm ảnh."""
    F, out = fs[f], []
    h, w = F.own.shape
    name = {i: g["slot"] for i, g in F.geo.items()}
    to_sk = lambda q: np.stack([view[0] + (q[:, 0] + .5) / z, view[1] + (q[:, 1] + .5) / z], 1)
    to_px = lambda q: np.stack([(q[..., 0] - view[0]) * z - .5, (q[..., 1] - view[1]) * z - .5], -1)
    for c in np.unique(F.own):
        zc = F.rank[c] if c else -1
        reg = (F.own == c).astype(np.uint8)
        big = cv2.copyMakeBorder(reg, W, W, W, W, cv2.BORDER_REPLICATE)   # sát khung hình không tính là vệt mỏng
        wide_c = cv2.morphologyEx(big, cv2.MORPH_OPEN, disk(W // 2))[W:-W, W:-W]
        thin = reg & ~wide_c
        near_wide = cv2.dilate(wide_c, np.ones((3, 3), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(thin, connectivity=8)
        for j in range(1, n):
            x, y, bw, bh, area = st[j]
            if area < 10:
                continue
            x0, y0, x1, y1 = max(0, x - W - 2), max(0, y - W - 2), min(w, x + bw + W + 2), min(h, y + bh + W + 2)
            m = lab[y0:y1, x0:x1] == j
            hole = not (near_wide[y0:y1, x0:x1][m]).any()   # bịt kín bốn phía = lỗ; còn ăn ra vùng rộng = khe hoặc chỉ là góc lõm nơi hai đường viền gặp nhau
            wid = 2 * cv2.distanceTransform(np.pad(m, 1).astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1]
            if wid.max() < 2.5:   # nửa điểm ảnh ở mép khử răng cưa
                continue
            own, rk = F.own[y0:y1, x0:x1], F.z[y0:y1, x0:x1]
            ys, xs = np.nonzero(m & (wid >= min(3, wid.max() * .6)))
            s = np.linspace(0, len(xs) - 1, min(len(xs), 60)).astype(int)
            P = np.stack([xs[s], ys[s]], 1)
            near = []
            for i in np.unique(own[rk > zc]):
                D, L = cv2.distanceTransformWithLabels((own != i).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
                yy, xx = np.nonzero(own == i)
                tab = np.zeros((L.max() + 1, 2), int)
                tab[L[yy, xx]] = np.stack([xx, yy], 1)
                near.append((i, D[P[:, 1], P[:, 0]], tab[L[P[:, 1], P[:, 0]]]))
            if len(near) < 2:
                continue
            dd = np.array([q[1] for q in near])
            o = dd.argsort(0)
            pairs = {}
            for k in range(len(P)):   # hai mép gần nhất, thuộc hai lớp khác nhau, ở hai phía của điểm
                ia = o[0, k]
                if dd[ia, k] > W:
                    continue
                va = near[ia][2][k] - P[k]
                for ib in o[1:, k]:
                    vb = near[ib][2][k] - P[k]
                    if dd[ia, k] + dd[ib, k] > W * 1.5:
                        break
                    if va @ vb < .35 * np.linalg.norm(va) * np.linalg.norm(vb):
                        pairs.setdefault((min(near[ia][0], near[ib][0]), max(near[ia][0], near[ib][0])), []).append((near[ia][0], near[ia][2][k], near[ib][0], near[ib][2][k], P[k]))
                        break
            if not pairs:
                continue
            (a, b), L = max(pairs.items(), key=lambda q: len(q[1]))
            if len(L) < .4 * len(P) or (ignore and {name[a], name[b]} <= ignore) or (only is not None and frozenset((name[a], name[b])) not in only):
                continue
            off = np.array([x0, y0])
            pa = np.array([q[1] if q[0] == a else q[3] for q in L]) + off
            pb = np.array([q[3] if q[0] == a else q[1] for q in L]) + off
            mid = np.array([q[4] for q in L]) + off
            # màu lộ ra phải khác cả hai mép
            col = lambda q: F.rgb[q[:, 1].clip(0, h - 1), q[:, 0].clip(0, w - 1)].astype(float)
            inn = lambda q, d: q + np.round((q - mid) / np.maximum(np.linalg.norm(q - mid, axis=1, keepdims=True), 1e-6) * d).astype(int)
            C0 = col(mid)
            ct = np.min([np.abs(C0 - col(inn(q, d))).max(1) for q in (pa, pb) for d in (3, 7, 12)], 0)   # vải có nếp sáng tối: chỉ tính khi khác mọi chỗ gần mép
            ct = 255. if c == 0 else float(np.median(ct))
            Y = [.299, .587, .114]
            dark = c != 0 and float(np.median(C0 @ Y)) < min(float(np.median(col(inn(q, 7)) @ Y)) for q in (pa, pb)) - 15   # tối hơn cả hai bên: mắt đọc là bóng / lòng trong
            c0 = dict(hole=hole, lo=name[c] if c else EMPTY, area=area / z / z, len=max(bw, bh) / z, width=float(wid.max()) / z, contrast=ct, dark=dark)
            if gate and not gate(c0):
                continue
            best, wide, deep = None, 0., 0.
            gap0 = np.linalg.norm(pa - pb, axis=1)
            for r, G in fs.items():
                if r == f:
                    continue
                qa, qb = track(F, G, a, to_sk(pa)), track(F, G, b, to_sk(pb))
                if qa is None or qb is None:
                    continue
                qa, qb = to_px(qa), to_px(qb)
                t = np.linspace(0, 1, 14)[:, None, None]
                S = np.round(qa * (1 - t) + qb * t).astype(int)
                inside = ((S >= 0) & (S < [w, h])).all(2).all(0)
                zr = G.z[S[..., 1].clip(0, h - 1), S[..., 0].clip(0, w - 1)]
                lim = G.rank[c] if c and c < len(G.rank) and G.rank[c] >= 0 else zc
                shut = (zr > lim).all(0) & inside
                if inside.any():
                    wide = max(wide, float(np.median(np.linalg.norm(qa - qb, axis=1)[inside] * ~shut[inside])))
                if shut.mean() >= .5:
                    deep = max(deep, float(np.median(np.linalg.norm(qa - qb, axis=1)[shut])))
                if best is None or shut.mean() > best[0]:
                    best = (float(shut.mean()), r)
            if best is None or best[0] < .5 or wide > 2.2 * W:   # có lúc hai mép xa hẳn nhau = hai bộ phận tách nhau thật
                continue
            out.append(dict(hole=hole, dark=dark, frame=f, lo=c0["lo"], a=name[a], b=name[b], width=round(float(wid.max()) / z, 1), area=round(area / z / z),
                            contrast=round(ct), shut=best[1], wide=round(wide / z, 1), deep=round(deep / z, 1), len=round(max(bw, bh) / z), at=[round(float(q)) for q in to_sk(mid.astype(float)).mean(0)],
                            box=[float(q) for q in (view[0] + x / z, view[1] + y / z, view[0] + (x + bw) / z, view[1] + (y + bh) / z)]))
    return out


def look(js, anim, frames=None, count=20, longest=1500, jobs=4, **kw):
    """vẽ tách lớp pose gốc (-1) và các frame cần soi -> ({frame: Frame}, frame, khung nhìn, điểm ảnh / đơn vị, số frame của anim)."""
    sc = R.scene_of(js, anim, once=True, bg=[1, 0, 1], **kw)
    with R.Stage(sc) as st:
        n = st.scene["frames"]
        geo = {int(k[4:]): json.loads(b) for k, b in st.run("geo", list(range(n)), 1).items()}
        fr = frames or pick(geo, count)
        s = st.scene
        s["view"] = v = st.frame_view(list(range(n)), .01)
        z = min(1.5, longest / max(v[2] - v[0], v[3] - v[1]))
        s["size"] = [round((v[i + 2] - v[i]) * z) for i in (0, 1)]
        s["view"] = v = [v[0], v[1], v[0] + s["size"][0] / z, v[1] + s["size"][1] / z]
        o, d = st.run("probe", [-1] + fr, jobs), st.run("draw", [-1] + fr, jobs)
    w, h = s["size"]
    fs = {}
    for f in [-1] + fr:
        rgb = np.asarray(Image.open(io.BytesIO(__import__("base64").b64decode(d["f_%d" % f].split(b",", 1)[1]))).convert("RGB"))[::-1]
        fs[f] = Frame(np.frombuffer(o["own_%d" % f], np.uint16).reshape(h, w), np.frombuffer(o["cov_%d" % f], np.uint8).reshape(h, w), json.loads(o["geo_%d" % f]), rgb)
    return fs, fr, v, z, n


def shape_ok(c, k, contrast):
    """phần xét được ngay trên một frame. k = cỡ hình so với nhân vật cao 900-2100 đơn vị."""
    if c["contrast"] < contrast or c["dark"]:
        return False
    pin = c["lo"] == EMPTY and c["hole"] and c["area"] >= 8 * k * k
    return pin or c["area"] >= 25 * k * k and (c["hole"] or c["len"] >= max(25 * k, 5 * c["width"]))   # còn thông ra vùng rộng mà ngắn = góc lõm nơi hai đường viền gặp nhau


def strong(c, k, w, contrast):
    """chỗ đáng báo, xét cả các frame khác. w = bề rộng tối đa (đơn vị skeleton)."""
    if not shape_ok(c, k, contrast) or c["shut"] != -1:
        return False
    pin = c["lo"] == EMPTY and c["hole"] and c["wide"] <= .4 * w and c["area"] <= 60 * k * k
    return pin or c["area"] >= 25 * k * k and c["wide"] <= .65 * w and c["deep"] <= .7 * w


def check(js, anim, frames=None, count=20, max_width=None, contrast=75, ignore=(), weak=False, **kw):
    """weak=True: trả cả chỗ yếu (chậm gấp đôi). -> (khe đã gộp theo cặp lớp, có khoá "weak" = lý do nếu là chỗ yếu; frame đã soi; {frame: ảnh}; khung nhìn)."""
    fs, fr, v, z, n = look(js, anim, frames, count, **kw)
    big = max(v[2] - v[0], v[3] - v[1])
    k = big / min(max(big, 900), 2100)
    W = max(6, round((max_width or 16 * k) * z))
    ignore = set(ignore)
    gate = None if weak else lambda c: shape_ok(c, k, contrast)
    al = [c for f in fr for c in cracks(fs, f, v, z, W, ignore, None, gate)]
    grp = {}
    for c in al:
        c["ok"] = strong(c, k, W / z, contrast)
        grp.setdefault((c["lo"], frozenset((c["a"], c["b"]))), []).append(c)
    top = {g: max(L, key=lambda c: (c["ok"], c["area"])) for g, L in grp.items()}
    # khe đáng báo phải còn đó >= 3 frame liền: vẽ thêm các frame sát bên
    hot = {g: c for g, c in top.items() if c["ok"]}
    near = sorted({q for c in hot.values() for q in range(c["frame"] - 2, c["frame"] + 3) if 0 <= q < n} - set(fs))
    if near:
        fs.update({f: F for f, F in look(js, anim, near, **kw)[0].items() if f >= 0})
    seen = {}
    for f in sorted({q for c in hot.values() for q in range(c["frame"] - 2, c["frame"] + 3) if 0 <= q < n}):
        for c in cracks(fs, f, v, z, W, ignore, {g[1] for g in hot}, gate):
            seen.setdefault((c["lo"], frozenset((c["a"], c["b"]))), set()).add(f)
    res = []
    for g, c in top.items():
        S = seen.get(g, set()) | {c["frame"]}
        run = 1
        for d in (1, -1):
            q = c["frame"] + d
            while q in S:
                run, q = run + 1, q + d
        why = "" if c["ok"] and run >= min(3, n) else "thoáng %d frame" % run if c["ok"] else "màu gần giống" if c["contrast"] < contrast else "tối, dễ đọc là bóng" if c["dark"] else "hở sẵn ở pose gốc" if c["shut"] != -1 else "có thể là hai phần tách nhau"
        res.append(dict(c, frames=sorted({q["frame"] for q in grp[g]} | S), weak=why))
    return sorted(res, key=lambda c: (bool(c["weak"]), -c["area"])), fr, {f: Image.fromarray(F.rgb[::-1]) for f, F in fs.items()}, v


def pictures(res, ims, v, out, top=12):
    """mỗi khe một hàng: frame hở (khoanh vàng) | frame khép kín cùng chỗ."""
    if not res:
        return None
    C, rows = 380, []
    for c in res[:top]:
        im = ims[c["frame"]]
        z = im.width / (v[2] - v[0])
        bx = [(c["box"][0] - v[0]) * z, (v[3] - c["box"][3]) * z, (c["box"][2] - v[0]) * z, (v[3] - c["box"][1]) * z]
        cx, cy, r = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2, max(bx[2] - bx[0], bx[3] - bx[1], 60) * .5 + 25
        row = Image.new("RGB", (2 * C, C + 20), (20, 20, 20))
        for i, f in enumerate((c["frame"], c["shut"])):
            q = ims[f].crop([int(cx - r), int(cy - r), int(cx + r), int(cy + r)]).resize((C, C), Image.LANCZOS)
            k = C / (2 * r)
            if i == 0:
                ImageDraw.Draw(q).rectangle([(bx[0] - cx + r) * k - 6, (bx[1] - cy + r) * k - 6, (bx[2] - cx + r) * k + 6, (bx[3] - cy + r) * k + 6], outline=(255, 230, 0), width=2)
            row.paste(q, (i * C, 20))
            ImageDraw.Draw(row).text((i * C + 6, 4), ("HO F%d: %s - %s" % (f, c["a"], c["b"])) if i == 0 else ("khep F%d" % f if f >= 0 else "khep: pose goc"), fill=(255, 255, 0))
        rows.append(row)
    cols = 2 if len(rows) > 3 else 1
    S = Image.new("RGB", (2 * C * cols, (C + 20) * -(-len(rows) // cols)))
    for i, row in enumerate(rows):
        S.paste(row, (i % cols * 2 * C, i // cols * (C + 20)))
    S.save(out)
    return out


def spans(f):
    o = []
    for x in f:
        if o and x == o[-1][1] + 1:
            o[-1][1] = x
        else:
            o.append([x, x])
    return ",".join("%d-%d" % (a, b) if b > a else str(a) for a, b in o)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("json")
    ap.add_argument("--anim")
    ap.add_argument("--frames")
    ap.add_argument("--count", type=int, default=20)
    ap.add_argument("--max-width", type=float)
    ap.add_argument("--contrast", type=float, default=75)
    ap.add_argument("--ignore", default="")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--out")
    for x in ("skin", "atlas", "images"):
        ap.add_argument("--" + x)
    a = ap.parse_args()
    raw = json.load(open(a.json, encoding="utf-8"))
    an = a.anim.split(",") if a.anim else [x for x in raw.get("animations", {}) if not SKIP.match(x)]
    kw = {k: getattr(a, k) if k == "skin" else os.path.abspath(getattr(a, k)) for k in ("skin", "atlas", "images") if getattr(a, k)}
    bad = 0
    for x in an:
        res, fr, ims, v = check(a.json, x, R.frames_of(a.frames, 0) if a.frames else None, a.count, a.max_width, a.contrast, set(filter(None, a.ignore.split(","))), a.all, **kw)
        hard = [c for c in res if not c["weak"]]
        bad += len(hard)
        print("%s: %s · soi frame %s" % (x, "%d khe hở" % len(hard) if hard else "không thấy khe hở", ",".join(map(str, fr))))
        for c in res if a.all else hard:
            print("  %s %s | %s lộ %s · rộng %g dài %d · rõ nhất F%d (hở ở F%s), khép ở %s · tại (%d, %d) · màu lệch %d%s" % (
                "LỖ " if c["hole"] else "KHE", c["a"], c["b"], c["lo"], c["width"], c["len"], c["frame"], spans(c["frames"]), "F%d" % c["shut"] if c["shut"] >= 0 else "pose gốc", *c["at"], c["contrast"],
                " · yếu: " + c["weak"] if c["weak"] else ""))
        if a.out and (res if a.all else hard):
            os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
            print("  ảnh soi:", pictures(res if a.all else hard, ims, v, "%s_%s.png" % (a.out, x)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
