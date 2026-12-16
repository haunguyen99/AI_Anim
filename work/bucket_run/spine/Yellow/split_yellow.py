"""Tách layer nhân vật vàng (xô chạy) từ ảnh phẳng src/runners_src.png.
Mỗi điểm ảnh thuộc đúng 1 layer (theo thứ tự trước -> sau). Phần khuất được bù (inpaint / tô màu) để xoay không lộ lỗ.
Chạy:  ~/venvs/anim/bin/python -I split_yellow.py   -> images/*.png + layers.json (bbox trong toạ độ ảnh gốc) + preview/_split_check.png"""
import json, os
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
src = np.array(Image.open(os.path.join(HERE, "src", "runners_src.png")).convert("RGBA"))
H, W = src.shape[:2]
rgb = src[..., :3].copy(); A = src[..., 3] > 8
# lấp lỗ 1 điểm ảnh trong hình (ảnh gốc có điểm gần trong suốt alpha 1..7 xen vào làm hở): đóng bằng nhân chữ thập + lấp lỗ kín, màu lấy từ điểm lân cận
from scipy import ndimage as _ndi
_Ac = _ndi.binary_closing(np.pad(A, 2), structure=_ndi.generate_binary_structure(2, 1))[2:-2, 2:-2] | _ndi.binary_fill_holes(A)
_add = _Ac & ~A
print("lấp", int(_add.sum()), "điểm ảnh hở")
rgb = cv2.inpaint(np.where(A[..., None], rgb, 0).astype(np.uint8), _add.astype(np.uint8), 2, cv2.INPAINT_TELEA)
src = src.copy(); src[..., :3] = rgb; src[..., 3] = np.where(_add, 252, src[..., 3]); A = _Ac
# chỉ nhân vật vàng (thành phần liên thông thứ 1: x 300..488)
lab_n, lab = cv2.connectedComponents(A.astype(np.uint8))
x0 = 296; keep = np.zeros_like(A); keep[:, x0:] = True; A &= keep

def poly(pts):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 1); return m.astype(bool)
def ell(cx, cy, rx, ry, ang=0):
    m = np.zeros((H, W), np.uint8); cv2.ellipse(m, (int(round(cx)), int(round(cy))), (int(rx), int(ry)), ang, 0, 360, 1, -1); return m.astype(bool)
hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV).astype(int)   # H 0..179, S, V
Hh, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
R, G, B = rgb[..., 0].astype(int), rgb[..., 1].astype(int), rgb[..., 2].astype(int)
box = lambda x0, y0, x1, y1: poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

brown = (V < 125) & (R > G) & (R - B > 20) & A & (S > 90)           # lông mày + ria
dark = (V < 70) & A
claimed = np.zeros((H, W), bool); L = {}; order = []
bgdist = cv2.distanceTransform(A.astype(np.uint8), cv2.DIST_L2, 3)
edge = A & (bgdist <= 2.5)
def claim(name, m, grow=False):
    if grow: m = m | (cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & edge)
    m = m & A & ~claimed; claimed.__ior__(m); L[name] = m; order.append(name)

