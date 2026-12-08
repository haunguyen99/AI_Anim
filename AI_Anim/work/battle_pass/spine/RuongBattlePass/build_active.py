"""Anim `active` (một lần) của RuongBattlePass: rương rung nhẹ -> nhún -> NHẢY LÊN, mở cửa trên không (cửa đóng -> mở vừa -> mở hẳn), xu trong rương bung ra
rồi rơi về chỗ cũ, rương tiếp đất (nhún nhẹ), xu ngoài rung theo cú chạm đất. Cuối anim = trạng thái cửa mở hẳn, xu về đúng chỗ PSD. F0: các chồng xu ngoài rương nằm BÊN TRONG rương (ẩn), bung ra theo đường đạn.
Chạy: .venv/Scripts/python.exe -I work/battle_pass/spine/RuongBattlePass/build_active.py   (chỉ ghi anim `active`, KHÔNG đụng lưới / weight / rig_demo)
Mọi số hay chỉnh nằm ở bảng THAM SỐ dưới đây (mốc frame, độ cao nhảy, độ cao xu, biên độ).

Cửa: 3 bản vẽ chia đều, CẮT CỨNG (giật frame), không scale / hoà giữa các layer: đóng (F16-17) -> mở vừa + núm lồi + 3 chốt (F18-19) -> mở hẳn (từ F20),
rồi nhịp khép của cửa mở hẳn: chùng nhẹ F26, khép vào ở F32 (scale 0,82) rồi hồi về mở hẳn.
Xu: bay theo parabola (lên nhanh, xuống nhanh dần), ngoài ra chỉ nảy lại 1 lần nhỏ (12% độ cao); độ cao mỗi xu bị chặn theo khoảng hở tới viền trên của rương
(xu nằm DƯỚI chest_front nên chui lên quá viền sẽ bị che).
"""
import json, math, os, sys, urllib.request
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "spine")); sys.path.insert(0, os.path.join(ROOT, "tools"))
import anim_kit as K
from key_reduce import reduce_keys
sys.stdout.reconfigure(encoding="utf-8")
JS = os.path.join(HERE, "ruong.json"); REL = "work/battle_pass/spine/RuongBattlePass/ruong.json"
FPS = 30
SK = json.load(open(JS, encoding="utf-8"))
BONES = [b["name"] for b in SK["bones"]]; BONE = {b["name"]: b for b in SK["bones"]}
LAY = json.load(open(os.path.join(HERE, "layers.json"), encoding="utf8"))["layers"]

