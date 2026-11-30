"""Tách PSD Ruong_battle_pass_anim_new2.psd (gửi lại 2026-11-30, canvas 1092x1024) -> images/*.png (mỗi layer một PNG đúng tên attachment) + layers.json (bbox PSD).
Chạy: .venv/Scripts/python.exe -I work/battle_pass/spine/RuongBattlePass/extract_layers.py
PSD là bảng THAM CHIẾU xếp chồng 3 trạng thái cửa (đóng `cuadong`, mở vừa `cuamo` + núm `chotcuamo` + 3 chốt `xoay`, mở hẳn `cửa mở hẳn` + 3 chốt);
thứ tự psd-tools = DƯỚI -> TRÊN (= thứ tự vẽ). Bản v1 (PSD cũ 1198x1024, có layer clip + multiply) nằm ở `_v1/`.
  - Mỗi đồng xu / chồng xu một layer riêng sẵn trong PSD (16 xương xu theo hình minh hoạ của người dùng): chỉ cắt viền trong suốt (alpha >= 4).
  - chest_front = `Layer 9 copy` (có mask): viền trước thân rương, nằm TRÊN xu trong rương để xu "ở trong" (thay cho clipping attachment của bản v1) -> nướng mask.
  - `cuadong` có núm nhồi sẵn: TÁCH núm thành `dial_c` (thành phần xanh nhạt / xanh liền nhau ở giữa cửa, viền mềm), chỗ núm trên cửa vá bằng cv2.inpaint
    -> `door_c` không còn núm, núm có xương riêng không scale theo cửa (inherit noScale).
  - `xoay` = 3 chốt trong 1 layer -> tách theo thành phần liền nhau thành bolt_h1..3 (từ trên xuống).
Toạ độ trong layers.json = canvas PSD (y xuống).
"""
import warnings, json, os, sys
warnings.filterwarnings("ignore")
import numpy as np, cv2
from psd_tools import PSDImage
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "images")
PSD = os.path.join(HERE, "src", "Ruong_battle_pass_anim_new2.psd")
os.makedirs(IMG, exist_ok=True)
for f in os.listdir(IMG):                       # asset cũ đã nằm ở _v1/images: dọn để không sót ảnh của rig cũ
    if f.endswith(".png"): os.remove(os.path.join(IMG, f))
p = PSDImage.open(PSD); W, H = p.size
L = list(p)
assert L[12].name.strip() == "Layer 9 copy" and L[13].name.strip() == "cuadong", "thứ tự layer PSD đã đổi: soát lại bảng NAMES"

INFO = {}


def canvas(l, composite=False):
    """layer đặt vào canvas PSD đầy đủ (uint8 RGBA). composite=True: nướng mask / hiệu ứng"""
    im = (l.composite(viewport=l.bbox, force=True) if composite else l.topil()).convert("RGBA")
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); c.paste(im, (l.bbox[0], l.bbox[1]))
    return np.asarray(c).copy()


def save(name, arr, psd_name, thr=4):
    """cắt theo alpha >= thr, ghi PNG, nhớ bbox canvas"""
    ys, xs = np.nonzero(arr[..., 3] >= thr)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    crop = arr[y0:y1, x0:x1].copy(); crop[crop[..., 3] < thr, 3] = 0
    Image.fromarray(crop, "RGBA").save(os.path.join(IMG, name + ".png"))
    INFO[name] = {"psd": psd_name, "bbox": [int(x0), int(y0), int(x1), int(y1)], "size": [int(x1 - x0), int(y1 - y0)]}
    print(f"{name:12s} {str(INFO[name]['bbox']):26s} <- {psd_name}")


NAMES = {0: "chest_body", 1: "coin_stack5", 2: "coin_stack4", 3: "coin_col1", 4: "coin_col2", 5: "coin_col3", 6: "coin_col4", 7: "coin_tilt",
         8: "coin_mid1", 9: "coin_mid2", 10: "coin_mid3", 11: "coin_bl1", 14: "door_o", 15: "bolt_o1", 16: "bolt_o2", 17: "bolt_o3",
         18: "door_h", 19: "knob_h", 21: "coin_bl2", 22: "coin_fr3", 23: "coin_fr2", 24: "coin_fr1", 25: "coin_ftilt"}
for i, nm in NAMES.items():   # coin_ftilt (xungoai1): layer rộng có bóng alpha 4-16 trải tới x 915 và nội dung ngoài canvas: cắt ở alpha >= 16 (chỉ bỏ bóng < 6%)
    save(nm, canvas(L[i]), L[i].name.strip(), thr=16 if nm == "coin_ftilt" else 4)