# --- mặt
eye_zone = ell(436, 77, 14, 15)
pupil = ell(443, 78, 6, 9) & (dark | (V > 235) & (S < 40))
pupil = cv2.dilate((dark & ell(443, 78, 7, 10)).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) | (ell(443, 78, 6, 8) & (V > 230) & (S < 60))
claim("pupil", pupil)
white = (V > 200) & (S < 60) & ell(435, 77, 15, 16)
claim("eye", cv2.morphologyEx(white.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)).astype(bool) | ell(435, 77, 12, 13) & ~claimed)
claim("brow", cv2.dilate((brown & box(412, 40, 452, 68)).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & box(412, 40, 452, 68) & (V < 160))
claim("nose", ell(452, 91, 7, 7) | ell(449, 89, 6, 6))
mz = box(424, 103, 451, 136) & ~brown
mouth_col = (~((Hh >= 12) & (Hh <= 30) & (S > 140) & (V > 170))) & A     # không phải vàng thân
claim("mustache", cv2.dilate((brown & box(412, 86, 462, 109)).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & box(412, 86, 462, 109) & (V < 170))
claim("mouth", poly([(428,108),(436,105),(449,104),(450,112),(448,124),(443,131),(436,133),(431,127),(428,117)]))
# --- tay sau (trước thân), chia cánh tay trên / cẳng tay + nắm tay
arm_b = poly([(316,90),(322,88),(340,82),(354,84),(360,90),(363,99),(356,107),(350,109),(342,107),(334,110),(333,118),(333,123),(326,128),(320,132),(310,130),(302,120),(301,114),(304,104),(311,94)])
fore_cut = poly([(334,110),(302,108),(296,140),(340,140)])
claim("forearm_B", arm_b & fore_cut, grow=True)
claim("arm_B", arm_b, grow=True)
# --- tay trước (cẳng tay + nắm đấm)
claim("fist_F", poly([(458,118),(458,104),(462,101),(476,100),(484,105),(488,113),(486,121),(478,126),(471,125),(466,122)]), grow=True)
claim("forearm_F", poly([(446,117),(452,117),(459,118),(466,122),(472,126),(468,131),(458,135),(446,137)]), grow=True)
# --- hạt trên miệng xô
claim("grain", (box(300, 0, 492, 34) & ~box(300, 27, 349, 40) & ~box(437, 27, 492, 40)) | (box(349, 27, 437, 35)), grow=False)
# --- giày + chân
claim("shoe_F", poly([(444,158),(462,153),(470,157),(474,166),(472,176),(466,186),(456,196),(444,204),(430,206),(422,202),(419,192),(422,182),(430,172),(440,164)]), grow=True)
claim("leg_F", poly([(396,150),(421,150),(432,152),(440,156),(444,158),(440,164),(430,172),(422,182),(419,192),(414,188),(406,174),(398,160)]))
claim("shoe_B", poly([(318,139),(326,141),(334,146),(337,156),(337,170),(330,180),(322,187),(312,188),(305,183),(302,172),(306,160),(312,148)]), grow=True)
claim("leg_B", poly([(336,152),(346,154),(360,156),(384,158),(380,160),(372,164),(362,174),(346,179),(336,177),(334,160)]))
claim("body", A)
# điểm lạc (không dính khối chính của layer) -> chuyển cho layer kề gần nhất, kẻo lưới (chỉ phủ khối lớn nhất) bỏ sót thành lỗ nhỏ ở mép
from scipy import ndimage as _nd
_names = ["body", "leg_B", "shoe_B", "leg_F", "shoe_F", "forearm_F", "fist_F", "forearm_B", "arm_B", "grain"]
_stray = np.zeros((H, W), bool)
for _k in _names:
    _lab, _n = _nd.label(L[_k], structure=np.ones((3, 3)))
    if _n > 1:
        _sz = _nd.sum(L[_k], _lab, range(1, _n + 1)); _big = 1 + int(np.argmax(_sz))
        _stray |= L[_k] & (_lab != _big)
print("điểm lạc chuyển layer:", int(_stray.sum()))
_owner = np.full((H, W), -1, int)
for _i, _k in enumerate(order): _owner[L[_k] & ~_stray] = _i
_idx = _nd.distance_transform_edt(_owner < 0, return_distances=False, return_indices=True)
_nearest = _owner[_idx[0], _idx[1]]
for _k in _names: L[_k] = L[_k] & ~_stray
for _y, _x in np.argwhere(_stray): L[order[_nearest[_y, _x]]][_y, _x] = True
_op = cv2.morphologyEx(L["body"].astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))).astype(bool)
_legs = ["leg_F", "leg_B"]; _near = np.zeros((H, W), bool)
for _k in _legs: _near |= cv2.dilate(L[_k].astype(np.uint8), np.ones((29, 29), np.uint8)).astype(bool)
_fin = L["body"] & ~_op & _near
_own = np.full((H, W), -1, int)
for _i, _k in enumerate(_legs): _own[L[_k]] = _i
_i2 = _nd.distance_transform_edt(_own < 0, return_distances=False, return_indices=True); _nn = _own[_i2[0], _i2[1]]
for _y, _x in np.argwhere(_fin): L["body"][_y, _x] = False; L[_legs[_nn[_y, _x]]][_y, _x] = True
print("vây thân trả cho chân:", int(_fin.sum()))
_names2 = list(L.keys()); _face = {"pupil", "eye", "brow", "nose", "mustache", "mouth"}
_lab = np.full((H, W), -1, int)
for _i, _n in enumerate(_names2): _lab[L[_n]] = _i
for _ in range(2):
    _cnt = np.stack([_nd.uniform_filter((_lab == _i).astype(float), 3) for _i in range(len(_names2))]); _win = _cnt.argmax(0)
    _ok = (_lab >= 0) & (_win != _lab)
    for _i, _n in enumerate(_names2):
        if _n in _face: _ok &= ~(_lab == _i); _ok &= ~(_win == _i)
    _lab = np.where(_ok, _win, _lab)
