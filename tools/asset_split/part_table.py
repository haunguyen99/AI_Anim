"""Bảng phân tích chi tiết (parts.json) và kiểm bảng với bộ layer: mỗi chi tiết là gì, gắn vào đâu, nằm trên / dưới cái nào, phần khuất là gì.

  python -I tools/asset_split/part_table.py <parts.json>                      # chưa có layer: kiểm bảng, in thứ tự lớp suy ra từ bảng
  python -I tools/asset_split/part_table.py <parts.json> --layers <_layers>   # kiểm thêm với layer thật
parts.json: {"parts": {tên layer: {"la", "gan_vao", "tren": [lớp ngay dưới nó], "duoi": [lớp đè lên nó], "khuat"}}}
LỖI = phải sửa (thứ tự trái bảng, vòng trên-dưới, vật treo lơ lửng, dòng thiếu). NGHI = mở ảnh xem (lớp dưới chưa vẽ bù, đè nhau mà bảng không nói).
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

NO = ("", "không", "khong", "-")


def edges(P):
    """{(trên, dưới)} gộp từ cả hai cột."""
    E = set()
    for n, p in P.items():
        E |= {(n, b) for b in p.get("tren", [])} | {(a, n) for a in p.get("duoi", [])}
    return E


def sort_layers(names, E):
    """thứ tự sau -> trước theo bảng; phần kẹt trong vòng trả riêng."""
    left, out = list(names), []
    while left:
        ok = [n for n in left if not any(a == n and b in left for a, b in E)]
        if not ok:
            # bỏ phần chỉ nằm trên vòng, giữ đúng các lớp trong vòng
            while True:
                top = [n for n in left if not any(b == n and a in left for a, b in E)]
                if not top:
                    return out, left
                left = [n for n in left if n not in top]
        out += ok[:1]
        left.remove(ok[0])
    return out, []


def load(folder, k=2):
    m = json.load(open(os.path.join(folder, "layers.json"), encoding="utf-8"))
    W, H = m["width"] // k + 1, m["height"] // k + 1
    M = {}
    for l in m["layers"]:
        a = np.zeros((m["height"], m["width"]), np.uint8)
        im = np.asarray(Image.open(os.path.join(folder, l["file"])).convert("RGBA"))[..., 3]
        y, x = max(l["y"], 0), max(l["x"], 0)
        im = im[y - l["y"]:, x - l["x"]:][:m["height"] - y, :m["width"] - x]
        a[y:y + im.shape[0], x:x + im.shape[1]] = im
        M[l["name"]] = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA) > 100
    return [l["name"] for l in m["layers"]], M, {l["name"] for l in m["layers"] if not l["visible"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("parts")
    ap.add_argument("--layers")
    ap.add_argument("--gap", type=int, default=6, help="vật treo cách vật giữ quá số px này = lơ lửng (px canvas)")
    a = ap.parse_args()
    P = json.load(open(a.parts, encoding="utf-8"))["parts"]
    bad, ask = [], []
    for n, p in P.items():
        for c in ("la", "khuat"):
            if not str(p.get(c, "")).strip():
                bad.append("%s: thiếu cột `%s`" % (n, c))
        if "chưa rõ" in str(p.get("la", "")).lower():
            ask.append("%s: chưa rõ là vật gì, phóng to concept hoặc hỏi" % n)
        for q in list(p.get("tren", [])) + list(p.get("duoi", [])) + ([p["gan_vao"]] if p.get("gan_vao") else []):
            if q not in P:
                bad.append("%s: nhắc tới `%s` không có trong bảng" % (n, q))
    E = {(x, y) for x, y in edges(P) if x in P and y in P}
    order, loop = sort_layers(P, E)
    if loop:
        bad.append("vòng trên-dưới, phải tách trước / sau một lớp trong: " + ", ".join(loop))
    if not a.layers:
        print("Thứ tự sau → trước theo bảng:\n  " + " · ".join(order))
    else:
        names, M, off = load(a.layers)
        ix = {n: i for i, n in enumerate(names)}
        bad += ["%s: có trong PSD, chưa có trong bảng" % n for n in names if n not in P and n not in off]
        bad += ["%s: có trong bảng, không có trong PSD" % n for n in P if n not in ix]
        E = {(x, y) for x, y in E if x in ix and y in ix}
        dil = lambda m, r: cv2.dilate(m.astype(np.uint8), np.ones((2 * r + 1, 2 * r + 1), np.uint8)) > 0
        for t, d in sorted(E, key=lambda e: ix[e[0]]):
            if ix[t] < ix[d]:
                bad.append("%s phải nằm TRÊN %s, PSD đang ngược" % (t, d))
            if t in off or d in off:
                continue
            ring = M[t] & dil(M[d] & ~M[t], 4)   # dải 8 px bên trong lớp trên, dọc chỗ lớp dưới ló ra
            if ring.sum() > 60 and (ring & M[d]).sum() < .5 * ring.sum():
                ask.append("%s chui dưới %s nhưng dừng ngay mép: mới vẽ bù %d%% dọc chỗ giáp" % (d, t, 100 * (ring & M[d]).sum() / ring.sum()))
        for n, p in P.items():
            g = p.get("gan_vao")
            if g and not n.endswith(("_glow", "_halo")) and n in M and g in M and n not in off and g not in off and not (dil(M[n], max(a.gap // 2, 1)) & M[g]).any():
                bad.append("%s: lơ lửng, không chạm `%s`" % (n, g))
        vis = [n for n in names if n in P and n not in off]
        up = {n: set() for n in names}   # lớp nào nằm trên n theo bảng, tính cả bắc cầu
        for _ in names:
            n0 = sum(map(len, up.values()))
            for t, d in E:
                up[d] |= {t} | up[t]
            if sum(map(len, up.values())) == n0:
                break
        near = {}
        cur = np.full(next(iter(M.values())).shape, -1, np.int16)   # lớp trên cùng tính tới lúc này
        for i, n in enumerate(vis):
            for j in np.unique(cur[M[n]]):
                if j >= 0:
                    near[(n, vis[j])] = int((cur[M[n]] == j).sum()) * 4
            cur[M[n]] = i
        for (t, d), px in sorted(near.items(), key=lambda z: -z[1]):
            if px > 1500 and t not in up[d]:
                ask.append("%s đè thẳng lên %s %d px mà bảng không nói tới" % (t, d, px))
        for i, n in enumerate(vis):
            f = 1 - (cur[M[n]] == i).mean() if M[n].any() else 0
            if f > .15 and str(P[n].get("khuat", "")).strip().lower() in NO:
                ask.append("%s: bị che %d%% nhưng cột `khuat` ghi không" % (n, f * 100))
    for t, z in (("LỖI", bad), ("NGHI", ask)):
        print("%s %d" % (t, len(z)))
        for q in z:
            print("  - " + q)
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(main())