save("chest_front", canvas(L[12], composite=True), "Layer 9 copy (mask nướng)")

# --- cửa đóng: tách núm
door = canvas(L[13]); bb = L[13].bbox
rgb = door[..., :3].astype(int); r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
cand = ((door[..., 3] > 128) & (b >= r - 5)).astype(np.uint8)                 # xanh / trắng xanh (cửa hồng có r > b ~ 70)
cand = cv2.morphologyEx(cand, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
n, lab, st, cen = cv2.connectedComponentsWithStats(cand, 8)
inner = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 500 and bb[0] + 60 < cen[i][0] < bb[2] - 10 and bb[1] + 60 < cen[i][1] < bb[3] - 60]
k = max(inner, key=lambda i: st[i, cv2.CC_STAT_AREA]); knob = (lab == k).astype(np.uint8)
knob = cv2.morphologyEx(knob, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
cs, _ = cv2.findContours(knob, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); filled = np.zeros_like(knob); cv2.drawContours(filled, cs, -1, 1, -1); knob = filled   # lấp lỗ
soft = cv2.GaussianBlur(cv2.dilate(knob, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.2)    # viền mềm 1-2 px
hole = cv2.dilate(knob, np.ones((41, 41), np.uint8))                           # rộng hơn núm nhiều: gồm cả bóng đổ của núm lên cửa (bóng nhỏ hơn 17 px còn sót vệt tối trên cửa)
base = cv2.inpaint(np.ascontiguousarray(door[..., :3]), hole * 255, 8, cv2.INPAINT_TELEA)
base = np.where(hole[..., None] > 0, cv2.GaussianBlur(base, (0, 0), 3), door[..., :3])      # vùng vá làm mượt, phần ngoài giữ nguyên
door_c = door.copy(); door_c[..., :3] = base
# BÓNG của núm: phần cửa gốc tối hơn cửa đã vá = bóng; đưa vào dial_c (đen-hồng, alpha theo độ tối) để bóng đi theo núm, không dính lại trên cửa
lum = lambda a: a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114
Lb, Lo, Lc = lum(base.astype(np.float32)), lum(door[..., :3].astype(np.float32)), 25.0
sh_a = np.clip((Lb - Lo) / np.maximum(Lb - Lc, 1.0), 0, 0.75) * (hole > 0) * (1 - soft)
sh_a = cv2.GaussianBlur(sh_a.astype(np.float32), (0, 0), 1.5) * (hole > 0)
sh_col = np.array([70, 10, 50], np.float32)                                    # tối, ngả hồng đậm (bóng trên cửa hồng)
al = soft + sh_a * (1 - soft)                                                  # alpha tổng của dial_c
col = (door[..., :3].astype(np.float32) * soft[..., None] + sh_col * (sh_a * (1 - soft))[..., None]) / np.maximum(al, 1e-4)[..., None]
dial = np.zeros_like(door); dial[..., :3] = np.clip(col, 0, 255).astype(np.uint8)
dial[..., 3] = np.clip(al * door[..., 3].astype(np.float32).clip(0, 255) * 0 + al * 255, 0, 255).astype(np.uint8)
save("door_c", door_c, "cuadong (đã bỏ núm)"); save("dial_c", dial, "cuadong (núm tách)")
ys, xs = np.nonzero(knob); print("   núm cửa đóng: tâm canvas (%.1f, %.1f), %d px" % (xs.mean(), ys.mean(), len(xs)))
INFO["dial_c"]["center"] = [round(float(xs.mean()), 1), round(float(ys.mean()), 1)]

# --- 3 chốt cửa mở vừa trong 1 layer
bolts = canvas(L[20]); m = (bolts[..., 3] > 8).astype(np.uint8)
n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
comps = sorted([i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 300], key=lambda i: cen[i][1])
assert len(comps) == 3, f"layer 'xoay' tách được {len(comps)} chốt, cần 3"
for j, i in enumerate(comps, 1):
    part = bolts.copy(); grow = cv2.dilate((lab == i).astype(np.uint8), np.ones((7, 7), np.uint8))   # giữ viền mờ quanh chốt
    part[..., 3] = np.where(grow > 0, bolts[..., 3], 0); save(f"bolt_h{j}", part, "xoay (chốt %d)" % j)

json.dump({"canvas": [W, H], "layers": INFO}, open(os.path.join(HERE, "layers.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
print("xong:", len(INFO), "ảnh")