for _i, _n in enumerate(_names2): L[_n] = (_lab == _i)
out = {}
for k in order: out[k] = L[k]
np.save(os.path.join(HERE, "_masks.npy"), np.stack([out[k] for k in order]))
json.dump(order, open(os.path.join(HERE, "_order.json"), "w"))
# ảnh kiểm: mỗi layer một màu
pal = {"pupil":(0,0,0),"eye":(255,255,255),"brow":(120,60,0),"nose":(255,0,255),"mustache":(160,80,0),"mouth":(255,0,0),"forearm_B":(0,200,255),"arm_B":(0,0,255),"fist_F":(255,128,0),"forearm_F":(0,255,0),"grain":(255,255,0),"shoe_F":(128,0,255),"leg_F":(0,128,128),"shoe_B":(255,0,128),"leg_B":(128,128,0),"body":(200,200,200)}
viz = np.full((H, W, 3), 255, np.uint8)
for k in order: viz[out[k]] = pal[k]
Image.fromarray(viz[:, 296:]).resize(((W - 296) * 5, H * 5), Image.NEAREST).save(os.path.join(HERE, "preview", "_split_check.png"))
for k in order: print(k, int(out[k].sum()))


# ===== bù phần khuất + xuất =====
def bleed(img, alpha):
    """tràn màu ra ngoài mép trong suốt (tránh viền đen khi lấy mẫu mượt)"""
    from scipy import ndimage as ndi
    inv = alpha < 8
    idx = ndi.distance_transform_edt(inv, return_distances=False, return_indices=True)
    return img[idx[0], idx[1]]
def meancol(m):
    return rgb[m].reshape(-1, 3).mean(0) if m.any() else np.array([255, 200, 0.0])
def ext(name, region, shift=None):
    """thêm vùng `region` (đa giác, bool) vào layer `name`, tô màu trung bình phần nhìn thấy"""
    return region

layer_rgb = {k: rgb.copy() for k in order}; layer_a = {k: np.where(L[k], src[..., 3], 0).astype(np.uint8) for k in order}
solid = lambda k, region, col=None: (layer_rgb[k].__setitem__(region, col if col is not None else meancol(L[k])), layer_a.__setitem__(k, np.where(region | (layer_a[k] > 0), np.maximum(layer_a[k], np.where(region, 255, 0)), 0).astype(np.uint8)))
# chi sau thân: chân kéo dài lên dưới thân; chân kéo dài xuống dưới giày (chép điểm ảnh thật của giày: cùng màu)
dil = lambda m, n: cv2.dilate(m.astype(np.uint8), np.ones((2 * n + 1, 2 * n + 1), np.uint8)).astype(bool)
under_src = lambda k, other, n: dil(L[k], n) & L[other] & (layer_a[k] == 0)
for k, other, n in [("leg_F", "shoe_F", 7), ("leg_B", "shoe_B", 7), ("forearm_F", "fist_F", 6), ("forearm_B", "arm_B", 6), ("fist_F", "forearm_F", 0)]:
    if n:
        m = under_src(k, other, n); layer_a[k] = np.where(m, src[..., 3], layer_a[k]).astype(np.uint8); layer_rgb[k] = np.where(m[..., None], rgb, layer_rgb[k])