# ================================================================= THAM SỐ (frame @30fps)
N = 44                                # độ dài anim (F)
SHAKE = (0, 11)                       # rung nhẹ: 3 chu kỳ, tắt dần ở hai đầu
SHAKE_ROT, SHAKE_X = 1.4, 2.0         # độ, px
CROUCH = (11, 15)                     # nhún chuẩn bị (4F)
CROUCH_SY, CROUCH_SX = 0.94, 1.035
TAKE, APEX, LAND = 16, 21, 26         # rời đất, đỉnh, chạm đất: bay 10F, lên 5F xuống 5F, KHÔNG dừng ở đỉnh (đỉnh nhọn, đi lên xong xuống luôn)
APEX_P = 1.2                          # độ nhọn của đỉnh: 1 = tam giác (nhọn nhất), 2 = parabola (đỉnh tròn, có "treo" ở đỉnh)
HOP = 64                              # px độ cao nhảy
STRETCH = (1.06, 0.97)                # sy, sx khi bật lên
IMPACT = (0.915, 1.05)                # sy, sx ngay khi chạm đất
IMPACT_REC = 8                        # F hồi từ nhún về 1 (có vượt nhẹ)
LEAN = (-2.2, 1.2)                    # nghiêng lúc bay (về phía cửa), nghiêng lúc chạm đất (độ)
# cửa (người dùng 2026-11-30): 3 bản vẽ CHIA ĐỀU, CẮT CỨNG (giật frame) từng layer, KHÔNG scale / hoà để chuyển giữa các layer: mỗi layer ở đúng setup (scale 1), mỗi layer 2F:
# đóng (F16-17, vẫn là cửa đóng của setup) -> mở vừa (F18-19: cửa + núm lồi + 3 chốt) -> mở hẳn (từ F20). Scale chỉ còn dùng cho NHỊP KHÉP của cửa mở hẳn sau đó.
SW_H, SW_O = 16, 17                   # frame cắt đóng -> mở vừa, mở vừa -> mở hẳn (người dùng 2026-12-08: nhanh hơn nữa, mỗi layer 1F)
# người dùng 2026-11-30: F19 (cửa mở vừa) và F20 (cửa mở hẳn) thêm scaleX cho cánh cửa HẸP LẠI (cánh đang quay ngang tầm mắt), vẫn cắt cứng giữa các layer.
# người dùng 2026-11-30: F16 -> F17 cửa đóng cũng scaleX HẸP VÀO trước (cánh bắt đầu quay), rồi F18 mới cắt cứng sang cửa mở vừa. Núm dial_c là con noScale nên không hẹp theo
C_SCALE = {}   # người dùng 2026-11-30 (lần sau): bỏ scale cửa đóng, thay bằng ĐẨY NHANH nhịp mở: cắt sang mở vừa ngay F16 (lúc rời đất), mở hẳn F18
H_SCALE = {SW_O - 1: 0.42}            # scaleX door_h ở frame cuối của layer mở vừa (F19); núm knob_h là con noScale nên KHÔNG hẹp theo
# scaleX door_o: hẹp ở frame đầu (F20) rồi mở rộng ra (F21, F22 vượt nhẹ 1,02), yên 1,0; sau đó nhịp khép: chùng 0,99 (F26), KHÉP VÀO rõ nhất 0,82 (F32), vượt 1,03 (F36), yên 1,0 (F42)
O_SCALE = [(SW_O, 0.30), (SW_O + 1, 0.9), (SW_O + 2, 1.26), (SW_O + 3, 0.95), (SW_O + 4, 1.05), (SW_O + 6, 1.0), (26, 0.99), (32, 0.82), (36, 1.03), (39, 0.995), (42, 1.0)]
ALIGN = False                        # KHÔNG dời cửa mở hẳn: người dùng thấy dời F20 -> F21 làm thân cánh cửa trượt, trông giật. Cánh chỉ scale quanh bản lề (mép phải cố định). True = dời ngang ở F20 cho tâm lát hẹp trùng cửa mở vừa, về 0 trong 2F
O_WOBBLE = (32, 44)                   # lắc mép tắt dần sau nhịp khép (nhỏ)
# xu trong rương: (xương, trễ F, độ cao px, lệch ngang px (âm = sang trái, ra phía cửa mở), xoay độ, thời gian bay F)
BURST0 = 18
COINS = [("coin_col4", 0, 52, -14, -14, 9), ("coin_tilt", 1, 34, -18, 18, 9), ("coin_stack5", 1, 50, 8, 8, 10), ("coin_col3", 1, 44, -12, 10, 9),
         ("coin_col2", 2, 38, -8, -8, 9), ("coin_col1", 2, 30, -6, 6, 8), ("coin_mid3", 2, 50, 6, -10, 10), ("coin_mid2", 3, 40, 4, 8, 9),
         ("coin_mid1", 3, 30, 3, -6, 8), ("coin_stack4", 3, 40, 10, 6, 10)]
