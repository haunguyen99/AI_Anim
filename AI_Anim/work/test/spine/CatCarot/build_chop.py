"""Anim `chop` cho CatCarot (người dùng 2026-12-10, bám video ref carotcut.mp4): lấy cà rốt từ lưới -> thả lên thớt ->
(1) dao CHẶT khúc có lá, khúc lá bị HẤT bay ra NGOÀI thớt (cung bay 14F, rơi ngoài mép phải rồi mờ dần) ->
(2) dao RẠCH một đường dọc giữa thân (khe hiện dần theo mũi dao) -> (3) dao thái 3 nhát còn lại (4 miếng) -> dao lướt dàn 4 lát tròn -> dao hồi pose F0.
File ra riêng catcarot_chop.json để giữ nguyên anim `cut` trong catcarot.json. Cách dựng khung giống build_catcarot.py (thớt + dao + clipping cong + draw order dao kẹp giữa các khúc).
Chạy: extract_pieces.py -> make_slit.py (một lần, cho slit.json) -> make_chop_assets.py -> python -I build_chop.py
Slot (dưới -> trên): board | head (khúc lá, xương pcb4) | pc3..pc1 | slice4..slice1 | cuc_clip | cuc_left | slit_clip | cuc_slit | knife
  - cuc_left = ảnh cà rốt nguyên, clipping cuc_clip (clip0..clip3) cắt dần phần bên phải; khúc lá hiện ở nhát 0 rồi bay đi; slit_clip/cuc_slit = lớp khe (đã bỏ khúc lá) hiện dần.
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "catcarot_chop.json")


def T(f):
    return 0.0 if f <= 0 else math.floor(f / FPS * 1e5 - 0.5) / 1e5


# ================================================================= THAM SỐ
CUC_POS = (-97.0, 57.0); CUC_S = 0.78
AXIS = 39.5; ON_BOARD = 15.0; CUC_ROT = ON_BOARD - AXIS
GRID = (-594.0, -688.0)
KNIFE_S = 0.80; KNIFE_REST = -26.0; KNIFE_LIFT, KNIFE_DOWN = 30.0, 54.5; KNIFE_Y = -335.0
KNIFE_IN = (10, 18)
LIFT_V = (55.0, 70.0); LINE_LEAN = 75.0; BLADE_REACH = 230.0
CUTS = 4                                 # 4 rãnh: nhát 0 chặt khúc lá, nhát 1..3 thái 3 miếng + phần đuôi = 4 miếng
HEAD_F = 21                              # nhát chặt khúc lá
HEAD_OUT_X = 570.0                      # khúc lá bị hất RA NGOÀI thớt (người dùng 2026-12-10): rơi ra ngoài mép phải thớt (mép = 484), toạ độ thế giới x lúc cuối
HEAD_T = 14                              # thời gian bay (frame)
HEAD_PEAK = 150.0                        # độ cao cung bay (đơn vị) so với đường thẳng đầu-cuối
HEAD_DROP = -40.0                        # điểm cuối thấp hơn điểm đầu bao nhiêu
HEAD_SPIN = -200.0                       # khúc lá xoay tổng cộng (độ, âm = thuận chiều kim đồng hồ)
HEAD_FADE = (13, 17)                     # mờ dần ở cuối đường bay (đã ra ngoài thớt)
SLIT = (36, 64)                          # rạch: F36 mũi dao đặt vào đầu thân (nghiêng sang từ F24, chậm), F64 tới đuôi (28F)
SLIT_ROT = 45.0
CUT_P = 6
CUT_F = [HEAD_F] + [SLIT[1] + 6 + CUT_P * i for i in range(CUTS - 1)]      # 21, 70, 76, 82
NS = 4; SLICE_IMG = [4, 3, 2, 1]; SF = [0.90, 1.0, 1.0, 1.0]; LAST_POP = (0.97, 1.025)
SLICE_FLAT = 0.80; SPREAD = 70.0; SAG = 12.0
HOLD = 0                                # bỏ đoạn dừng (người dùng 2026-12-10): dao lướt xong trượt thẳng về idle
fl = CUT_F[-1]
N = fl + 14 + HOLD + 8 + 3                 # sau lướt (SW1 = fl+14): hold HOLD, về idle 8F, giữ 3F


def png_size(p):
    import struct
    with open(p, "rb") as fh:
        h = fh.read(24)
    return struct.unpack(">II", h[16:24])


IMG = {n: png_size(os.path.join(HERE, "images", n + ".png")) for n in
       ["board", "carot_whole", "carot_slit", "carot_slit_body", "knife", "pc4", "chop_pc1", "chop_pc2", "chop_pc3"] + ["slice%d" % n for n in range(1, 5)]}
W8, H8 = png_size(os.path.join(HERE, "src", "carot_cut.png"))
P = json.load(open(os.path.join(HERE, "pieces.json"), encoding="utf8"))
SL = json.load(open(os.path.join(HERE, "slit.json"), encoding="utf8"))
S8 = 1.0 / P["scale"]; C8 = tuple(P["cut_center"])
W7, H7 = IMG["carot_whole"]
OFF8 = (-(C8[0] - W8 / 2) * S8, (C8[1] - H8 / 2) * S8)
KW, KH = IMG["knife"]; PIV = (200, 470)
KOFF = (KW / 2 - PIV[0], PIV[1] - KH / 2)


def img2local(xp, yp):
    return (OFF8[0] + (xp - W8 / 2) * S8, OFF8[1] - (yp - H8 / 2) * S8)


def local2world(lx, ly):
    a = math.radians(CUC_ROT)
    return (CUC_POS[0] + CUC_S * (lx * math.cos(a) - ly * math.sin(a)), CUC_POS[1] + CUC_S * (lx * math.sin(a) + ly * math.cos(a)))


def world2local_vec(dx, dy):             # vector thế giới -> vector trong hệ xương cuc (xoay ngược, chia scale)
    a = math.radians(-CUC_ROT)
    return ((dx * math.cos(a) - dy * math.sin(a)) / CUC_S, (dx * math.sin(a) + dy * math.cos(a)) / CUC_S)


AX = (math.cos(math.radians(CUC_ROT + AXIS)), math.sin(math.radians(CUC_ROT + AXIS)))
NRM = (-AX[1], AX[0])


def u_of(M):
    return (M[0] - CUC_POS[0]) * AX[0] + (M[1] - CUC_POS[1]) * AX[1]


def cut_pt(j):
    return local2world(*img2local(*P["groove_center"][j]))


def bbox_center_world(k):
    x0, y0, x1, y1 = P["pieces"][str(k)]["bbox"]
    return local2world(*img2local((x0 + x1) / 2, (y0 + y1) / 2))


# ================================================================= rig
bones = [
    {"name": "root"}, {"name": "board", "parent": "root"},
    {"name": "cuc", "parent": "root", "x": CUC_POS[0], "y": CUC_POS[1], "rotation": CUC_ROT, "scaleX": CUC_S, "scaleY": CUC_S},
    {"name": "pcb4", "parent": "cuc", "x": 0, "y": 0},          # pivot = tâm khúc lá (đặt lại ngay bên dưới)
    *[{"name": "slice%d" % (i + 1), "parent": "root", "x": CUC_POS[0], "y": CUC_POS[1]} for i in range(NS)],
    {"name": "knife", "parent": "root", "x": 160, "y": KNIFE_Y, "rotation": KNIFE_REST, "scaleX": KNIFE_S, "scaleY": KNIFE_S},
]
slots = [{"name": "board", "bone": "board", "attachment": "board"}, {"name": "head", "bone": "pcb4"}]
slots += [{"name": "pc%d" % k, "bone": "cuc"} for k in (3, 2, 1)]
slots += [{"name": "slice%d" % (i + 1), "bone": "slice%d" % (i + 1)} for i in range(NS - 1, -1, -1)]
slots += [{"name": "cuc_clip", "bone": "cuc"}, {"name": "cuc_left", "bone": "cuc", "attachment": "carot_whole"},
          {"name": "slit_clip", "bone": "cuc"}, {"name": "cuc_slit", "bone": "cuc"}, {"name": "knife", "bone": "knife", "attachment": "knife"}]
SLOT_IDX = {s["name"]: i for i, s in enumerate(slots)}
KNIFE_UNDER = SLOT_IDX["cuc_clip"] - SLOT_IDX["knife"]

_x0, _y0, _x1, _y1 = P["pieces"]["4"]["bbox"]; HEAD_C = img2local((_x0 + _x1) / 2, (_y0 + _y1) / 2)
bones[3].update({"x": round(HEAD_C[0], 3), "y": round(HEAD_C[1], 3)})
full = {"x": 0, "y": 0, "width": W7, "height": H7}
att = {
    "board": {"board": {"width": IMG["board"][0], "height": IMG["board"][1]}},
    "cuc_left": {"carot_whole": dict(full), "carot_slit": dict(full)},
    "cuc_slit": {"carot_slit_body": dict(full)},
    "knife": {"knife": {"x": KOFF[0], "y": KOFF[1], "width": KW, "height": KH}},
    **{"slice%d" % (i + 1): {"slice%d" % SLICE_IMG[i]: {"width": IMG["slice%d" % SLICE_IMG[i]][0], "height": IMG["slice%d" % SLICE_IMG[i]][1]}} for i in range(NS)},
}
for k, nm in ((4, "pc4"), (3, "chop_pc3"), (2, "chop_pc2"), (1, "chop_pc1")):
    x0, y0, x1, y1 = P["pieces"][str(k)]["bbox"]; lx, ly = img2local((x0 + x1) / 2, (y0 + y1) / 2)
    if k == 4: lx = ly = 0.0                                  # khúc lá: xương pcb4 đã nằm ở tâm khúc
    a = {nm: {"x": round(lx, 3), "y": round(ly, 3), "scaleX": S8, "scaleY": S8, "width": x1 - x0, "height": y1 - y0}}
    att["head" if k == 4 else "pc%d" % k] = a
clips = {}
for c in P["clips"]:
    verts = [v for p in c["poly"] for v in img2local(*p)]
    clips["clip%d" % c["j"]] = {"type": "clipping", "end": "cuc_left", "vertexCount": len(c["poly"]), "vertices": [round(v, 2) for v in verts], "color": "ce3a3aff"}
att["cuc_clip"] = clips
# ---- khe hiện dần: vùng u > us (u dọc trục khe, hướng về cuống), us đi từ chỗ rãnh 0 (mép thân) tới quá đuôi
_sa = math.radians(SL["axis_deg"]); SA_ = (math.cos(_sa), math.sin(_sa)); SP_ = (-SA_[1], SA_[0])
_cr, _tp = SL["crown"], SL["tip"]
U_CROWN = _cr[0] * SA_[0] + _cr[1] * SA_[1]; U_TIP = _tp[0] * SA_[0] + _tp[1] * SA_[1]
_g0 = img2local(*P["groove_center"][0]); U_G0 = _g0[0] * SA_[0] + _g0[1] * SA_[1]
U_S0 = min(U_CROWN + 14.0, U_G0 + 6.0); U_S1 = U_TIP - 14.0


def slit_pt(u):                          # điểm trên đường khe (toạ độ xương cuc) tại u
    t = u - U_CROWN
    return (_cr[0] + SA_[0] * t, _cr[1] + SA_[1] * t)


NSTEP = SLIT[1] - SLIT[0]
SCLIPS = {}
for n in range(NSTEP):
    us = U_S0 + (U_S1 - U_S0) * n / float(NSTEP - 1)
    base = (SA_[0] * us, SA_[1] * us); far = 1600.0
    pts = [(base[0] - SP_[0] * 900, base[1] - SP_[1] * 900), (base[0] + SP_[0] * 900, base[1] + SP_[1] * 900),
           (base[0] + SP_[0] * 900 + SA_[0] * far, base[1] + SP_[1] * 900 + SA_[1] * far), (base[0] - SP_[0] * 900 + SA_[0] * far, base[1] - SP_[1] * 900 + SA_[1] * far)]
    SCLIPS["sclip%d" % n] = {"type": "clipping", "end": "cuc_slit", "vertexCount": 4, "vertices": [round(v, 2) for p in pts for v in p], "color": "3a3aceff"}
att["slit_clip"] = SCLIPS


# ================================================================= công cụ key
def ease_curve(t1, v1, t2, v2, e):
    if e is None: return None
    if e == "step": return "stepped"
    a, b = {"in": (0.55, 0.0), "out": (0.0, 0.55), "io": (0.45, 0.45)}[e]
    dt = t2 - t1
    return [round(t1 + dt * 0.4, 5), round(v1 + (v2 - v1) * a, 5), round(t2 - dt * 0.4, 5), round(v2 - (v2 - v1) * b, 5)]


def chan(keys, names):
    out = []; nv = len(names)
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


def dedupe(lst):
    d = {}
    for k in sorted(lst, key=lambda k: k[0]): d[k[0]] = k
    return [d[f] for f in sorted(d)]


BA, SA, DO = {}, {}, []


def bone(name, **kw):
    BA.setdefault(name, {}).update(kw)


def attach(slot, seq):
    SA.setdefault(slot, {})["attachment"] = [({"time": T(f), "name": n} if n else {"time": T(f)}) for f, n in seq]


# ================================================================= ANIM
bone("cuc", translate=chan([(0, *GRID, "out"), (2, GRID[0], GRID[1] + 45, "io"), (4, -510, -470, "io"), (6, -259, -8, "in"), (8, CUC_POS[0] - 3, CUC_POS[1] - 8, "out"),
                            (10, CUC_POS[0], CUC_POS[1])], ("x", "y")))
cuc_scale = [(0, 0.95, 0.95, "out"), (2, 1.05, 1.05, "io"), (6, 1.18, 1.18, "in"), (8, 1.22, 1.22, "out"), (9, 0.97, 0.97, "out"), (11, 1.0, 1.0)]
rk = [(0, 0.0, "io"), (4, 22.0, "io"), (6, 12.0, "io"), (9, 0.0, "io")]
for j, f in enumerate(CUT_F):            # mỗi nhát cà rốt nhún nhẹ + lắc 1.2 độ
    cuc_scale += [(f, 1.0, 1.0, "out"), (f + 1, 1.02, 0.965, "out"), (f + 3, 1.0, 1.0)]
    rk += [(f, 0.0, "out"), (f + 1, 1.2 * (1 if j % 2 == 0 else -1), "out"), (f + 3, 0.0, "io")]
cuc_scale += [(SLIT[0], 1.0, 1.0, "out"), (SLIT[0] + 1, 1.015, 0.97, "out"), (SLIT[0] + 4, 1.0, 1.0), (SLIT[1], 1.0, 1.0, "out"), (SLIT[1] + 1, 1.01, 0.98, "out"), (SLIT[1] + 3, 1.0, 1.0)]
cuc_scale.sort(key=lambda k: k[0]); rk.sort(key=lambda k: k[0]); rk.append((N, 0.0))
bone("cuc", scale=chan([(k[0], k[1], k[2], k[3] if len(k) > 3 else None) for k in cuc_scale], ("x", "y")),
     rotate=chan([(k[0], k[1], k[2] if len(k) > 2 else None) for k in rk], ("value",)))

# ---- khúc lá bị hất: bay một cung ngắn, xoay, rơi rồi mờ dần
_hw = local2world(*HEAD_C); HEAD_DX = HEAD_OUT_X - _hw[0]
HEAD_FR = (0, 1, 3, 5, 8, 11, HEAD_T)
hk = [(HEAD_F, HEAD_C[0], HEAD_C[1], "out")]
for fr in HEAD_FR[1:]:
    u = fr / float(HEAD_T); sx = 1.0 - (1.0 - u) ** 1.6                      # bay ra nhanh dần rồi thoải
    lx, ly = world2local_vec(HEAD_DX * sx, HEAD_PEAK * 4 * u * (1 - u) + HEAD_DROP * u)
    hk.append((HEAD_F + fr, HEAD_C[0] + lx, HEAD_C[1] + ly, "out" if fr < 8 else None))
bone("pcb4", translate=chan(dedupe(hk), ("x", "y")),
     rotate=chan([(HEAD_F, 0.0, "out")] + [(HEAD_F + fr, HEAD_SPIN * min(1.0, (fr / float(HEAD_T)) ** 0.8), "out") for fr in (3, 5, 8, 11)] + [(HEAD_F + HEAD_T, HEAD_SPIN)], ("value",)))
SA["head"] = {"rgba": [{"time": T(0), "color": "ffffffff"}, {"time": T(HEAD_F + HEAD_FADE[0]), "color": "ffffffff"}, {"time": T(HEAD_F + HEAD_FADE[1]), "color": "ffffff00"}]}
attach("head", [(0, None), (HEAD_F, "pc4"), (HEAD_F + HEAD_FADE[1] + 1, None)])

# ---- lưỡi dao lướt dàn miếng
SW0, SW1 = fl + 6, fl + 14                 # dao lướt dàn miếng nhanh: 8F (F88 -> F96), rồi trượt thẳng về idle (người dùng 2026-12-10: lướt nhanh hơn)
RET = SW1 + HOLD + 8
MSW0 = cut_pt(CUTS - 1)
MSW1_u = u_of(bbox_center_world(3)) + 40.0
MSW1 = (CUC_POS[0] + AX[0] * MSW1_u, CUC_POS[1] + AX[1] * MSW1_u)


def piv_at(M):
    a = math.radians(LINE_LEAN)
    return (M[0] + BLADE_REACH * math.sin(a), M[1] - BLADE_REACH * math.cos(a))


def piv(j):
    return piv_at(cut_pt(max(0, min(CUTS - 1, j))))


def t_knife_at(u):
    return SW0 + (SW1 - SW0) * (u - u_of(MSW0)) / (u_of(MSW1) - u_of(MSW0))


TI = {}
for k in range(4):                       # miếng k (0 = đuôi) đổi thành lát khi lưỡi dao lướt qua tâm miếng
    TI[k] = max(SW0 + 0.5 + 0.3 * k, t_knife_at(u_of(local2world(*img2local(*P["pieces"][str(k)]["centroid"])))))
clip_seq = [(0, None)] + [(f, "clip%d" % j) for j, f in enumerate(CUT_F)]
attach("cuc_clip", clip_seq)
for j in range(1, CUTS):
    k = CUTS - j; attach("pc%d" % k, [(0, None), (CUT_F[j], "chop_pc%d" % k), (min(TI[k], SW1), None)])
attach("cuc_left", [(0, "carot_whole"), (SLIT[1], "carot_slit"), (TI[0], None)])
attach("cuc_slit", [(0, None), (SLIT[0], "carot_slit_body"), (SLIT[1], None)])
attach("slit_clip", [(0, None)] + [(SLIT[0] + n, "sclip%d" % n) for n in range(NSTEP)] + [(SLIT[1], None)])

# ---- draw order: dao tụt xuống giữa hai khúc lúc chém, nhấc lên thì về lại trên cùng
for j, f in enumerate(CUT_F):
    DO.append({"time": T(f if j == 0 else f - 1), "offsets": [{"slot": "knife", "offset": KNIFE_UNDER}]})
    DO.append({"time": T(f + 3)})

# ---- dao
ar = math.radians(50.0); c0 = cut_pt(0); U0 = (c0[0] + BLADE_REACH * math.sin(ar) + 75, c0[1] - BLADE_REACH * math.cos(ar) - 110)
OFFR = (300.0, -20.0)
kr = [(0, KNIFE_REST, None), (KNIFE_IN[0], KNIFE_REST, None), (KNIFE_IN[1], KNIFE_REST, "in")]
kt = [(0, U0[0] + OFFR[0], U0[1] + OFFR[1], None), (KNIFE_IN[0], U0[0] + OFFR[0], U0[1] + OFFR[1], "out"), (KNIFE_IN[1], U0[0], U0[1], "in")]


def piv_tip(M, r):                       # cán dao khi MŨI dao ở điểm M, dao xoay r
    th = math.radians(r + 14.9); L = 467.7 * KNIFE_S
    return (M[0] + L * math.sin(th), M[1] - L * math.cos(th))


# nhát 0 chặt khúc lá: dao bổ xuống rãnh 0, nhấc nhanh hơn một chút (hất), rồi nghiêng chậm sang đầu khe
f0 = CUT_F[0]; d0 = piv(0)
kr += [(f0, KNIFE_DOWN, "out"), (f0 + 3, KNIFE_LIFT - 8, "out")]; kt += [(f0, d0[0], d0[1], "out"), (f0 + 3, d0[0] + LIFT_V[0] * 1.3, d0[1] + LIFT_V[1] * 1.3, "out")]
M_S0 = local2world(*slit_pt(U_S0)); M_S1 = local2world(*slit_pt(U_S1))
a0, a1 = piv_tip(M_S0, SLIT_ROT), piv_tip(M_S1, SLIT_ROT)
kr += [(SLIT[0], SLIT_ROT, None), (SLIT[1], SLIT_ROT, None)]
kt += [(SLIT[0], *a0, None), (SLIT[1], *a1, None)]
_p1 = piv(1)
kr += [(SLIT[1] + 3, KNIFE_LIFT, "in")]; kt += [(SLIT[1] + 3, _p1[0] + LIFT_V[0], _p1[1] + LIFT_V[1], "in")]
for j in range(1, CUTS):
    f = CUT_F[j]; dn = piv(j)
    kr += [(f, KNIFE_DOWN, "out")]; kt += [(f, dn[0], dn[1], "out")]
    if j < CUTS - 1:
        nx = piv(j + 1); kr += [(f + 3, KNIFE_LIFT, "in")]; kt += [(f + 3, nx[0] + LIFT_V[0], nx[1] + LIFT_V[1], "in")]
kr += [(fl + 3, KNIFE_LIFT, "in"), (SW0, KNIFE_DOWN, None)]
kt += [(fl + 3, piv_at(MSW0)[0] + LIFT_V[0], piv_at(MSW0)[1] + LIFT_V[1], "in"), (SW0, *piv_at(MSW0), None)]
kr += [(SW1, KNIFE_DOWN, None), (SW1 + HOLD, KNIFE_DOWN, None), (RET, KNIFE_REST, None)]
kt += [(SW1, *piv_at(MSW1), None), (SW1 + HOLD, *piv_at(MSW1), None), (RET, U0[0] + OFFR[0], U0[1] + OFFR[1], None)]
# đoạn nghiêng sang rạch chậm: phải 'io' từ F(f0+3) tới SLIT[0]
kr = [(k[0], k[1], "io") if k[0] == f0 + 3 else k for k in kr]; kt = [(k[0], k[1], k[2], "io") if k[0] == f0 + 3 else k for k in kt]
bone("knife", rotate=chan(dedupe(kr), ("value",)), translate=chan(dedupe(kt), ("x", "y")))

# ---- 4 lát: hiện đúng chỗ miếng cũ lúc lưỡi dao chạm, bật ra dàn dọc trục (hàng cong nhẹ), nằm lại trên thớt
for i in range(NS):
    nm = "slice%d" % (i + 1); kk = (i - (NS - 1) / 2.0) / ((NS - 1) / 2.0); k2 = i - (NS - 1) / 2.0
    cpos = local2world(*img2local(*P["pieces"][str(i)]["centroid"]))
    sag = -SAG * (1.0 - kk * kk)
    fpos = (CUC_POS[0] + AX[0] * SPREAD * k2 + NRM[0] * sag, CUC_POS[1] + AX[1] * SPREAD * k2 + NRM[1] * sag)
    opos = (fpos[0] + (fpos[0] - cpos[0]) * 0.12, fpos[1] + (fpos[1] - cpos[1]) * 0.12)
    frot = kk * 7.0
    ti = TI[i]; sc = SLICE_FLAT * SF[i]
    s0, s1 = (0.9, 1.08) if i < NS - 1 else LAST_POP
    bone(nm, translate=chan([(ti, *cpos, "out"), (ti + 2, *opos, "io"), (ti + 4, *fpos)], ("x", "y")),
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
                elif kind == "scale" and name != "cuc":
                    sx, sy = st.get("scaleX", 1), st.get("scaleY", 1)
                    k["x"] = round(k["x"] / sx, 5); k["y"] = round(k["y"] / sy, 5)
                    if isinstance(k.get("curve"), list):
                        c = k["curve"]; c[1] /= sx; c[3] /= sx; c[5] /= sy; c[7] /= sy
                if isinstance(k.get("curve"), list): k["curve"] = [round(v, 5) for v in k["curve"]]


to_relative(BA)
ANIM["bones"] = BA
sk = {"skeleton": {"spine": "4.2.43", "fps": FPS, "images": "./images/"}, "bones": bones, "slots": slots,
      "skins": [{"name": "default", "attachments": att}], "animations": {"chop": ANIM}}
json.dump(sk, open(OUT, "w", encoding="utf8"), indent=1)
print("Đã ghi", OUT, "|", len(bones), "xương,", len(slots), "slot | anim chop %d F = %.2f s | nhát %s | TI=%s" % (N, N / FPS, CUT_F, {k: round(v, 1) for k, v in TI.items()}))
