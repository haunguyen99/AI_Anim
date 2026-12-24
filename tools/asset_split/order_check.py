"""Tìm lớp xếp sai thứ tự: so bản ghép với concept từng điểm ảnh. Chỗ lớp TRÊN khác màu concept mà một lớp BỊ NÓ CHE lại khớp
= lớp dưới đáng lẽ nằm trên (hoặc lớp trên vẽ thừa). Chỉ là nghi vấn: phải mở ảnh xem từng chỗ.

  python -I tools/asset_split/order_check.py <concept.png> <thư mục _layers> --out <thư mục> [--min 60] [--top 24] [--suggest]
In: cặp (lớp trên > lớp dưới), số px theo concept, vị trí; ghi order_*.png: mỗi hàng concept | bản ghép | vùng nghi (đỏ).
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import partkit as K  # noqa: E402


def shift_of(con, flat, mask):
    """độ lệch (dx, dy) của canvas so với concept đã phóng: canvas có thể đã nới / dời."""
    g = lambda z: cv2.GaussianBlur(cv2.cvtColor(z.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 3) * mask
    (dx, dy), _ = cv2.phaseCorrelate(g(con), g(flat))
    return dx, dy


def find(con, L, order, tol_bad=46, tol_ok=20, blur=2.0):
    H, W = con.shape[:2]
    lab = lambda z: cv2.cvtColor(cv2.GaussianBlur(z.astype(np.uint8), (0, 0), blur), cv2.COLOR_RGB2LAB).astype(np.float32)
    C = lab(con)
    top = np.full((H, W), -1, np.int16)
    for i, n in enumerate(order):
        top[L[n][..., 3] > 200] = i
    D = {}
    for i, n in enumerate(order):
        a = L[n]
        m = a[..., 3] > 235
        if m.any():
            d = np.full((H, W), 999., np.float32)
            d[m] = np.sqrt(((lab(K.bleed(a)[..., :3]) - C) ** 2).sum(2))[m]
            D[i] = d
    td = np.full((H, W), 0., np.float32)
    for i, d in D.items():
        td = np.where(top == i, d, td)
    bad = (td > tol_bad) & (td < 900)
    best, who = np.full((H, W), 999., np.float32), np.full((H, W), -1, np.int16)
    for i, d in D.items():
        m = bad & (i < top) & (d < best)
        best[m], who[m] = d[m], i
    hit = bad & (best < tol_ok)
    hit = cv2.morphologyEx(hit.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
    out = []
    for key in np.unique((top.astype(np.int32) * 1000 + who)[hit]):
        t, w = divmod(int(key), 1000)
        n, c, st, ce = cv2.connectedComponentsWithStats(cv2.dilate((hit & (top == t) & (who == w)).astype(np.uint8), np.ones((5, 5), np.uint8)))
        for j in range(1, n):
            px = int((hit & (c == j)).sum())
            out.append(dict(tren=order[t], duoi=order[w], px=px, box=[int(v) for v in st[j, :4]], cach=t - w))
    return sorted(out, key=lambda z: -z["px"]), hit


def suggest(con, L, order, pairs, gain=25., cap=60., rounds=3, log=print):
    """thử từng cặp nghi: hạ lớp trên xuống ngay dưới lớp dưới, hoặc nâng lớp dưới lên ngay trên; nhận khi tổng sai màu (Lab, chặn ở cap,
    tính ở cỡ concept) giảm > gain (đơn vị: px sai hẳn). Trả (thứ tự mới, [việc đã đổi]). Vẫn phải xem ảnh: khớp ở tư thế gốc
    chưa chắc đúng khi cử động (lớp _back phải ở sau, tay cầm phải kẹp vũ khí)."""
    h, w = con.shape[:2]
    lab = lambda z: cv2.cvtColor(cv2.GaussianBlur(z.clip(0, 255).astype(np.uint8), (0, 0), .8), cv2.COLOR_RGB2LAB).astype(np.float32)
    P = {}
    for n in order:
        a = K.premul(L[n])
        ys, xs = np.where(a[..., 3] > 4)
        if len(xs):
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            P[n] = (y0, y1, x0, x1, a[y0:y1, x0:x1])
    C, bg = lab(con.astype(np.float32)), con[3, 3].astype(np.float32)

    def err(o, r):
        y0, y1, x0, x1 = r
        c = np.zeros((y1 - y0, x1 - x0, 3), np.float32) + bg
        for n in o:
            if n not in P:
                continue
            a0, a1, b0, b1, a = P[n]
            u0, u1, v0, v1 = max(a0, y0), min(a1, y1), max(b0, x0), min(b1, x1)
            if u0 >= u1 or v0 >= v1:
                continue
            q = a[u0 - a0:u1 - a0, v0 - b0:v1 - b0]
            t = c[u0 - y0:u1 - y0, v0 - x0:v1 - x0]
            t *= 1 - q[..., 3:] / 255
            t += q[..., :3]
        d = np.sqrt(((lab(c) - C[y0:y1, x0:x1]) ** 2).sum(2))
        return float(np.minimum(d, cap).sum() / cap)
    o, done = list(order), []
    for _ in range(rounds):
        ch = False
        for t, u in pairs:
            i, j = o.index(t), o.index(u)
            if i < j or t not in P or u not in P:
                continue
            best = None
            for nm in ("hạ", "nâng"):
                q = [n for n in o if n != (t if nm == "hạ" else u)]
                q.insert(q.index(u) if nm == "hạ" else q.index(t) + 1, t if nm == "hạ" else u)
                m = P[t if nm == "hạ" else u]
                mid = [P[n] for n in (o[j:i] if nm == "hạ" else o[j + 1:i + 1]) if n in P]   # chỉ vùng lớp này chồng lên các lớp nó nhảy qua mới đổi
                r = (max(m[0], min(z[0] for z in mid)) - 3, min(m[1], max(z[1] for z in mid)) + 3, max(m[2], min(z[2] for z in mid)) - 3, min(m[3], max(z[3] for z in mid)) + 3)
                r = max(r[0], 0), min(r[1], h), max(r[2], 0), min(r[3], w)
                if r[0] >= r[1] or r[2] >= r[3]:
                    continue
                g = err(o, r) - err(q, r)
                if best is None or g > best[0]:
                    best = (g, nm, q)
            if best and best[0] > gain:
                o, ch = best[2], True
                done.append((t, u, best[1], round(best[0])))
                log("  %s %s so với %s: khớp hơn %d px" % (best[1], t if best[1] == "hạ" else u, u if best[1] == "hạ" else t, best[0]))
        if not ch:
            break
    return o, done


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("concept")
    ap.add_argument("layers")
    ap.add_argument("--out", required=True)
    ap.add_argument("--min", type=int, default=60)
    ap.add_argument("--top", type=int, default=24)
    ap.add_argument("--suggest", action="store_true", help="thử đổi thứ tự, ghi order_new.json + ảnh trước / sau")
    a = ap.parse_args()
    order, L, off, (W, H) = K.load_layers(a.layers)
    order = [n for n in order if n not in off and not n.endswith(("_glow", "_halo", "shadow"))]
    im = Image.open(a.concept).convert("RGB")
    k = W / im.width
    if abs(H / im.height - k) > .01:
        k = round(min(W / im.width, H / im.height) * 2) / 2 or 1
    c = np.asarray(im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS))
    con = np.zeros((H, W, 3), np.uint8) + c[3, 3]
    con[:min(H, c.shape[0]), :min(W, c.shape[1])] = c[:H, :W]
    bg = Image.new("RGBA", (W, H), tuple(int(v) for v in c[3, 3]) + (255,))
    bg.alpha_composite(K.flatten(L, order, (W, H)))
    flat = np.asarray(bg.convert("RGB"))
    dx, dy = shift_of(con, flat, np.ones((H, W), np.float32))
    if max(abs(dx), abs(dy)) > 1.5:
        con = cv2.warpAffine(con, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderValue=tuple(int(v) for v in c[3, 3]))
    print("canvas %dx%d = %.2f lần concept, lệch (%.0f, %.0f)" % (W, H, k, dx, dy))
    r, hit = find(con, L, order)
    r = [z for z in r if z["px"] >= a.min * k * k]
    os.makedirs(a.out, exist_ok=True)
    red = flat.copy()
    red[hit] = (255, 0, 0)
    rows = r[:a.top]
    S = Image.new("RGB", (3 * 330 * 2, 356 * ((len(rows) + 1) // 2) or 1), (30, 30, 30))
    d = ImageDraw.Draw(S)
    for i, z in enumerate(rows):
        x, y, w, h = z["box"]
        s = int(max(w, h, 70 * k) * 1.8)
        x0, y0 = int(min(max(x + w // 2 - s // 2, 0), max(W - s, 0))), int(min(max(y + h // 2 - s // 2, 0), max(H - s, 0)))
        for j, q in enumerate((con, flat, red)):
            S.paste(Image.fromarray(q[y0:y0 + s, x0:x0 + s]).resize((326, 326)), (i % 2 * 990 + j * 330, i // 2 * 356 + 28))
        d.text((i % 2 * 990 + 4, i // 2 * 356 + 6), "%d. %s > %s  %d px" % (i + 1, z["tren"], z["duoi"], z["px"] / k / k), fill="yellow", font_size=17)
    S.save(os.path.join(a.out, "order_check.png"))
    print("%d chỗ nghi (>= %d px concept)" % (len(r), a.min))
    for i, z in enumerate(rows):
        print("%2d. %s đang che %s: %d px, khung %s" % (i + 1, z["tren"], z["duoi"], z["px"] / k / k, z["box"]))

    if a.suggest:
        z = (round(W / k), round(H / k))
        S = {n: K.unpremul(cv2.resize(K.premul(L[n]), z, interpolation=cv2.INTER_AREA)) for n in order}
        c2 = cv2.resize(con, z, interpolation=cv2.INTER_AREA)
        pr, seen = [], set()
        for q in find(con, L, order)[0]:
            if (q["tren"], q["duoi"]) not in seen and q["px"] > 25 * k * k:
                seen.add((q["tren"], q["duoi"]))
                pr.append((q["tren"], q["duoi"]))
        new, done = suggest(c2, S, order, pr[:45], rounds=2)
        json.dump(dict(order=new, doi=done), open(os.path.join(a.out, "order_new.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        g = Image.new("RGBA", (W, H), tuple(int(v) for v in con[3, 3]) + (255,))
        g.alpha_composite(K.flatten(L, new, (W, H)))
        o = Image.new("RGB", (W * 3, H))
        for i, q in enumerate((Image.fromarray(con), Image.fromarray(flat), g.convert("RGB"))):
            o.paste(q, (i * W, 0))
        o.save(os.path.join(a.out, "order_before_after.png"))
        print("đổi %d chỗ -> order_new.json, order_before_after.png (concept | cũ | mới)" % len(done))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