BOUNCE = 0.12                         # nảy lại sau khi hạ: 12% độ cao, 4F
BOUNCE_F = 4
CLEAR_K = 0.8                         # độ cao tối đa = 80% khoảng hở tới viền trên của rương
PULSE = 0.08                          # xu to lên 8% ở đỉnh (đang bay về phía người xem)
# xu NGOÀI rương (các chồng / đồng nằm trước rương ở setup): ở F0 xếp hết BÊN TRONG rương (ẩn sau cửa, alpha 0 tới lúc bung), rồi bắn ra từ miệng rương theo
# đường đạn tới đúng chỗ của chúng; chồng 3 xu hạ từ dưới lên (đồng dưới trước) để xếp chồng đúng.
# (xương, trễ F so với BURST0, chỗ bắt đầu trong rương (canvas PSD), độ cao vòng cung px, xoay lúc bay độ, thời gian bay F)
OUT = [("coin_fr3", 0, (470, 640), 30, 4, 8), ("coin_bl1", 0, (385, 640), 32, -5, 8), ("coin_fr2", 1, (470, 588), 34, -6, 8),
       ("coin_bl2", 1, (385, 588), 36, 8, 8), ("coin_fr1", 2, (470, 536), 38, 7, 8), ("coin_ftilt", 3, (440, 480), 44, -14, 9)]
OUT_BOUNCE = 0.15                     # nảy lại sau khi hạ: 15% độ cao vòng cung, 3F
OUT_BOUNCE_F = 3
OUT_S0 = 1.0                          # người dùng 2026-11-30: xu GIỮ NGUYÊN kích thước (scale 1) từ lúc nằm trong rương tới lúc rơi ra, không phóng từ nhỏ lên
BEHIND = "chest_front"                # trước lúc bung, xu ngoài rương được xếp NGAY DƯỚI slot này (bị viền rương + cửa che = nằm trong rương), tới frame bung mới đưa lên trước (drawOrder), alpha luôn 1


# ================================================================= công cụ
F = N + 1
rot = {b: [0.0] * F for b in BONES}; tx = {b: [0.0] * F for b in BONES}; ty = {b: [0.0] * F for b in BONES}
sx = {b: [1.0] * F for b in BONES}; sy = {b: [1.0] * F for b in BONES}


def sm(a, b, f):   # smoothstep theo frame
    return K.ss(a, b, f)


def clamp01(u): return min(1.0, max(0.0, u))


def lerp(a, b, t): return a + (b - a) * t


# ---------------------------------------------------------------- rương: rung, nhún, nhảy, chạm đất
def track(pts, f):
    """nội suy mượt (smoothstep) giữa các mốc [(frame, giá trị)] tăng dần; ngoài đầu / cuối giữ nguyên"""
    if f <= pts[0][0]: return pts[0][1]
    for (f0, v0), (f1, v1) in zip(pts, pts[1:]):
        if f <= f1: return lerp(v0, v1, K.ss(f0, f1, f))
    return pts[-1][1]


