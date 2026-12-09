"""Tách ảnh dưa đã thái (images/cuc_cut.png) thành 7 lát layer pc1..pc7 theo các rãnh cắt (người dùng 2026-12-09: tách quả dưa thành layer lát cắt,
dùng draw order đưa dao vào giữa các lát). Rãnh = dải kem sáng cong; ranh giới lát = mép TRÁI của dải (dải thuộc lát bên phải = mặt cắt).
Dùng 7 rãnh bên phải (bỏ rãnh trái cùng: phần dưa còn lại bên trái dùng ảnh dưa nguyên cuc_whole.png). Ghi images/pc1..pc7.png + pieces.json.
Chạy: python -I extract_pieces.py   (cần numpy, Pillow, scipy)
"""
import json, math, os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(HERE, "src", "cuc_cut.png")).convert("RGBA")
A = np.asarray(im).astype(float); H, W = A.shape[:2]
r, g, b, a = A[..., 0], A[..., 1], A[..., 2], A[..., 3]
alpha = a > 8
cream = ndi.binary_opening((r > 165) & (g > 185) & (b > 110) & (g > r - 5) & (a > 200), iterations=1)
lab, n = ndi.label(cream)
sizes = ndi.sum(cream, lab, range(1, n + 1))
AXD = 34.0
ax = (math.cos(math.radians(AXD)), -math.sin(math.radians(AXD))); pe = (math.sin(math.radians(AXD)), math.cos(math.radians(AXD)))
cx, cy = (97 + 1151) / 2, (171 + 1051) / 2
yy, xx = np.mgrid[:H, :W]
U = (xx - cx) * ax[0] + (yy - cy) * ax[1]; V = (xx - cx) * pe[0] + (yy - cy) * pe[1]
grooves = []
for k in np.argsort(-sizes)[:9]:
    if sizes[k] < 3000: continue
    m = lab == k + 1
    if np.hypot(*(np.array([xx[m].mean() - 269, yy[m].mean() - 701]))) < 5: continue
    grooves.append((float(U[m].mean()), k + 1))
grooves.sort()
print("rãnh:", [(round(u), k) for u, k in grooves])
# bỏ mảnh vụn cạnh rãnh trái (u < -330: highlight đầu quả), giữ 8 rãnh thật
grooves = [x for x in grooves if x[0] > -330]
assert len(grooves) == 8, len(grooves)
chosen = grooves[1:]                                  # 7 rãnh bên phải
curves = []
for u0, k in chosen:
    m = lab == k
    vs, us = V[m], U[m]
    bins = np.arange(np.floor(vs.min()), vs.max() + 8, 8)
    pts = []
    for i in range(len(bins) - 1):
        s = (vs >= bins[i]) & (vs < bins[i + 1])
        if s.sum() > 3: pts.append(((bins[i] + bins[i + 1]) / 2, us[s].min()))
    pts = np.array(pts); coef = np.polyfit(pts[:, 0], pts[:, 1], 2)
    curves.append(coef); print("rãnh u=%d: %d điểm, lệch tối đa %.1f" % (u0, len(pts), np.abs(np.polyval(coef, pts[:, 0]) - pts[:, 1]).max()))
# chỉ số lát: số rãnh có mép trái <= u
idx = np.zeros((H, W), int)
for coef in curves: idx += (U >= np.polyval(coef, V)).astype(int)
out = {"pieces": {}, "clips": [], "groove_center": [], "rem_centroid": None}
solid = alpha
for k in range(1, 8):
    mk = solid & (idx == k)
    ys, xs = np.where(mk); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    arr = A.copy().astype(np.uint8); arr[..., 3] = np.where(mk, arr[..., 3], 0).astype(np.uint8)
    Image.fromarray(arr[y0:y1, x0:x1]).save(os.path.join(HERE, "images", "pc%d.png" % k))
    out["pieces"][str(k)] = {"bbox": [int(x0), int(y0), int(x1), int(y1)], "centroid": [float(xs.mean()), float(ys.mean())]}
rem = solid & (idx == 0); ys, xs = np.where(rem); out["rem_centroid"] = [float(xs.mean()), float(ys.mean())]
# polygon cắt j (j=0: rãnh phải nhất): vùng bên TRÁI mép trái rãnh, toạ độ px ảnh
for j in range(7):
    coef = curves[6 - j]
    vv = np.linspace(-700, 700, 29); uu = np.polyval(coef, vv)
    pts = [(cx + u * ax[0] + v * pe[0], cy + u * ax[1] + v * pe[1]) for u, v in zip(uu, vv)]
    far = -1500.0
    pts += [(cx + far * ax[0] + 700 * pe[0], cy + far * ax[1] + 700 * pe[1]), (cx + far * ax[0] - 700 * pe[0], cy + far * ax[1] - 700 * pe[1])]
    out["clips"].append({"j": j, "poly": [[round(float(x), 1), round(float(y), 1)] for x, y in pts]})
    uc = np.polyval(coef, 0.0) + 14                    # giữa dải kem (rộng ~28 px dọc trục)
    out["groove_center"].append([float(cx + uc * ax[0]), float(cy + uc * ax[1])])
json.dump(out, open(os.path.join(HERE, "pieces.json"), "w"), indent=1)
print("ghi pc1..pc7.png + pieces.json")