_bin = cv2.erode(L["body"].astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)   # phần bù chỉ nằm sâu trong thân (rìa thân hơi trong suốt, kẻo lộ màu bù)
solid("leg_F", (poly([(392,118),(425,118),(425,146),(394,146)]) | ell(409,128,15,15)) & _bin)
solid("leg_B", (poly([(352,134),(392,134),(392,156),(352,156)]) | ell(372,134,14,14)) & _bin)
solid("forearm_F", (poly([(426,116),(447,116),(447,137),(426,137)]) | ell(430,126,14,14)) & _bin)
# hạt: kéo dài xuống dưới viền xô (inpaint từ kết cấu hạt)
g = L["grain"]; gext = poly([(349,30),(437,30),(437,48),(349,48)]) & ~g
gim = rgb.copy(); gim[~g & ~gext] = meancol(g)
gin = cv2.inpaint(gim, gext.astype(np.uint8), 4, cv2.INPAINT_TELEA)
layer_rgb["grain"] = np.where(gext[..., None], gin, layer_rgb["grain"]); layer_a["grain"] = np.where(gext, 255, layer_a["grain"]).astype(np.uint8)
# thân: vá chỗ mặt / tay trước đè lên thân
front = ["pupil", "eye", "brow", "nose", "mustache", "mouth", "forearm_B", "arm_B"]
hole = np.zeros((H, W), bool)
for k in front: hole |= L[k]
hole &= (box(334, 40, 450, 140) | box(412, 40, 452, 140))        # chỉ trong hình thân
hole = dil(hole, 1) & ~dil(~A, 0) | hole
body_in = rgb.copy(); body_in[~L["body"] & ~hole] = meancol(L["body"])
patch = cv2.inpaint(body_in, hole.astype(np.uint8), 5, cv2.INPAINT_TELEA)
layer_rgb["body"] = np.where(hole[..., None], patch, layer_rgb["body"]); layer_a["body"] = np.where(hole, 255, layer_a["body"]).astype(np.uint8)
# thân bên dưới tay sau: phần tay thò ra ngoài hình thân thì không vá (chỉ vá trong x >= 334)
outside = hole & (np.arange(W)[None, :] < 334); layer_a["body"][outside] = 0
# mắt: chỗ con ngươi tô trắng
layer_rgb["eye"] = np.where(L["pupil"][..., None], 255, layer_rgb["eye"]); layer_a["eye"] = np.where(L["pupil"], 255, layer_a["eye"]).astype(np.uint8)
eye_full = dil(L["eye"] | L["pupil"], 0)
DRAW = ["leg_B", "shoe_B", "leg_F", "shoe_F", "forearm_F", "fist_F", "grain", "body", "eye", "pupil", "mouth", "mustache", "nose", "brow", "forearm_B", "arm_B"]
# chồng mí: layer sau kéo dài 3 điểm ảnh xuống dưới layer trước kề nó (ảnh gốc), kẻo lọc tuyến tính ở mép cắt làm lộ nền thành đường kẻ tối
_FACE = {"pupil", "eye", "mouth", "mustache", "nose", "brow"}
for _i, _k in enumerate(DRAW):
    _front = np.zeros((H, W), bool)
    for _j in DRAW[_i + 1:]: _front |= L[_j]
    _und = dil(L[_k] | (layer_a[_k] > 0), 3) & _front & (layer_a[_k] == 0) & A
    layer_a[_k] = np.where(_und, 255, layer_a[_k]).astype(np.uint8)
    layer_rgb[_k] = np.where(_und[..., None], rgb, layer_rgb[_k])
info = {}
os.makedirs(os.path.join(HERE, "images"), exist_ok=True)
for k in DRAW:
    a = layer_a[k]; im = layer_rgb[k]
    if k not in ("brow", "mustache", "pupil", "mouth", "eye", "nose"):   # điểm viền bán trong suốt bị tối -> lấy màu điểm đục sáng gần nhất
        v = im.max(-1); bad = (a > 0) & (v < 150); good = (a >= 250) & (v >= 170)
        if bad.any() and good.any():
            from scipy import ndimage as ndi
            idx = ndi.distance_transform_edt(~good, return_distances=False, return_indices=True)
            im = np.where(bad[..., None], im[idx[0], idx[1]], im)
    im = bleed(im, a)
    ys, xs = np.where(a > 0); y0, y1, x0_, x1 = ys.min() - 1, ys.max() + 2, xs.min() - 1, xs.max() + 2
    out_ = np.dstack([im, a])[y0:y1, x0_:x1]
    Image.fromarray(out_).save(os.path.join(HERE, "images", k + ".png"))
    info[k] = {"x": int(x0_), "y": int(y0), "w": int(x1 - x0_), "h": int(y1 - y0)}
json.dump({"draw": DRAW, "layers": info, "canvas": [W, H]}, open(os.path.join(HERE, "layers.json"), "w"), indent=1)
# ghép lại và so với ảnh gốc
comp = np.zeros((H, W, 4), np.float32)
for k in DRAW:
    i = info[k]; im = np.array(Image.open(os.path.join(HERE, "images", k + ".png"))).astype(np.float32)
    a = im[..., 3:4] / 255; sl = (slice(i["y"], i["y"] + i["h"]), slice(i["x"], i["x"] + i["w"]))
    base = comp[sl]; ba = base[..., 3:4] / 255; oa = a + ba * (1 - a)
    comp[sl] = np.concatenate([(im[..., :3] * a + base[..., :3] * ba * (1 - a)) / np.maximum(oa, 1e-6), oa * 255], -1)
ref = src.astype(np.float32); sel = np.zeros((H, W), bool); sel[:, 296:] = True
d = np.abs(comp[..., :3] - ref[..., :3]).max(-1) * (ref[..., 3] > 128) * sel
print("lệch TB (điểm ảnh đục):", float(d[(ref[..., 3] > 128) & sel].mean()), " >30:", int((d > 30).sum()))
Image.fromarray(np.clip(d * 4, 0, 255).astype(np.uint8)[:, 296:]).resize(((W - 296) * 4, H * 4), Image.NEAREST).save(os.path.join(HERE, "preview", "_diff.png"))
