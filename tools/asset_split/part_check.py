"""Soi TỪNG chi tiết sau khi ghép: đúng concept chưa, đủ để rig / anim chưa.

  python -I tools/asset_split/part_check.py <concept.png> <_layers> <parts.json> --out <thư mục> [--only a,b] [--rows 7]
Mỗi hàng một chi tiết: concept | bản ghép | chi tiết đứng riêng (nền hồng) | xoay +góc | xoay -góc (đỏ = hở nền quanh khớp).
parts.json (xem part_table.py) thêm cho mỗi chi tiết: "cu_dong" (làm gì trong anim), "goc" (độ xoay lớn nhất phải chịu, 0 = đứng yên),
"tam" ([x, y] px concept, tâm xoay = khớp / chỗ gắn). Xoay kéo theo mọi chi tiết gắn vào nó (gan_vao). Chi tiết uốn bằng lưới chỉ được thử như vật cứng.
Ghi part_check_NN.png + part_check.json; cột "dung" / "du" để người soi điền sau khi xem ảnh: số đo chỉ xếp thứ tự xem, không thay mắt.
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from order_check import shift_of  # noqa: E402

BG, PINK, CELL = (120, 150, 170), (255, 120, 200), 330


def over(dst, im, x, y):
    """dán im RGBA (uint8) lên dst RGBA float (màu đã nhân alpha) tại (x, y), tự cắt mép."""
    H, W = dst.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + im.shape[1], W), min(y + im.shape[0], H)
    if x1 <= x0 or y1 <= y0:
        return
    s = im[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)
    k = s[..., 3:] / 255
    d = dst[y0:y1, x0:x1]
    d[..., :3] = s[..., :3] * k + d[..., :3] * (1 - k)
    d[..., 3:] = s[..., 3:] + d[..., 3:] * (1 - k)


def on(a, col=BG):
    return (a[..., :3] + np.array(col, np.float32) * (1 - a[..., 3:] / 255)).clip(0, 255).astype(np.uint8)


def turn(im, x, y, c, deg):
    """xoay layer quanh c (px canvas) -> (ảnh mới, x, y)."""
    h, w = im.shape[:2]
    M = cv2.getRotationMatrix2D((c[0] - x, c[1] - y), deg, 1)
    p = (M[:, :2] @ np.array([[0, w, w, 0], [0, 0, h, h]], float)).T + M[:, 2]
    lo = np.floor(p.min(0)).astype(int)
    M[:, 2] -= lo
    n = np.ceil(p.max(0)).astype(int) - lo
    q = im.astype(np.float32)
    q[..., :3] *= q[..., 3:] / 255
    q = cv2.warpAffine(q, M, (int(n[0]), int(n[1])))
    q[..., :3] /= np.maximum(q[..., 3:] / 255, .004)
    return q.clip(0, 255).astype(np.uint8), x + int(lo[0]), y + int(lo[1])


def closed_holes(a):
    """vùng trong suốt không thông ra ngoài."""
    bg = (a < 90).astype(np.uint8)
    n, c = cv2.connectedComponents(np.pad(bg, 1, constant_values=1), connectivity=4)
    c = c[1:-1, 1:-1]
    return (bg > 0) & (c != c[0, 0] if bg[0, 0] else c > 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("concept")
    ap.add_argument("layers")
    ap.add_argument("parts")
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="")
    ap.add_argument("--rows", type=int, default=7)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    P = json.load(open(a.parts, encoding="utf-8"))["parts"]
    m = json.load(open(os.path.join(a.layers, "layers.json"), encoding="utf-8"))
    W, H = m["width"], m["height"]
    L = {l["name"]: (np.asarray(Image.open(os.path.join(a.layers, l["file"])).convert("RGBA")), l["x"], l["y"]) for l in m["layers"]}
    vis = [l["name"] for l in m["layers"] if l["visible"]]
    glow = tuple(n for n in vis if n.endswith(("_glow", "_halo")))
    body = [n for n in vis if n not in glow]

    def comp(move=(), c=(0, 0), deg=0):
        o = np.zeros((H, W, 4), np.float32)
        for n in body:
            over(o, *(turn(*L[n], c, deg) if n in move else L[n]))
        return o

    flat = comp()
    F = on(flat)
    con = Image.open(a.concept).convert("RGBA")
    k = W / con.width
    q = np.asarray(con.resize((W, round(con.height * k)), Image.LANCZOS)).astype(np.float32)
    q[..., :3] *= q[..., 3:] / 255
    C = np.full((H, W, 3), BG, np.uint8)
    C[:min(H, len(q))] = on(q)[:H]
    dx, dy = shift_of(C, F, np.ones((H, W), np.float32))
    if abs(dx) + abs(dy) > 1.5:
        C = cv2.warpAffine(C, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderValue=BG)
    else:
        dx = dy = 0
    lab = lambda z: cv2.cvtColor(cv2.GaussianBlur(z, (0, 0), 2.5), cv2.COLOR_RGB2LAB).astype(np.float32)
    diff = np.sqrt(((lab(C) - lab(F)) ** 2).sum(2))
    top = np.full((H, W), -1, np.int16)
    for i, n in enumerate(body):
        im, x, y = L[n]
        x0, y0 = max(x, 0), max(y, 0)
        s = im[y0 - y:H - y, x0 - x:W - x, 3] > 200
        top[y0:y0 + s.shape[0], x0:x0 + s.shape[1]][s] = i
    hole0 = closed_holes(flat[..., 3])
    kids = {}
    for n, p in P.items():
        kids.setdefault(p.get("gan_vao") or "", []).append(n)

    def tree(n, seen):
        if n not in seen:
            seen.add(n)
            for z in kids.get(n, []):
                tree(z, seen)
        return seen

    R = []
    pick = [n for n in a.only.split(",") if n] or body
    for n in pick:
        p, i = P.get(n, {}), body.index(n)
        see = top == i
        im = L[n][0]
        r = dict(ten=n, la=p.get("la", "CHƯA CÓ TRONG BẢNG"), cu_dong=p.get("cu_dong", ""), thay=int(see.sum()),
                 lech=round(float((diff[see] > 40).mean() * 100), 1) if see.any() else None,
                 khuat=round(100 - 100 * see.sum() / max((im[..., 3] > 200).sum(), 1)), ho=None, dung="", du="")
        R.append(r)
    R.sort(key=lambda r: -(r["lech"] or 0) * min(r["thay"], 4000) ** .5)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 15)
    except Exception:
        font = ImageFont.load_default()
    page = None
    for j, r in enumerate(R):
        n, p = r["ten"], P.get(r["ten"], {})
        im, x, y = L[n]
        s = max(im.shape[0], im.shape[1], 90) * 1.25
        cx, cy = x + im.shape[1] / 2, y + im.shape[0] / 2
        box = [int(cx - s / 2), int(cy - s / 2), int(cx + s / 2), int(cy + s / 2)]
        cut = lambda z, b=box: Image.fromarray(z).crop(b).resize((CELL, CELL), Image.LANCZOS)
        one = np.zeros((H, W, 4), np.float32)
        over(one, im, x, y)
        cells = [cut(C), cut(F), cut(on(one, PINK))]
        g = float(p.get("goc") or 0)
        if g and p.get("tam"):
            c = (p["tam"][0] * k + dx, p["tam"][1] * k + dy)
            mv = tree(n, set())
            near = np.hypot(np.arange(W)[None] - c[0], np.arange(H)[:, None] - c[1]) < 60 * k   # chỉ tính quanh khớp: tóc, chân tách nhau tạo kẽ là bình thường
            r["ho"] = 0
            big = [int(box[0] - s * .2), int(box[1] - s * .2), int(box[2] + s * .2), int(box[3] + s * .2)]
            for d in (g, -g):
                o = comp(mv, c, d)
                h = cv2.morphologyEx((closed_holes(o[..., 3]) & ~hole0 & (flat[..., 3] > 200) & near).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
                r["ho"] = max(r["ho"], int(h.sum()))
                z = on(o)
                z[h] = (255, 0, 0)
                cells.append(cut(z, big))
        if j % a.rows == 0:
            page = Image.new("RGB", (CELL * 5 + 40, (CELL + 26) * min(a.rows, len(R) - j)), (24, 24, 28))
        t = (j % a.rows) * (CELL + 26)
        d = ImageDraw.Draw(page)
        d.text((6, t + 4), "%s: %s | lệch concept %s%% | khuất %d%% | %s ±%g°%s" % (
            n, r["la"], r["lech"], r["khuat"], r["cu_dong"] or "chưa ghi cử động", g, "" if r["ho"] is None else " | hở %d px" % r["ho"]), (255, 255, 255), font)
        for e, z in enumerate(cells):
            page.paste(z, (e * (CELL + 10), t + 26))
        page.save(os.path.join(a.out, "part_check_%02d.png" % (j // a.rows)))
    json.dump(R, open(os.path.join(a.out, "part_check.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d chi tiết, %d trang -> %s" % (len(R), (len(R) - 1) // a.rows + 1, a.out))
    for r in R:
        w = []
        if r["lech"] is None:
            w.append("khuất hết: không so được với concept, xem hình đứng riêng")
        elif r["lech"] > 12:
            w.append("lệch concept %s%%" % r["lech"])
        if r["ho"] and r["ho"] > 60:
            w.append("hở nền quanh khớp %d px" % r["ho"])
        if not r["cu_dong"]:
            w.append("chưa ghi cử động")
        elif (P[r["ten"]].get("goc") or 0) and not P[r["ten"]].get("tam"):
            w.append("có góc xoay mà thiếu tâm")
        if w:
            print("  - %s: %s" % (r["ten"], "; ".join(w)))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
