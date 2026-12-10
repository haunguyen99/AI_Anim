"""Dựng rig + anim `cut` (một lần) cho CatCarot: lấy cà rốt từ lưới -> thả lên thớt -> dao thái 4 nhát (4 rãnh) -> dao lướt đẩy 5 khúc ra -> dao hồi về vị trí frame đầu.
Cùng khung với CatDua (thớt + dao + nhịp chém lấy từ CatDua/build_catdua.py), đổi dưa chuột thành cà rốt từ carot.psd + ảnh cà rốt đã thái (src/carot_cut.png).
Chạy: python3 -I work/test/spine/CatCarot/build_catcarot.py [out.json]   (sau khi chạy extract_pieces.py một lần để có images/carot_whole.png, pc0..pc4.png + pieces.json)

Hệ toạ độ: gốc = tâm thớt, 1 đơn vị = 1 px ảnh gốc của thớt (968x712).
Rig: root > board | cuc (cà rốt, pivot = tâm ảnh cà rốt nguyên) | slice1..5 (5 lát tròn từ carot.psd) | knife (pivot ở cán).
Trước khi thái có một hành động RẠCH khe dọc giữa cà rốt (người dùng 2026-12-10): dao đặt mũi vào đầu cuống, kéo dọc tới đuôi, khe hiện dần theo mũi dao (slot cuc_slit = ảnh cà rốt có khe, bị clipping `slit_clip` mở dần từng frame); xong thì cuc_left đổi sang ảnh có khe (khúc pc đã in sẵn khe: make_slit.py).
Làm giống CatDua v26 (người dùng 2026-12-10: "trong file psd có miếng này, làm tương tự cắt dưa"):
  - `cuc_left` = ảnh cà rốt nguyên, bị clipping `cuc_clip` (4 polygon cong theo 4 rãnh, đổi theo từng nhát) cắt bỏ phần bên phải;
  - `pc4..pc1` = các khúc tách từ ảnh thái (extract_pieces.py), khúc cuống (có lá) hiện ở nhát 1 ... pc1 hiện ở nhát 4;
  - draw order: lúc dao ngả xuống vệt, slot `knife` tụt xuống ngay dưới `cuc_clip` = lưỡi dao kẹp giữa hai khúc; nhấc lên thì về lại trên cùng;
  - sau nhát cuối: 1 nhịp nhấc dao, rồi dao lướt trái -> phải; lưỡi dao chạm khúc nào thì khúc đó đổi thành 1 lát tròn (slice<i>) rồi lát bật ra dàn thành hàng cong nhẹ (lát trái nằm trên); hold; dao về đúng pose frame 0.
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "catcarot.json")


def T(f):
    return 0.0 if f <= 0 else math.floor(f / FPS * 1e5 - 0.5) / 1e5   # key không bao giờ muộn hơn frame (ktime)


# ================================================================= THAM SỐ
CUC_POS = (-97.0, 57.0)                  # tâm cà rốt trên thớt
CUC_S = 0.78                             # scale cà rốt trên thớt
AXIS = 39.5                              # trục cà rốt trong ảnh gốc (độ, ngược chiều kim đồng hồ)
ON_BOARD = 15.0                          # trục cà rốt trên thớt (độ)
CUC_ROT = ON_BOARD - AXIS
GRID = (-594.0, -688.0)                  # ô lưới nơi cà rốt nằm lúc đầu
KNIFE_S = 0.80
KNIFE_REST = -26.0
KNIFE_LIFT, KNIFE_DOWN = 30.0, 54.5
KNIFE_Y = -335.0
CUTS = 4                                 # 4 nhát = 4 rãnh = 5 khúc (pc0 đuôi .. pc4 cuống)
USE_SLIT = False                         # người dùng 2026-12-10: "bỏ cái rạch đi" -> không rạch; True = bản có rạch khe (cần chạy make_slit.py sau extract_pieces.py)
SLIT = (32, 60)                          # dao đặt mũi vào đầu cuống F32 (nghiêng sang từ F18, 14F chậm), rạch tới đuôi F60 (28F)
SLIT_ROT = 45.0                          # góc dao lúc rạch (mũi dao dán vào khe)
CUT_F0, CUT_P = (SLIT[1] + 6 if USE_SLIT else 21), 6          # nhát đầu ngay sau nhịp nhấc dao khỏi khe (cùng nhịp 6F với các nhát)
KNIFE_IN = (10, 18)
LIFT_V = (55.0, 70.0)
LINE_LEAN = 75.0
BLADE_REACH = 230.0
NS = 5                                   # số lát = số khúc (4 nhát -> 5 khúc)
SLICE_IMG = [4, 4, 3, 2, 1]              # lát i (0 = đuôi .. 4 = cuống) dùng ảnh slice<n> (ảnh 1 to nhất -> 4 nhỏ nhất, theo độ thon của cà rốt)
LAST_POP = (0.97, 1.025)                # nhịp scale lát cuối: (lúc hiện, đỉnh nảy); các lát khác (0.9, 1.08)
SF = [0.90, 1.0, 1.0, 1.0, 1.0]          # hệ số scale riêng từng lát (lát đuôi nhỏ hơn)
SLICE_FLAT = 0.80                        # scale lát trên thớt
SPREAD = 70.0                            # khoảng cách giữa hai lát sau khi dàn (lát gối lên nhau như ảnh người dùng)
GAP_CUT = 0.0                           # mỗi nhát thái đẩy các khúc bên phải nó ra xa thêm GAP_CUT (đơn vị ảnh cà rốt nguyên; người dùng 2026-12-10: lúc dao cắt các khúc thưa ra chút)
SAG = 12.0                               # hàng lát võng nhẹ ở giữa
HOLD = 6
N = CUT_F0 + CUT_P * (CUTS - 1) + 31

# ================================================================= ảnh
def png_size(p):
    import struct
    with open(p, "rb") as fh:
        h = fh.read(24)
    return struct.unpack(">II", h[16:24])


NP = CUTS + 1
IMG = {n: png_size(os.path.join(HERE, "images", n + ".png")) for n in ["board", "carot_whole", "carot_slit", "knife"] + ["pc%d" % k for k in range(NP)] + ["slice%d" % n for n in range(1, 5)]}
W8, H8 = png_size(os.path.join(HERE, "src", "carot_cut.png"))
P = json.load(open(os.path.join(HERE, "pieces.json"), encoding="utf8"))
if USE_SLIT:
    SL = json.load(open(os.path.join(HERE, "slit.json"), encoding="utf8"))      # đầu đuôi / đầu cuống của khe (toạ độ xương cuc) + hướng
S8 = 1.0 / P["scale"]                    # ảnh thái to gấp 2.86 lần ảnh nguyên
C8 = tuple(P["cut_center"])              # điểm trong ảnh thái trùng tâm ảnh nguyên (gốc xương cuc)
W7, H7 = IMG["carot_whole"]
OFF8 = (-(C8[0] - W8 / 2) * S8, (C8[1] - H8 / 2) * S8)
KW, KH = IMG["knife"]; PIV = (200, 470)
KOFF = (KW / 2 - PIV[0], PIV[1] - KH / 2)


def img2local(xp, yp):                   # px ảnh thái -> toạ độ xương cuc
    return (OFF8[0] + (xp - W8 / 2) * S8, OFF8[1] - (yp - H8 / 2) * S8)


def local2world(lx, ly):
    a = math.radians(CUC_ROT)
    return (CUC_POS[0] + CUC_S * (lx * math.cos(a) - ly * math.sin(a)), CUC_POS[1] + CUC_S * (lx * math.sin(a) + ly * math.cos(a)))


AX = (math.cos(math.radians(CUC_ROT + AXIS)), math.sin(math.radians(CUC_ROT + AXIS)))
NRM = (-AX[1], AX[0])


def u_of(M):
    return (M[0] - CUC_POS[0]) * AX[0] + (M[1] - CUC_POS[1]) * AX[1]


def cut_pt(j):                           # giữa rãnh j (nhát j: rãnh phải nhất = 0), toạ độ thớt
    return local2world(*img2local(*P["groove_center"][j]))


def bbox_center_world(k):
    x0, y0, x1, y1 = P["pieces"][str(k)]["bbox"]
    return local2world(*img2local((x0 + x1) / 2, (y0 + y1) / 2))


# ================================================================= rig
bones = [
    {"name": "root"},
    {"name": "board", "parent": "root"},
    {"name": "cuc", "parent": "root", "x": CUC_POS[0], "y": CUC_POS[1], "rotation": CUC_ROT, "scaleX": CUC_S, "scaleY": CUC_S},
]
for k in range(1, NP):
    bones.append({"name": "pcb%d" % k, "parent": "cuc"})          # xương riêng từng khúc layer (con của cuc) để khúc tách ra khỏi nhau sau mỗi nhát
for i in range(NS):
    bones.append({"name": "slice%d" % (i + 1), "parent": "root", "x": CUC_POS[0], "y": CUC_POS[1]})
bones.append({"name": "knife", "parent": "root", "x": 160, "y": KNIFE_Y, "rotation": KNIFE_REST, "scaleX": KNIFE_S, "scaleY": KNIFE_S})
slots = [{"name": "board", "bone": "board", "attachment": "board"}]
slots += [{"name": "pc%d" % k, "bone": "pcb%d" % k} for k in range(NP - 1, 0, -1)]        # phải -> trái: khúc trái nằm trên
slots += [{"name": "slice%d" % (i + 1), "bone": "slice%d" % (i + 1)} for i in range(NS - 1, -1, -1)]     # lát trái (đuôi) nằm trên, lát cuống dưới cùng
slots += [{"name": "cuc_clip", "bone": "cuc"}, {"name": "cuc_left", "bone": "cuc", "attachment": "carot_whole"}]
if USE_SLIT:
    slots += [{"name": "slit_clip", "bone": "cuc"}, {"name": "cuc_slit", "bone": "cuc"}]       # lớp ảnh có khe, hiện dần theo mũi dao
slots += [{"name": "knife", "bone": "knife", "attachment": "knife"}]
SLOT_IDX = {s["name"]: i for i, s in enumerate(slots)}
KNIFE_UNDER = SLOT_IDX["cuc_clip"] - SLOT_IDX["knife"]

att = {
    "board": {"board": {"width": IMG["board"][0], "height": IMG["board"][1]}},
    "cuc_left": {"carot_whole": {"x": 0, "y": 0, "width": W7, "height": H7}, **({"carot_slit": {"x": 0, "y": 0, "width": W7, "height": H7}} if USE_SLIT else {})},
    **({"cuc_slit": {"carot_slit": {"x": 0, "y": 0, "width": W7, "height": H7}}} if USE_SLIT else {}),
    "knife": {"knife": {"x": KOFF[0], "y": KOFF[1], "width": KW, "height": KH}},
}
for k in range(NP):
    x0, y0, x1, y1 = P["pieces"][str(k)]["bbox"]
    lx, ly = img2local((x0 + x1) / 2, (y0 + y1) / 2)
    base = {"scaleX": S8, "scaleY": S8, "width": x1 - x0, "height": y1 - y0}
    if k > 0: att["pc%d" % k] = {"pc%d" % k: {"x": round(lx, 3), "y": round(ly, 3), **base}}
for i in range(NS):
    n = SLICE_IMG[i]
    att["slice%d" % (i + 1)] = {"slice%d" % n: {"width": IMG["slice%d" % n][0], "height": IMG["slice%d" % n][1]}}
clips = {}
for c in P["clips"]:
    verts = [v for p in c["poly"] for v in img2local(*p)]
    clips["clip%d" % c["j"]] = {"type": "clipping", "end": "cuc_left", "vertexCount": len(c["poly"]), "vertices": [round(v, 2) for v in verts], "color": "ce3a3aff"}
att["cuc_clip"] = clips
# ---- khe hiện dần: polygon (toạ độ xương cuc) = nửa mặt phẳng phía đầu cuống của đường vuông góc trục khe, đẩy dần từ đầu cuống về đuôi
if USE_SLIT:
    _sa = math.radians(SL["axis_deg"]); SA_ = (math.cos(_sa), math.sin(_sa)); SP_ = (-SA_[1], SA_[0])
    _cr, _tp = SL["crown"], SL["tip"]
    U_CROWN = _cr[0] * SA_[0] + _cr[1] * SA_[1]; U_TIP = _tp[0] * SA_[0] + _tp[1] * SA_[1]
    NSTEP = SLIT[1] - SLIT[0]                  # số bước hiện: mỗi frame một bước
    SCLIPS = {}
    for n in range(NSTEP):
        us = U_CROWN + 14.0 + (U_TIP - 14.0 - (U_CROWN + 14.0)) * n / float(NSTEP - 1)         # mép khe đã hiện (u lớn hơn us = đã hiện)
        base = (SA_[0] * us, SA_[1] * us); far = 1600.0
        pts = [(base[0] - SP_[0] * 900, base[1] - SP_[1] * 900), (base[0] + SP_[0] * 900, base[1] + SP_[1] * 900),
               (base[0] + SP_[0] * 900 + SA_[0] * far, base[1] + SP_[1] * 900 + SA_[1] * far), (base[0] - SP_[0] * 900 + SA_[0] * far, base[1] - SP_[1] * 900 + SA_[1] * far)]
        SCLIPS["sclip%d" % n] = {"type": "clipping", "end": "cuc_slit", "vertexCount": 4, "vertices": [round(v, 2) for p in pts for v in p], "color": "3a3ace ff".replace(" ", "")}
    att["slit_clip"] = SCLIPS

# ================================================================= công cụ key
def ease_curve(t1, v1, t2, v2, e):
    if e is None: return None
    if e == "step": return "stepped"
    a, b = {"in": (0.55, 0.0), "out": (0.0, 0.55), "io": (0.45, 0.45)}[e]
    dt = t2 - t1
    return [round(t1 + dt * 0.4, 5), round(v1 + (v2 - v1) * a, 5), round(t2 - dt * 0.4, 5), round(v2 - (v2 - v1) * b, 5)]


def chan(keys, names):
    out = []
    nv = len(names)
    for i, k in enumerate(keys):
        f, vals, e = k[0], list(k[1:1 + nv]), (k[1 + nv] if len(k) > 1 + nv else None)
        d = {"time": T(f)}
        for n, v in zip(names, vals): d[n] = round(v, 4)
        if e and i + 1 < len(keys):
            nx = keys[i + 1]; c = []
            for j in range(nv):
                cc = ease_curve(T(f), vals[j], T(nx[0]), nx[1 + j], e)
                if cc == "stepped": c = "stepped"; break
                c += cc
            if c: d["curve"] = c
        out.append(d)
    return out


BA, SA, DO = {}, {}, []


def bone(name, **kw):
    BA.setdefault(name, {}).update(kw)


def attach(slot, seq):
    SA.setdefault(slot, {})["attachment"] = [({"time": T(f), "name": n} if n else {"time": T(f)}) for f, n in seq]


# ================================================================= ANIM
bone("cuc",
     translate=chan([(0, *GRID, "out"), (2, GRID[0], GRID[1] + 45, "io"), (4, -510, -470, "io"), (6, -259, -8, "in"), (8, CUC_POS[0] - 3, CUC_POS[1] - 8, "out"),
                     (10, CUC_POS[0], CUC_POS[1])], ("x", "y")))
cuc_scale = [(0, 0.95, 0.95, "out"), (2, 1.05, 1.05, "io"), (6, 1.18, 1.18, "in"), (8, 1.22, 1.22, "out"), (9, 0.97, 0.97, "out"), (11, 1.0, 1.0)]
rk = [(0, 0.0, "io"), (4, 22.0, "io"), (6, 12.0, "io"), (9, 0.0, "io")]
for j in range(CUTS):
    f = CUT_F0 + CUT_P * j
    cuc_scale += [(f, 1.0, 1.0, "out"), (f + 1, 1.02, 0.965, "out"), (f + 3, 1.0, 1.0)]
    rk += [(f, 0.0, "out"), (f + 1, 1.2 * (1 if j % 2 == 0 else -1), "out"), (f + 3, 0.0, "io")]
if USE_SLIT:
    cuc_scale += [(SLIT[0], 1.0, 1.0, "out"), (SLIT[0] + 1, 1.015, 0.97, "out"), (SLIT[0] + 4, 1.0, 1.0), (SLIT[1], 1.0, 1.0, "out"), (SLIT[1] + 1, 1.01, 0.98, "out"), (SLIT[1] + 3, 1.0, 1.0)]
cuc_scale.sort(key=lambda k: k[0]); rk.sort(key=lambda k: k[0]); rk.append((N, 0.0))
bone("cuc", scale=chan([(k[0], k[1], k[2], k[3] if len(k) > 3 else None) for k in cuc_scale], ("x", "y")),
     rotate=chan([(k[0], k[1], k[2] if len(k) > 2 else None) for k in rk], ("value",)))

fl = CUT_F0 + CUT_P * (CUTS - 1)
SW0, SW1 = fl + 6, fl + 14
RET = SW1 + HOLD + 8
# khúc k (1..4) có mép trái = rãnh j = CUTS-k; lưỡi dao lướt từ rãnh cuối (j=CUTS-1) tới quá khúc cuống
MSW0 = cut_pt(CUTS - 1)
u1 = u_of(bbox_center_world(CUTS)) + 40.0       # lướt tới quá khúc cuống một chút
MSW1 = (CUC_POS[0] + AX[0] * u1, CUC_POS[1] + AX[1] * u1)


def piv_at(M):
    a = math.radians(LINE_LEAN)
    return (M[0] + BLADE_REACH * math.sin(a), M[1] - BLADE_REACH * math.cos(a))


def piv(j):
    return piv_at(cut_pt(max(0, min(CUTS - 1, j))))


def t_knife_at(u):
    return SW0 + (SW1 - SW0) * (u - u_of(MSW0)) / (u_of(MSW1) - u_of(MSW0))


def dedupe(lst):
    d = {}
    for k in sorted(lst, key=lambda k: k[0]): d[k[0]] = k
    return [d[f] for f in sorted(d)]


# ---- khúc pc4..pc1 hiện + clipping đổi polygon đúng lúc mỗi nhát chạm
_ca, _sa2 = math.cos(math.radians(AXIS)), math.sin(math.radians(AXIS))
for k in range(1, NP):                   # khúc k hiện ở nhát jk; mỗi nhát j >= jk đẩy nó ra thêm GAP_CUT dọc trục (3F, chậm dần)
    jk = CUTS - k; keys = [(0, 0.0, 0.0)]; cur = 0.0
    for j in range(jk, CUTS):
        f = CUT_F0 + CUT_P * j; nxt = GAP_CUT * (j - jk + 1)
        keys += [(f, cur * _ca, cur * _sa2, "out"), (f + 3, nxt * _ca, nxt * _sa2)]; cur = nxt
    bone("pcb%d" % k, translate=chan(dedupe(keys), ("x", "y")))
TI = {}
for k in range(NP):                      # khúc k (0 = đuôi) đổi thành lát khi lưỡi dao lướt qua tâm khúc
    TI[k] = max(SW0 + 0.5 + 0.3 * k, t_knife_at(u_of(local2world(*img2local(*P["pieces"][str(k)]["centroid"])))))
clip_seq = [(0, None)]
for j in range(CUTS):
    f = CUT_F0 + CUT_P * j
    clip_seq.append((f, "clip%d" % j))
    k = CUTS - j
    attach("pc%d" % k, [(0, None), (f, "pc%d" % k), (min(TI[k], SW1), None)])
attach("cuc_clip", clip_seq)
attach("cuc_left", [(0, "carot_whole"), (SLIT[1], "carot_slit"), (TI[0], None)] if USE_SLIT else [(0, "carot_whole"), (TI[0], None)])
if USE_SLIT:
    attach("cuc_slit", [(0, None), (SLIT[0], "carot_slit"), (SLIT[1], None)])
    attach("slit_clip", [(0, None)] + [(SLIT[0] + n, "sclip%d" % n) for n in range(NSTEP)] + [(SLIT[1], None)])

# ---- draw order
for j in range(CUTS):
    f = CUT_F0 + CUT_P * j
    DO.append({"time": T(f if j == 0 else f - 1), "offsets": [{"slot": "knife", "offset": KNIFE_UNDER}]})   # nhát đầu: dao chỉ tụt xuống dưới đúng F21 (F20 dao còn đang vào, phải nằm trên cà rốt)
    DO.append({"time": T(f + 3)})

# ---- dao
ar = math.radians(50.0); c0 = cut_pt(0); U0 = (c0[0] + BLADE_REACH * math.sin(ar) + 75, c0[1] - BLADE_REACH * math.cos(ar) - 110)
OFFR = (300.0, -20.0)
kr = [(0, KNIFE_REST, None), (KNIFE_IN[0], KNIFE_REST, None), (KNIFE_IN[1], KNIFE_REST, "io")]
kt = [(0, U0[0] + OFFR[0], U0[1] + OFFR[1], None), (KNIFE_IN[0], U0[0] + OFFR[0], U0[1] + OFFR[1], "out"), (KNIFE_IN[1], U0[0], U0[1], "io")]
def piv_tip(M, r):                       # cán dao khi MŨI dao ở điểm M, dao xoay r (mũi nằm cách cán 374 đơn vị, lệch 14.9 độ so với trục ảnh)
    th = math.radians(r + 14.9); L = 467.7 * KNIFE_S
    return (M[0] + L * math.sin(th), M[1] - L * math.cos(th))


if USE_SLIT:
    M_S0 = local2world(SL["crown"][0] + SA_[0] * 14.0, SL["crown"][1] + SA_[1] * 14.0); M_S1 = local2world(SL["tip"][0] - SA_[0] * 14.0, SL["tip"][1] - SA_[1] * 14.0)
    a0, a1 = piv_tip(M_S0, SLIT_ROT), piv_tip(M_S1, SLIT_ROT)
    kr += [(SLIT[0], SLIT_ROT, None), (SLIT[1], SLIT_ROT, None)]
    kt += [(SLIT[0], *a0, None), (SLIT[1], *a1, None)]
    _c0 = piv(0)
    kr += [(SLIT[1] + 3, KNIFE_LIFT, "in")]; kt += [(SLIT[1] + 3, _c0[0] + LIFT_V[0], _c0[1] + LIFT_V[1], "in")]
for j in range(CUTS):
    f = CUT_F0 + CUT_P * j
    dn = piv(j)
    kr += [(f, KNIFE_DOWN, "out")]; kt += [(f, dn[0], dn[1], "out")]
    if j < CUTS - 1:
        nx = piv(j + 1); kr += [(f + 3, KNIFE_LIFT, "in")]; kt += [(f + 3, nx[0] + LIFT_V[0], nx[1] + LIFT_V[1], "in")]
kr += [(fl + 3, KNIFE_LIFT, "in"), (SW0, KNIFE_DOWN, None)]
kt += [(fl + 3, piv_at(MSW0)[0] + LIFT_V[0], piv_at(MSW0)[1] + LIFT_V[1], "in"), (SW0, *piv_at(MSW0), None)]
kr += [(SW1, KNIFE_DOWN, None), (SW1 + HOLD, KNIFE_DOWN, None), (RET, KNIFE_REST, None)]
kt += [(SW1, *piv_at(MSW1), None), (SW1 + HOLD, *piv_at(MSW1), None), (RET, U0[0] + OFFR[0], U0[1] + OFFR[1], None)]


bone("knife", rotate=chan(dedupe(kr), ("value",)), translate=chan(dedupe(kt), ("x", "y")))

# ---- 5 lát: hiện đúng chỗ khúc cũ lúc lưỡi dao chạm, rồi bật ra dàn dọc trục (hàng cong nhẹ), nằm lại trên thớt
for i in range(NS):
    nm = "slice%d" % (i + 1); kk = (i - (NS - 1) / 2.0) / ((NS - 1) / 2.0)
    cpos = local2world(*img2local(*P["pieces"][str(i)]["centroid"]))
    cpos = (cpos[0] + AX[0] * GAP_CUT * i * CUC_S, cpos[1] + AX[1] * GAP_CUT * i * CUC_S)       # khúc i đã bị đẩy ra GAP_CUT*i
    sag = -SAG * (1.0 - kk * kk)
    k2 = i - (NS - 1) / 2.0
    fpos = (CUC_POS[0] + AX[0] * SPREAD * k2 + NRM[0] * sag, CUC_POS[1] + AX[1] * SPREAD * k2 + NRM[1] * sag)
    opos = (fpos[0] + (fpos[0] - cpos[0]) * 0.12, fpos[1] + (fpos[1] - cpos[1]) * 0.12)
    frot = kk * 7.0
    ti = TI[i]; sc = SLICE_FLAT * SF[i]
    s0, s1 = (0.9, 1.08) if i < NS - 1 else LAST_POP        # lát cuối (cuống): nhịp scale nhẹ hơn (người dùng 2026-12-10)
    bone(nm,
         translate=chan([(ti, *cpos, "out"), (ti + 2, *opos, "io"), (ti + 4, *fpos)], ("x", "y")),
         scale=chan([(ti, sc * s0, sc * s0, "out"), (ti + 2, sc * s1, sc * s1, "io"), (ti + 4, sc, sc)], ("x", "y")),
         rotate=chan([(ti, 0.0, "out"), (ti + 2, frot * 1.5, "io"), (ti + 4, frot)], ("value",)))
    attach(nm, [(0, None), (ti, "slice%d" % SLICE_IMG[i])])

ANIM = {"bones": {}, "slots": SA, "drawOrder": DO}


def to_relative(ch_bones):
    B = {b["name"]: b for b in bones}
    for name, chs in ch_bones.items():
        st = B[name]
        for kind, keys in chs.items():
            for k in keys:
                if kind == "translate":
                    k["x"] = round(k["x"] - st.get("x", 0), 4); k["y"] = round(k["y"] - st.get("y", 0), 4)
                    if isinstance(k.get("curve"), list):
                        c = k["curve"]; c[1] -= st.get("x", 0); c[3] -= st.get("x", 0); c[5] -= st.get("y", 0); c[7] -= st.get("y", 0)
                elif kind == "rotate" and name != "cuc":
                    k["value"] = round(k["value"] - st.get("rotation", 0), 4)
                    if isinstance(k.get("curve"), list):
                        c = k["curve"]; c[1] -= st.get("rotation", 0); c[3] -= st.get("rotation", 0)
                elif kind == "scale" and name not in ("cuc",):
                    sx, sy = st.get("scaleX", 1), st.get("scaleY", 1)
                    k["x"] = round(k["x"] / sx, 5); k["y"] = round(k["y"] / sy, 5)
                    if isinstance(k.get("curve"), list):
                        c = k["curve"]; c[1] /= sx; c[3] /= sx; c[5] /= sy; c[7] /= sy
                if isinstance(k.get("curve"), list): k["curve"] = [round(v, 5) for v in k["curve"]]


to_relative(BA)
for b, ch in BA.items():
    ANIM["bones"][b] = ch

sk = {
    "skeleton": {"spine": "4.2.43", "fps": FPS, "images": "./images/"},
    "bones": bones, "slots": slots,
    "skins": [{"name": "default", "attachments": att}],
    "animations": {"cut": ANIM},
}
json.dump(sk, open(OUT, "w", encoding="utf8"), indent=1)
print("Đã ghi", OUT, "|", len(bones), "xương,", len(slots), "slot | anim cut %d F = %.2f s | TI=%s" % (N, N / FPS, {k: round(v, 1) for k, v in TI.items()}))
