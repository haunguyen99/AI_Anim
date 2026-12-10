"""Khe rạch dọc cà rốt (người dùng 2026-12-10: trước khi thái thêm hành động rạch ở giữa cà rốt). Nguồn = lớp 'Cà rốt cam với khe cắt dọc' trong carot.psd (4 lớp giống hệt nhau -> L2).
Làm: (1) images/carot_slit.png = cà rốt có khe, cắt cùng khung với carot_whole.png; (2) tìm khe = chỗ khác giữa L2 và L0 (cà rốt không khe), ghi 2 đầu khe + trục vào slit.json;
(3) in khe lên các khúc pc1..pc4 / pc0 (đã tách bởi extract_pieces.py) để sau nhát thái khúc vẫn có khe.
Chạy sau extract_pieces.py: python -I make_slit.py   (cần numpy, Pillow, scipy)
"""
import json, os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
L0 = Image.open(os.path.join(HERE, "src", "L0.png")).convert("RGBA")
L2 = Image.open(os.path.join(HERE, "src", "L2.png")).convert("RGBA")
wb = L0.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
L2.crop(wb).save(os.path.join(HERE, "images", "carot_slit.png"))
WC = ((wb[0] + wb[2]) / 2, (wb[1] + wb[3]) / 2)
A0 = np.asarray(L0).astype(float); A2 = np.asarray(L2).astype(float)
d = np.abs(A2[..., :3] - A0[..., :3]).max(-1) * (A0[..., 3] > 200)
core = d > 40
ys, xs = np.where(core); pts = np.c_[xs, ys].astype(float); c = pts.mean(0)
u, s, vt = np.linalg.svd(pts - c, full_matrices=False); ax = vt[0] if vt[0][0] > 0 else -vt[0]     # ax: hướng sang phải (đầu cuống)
t = (pts - c) @ ax; p_tip = c + ax * t.min(); p_crown = c + ax * t.max()
loc = lambda p: [float(p[0] - WC[0]), float(-(p[1] - WC[1]))]                                     # canvas psd -> toạ độ xương cuc (y lên)
print("khe: %d px, đầu đuôi %s, đầu cuống %s" % (core.sum(), np.round(p_tip), np.round(p_crown)))
# mặt nạ khe (nở ra + làm mềm mép)
mk = ndi.binary_dilation(d > 14, iterations=5)
mask = ndi.gaussian_filter(mk.astype(float), 3.0)
# ---- in khe lên các khúc (ảnh thái = canvas * SC + OFF)
P = json.load(open(os.path.join(HERE, "pieces.json"), encoding="utf8")); SC = P["scale"]; OFF = (-15.0, -4.0)
cw, ch = L0.size
big = (int(cw * SC), int(ch * SC))
rgb = np.asarray(L2.resize(big, Image.BICUBIC)).astype(float)[..., :3]
mbig = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).resize(big, Image.BICUBIC)).astype(float) / 255.0
for k, info in P["pieces"].items():
    x0, y0, x1, y1 = info["bbox"]; f = os.path.join(HERE, "images", "pc%s.png" % k)
    pc = np.asarray(Image.open(f).convert("RGBA")).astype(float)
    for yy in range(pc.shape[0]):
        pass
    H, W = pc.shape[:2]
    sx0, sy0 = int(round(x0 - OFF[0])), int(round(y0 - OFF[1]))              # toạ độ cùng khung với ảnh L2 phóng to
    sub_rgb = np.zeros((H, W, 3)); sub_m = np.zeros((H, W))
    ax0, ay0 = max(0, sx0), max(0, sy0); ax1, ay1 = min(big[0], sx0 + W), min(big[1], sy0 + H)
    if ax1 > ax0 and ay1 > ay0:
        sub_rgb[ay0 - sy0:ay1 - sy0, ax0 - sx0:ax1 - sx0] = rgb[ay0:ay1, ax0:ax1]
        sub_m[ay0 - sy0:ay1 - sy0, ax0 - sx0:ax1 - sx0] = mbig[ay0:ay1, ax0:ax1]
    sub_m *= (pc[..., 3] > 0)
    pc[..., :3] = pc[..., :3] * (1 - sub_m[..., None]) + sub_rgb * sub_m[..., None]
    Image.fromarray(pc.astype(np.uint8)).save(f)
json.dump({"tip": loc(p_tip), "crown": loc(p_crown), "axis_deg": float(np.degrees(np.arctan2(-ax[1], ax[0])))}, open(os.path.join(HERE, "slit.json"), "w"), indent=1)
print("đã in khe lên", len(P["pieces"]), "khúc; slit.json")
