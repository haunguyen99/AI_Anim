"""Ảnh riêng cho anim `chop` (catcarot_chop.json): chặt khúc lá hất đi -> rạch 1 đường -> cắt miếng.
Chạy SAU extract_pieces.py (pc0..pc4 phẳng, không khe) và slit.json (make_slit.py đã chạy một lần):
  images/chop_pc1..3.png   = khúc pc1..3 có in sẵn khe (khúc pc4 = khúc lá bị hất đi, để phẳng; pc0 = phần còn lại, nằm ở cuc_left)
  images/carot_slit_body.png = ảnh cà rốt có khe, ĐÃ BỎ khúc lá (phần phải rãnh 0) -> lớp khe hiện dần khi rạch, không dính khúc lá đã bay đi
Chạy: python -I make_chop_assets.py   (numpy, Pillow, scipy)
"""
import json, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
L0 = Image.open(os.path.join(HERE, "src", "L0.png")).convert("RGBA")
L2 = Image.open(os.path.join(HERE, "src", "L2.png")).convert("RGBA")
wb = L0.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
slit_img = L2.crop(wb)
A0 = np.asarray(L0).astype(float); A2 = np.asarray(L2).astype(float)
d = np.abs(A2[..., :3] - A0[..., :3]).max(-1) * (A0[..., 3] > 200)
mask = ndi.gaussian_filter(ndi.binary_dilation(d > 14, iterations=5).astype(float), 3.0)
P = json.load(open(os.path.join(HERE, "pieces.json"), encoding="utf8")); SC = P["scale"]; OFF = (-15.0, -4.0)
cw, ch = L0.size
big = (int(cw * SC), int(ch * SC))
rgb = np.asarray(L2.resize(big, Image.BICUBIC)).astype(float)[..., :3]
mbig = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).resize(big, Image.BICUBIC)).astype(float) / 255.0
for k in (1, 2, 3):
    x0, y0, x1, y1 = P["pieces"][str(k)]["bbox"]
    pc = np.asarray(Image.open(os.path.join(HERE, "images", "pc%d.png" % k)).convert("RGBA")).astype(float)
    H, W = pc.shape[:2]; sx0, sy0 = int(round(x0 - OFF[0])), int(round(y0 - OFF[1]))
    sub_rgb = np.zeros((H, W, 3)); sub_m = np.zeros((H, W))
    ax0, ay0 = max(0, sx0), max(0, sy0); ax1, ay1 = min(big[0], sx0 + W), min(big[1], sy0 + H)
    sub_rgb[ay0 - sy0:ay1 - sy0, ax0 - sx0:ax1 - sx0] = rgb[ay0:ay1, ax0:ax1]; sub_m[ay0 - sy0:ay1 - sy0, ax0 - sx0:ax1 - sx0] = mbig[ay0:ay1, ax0:ax1]
    sub_m *= (pc[..., 3] > 0)
    pc[..., :3] = pc[..., :3] * (1 - sub_m[..., None]) + sub_rgb * sub_m[..., None]
    Image.fromarray(pc.astype(np.uint8)).save(os.path.join(HERE, "images", "chop_pc%d.png" % k))
# ảnh khe bỏ khúc lá: polygon bên TRÁI rãnh 0 (toạ độ ảnh thái) -> toạ độ ảnh nguyên đã cắt
poly = P["clips"][0]["poly"]
pts = [((x - OFF[0]) / SC - wb[0], (y - OFF[1]) / SC - wb[1]) for x, y in poly]
S = 4; m = Image.new("L", (slit_img.width * S, slit_img.height * S), 0)
ImageDraw.Draw(m).polygon([(x * S, y * S) for x, y in pts], fill=255)
m = m.resize(slit_img.size, Image.LANCZOS)
body = slit_img.copy(); body.putalpha(Image.fromarray(np.minimum(np.asarray(body.getchannel("A")), np.asarray(m))))
body.save(os.path.join(HERE, "images", "carot_slit_body.png"))
slit_img.save(os.path.join(HERE, "images", "carot_slit.png"))
print("ghi chop_pc1..3.png, carot_slit_body.png, carot_slit.png")