SY_PTS = [(0, 1.0), (CROUCH[0], 1.0), (CROUCH[1], CROUCH_SY), (TAKE, CROUCH_SY), (TAKE + 2, STRETCH[0]), (APEX, 1.0), (LAND - 2, 1.02), (LAND - 1, 1.03)]
SX_PTS = [(0, 1.0), (CROUCH[0], 1.0), (CROUCH[1], CROUCH_SX), (TAKE, CROUCH_SX), (TAKE + 2, STRETCH[1]), (APEX, 1.0), (LAND - 2, 0.99), (LAND - 1, 0.98)]
LEAN_PTS = [(0, 0.0), (TAKE, 0.0), (TAKE + 3, LEAN[0]), (APEX + 2, LEAN[0] * 0.5), (LAND - 1, LEAN[0] * 0.15)]
for f in range(F):
    ch_rot = ch_tx = ch_ty = 0.0
    if SHAKE[0] <= f <= SHAKE[1]:
        u = (f - SHAKE[0]) / (SHAKE[1] - SHAKE[0]); env = math.sin(math.pi * u) ** 0.8
        ch_rot += SHAKE_ROT * env * math.sin(2 * math.pi * 3.2 * u); ch_tx += SHAKE_X * env * math.sin(2 * math.pi * 3.2 * u - 0.9)
    if TAKE <= f < LAND:
        u = (f - TAKE) / (LAND - TAKE); ch_ty = HOP * (1 - abs(1 - 2 * u) ** APEX_P)      # lên rồi xuống, đỉnh nhọn (không treo): rời đất TAKE, đỉnh APEX, chạm LAND
    if f < LAND:
        ch_sy, ch_sx = track(SY_PTS, f), track(SX_PTS, f); ch_rot += track(LEAN_PTS, f)
    else:                                          # chạm đất: nhún NGAY (F37) rồi lò xo tắt dần: 1 -> hồi vượt nhẹ -> 1
        d = f - LAND; damp = math.exp(-d / 3.2) * math.cos(2 * math.pi * d / 7.5)
        ch_sy = 1 + (IMPACT[0] - 1) * damp; ch_sx = 1 + (IMPACT[1] - 1) * damp
        ch_rot += LEAN[1] * math.exp(-d / 3.0) * math.sin(2 * math.pi * d / 8.0)
    rot["chest"][f] = ch_rot; tx["chest"][f] = ch_tx; ty["chest"][f] = ch_ty; sy["chest"][f] = ch_sy; sx["chest"][f] = ch_sx

# ---------------------------------------------------------------- cửa (scale hẹp F19 / F20 + nhịp khép của cửa mở hẳn; đổi layer = attachment, xem build())
hx_h = BONE["door_h"]["x"]; hx_o = BONE["door_o"]["x"]                                      # bản lề (thế giới): mở vừa ở trái cánh, mở hẳn ở phải cánh
for f, v in H_SCALE.items(): sx["door_h"][f] = v
for f, v in C_SCALE.items(): sx["door_c"][f] = v
DO_TX = (hx_h + 0.5 * H_SCALE[SW_O - 1] * 227.0) - (hx_o - 0.5 * O_SCALE[0][1] * 246.0) if ALIGN else 0.0   # tâm lát hẹp cửa mở hẳn trùng tâm lát cửa mở vừa
for f in range(SW_O, F):
    sx["door_o"][f] = track(O_SCALE, f)
    tx["door_o"][f] = DO_TX * (1 - K.ss(SW_O, SW_O + 2, f))
    d0 = f - SW_O; rot["door_o_tip"][f] = 7.0 * math.exp(-d0 / 3.0) * math.sin(2 * math.pi * d0 / 6.0)   # người dùng 2026-12-08: cửa bật ra mạnh hơn: mép cánh giật ngay lúc bật (7 độ, tắt dần)
    if f >= O_WOBBLE[0]:
        d = f - O_WOBBLE[0]; rot["door_o_tip"][f] += 3.0 * math.exp(-d / 5.0) * math.sin(2 * math.pi * d / 7.0)
print("cửa: đóng -> mở vừa F%d -> mở hẳn F%d | scale door_h:" % (SW_H, SW_O), H_SCALE, "| scale door_o:", {f: round(sx["door_o"][f], 3) for f in range(SW_O, 44, 1) if f < 26 or f % 2 == 0}, "| dời ngang door_o F20: %.1f" % DO_TX)

# ---------------------------------------------------------------- núm cửa, CHỈ F15-18, CHỈ scale + vị trí (người dùng 2026-11-30: KHÔNG xoay núm)
# dial_c F15: hẹp ngang nhẹ (núm bắt đầu quay theo cánh); knob_h F16-17 (con noScale, không hẹp theo cánh): rớt nhẹ theo đà nhảy rồi nhấc về, hẹp ngang dần theo cánh đang quay vào
sy["dial_c"][SW_H - 1] = 0.85   # người dùng 2026-12-08: F15 bỏ scale ngang (X giữ 1), chỉ scale DỌC xuống 0,85
KNOB = {SW_H: (0.0, -3.0, 0.8), SW_H + 1: (0.0, 2.0, 0.82)}     # (tx, ty, scaleX); người dùng 2026-12-08: cửa mở vừa chỉ còn 1F (F16, cánh đã hẹp 0,42) nên núm F16 phải hẹp ngang theo (trước 1,0: núm to chìa ra khỏi cánh)
for f, (kx, ky, ks) in KNOB.items():
    tx["knob_h"][f] = kx; ty["knob_h"][f] = ky; sx["knob_h"][f] = ks

