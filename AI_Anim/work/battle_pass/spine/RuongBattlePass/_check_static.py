"""Kiểm: ghép lại các ảnh đã tách theo đúng thứ tự PSD, so với composite PSD gốc của từng trạng thái cửa (nền trắng)."""
import warnings; warnings.filterwarnings("ignore")
import json, numpy as np, os
from PIL import Image
from psd_tools import PSDImage
HERE = os.path.dirname(os.path.abspath(__file__))
J = json.load(open(os.path.join(HERE, "layers.json"))); lay = J["layers"]; W, H = J["canvas"]
def cv(n):
    im = np.asarray(Image.open(os.path.join(HERE, "images", n + ".png")).convert("RGBA"), np.float32) / 255; x0, y0, x1, y1 = lay[n]["bbox"]
    c = np.zeros((H, W, 4), np.float32); c[y0:y1, x0:x1] = im; return c
def over(dst, src):
    a = src[..., 3:4]; oa = a + dst[..., 3:4] * (1 - a); out = dst.copy()
    out[..., :3] = np.where(oa > 0, (src[..., :3] * a + dst[..., :3] * dst[..., 3:4] * (1 - a)) / np.maximum(oa, 1e-6), 0); out[..., 3:4] = oa; return out
ORDER = ["chest_body", "coin_stack5", "coin_stack4", "coin_col1", "coin_col2", "coin_col3", "coin_col4", "coin_tilt", "coin_mid1", "coin_mid2", "coin_mid3", "coin_bl1",
         "chest_front", "door_c", "dial_c", "door_o", "bolt_o1", "bolt_o2", "bolt_o3", "door_h", "knob_h", "bolt_h1", "bolt_h2", "bolt_h3",
         "coin_bl2", "coin_fr3", "coin_fr2", "coin_fr1", "coin_ftilt"]
STATES = {"closed": ["door_c", "dial_c"], "half": ["door_h", "knob_h", "bolt_h1", "bolt_h2", "bolt_h3"], "open": ["door_o", "bolt_o1", "bolt_o2", "bolt_o3"], "none": []}
DOORS = set(sum(STATES.values(), []))
p = PSDImage.open(os.path.join(HERE, "src", "Ruong_battle_pass_anim_new2.psd")); L = list(p)
PSD_DOOR = {"closed": [13], "half": [18, 19, 20], "open": [14, 15, 16, 17], "none": []}
f = lambda x: x[..., :3] * x[..., 3:4] + (1 - x[..., 3:4])
for st, names in STATES.items():
    c = np.zeros((H, W, 4), np.float32)
    for n in ORDER:
        if n in DOORS and n not in names: continue
        c = over(c, cv(n))
    for i, l in enumerate(L): l.visible = (i not in (13, 14, 15, 16, 17, 18, 19, 20)) or i in PSD_DOOR[st]
    ref = np.asarray(p.composite(force=True).convert("RGBA"), np.float32) / 255
    d = np.abs(f(c) - f(ref)) * 255
    print(f"{st:7s} lệch TB {d.mean():.3f}/255 | px lệch > 8: {int((d.max(2) > 8).sum())} | max {d.max():.0f}")
    Image.fromarray((np.clip(f(c), 0, 1) * 255).astype(np.uint8)).save(os.path.join(HERE, "preview", f"static2_{st}.png"))
    Image.fromarray((np.clip(f(ref), 0, 1) * 255).astype(np.uint8)).save(os.path.join(HERE, "preview", f"psd2_{st}.png"))
