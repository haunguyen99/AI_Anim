"""Thay HÌNH của vài layer trong rig Spine đã có anim (sửa hình theo góp ý) mà không đụng xương, IK, key.

  python -I tools/spine/swap_layers.py <rig.json> --old <v_cũ>_layers --new <v_mới>_layers [--cfg rig_cfg.py] [--like ban_chot.json.bak] [--order] [--dry]
Chỉ thay layer khác nhau giữa hai bản. Ảnh rời: dời điểm gắn theo khung mới. Lưới: hình mới còn nằm trong lưới cũ thì giữ nguyên lưới; vượt ra ngoài thì
dựng lại lưới bằng MESH trong --cfg (thiếu --cfg thì dừng). --order: xếp lại slot theo thứ tự layer mới (anim có drawOrder thì từ chối).
Layer mới chưa có slot: khai "slot mới" bằng --add tên:xương. --like: so key với bản chốt sau khi ghi. Có bản lưu Hoàn tác trong Spine Live.
Rút từ 5 nhân vật sửa hình 2026-12-24/25.
"""
import argparse
import filecmp
import importlib.util
import json
import math
import os
import shutil
import sys
import tempfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import rig_kit as K  # noqa: E402


def meta(d):
    m = json.load(open(os.path.join(d, "layers.json"), encoding="utf-8"))
    miss = [l["file"] for l in m["layers"] if not os.path.isfile(os.path.join(d, l["file"]))]
    if miss:
        sys.exit("%s thiếu %d ảnh (lần xuất trước bị ngắt?): xuất lại PSD đã" % (d, len(miss)))
    return m, {l["name"]: l for l in m["layers"]}


def keys(j):
    return json.dumps([j["bones"], j.get("ik"), j.get("transform"), j.get("physics"), j.get("animations")], sort_keys=True)


def frame(cur, old, box):
    """khung thật của ảnh trong rig (có thể rộng hơn layer vì lần trước giữ lưới cũ); None nếu hình không phải bản --old."""
    a, b = np.asarray(cur.convert("RGBA")), np.asarray(old)
    ya, xa = np.nonzero(a[..., 3] > 2)
    yb, xb = np.nonzero(b[..., 3] > 2)
    if not len(ya) or not len(yb):
        return None
    dx, dy = int(xa.min() - xb.min()), int(ya.min() - yb.min())
    z = Image.new("RGBA", cur.size)
    z.paste(old, (dx, dy))
    d = np.abs(a[..., 3].astype(int) - np.asarray(z)[..., 3])
    return (box[0] - dx, box[1] - dy, cur.width, cur.height) if (d > 60).sum() <= max(40, .01 * (a[..., 3] > 60).sum()) else None