# ---------------------------------------------------------------- xu trong rương (khoảng hở tới viền trên chest_front)
fr = np.asarray(Image.open(os.path.join(HERE, "images", "chest_front.png")))[..., 3] > 128; fx0, fy0 = LAY["chest_front"]["bbox"][:2]
def band_bottom(x):
    c = x - fx0
    if c < 0 or c >= fr.shape[1]: return None
    col = fr[:, c]; y = 0
    while y < len(col) and not col[y]: y += 1
    while y < len(col) and col[y]: y += 1              # đi hết dải viền trên (liền từ đỉnh xuống)
    return y + fy0 if y < len(col) else None
CLEAR = {}
for nm, *_ in COINS:
    x0, y0, x1, y1 = LAY[nm]["bbox"]
    bs = [band_bottom(x) for x in range(max(x0, 270), min(x1, 640), 6)]; bs = [b for b in bs if b and b < 400]
    CLEAR[nm] = (y0 - max(bs)) if bs else 40
for nm, d, h, dxp, ra, tf in COINS:
    h = max(5.0, min(h, CLEAR_K * CLEAR[nm])); t0 = BURST0 + d
    for f in range(F):
        u = (f - t0) / tf
        if 0 <= u <= 1:
            ty[nm][f] = h * 4 * u * (1 - u); tx[nm][f] = dxp * math.sin(math.pi * u); rot[nm][f] = ra * math.sin(math.pi * u)
            sc = 1 + PULSE * math.sin(math.pi * u); sx[nm][f] = sc; sy[nm][f] = sc
        elif 0 < (f - t0 - tf) <= BOUNCE_F:                            # nảy lại một lần nhỏ
            v = (f - t0 - tf) / float(BOUNCE_F); ty[nm][f] = BOUNCE * h * 4 * v * (1 - v)
# ---------------------------------------------------------------- xu ngoài rương: từ trong rương bắn ra rồi hạ đúng chỗ
OUT_ALPHA = {}                                        # xương -> frame bắt đầu hiện (để ghi rgba)
def S_(px, py): return (px - 595, 906 - py)           # canvas PSD -> thế giới Spine (cùng OX, OY của build_ruong.py)
for nm, d, (cx, cy), arc, ra, tf in OUT:
    t0 = BURST0 + d; OUT_ALPHA[nm] = t0
    rx, ry = BONE["chest"]["x"] + BONE[nm]["x"], BONE["chest"]["y"] + BONE[nm]["y"]      # chỗ nghỉ (thế giới; root / chest ở gốc, góc 0)
    sx0, sy0 = S_(cx, cy); sx0 += tx["chest"][t0]; sy0 += ty["chest"][t0]                 # chỗ bắt đầu: trong miệng rương, theo cả cú nhảy của rương tại lúc bung
    for f in range(F):
        u = (f - t0) / tf
        if u <= 0: X, Y, sc, r = sx0 - tx["chest"][t0] + tx["chest"][f], sy0 - ty["chest"][t0] + ty["chest"][f], OUT_S0, 0.0     # trong rương: đi theo rung / nhún / nhảy của rương
        elif u < 1:
            X = lerp(sx0, rx, u); Y = lerp(sy0, ry, u) + arc * 4 * u * (1 - u)             # x đều, y parabola (bắn lên rồi rơi)
            sc = lerp(OUT_S0, 1.0, 1 - (1 - clamp01(u / 0.6)) ** 2); r = ra * math.sin(math.pi * u)
        else:
            v = (f - t0 - tf) / float(OUT_BOUNCE_F); X, Y, sc, r = rx, ry + (OUT_BOUNCE * arc * 4 * v * (1 - v) if 0 < v <= 1 else 0.0), 1.0, 0.0
        tx[nm][f] = X - rx; ty[nm][f] = Y - ry; rot[nm][f] = r; sx[nm][f] = sy[nm][f] = sc

