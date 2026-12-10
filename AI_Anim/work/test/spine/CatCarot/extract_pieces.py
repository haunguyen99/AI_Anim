"""Tách ảnh cà rốt đã thái (src/carot_cut.png, 4 rãnh) thành 5 khúc layer pc0..pc4 theo các rãnh + ảnh cà rốt nguyên (cắt từ carot.psd).
pc0 = khúc đuôi (trái nhất, thay phần cà rốt nguyên còn lại khi dao lướt), pc4 = khúc cuống có lá (phải nhất, hiện ở nhát 1). Rãnh = dải đỏ sẫm hẹp; mép TRÁI của dải = ranh giới (dải thuộc khúc bên phải).
Ảnh cà rốt nguyên khớp ảnh thái: scale 2.86 (cut px / psd px), lệch (-15,-4) (đã dò bằng IoU 0.984).
Chạy: python -I extract_pieces.py   (cần numpy, Pillow, scipy)  -> images/carot_whole.png, images/pc0..pc4.png, pieces.json
"""
import json, math, os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
SC, OFF = 2.86, (-15.0, -4.0)
AXD = 39.5
NG = 4
# ---- ảnh nguyên (L0 của PSD), cắt sát
whole = Image.open(os.path.join(HERE, "src", "L0.png")).convert("RGBA")
wb = whole.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
whole.crop(wb).save(os.path.join(HERE, "images", "carot_whole.png"))
WC = ((wb[0] + wb[2]) / 2, (wb[1] + wb[3]) / 2)                         # tâm bbox trong canvas PSD
CC = (WC[0] * SC + OFF[0], WC[1] * SC + OFF[1])                         # tâm đó trong ảnh thái (px)

im = Image.open(os.path.join(HERE, "src", "carot_cut.png")).convert("RGBA")
A = np.asarray(im).astype(float); H, W = A.shape[:2]
r, g, b, a = A[..., 0], A[..., 1], A[..., 2], A[..., 3]
alpha = a > 128
gg = np.where(alpha, g, 255.0)
th = ndi.grey_closing(gg, size=(41, 41)) - gg                            # rãnh = vệt tối hẹp
inner = ndi.binary_erosion(alpha, iterations=18)
m = ndi.binary_opening(inner & (th > 30) & (r > 150) & (g < 150), iterations=1)
lab, n = ndi.label(m); sizes = ndi.sum(m, lab, range(1, n + 1))
ax = (math.cos(math.radians(AXD)), -math.sin(math.radians(AXD))); pe = (math.sin(math.radians(AXD)), math.cos(math.radians(AXD)))
cx, cy = CC
yy, xx = np.mgrid[:H, :W]
U = (xx - cx) * ax[0] + (yy - cy) * ax[1]; V = (xx - cx) * pe[0] + (yy - cy) * pe[1]
comps = [(float(U[lab == k + 1].mean()), k + 1) for k in np.argsort(-sizes)[:NG] if sizes[k] > 1500]
comps.sort(); assert len(comps) == NG, comps
data = []
for u0, k in comps:
    mk = lab == k; vs, us = V[mk], U[mk]
    bins = np.arange(np.floor(vs.min()), vs.max() + 8, 8); pts = []
    for i in range(len(bins) - 1):
        s = (vs >= bins[i]) & (vs < bins[i + 1])
        if s.sum() > 3: pts.append(((bins[i] + bins[i + 1]) / 2, us[s].min()))
    data.append(np.array(pts))
# bậc 2 với độ cong chung cho cả 4 rãnh (rãnh cuống chỉ có đoạn ngắn)
ind = [np.polyfit(d[:, 0], d[:, 1], 2) for d in data]
a_sh = float(np.mean([c[0] for c in ind[:3]]))
curves = []
for d in data:
    bc = np.polyfit(d[:, 0], d[:, 1] - a_sh * d[:, 0] ** 2, 1)
    curves.append(np.array([a_sh, bc[0], bc[1]]))
    print("rãnh: %d điểm, v %.0f..%.0f, lệch tối đa %.1f" % (len(d), d[:, 0].min(), d[:, 0].max(), np.abs(np.polyval(curves[-1], d[:, 0]) - d[:, 1]).max()))
idx = np.zeros((H, W), int)
for coef in curves: idx += (U >= np.polyval(coef, V)).astype(int)
out = {"pieces": {}, "clips": [], "groove_center": [], "cut_center": list(CC), "scale": SC}
for k in range(0, NG + 1):
    mk = alpha & (idx == k)
    ys, xs = np.where(mk); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    arr = A.copy().astype(np.uint8); arr[..., 3] = np.where(mk, arr[..., 3], 0).astype(np.uint8)
    Image.fromarray(arr[y0:y1, x0:x1]).save(os.path.join(HERE, "images", "pc%d.png" % k))
    out["pieces"][str(k)] = {"bbox": [int(x0), int(y0), int(x1), int(y1)], "centroid": [float(xs.mean()), float(ys.mean())]}
# polygon cắt j (j=0: rãnh phải nhất): vùng bên TRÁI mép trái rãnh, toạ độ px ảnh thái
for j in range(NG):
    coef = curves[NG - 1 - j]
    vv = np.linspace(-900, 900, 37); uu = np.polyval(coef, vv)
    pts = [(cx + u * ax[0] + v * pe[0], cy + u * ax[1] + v * pe[1]) for u, v in zip(uu, vv)]
    far = -1500.0
    pts += [(cx + far * ax[0] + 900 * pe[0], cy + far * ax[1] + 900 * pe[1]), (cx + far * ax[0] - 900 * pe[0], cy + far * ax[1] - 900 * pe[1])]
    out["clips"].append({"j": j, "poly": [[round(float(x), 1), round(float(y), 1)] for x, y in pts]})
    uc = np.polyval(coef, 0.0) + 10
    out["groove_center"].append([float(cx + uc * ax[0]), float(cy + uc * ax[1])])
json.dump(out, open(os.path.join(HERE, "pieces.json"), "w"), indent=1)
# ảnh kiểm: đường rãnh vẽ lên ảnh
from PIL import ImageDraw
bgim = Image.new("RGBA", im.size, (190, 190, 190, 255)); bgim.alpha_composite(im); d = ImageDraw.Draw(bgim)
for j, c in enumerate(out["clips"]):
    p = [tuple(q) for q in c["poly"][:37]]; d.line(p, fill=(0, 0, 255, 255), width=4)
bgim.resize((627, 627)).save(os.path.join(HERE, "ref", "grooves_check.png"))
print("ghi carot_whole.png + pc0..pc%d.png + pieces.json" % NG)