def in_mesh(at, img, off):
    """phần hình (alpha > 40) nằm ngoài lưới cũ, tính theo px khung cũ."""
    import cv2
    w, h = at["width"], at["height"]
    pad = 40
    cov = np.zeros((h + 2 * pad, w + 2 * pad), np.uint8)
    V = (np.array(at["uvs"]).reshape(-1, 2) * (w, h) + pad).round().astype(np.int32)
    for t in np.array(at["triangles"]).reshape(-1, 3):
        cv2.fillConvexPoly(cov, V[t], 1)
    cov = cv2.dilate(cov, np.ones((3, 3), np.uint8))
    a = np.asarray(img)[..., 3] > 40
    ys, xs = np.nonzero(a)
    xs, ys = xs + off[0] + pad, ys + off[1] + pad
    ok = (xs >= 0) & (ys >= 0) & (xs < cov.shape[1]) & (ys < cov.shape[0])
    return int((~ok).sum() + (cov[ys[ok], xs[ok]] == 0).sum())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rig")
    ap.add_argument("--old", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--cfg")
    ap.add_argument("--like")
    ap.add_argument("--add", action="append", default=[])
    ap.add_argument("--order", action="store_true")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    j = json.load(open(a.rig, encoding="utf-8"))
    before, imgs = keys(j), os.path.join(os.path.dirname(os.path.abspath(a.rig)), "images")
    (mo, A), (mn, B) = meta(a.old), meta(a.new)
    size = (round(j["skeleton"]["width"]), round(j["skeleton"]["height"]))
    if abs(mo["width"] / size[0] - mo["height"] / size[1]) > .01 or (mo["width"], mo["height"]) != (mn["width"], mn["height"]):
        sys.exit("Khung hai bản PSD và khung skeleton không cùng tỉ lệ: %s %s %s" % ((mo["width"], mo["height"]), (mn["width"], mn["height"]), size))
    add = dict(x.split(":") for x in a.add)
    att = j["skins"][0]["attachments"]
    home = {n: s for s, v in att.items() for n in v}   # ảnh -> slot (mắt nhắm nằm trong slot khác tên)
    ch = [n for n in B if n not in A or any(A[n][k] != B[n][k] for k in "xywh") or not filecmp.cmp(os.path.join(a.old, A[n]["file"]), os.path.join(a.new, B[n]["file"]), False)]
    lost = [n for n in ch if n not in home and n not in add]
    if lost:
        sys.exit("Layer chưa có trong rig: %s. Thêm --add tên:xương" % ", ".join(lost))
    print("khác nhau %d layer: %s" % (len(ch), ", ".join(ch)))
    if a.dry or not ch and not a.order:
        return 0
    cfg = None
    if a.cfg:
        sys.path.insert(0, os.path.dirname(os.path.abspath(a.cfg)))
        sp = importlib.util.spec_from_file_location("rig_cfg_swap", a.cfg)
        cfg = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(cfg)
    todo = {}
    with tempfile.TemporaryDirectory() as t:
        bo, _, _ = K.images(a.old, size, os.path.join(t, "o"))
        bn, al, _ = K.images(a.new, size, os.path.join(t, "n"))
        for n in ch:
            im = Image.open(os.path.join(t, "n", n + ".png")).copy()
            if n in add:
                if not cfg:
                    sys.exit("Slot mới cần --cfg để biết toạ độ xương")
                j["slots"].append({"name": n, "bone": add[n], "attachment": n})
                x, y, w, h = bn[n]
                lx, ly = cfg.RIG.local(add[n], *cfg.RIG.world((x + w / 2, y + h / 2)))
                att[n] = {n: {"x": round(lx, 3), "y": round(ly, 3), "rotation": round(-cfg.RIG.A[add[n]], 3), "width": w, "height": h}}
                todo[n] = im
                continue
            v, q = att[home[n]][n], bn[n]
            o = frame(Image.open(os.path.join(imgs, n + ".png")), Image.open(os.path.join(t, "o", n + ".png")).convert("RGBA"), bo[n])
            if not o:
                sys.exit("%s: hình trong rig không phải bản --old. Chọn đúng bản đang nằm trong rig." % n)
            off = (q[0] - o[0], q[1] - o[1])
            if v.get("type") == "mesh":
                out = in_mesh(v, im, off)
                if out <= 25 and off[0] >= 0 and off[1] >= 0 and off[0] + q[2] <= o[2] and off[1] + q[3] <= o[3]:
                    z = Image.new("RGBA", (o[2], o[3]))
                    z.paste(im, off)
                    im = z
                    print("  %s: giữ lưới cũ" % n)
                elif cfg and n in cfg.MESH:
                    fn, eps, edge, step = cfg.MESH[n][:4]
                    m = K.mesh(cfg.RIG, n, q, al[n], fn, eps, edge, step, getattr(cfg, "EXTRA", {}).get(n, ()))
                    if getattr(cfg, "FATTEN", 0):
                        K.fatten(cfg.RIG, m, q, fn, cfg.FATTEN)
                    att[home[n]][n] = m
                    print("  %s: hình vượt lưới cũ %d px, đã dựng lại lưới" % (n, out))
                else:
                    sys.exit("%s: hình mới vượt lưới cũ %d px, cần --cfg có MESH của layer này" % (n, out))
            else:
                sx, sy, r = v.get("scaleX", 1), v.get("scaleY", 1), math.radians(v.get("rotation", 0))
                dx, dy = ((q[0] + q[2] / 2) - (o[0] + o[2] / 2)) * sx, -((q[1] + q[3] / 2) - (o[1] + o[3] / 2)) * sy
                v["x"] = round(v.get("x", 0) + dx * math.cos(r) - dy * math.sin(r), 3)
                v["y"] = round(v.get("y", 0) + dx * math.sin(r) + dy * math.cos(r), 3)
                v["width"], v["height"] = q[2], q[3]
            todo[n] = im
        if a.order or add:
            if any("drawOrder" in z for z in j["animations"].values()):
                sys.exit("Có anim dùng drawOrder: đổi thứ tự slot sẽ làm lệch key đó, dựng lại anim ấy thay vì dùng lệnh này.")
            S = {s["name"]: s for s in j["slots"]}
            if set(S) - set(B):
                sys.exit("Slot không có trong PSD mới: %s" % ", ".join(sorted(set(S) - set(B))))
            j["slots"] = [S[n] for n in B if n in S]
        if keys(j) != before:
            sys.exit("Dừng: xương hoặc key bị đổi, không ghi gì.")
        try:
            import spine_live_cmd
            spine_live_cmd.claude_backup(os.path.abspath(a.rig), "Trước khi thay hình")
        except Exception as e:
            print("Không lưu được bản Hoàn tác:", e)
            shutil.copy(a.rig, a.rig + ".truoc_swap.bak")
        for n, im in todo.items():
            im.save(os.path.join(imgs, n + ".png"))
        json.dump(j, open(a.rig, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("Đã thay %d ảnh, xương và key không đổi." % len(todo))
    if a.like:
        L = json.load(open(a.like, encoding="utf-8"))["animations"]
        for n, z in L.items():
            y = j["animations"].get(n, {})
            print("  %s so với bản chốt: %s" % (n, "key giống hệt" if all(y.get(k) == z.get(k) for k in set(y) | set(z) if k != "drawOrder") else "KEY KHÁC"))
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(main())