z = lambda v: abs(v) < 1e-9


def T(f): return K.ktime(f / FPS, FPS)


def build():
    bones = {}
    for b in BONES:
        tl = {}
        if any(abs(v) > 1e-6 for v in rot[b]): tl["rotate"] = reduce_keys([rot[b]], ["value"], 0.1, False)
        if any(abs(v) > 1e-6 for v in tx[b] + ty[b]): tl["translate"] = reduce_keys([tx[b], ty[b]], ["x", "y"], 0.2, False)
        if any(abs(v - 1) > 1e-6 for v in sx[b] + sy[b]): tl["scale"] = reduce_keys([sx[b], sy[b]], ["x", "y"], 0.002, False)
        if tl: bones[b] = tl
    W, C = "ffffffff", "ffffff00"
    slots = {}
    # Z-order (dưới -> trên): door_c, dial_c, door_o, bolt_o*, door_h, knob_h, bolt_h*. CẮT CỨNG: bản ra gỡ attachment đúng frame bản vào bật, alpha luôn 1
    # => không có frame nào thấy hai bản vẽ chồng nhau.
    for sl in ("door_c", "dial_c"):                      # cắt cứng: cửa đóng + núm gỡ đúng frame cửa mở vừa bật, alpha luôn 1
        slots[sl] = {"attachment": [{"time": T(SW_H)}]}
    for sl in ("door_h", "knob_h", "bolt_h1", "bolt_h2", "bolt_h3"):
        slots[sl] = {"attachment": [{"time": T(SW_H), "name": sl}, {"time": T(SW_O)}]}
    for sl in ("door_o", "bolt_o1", "bolt_o2", "bolt_o3"):
        slots[sl] = {"attachment": [{"time": T(SW_O), "name": sl}]}
    order0 = [s["name"] for s in SK["slots"]]
    def order_at(f):                                   # xu ngoài chưa bung (t0 > f) đứng ngay dưới BEHIND; còn lại giữ thứ tự setup
        pend = [n for n in order0 if n in OUT_ALPHA and OUT_ALPHA[n] > f and order0.index(n) > order0.index(BEHIND)]
        base = [n for n in order0 if n not in pend]; i = base.index(BEHIND)
        return base[:i] + pend + base[i:]
    keys = []
    for f in sorted({0} | {t0 for t0 in OUT_ALPHA.values()}):
        o = order_at(f); offs = [{"slot": n, "offset": o.index(n) - order0.index(n)} for n in order0 if o.index(n) != order0.index(n)]
        keys.append({"time": T(f), **({"offsets": offs} if offs else {})})
    return {"bones": bones, "slots": slots, "drawOrder": keys}


if __name__ == "__main__":
    print("khoảng hở xu tới viền trên (px) -> độ cao dùng:", {nm: (CLEAR[nm], round(max(5.0, min(h, CLEAR_K * CLEAR[nm])), 1)) for nm, _, h, *_ in COINS})
    anim = build()
    K.write_anim(JS, "active", anim, "Claude gen active (RuongBattlePass)", skel=SK)
    try:
        urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{os.environ.get('SPINE_PORT', '8781')}/api/spine/anim", json.dumps({"json": REL, "op": "meta", "name": "active", "loop": False}).encode(),
                               {"Content-Type": "application/json"}), timeout=3).read()
    except Exception:
        pass
    print("active:", N, "F =", round(N / FPS, 2), "s |", len(anim["bones"]), "xương có key")
