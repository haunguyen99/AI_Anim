"""Dựng rig + anim `cut` (một lần) cho CatDua: lấy dưa từ lưới -> thả lên thớt -> dao thái 7 nhát -> dao lướt dàn 5 lát -> dao hồi về vị trí frame đầu.
Phân tích theo video ref/ingamedua.mp4 (30 fps, 446x960), frame anim f = frame video n - 28. Nguồn hình = đúng các PNG người dùng giao; video chỉ là ref.
Chạy: python3 -I work/test/spine/CatDua/build_catdua.py [out.json]   (sau khi chạy extract_pieces.py một lần để có images/pc1..pc7.png + pieces.json)

Hệ toạ độ: gốc = tâm thớt, 1 đơn vị = 1 px ảnh gốc của thớt (968x712). Nền UI ui/game.json: at = tâm thớt trong video (371, 610), scale 0.1235 (px video / đơn vị).
Rig: root > board | cuc (dưa) | slice1..5 | knife (pivot ở cán).
Dưa (người dùng 2026-12-09: tách quả dưa bị thái thành layer lát cắt, dùng draw order đưa dao vào giữa các lát):
  - `cuc_left` = ảnh dưa nguyên (phần dưa chưa cắt, bên TRÁI rãnh), bị clipping `cuc_clip` (7 polygon cong theo 7 rãnh, đổi theo từng nhát) cắt bỏ phần bên phải;
  - `pc7..pc1` = 7 lát layer tách từ ảnh dưa đã thái (extract_pieces.py), lát phải nhất hiện ở nhát 1 ... lát pc1 hiện ở nhát 7; xếp từ phải sang trái (lát trái trên cùng);
  - draw order: lúc dao ngả xuống vệt thì slot `knife` tụt xuống ngay dưới `cuc_clip`/`cuc_left` (nằm TRÊN các lát bên phải, DƯỚI phần dưa bên trái) = lưỡi dao kẹp giữa hai lát; lúc dựng lên về lại trên cùng.
Mọi con số hay chỉnh nằm ở bảng THAM SỐ.
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "catdua.json")


def T(f):
    return 0.0 if f <= 0 else math.floor(f / FPS * 1e5 - 0.5) / 1e5   # key không bao giờ muộn hơn frame (ktime)


# ================================================================= THAM SỐ
CUC_POS = (-97.0, 57.0)                  # tâm dưa trên thớt (video n37)
CUC_S = 0.80                             # scale dưa trên thớt
CUC_ROT = -19.0                          # ảnh gốc dốc 34 độ, trên thớt ~15 độ
AXIS = 34.0                              # trục dưa trong ảnh gốc (độ, ngược chiều kim đồng hồ)
GRID = (-594.0, -688.0)                  # ô lưới nơi dưa nằm lúc đầu (video n28)
KNIFE_S = 0.80
KNIFE_REST = -26.0                       # góc dao lúc đứng chờ ở F0 / lúc vào / lúc hồi về (lưỡi dựng, hơi ngả phải)
KNIFE_LIFT, KNIFE_DOWN = 30.0, 54.5       # thái bằng XOAY + dịch: nhấc lưỡi ngả ~50 độ <-> hạ lưỡi ngả 75 độ (gần nằm ngang); biên độ xoay ~25 độ (người dùng 2026-12-09: giảm khoảng xoay lúc đưa lên)
KNIFE_Y = -335.0                         # cao độ pivot (cán) so với tâm thớt (chỉ là setup)
CUTS = 7                                 # 7 nhát = 7 rãnh = 7 lát layer pc1..pc7
CUT_F0, CUT_P = 21, 6                    # nhát đầu ở F21 (dao vừa vào tới nơi là chém luôn), mỗi nhát 6F (3F xuống, 3F lên)
KNIFE_IN = (10, 18)                      # dao trượt vào từ phải: F10 -> F18
LIFT_V = (55.0, 70.0)                    # lúc nhấc cán dao còn DỊCH thêm chéo lên phải (người dùng 2026-12-09: thêm translate, đang đứng im); lúc hạ dịch ngược lại
LINE_LEAN = 75.0                         # lưỡi dao hạ xuống ngả 75 độ so với phương thẳng đứng (đầu về bên trái, gần nằm ngang); KNIFE_DOWN = LINE_LEAN - 20.5
BLADE_REACH = 230.0                      # khoảng cách từ cán (pivot) tới chỗ lưỡi cắt ngang dưa
NS = 5                                   # số lát sau khi dàn; chỉ có 3 ảnh lát nên dùng lần lượt slice1, 2, 3, 1, 2
SLICE_FLAT = 0.85                        # scale lát trên thớt
KNIFE_CURVE = False                      # True: dao lướt theo đường cong người dùng vẽ (bản 27); False: dao lướt thẳng như bản 26 (người dùng 2026-12-09 chọn bản 26)
SAG = 12.0                               # độ cong của hàng lát: giữa hàng võng xuống SAG đơn vị so với đường thẳng đầu-cuối (người dùng: cong 1 xíu)
SW_RAISE = 42.0                          # nâng đường lướt của dao lên so với trục dưa (lưỡi dao nằm thấp hơn tâm vài chục đơn vị)
SLICE_SP = 54.0                          # khoảng cách giữa hai lát dọc đường cong (người dùng 2026-12-09: xếp gần nhau hơn; trước 72)
SPREAD = 62.0                            # khoảng cách giữa hai lát sau khi dàn (lát gối lên nhau)
COMPACT = 24.0                           # khoảng cách lúc mới tách
HOLD = 6                                 # giữ yên sau khi dàn xong rồi dao mới về
N = CUT_F0 + CUT_P * (CUTS - 1) + 31     # độ dài anim (F): sau nhát cuối: 6F một nhịp nhấc dao thêm + 8F lướt dàn lát + 6F hold + 8F hồi về + 3F giữ

# ================================================================= ảnh
def png_size(p):
    import struct
    with open(p, "rb") as fh:
        h = fh.read(24)
    return struct.unpack(">II", h[16:24])


IMG = {n: png_size(os.path.join(HERE, "images", n + ".png")) for n in
       ["board", "cuc_whole", "slice1", "slice2", "slice3", "knife"] + ["pc%d" % k for k in range(1, 8)]}
W8, H8 = png_size(os.path.join(HERE, "src", "cuc_cut.png"))      # ảnh dưa đã thái (nguồn tách lát)
P = json.load(open(os.path.join(HERE, "pieces.json"), encoding="utf8"))
S8 = 0.357                               # ảnh dưa thái to gấp 2.8 lần ảnh dưa nguyên
C7 = ((31 + 407) / 2, (65 + 375) / 2); C8 = ((97 + 1151) / 2, (171 + 1051) / 2)   # tâm bbox từng ảnh (px ảnh, y xuống)
W7, H7 = IMG["cuc_whole"]
OFF7 = (-(C7[0] - W7 / 2), (C7[1] - H7 / 2))          # dời ảnh để tâm bbox trùng gốc xương dưa
OFF8 = (-(C8[0] - W8 / 2) * S8, (C8[1] - H8 / 2) * S8)
KW, KH = IMG["knife"]; PIV = (200, 470)                # pivot dao = chỗ cầm (px ảnh, y xuống)
KOFF = (KW / 2 - PIV[0], PIV[1] - KH / 2)


def img2local(xp, yp):                   # px ảnh dưa thái -> toạ độ xương cuc
    return (OFF8[0] + (xp - W8 / 2) * S8, OFF8[1] - (yp - H8 / 2) * S8)


def local2world(lx, ly):                 # xương cuc (lúc đã nằm trên thớt) -> toạ độ thớt
    a = math.radians(CUC_ROT)
    return (CUC_POS[0] + CUC_S * (lx * math.cos(a) - ly * math.sin(a)), CUC_POS[1] + CUC_S * (lx * math.sin(a) + ly * math.cos(a)))


AX = (math.cos(math.radians(CUC_ROT + AXIS)), math.sin(math.radians(CUC_ROT + AXIS)))


def u_of(M):                             # toạ độ dọc trục dưa so với tâm dưa
    return (M[0] - CUC_POS[0]) * AX[0] + (M[1] - CUC_POS[1]) * AX[1]


def cut_pt(j):                           # giữa rãnh j (nhát j: rãnh phải nhất = 0), toạ độ thớt
    return local2world(*img2local(*P["groove_center"][j]))


# ================================================================= rig
bones = [
    {"name": "root"},
    {"name": "board", "parent": "root"},
    {"name": "cuc", "parent": "root", "x": CUC_POS[0], "y": CUC_POS[1], "rotation": CUC_ROT, "scaleX": CUC_S, "scaleY": CUC_S},
    *[{"name": "slice%d" % (i + 1), "parent": "root", "x": CUC_POS[0], "y": CUC_POS[1]} for i in range(NS)],
    {"name": "knife", "parent": "root", "x": 160, "y": KNIFE_Y, "rotation": KNIFE_REST, "scaleX": KNIFE_S, "scaleY": KNIFE_S},
]
slots = [{"name": "board", "bone": "board", "attachment": "board"}]
slots += [{"name": "pc%d" % k, "bone": "cuc"} for k in range(7, 0, -1)]             # phải -> trái: lát trái nằm trên
slots += [{"name": "slice%d" % (i + 1), "bone": "slice%d" % (i + 1)} for i in range(NS)]                       # lát dàn nằm dưới dưa-trái và dưới dao
slots += [{"name": "cuc_clip", "bone": "cuc"}, {"name": "cuc_left", "bone": "cuc", "attachment": "cuc_whole"}]
slots += [{"name": "knife", "bone": "knife", "attachment": "knife"}]
SLOT_IDX = {s["name"]: i for i, s in enumerate(slots)}
KNIFE_UNDER = SLOT_IDX["cuc_clip"] - SLOT_IDX["knife"]          # offset đưa dao xuống ngay dưới cuc_clip (trên các lát bên phải, dưới dưa bên trái)

att = {
    "board": {"board": {"width": IMG["board"][0], "height": IMG["board"][1]}},
    "cuc_left": {"cuc_whole": {"x": OFF7[0], "y": OFF7[1], "width": W7, "height": H7}},
    "knife": {"knife": {"x": KOFF[0], "y": KOFF[1], "width": KW, "height": KH}},
    **{"slice%d" % (i + 1): {"slice%d" % (i % 3 + 1): {"width": IMG["slice%d" % (i % 3 + 1)][0], "height": IMG["slice%d" % (i % 3 + 1)][1]}} for i in range(NS)},
}
for k in range(1, 8):                                            # lát layer: ảnh cắt sát, đặt đúng chỗ trong ảnh dưa thái
    x0, y0, x1, y1 = P["pieces"][str(k)]["bbox"]
    lx, ly = img2local((x0 + x1) / 2, (y0 + y1) / 2)
    att["pc%d" % k] = {"pc%d" % k: {"x": round(lx, 3), "y": round(ly, 3), "scaleX": S8, "scaleY": S8, "width": x1 - x0, "height": y1 - y0}}
clips = {}
for c in P["clips"]:                                             # polygon cong bên TRÁI rãnh j (toạ độ xương cuc)
    verts = [v for p in c["poly"] for v in img2local(*p)]
    clips["clip%d" % c["j"]] = {"type": "clipping", "end": "cuc_left", "vertexCount": len(c["poly"]), "vertices": [round(v, 2) for v in verts], "color": "ce3a3aff"}
att["cuc_clip"] = clips

# ================================================================= công cụ key
def ease_curve(t1, v1, t2, v2, e):
    """curve Spine 4.2 một kênh (thời gian giây + giá trị tuyệt đối). e: None (tuyến tính) | in | out | io | step."""
    if e is None: return None
    if e == "step": return "stepped"
    a, b = {"in": (0.55, 0.0), "out": (0.0, 0.55), "io": (0.45, 0.45)}[e]
    dt = t2 - t1
    return [round(t1 + dt * 0.4, 5), round(v1 + (v2 - v1) * a, 5), round(t2 - dt * 0.4, 5), round(v2 - (v2 - v1) * b, 5)]


def chan(keys, names):
    """keys = [(frame, v1[, v2], ease)] -> danh sách key Spine; names = ('x','y') hay ('value',) hay ('x','y') cho scale."""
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


BA, SA, DO = {}, {}, []     # animation: bones, slots, drawOrder


def bone(name, **kw):
    BA.setdefault(name, {}).update(kw)


def attach(slot, seq):                    # seq = [(frame, name|None)]
    SA.setdefault(slot, {})["attachment"] = [({"time": T(f), "name": n} if n else {"time": T(f)}) for f, n in seq]


# ================================================================= ANIM
# ---- dưa: nhấc khỏi ô lưới (F0-2), bay vòng cung (F4, F6), thả xuống thớt với nảy (F8 to, F9 nhỏ)
bone("cuc",
     translate=chan([(0, *GRID, "out"), (2, GRID[0], GRID[1] + 45, "io"), (4, -510, -470, "io"), (6, -259, -8, "in"), (8, CUC_POS[0] - 3, CUC_POS[1] - 8, "out"),
                     (10, CUC_POS[0], CUC_POS[1])], ("x", "y")))
# rotate / scale của cuc là TƯƠNG ĐỐI với setup (cộng thêm / nhân thêm)
cuc_scale = [(0, 0.95, 0.95, "out"), (2, 1.05, 1.05, "io"), (6, 1.18, 1.18, "in"), (8, 1.22, 1.22, "out"), (9, 0.97, 0.97, "out"), (11, 1.0, 1.0)]
rk = [(0, 0.0, "io"), (4, 22.0, "io"), (6, 12.0, "io"), (9, 0.0, "io")]
for j in range(CUTS):                    # mỗi nhát dưa nhún nhẹ (dọc 0.965, ngang 1.02) + lắc 1.2 độ
    f = CUT_F0 + CUT_P * j
    cuc_scale += [(f, 1.0, 1.0, "out"), (f + 1, 1.02, 0.965, "out"), (f + 3, 1.0, 1.0)]
    rk += [(f, 0.0, "out"), (f + 1, 1.2 * (1 if j % 2 == 0 else -1), "out"), (f + 3, 0.0, "io")]
cuc_scale.sort(key=lambda k: k[0]); rk.sort(key=lambda k: k[0]); rk.append((N, 0.0))
bone("cuc", scale=chan([(k[0], k[1], k[2], k[3] if len(k) > 3 else None) for k in cuc_scale], ("x", "y")),
     rotate=chan([(k[0], k[1], k[2] if len(k) > 2 else None) for k in rk], ("value",)))

fl = CUT_F0 + CUT_P * (CUTS - 1)           # nhát cuối
SW0, SW1 = fl + 6, fl + 14                 # dao lướt dàn lát; trước đó (fl+3) dao nhấc lên thêm một nhịp xoay bên ngoài dưa (người dùng 2026-12-09: không làm dưa mờ / biến mất để che giật lớp)
RET = SW1 + HOLD + 8                       # giữ yên HOLD frame rồi dao hồi về 8F
# đường cong dàn lát + đường dao lướt (người dùng 2026-12-09 vẽ đỏ trên ảnh: đầu trái nằm ngang, đầu phải ngóc lên); bậc 2 khớp 6 điểm vẽ tay, toạ độ thớt
CURVE = (2.05559729e-03, 7.23053315e-01, 51.9843661); CX0, CX1 = -251.0, 74.0
_CS = []
for _i in range(401):
    _x = CX0 + (CX1 - CX0) * _i / 400.0; _y = CURVE[0] * _x * _x + CURVE[1] * _x + CURVE[2]
    _CS.append((_x, _y, 0.0 if not _CS else _CS[-1][2] + math.hypot(_x - _CS[-1][0], _y - _CS[-1][1])))
CL = _CS[-1][2]


def curve_pt(sv):                         # điểm trên đường cong theo độ dài cung sv (0..CL)
    sv = max(0.0, min(CL, sv))
    for i in range(1, len(_CS)):
        if _CS[i][2] >= sv:
            a, b = _CS[i - 1], _CS[i]; w = (sv - a[2]) / max(1e-9, b[2] - a[2])
            return (a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w)
    return (_CS[-1][0], _CS[-1][1])


def curve_tan(sv):                        # góc tiếp tuyến (độ, 0 = nằm ngang, dương = ngóc lên bên phải)
    a, b = curve_pt(sv - 4), curve_pt(sv + 4)
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def sw_pt(sv):                            # điểm lưỡi dao lướt: bám TRỤC DƯA (che chỗ lát đổi chỗ) rồi hòa dần về đường cong ở đầu phải (người dùng 2026-12-09: dao dịch gần dưa hơn)
    c = curve_pt(sv); u = u_of(c); a = (CUC_POS[0] + AX[0] * u, CUC_POS[1] + AX[1] * u)
    w = 1.0 - min(1.0, max(0.0, (sv / CL - 0.55) / 0.45)) ** 2 * (3 - 2 * min(1.0, max(0.0, (sv / CL - 0.55) / 0.45)))
    return (c[0] + (a[0] - c[0]) * w, c[1] + (a[1] - c[1]) * w + SW_RAISE * w)      # nâng thêm SW_RAISE để thân lưỡi (to) phủ giữa dưa


MSW0, MSW1 = (sw_pt(0.0), sw_pt(CL)) if KNIFE_CURVE else (cut_pt(CUTS - 1), (100.0, 110.0))   # lưỡi dao lướt từ đầu trái sang đầu phải


def piv_at(M):                            # cán dao khi lưỡi nằm trên điểm M (cùng góc nghiêng như lúc chém)
    a = math.radians(LINE_LEAN)
    return (M[0] + BLADE_REACH * math.sin(a), M[1] - BLADE_REACH * math.cos(a))


def piv(j, down=True):                   # vị trí cán dao cho nhát j: dao XOAY quanh đúng điểm này (hạ <-> nhấc), không tịnh tiến
    return piv_at(cut_pt(max(0, min(CUTS - 1, j))))


def t_knife_at(u):                        # frame lưỡi dao (đang lướt) tới toạ độ dọc trục dưa u
    if not KNIFE_CURVE:
        return SW0 + (SW1 - SW0) * (u - u_of(MSW0)) / (u_of(MSW1) - u_of(MSW0))
    best, bs = 1e9, 0.0
    for i in range(0, 401):
        sv = CL * i / 400.0; d = abs(u_of(curve_pt(sv)) - u)
        if d < best: best, bs = d, sv
    return SW0 + (SW1 - SW0) * bs / CL


# ---- lát layer pc7..pc1 hiện + clipping đổi polygon đúng lúc mỗi nhát chạm; phần dưa còn lại (cuc_left) nhỏ dần
clip_seq = [(0, None)]
for j in range(CUTS):
    f = CUT_F0 + CUT_P * j
    clip_seq.append((f, "clip%d" % j))
    k = 7 - j
    hide = max(SW0 + 0.3, t_knife_at(u_of(local2world(*img2local(*P["pieces"][str(k)]["centroid"])))))   # lát bị thay bằng lát dàn khi lưỡi dao lướt qua nó
    attach("pc%d" % k, [(0, None), (f, "pc%d" % k), (min(hide, SW1), None)])
attach("cuc_clip", clip_seq)
hide_rem = max(SW0 + 0.3, t_knife_at(u_of(local2world(*img2local(*P["rem_centroid"])))))   # phần dưa còn lại biến mất khi dao (đã nằm TRÊN cùng) lướt qua nó
attach("cuc_left", [(0, "cuc_whole"), (hide_rem, None)])

# ---- draw order: lúc dao ngả xuống vệt, dao tụt xuống dưới dưa bên trái (nằm giữa hai lát); dựng lên thì về lại trên cùng
for j in range(CUTS):
    f = CUT_F0 + CUT_P * j
    DO.append({"time": T(f - 1), "offsets": [{"slot": "knife", "offset": KNIFE_UNDER}]})
    DO.append({"time": T(f + 3)})            # đã nhấc xong thì dao mới lên lại trên cùng

# ---- dao: vào từ phải, 7 nhát, lướt dàn lát, hold, hồi về đúng vị trí frame đầu
ar = math.radians(50.0); c0 = cut_pt(0); U0 = (c0[0] + BLADE_REACH * math.sin(ar) + 75, c0[1] - BLADE_REACH * math.cos(ar) - 110)     # chỗ dao đứng chờ (F0 / vào / hồi về)
OFFR = (300.0, -20.0)                    # dao vào từ ngoài mép phải thớt; cũng là chỗ dao đứng ở F0 và hồi về
kr = [(0, KNIFE_REST, None), (KNIFE_IN[0], KNIFE_REST, None), (KNIFE_IN[1], KNIFE_REST, "in")]
kt = [(0, U0[0] + OFFR[0], U0[1] + OFFR[1], None), (KNIFE_IN[0], U0[0] + OFFR[0], U0[1] + OFFR[1], "out"), (KNIFE_IN[1], U0[0], U0[1], "in")]
for j in range(CUTS):
    f = CUT_F0 + CUT_P * j
    dn, up = piv(j, True), piv(j, False)
    kr += [(f, KNIFE_DOWN, "out")]; kt += [(f, dn[0], dn[1], "out")]          # 3F bổ xuống (nhanh dần), 3F nhấc lên (chậm dần)
    if j < CUTS - 1:
        nx = piv(j + 1, True); kr += [(f + 3, KNIFE_LIFT, "in")]; kt += [(f + 3, nx[0] + LIFT_V[0], nx[1] + LIFT_V[1], "in")]   # lúc nhấc: dịch sang rãnh kế + chéo lên phải; hạ xuống dịch ngược lại
SWF = (0.25, 0.5, 0.75) if KNIFE_CURVE else ()    # điểm trung gian trên đường lướt (chỉ khi lướt theo đường cong)
ROT_FOLLOW = 0.3                         # dao xoay theo 30% độ dốc đường cong


def sw_rot(sv):
    return KNIFE_DOWN + (ROT_FOLLOW * (curve_tan(sv) - curve_tan(0.0)) if KNIFE_CURVE else 0.0)


kr += [(fl + 3, KNIFE_LIFT, "in"), (SW0, KNIFE_DOWN, None)]
kt += [(fl + 3, piv_at(MSW0)[0] + LIFT_V[0], piv_at(MSW0)[1] + LIFT_V[1], "in"), (SW0, *piv_at(MSW0), None)]
for fr in SWF:
    kr += [(SW0 + fr * (SW1 - SW0), sw_rot(fr * CL), None)]
    kt += [(SW0 + fr * (SW1 - SW0), *piv_at(sw_pt(fr * CL)), None)]
kr += [(SW1, sw_rot(CL), None), (SW1 + HOLD, sw_rot(CL), None), (RET, KNIFE_REST, None)]
kt += [(SW1, *piv_at(MSW1), None), (SW1 + HOLD, *piv_at(MSW1), None), (RET, U0[0] + OFFR[0], U0[1] + OFFR[1], None)]


def dedupe(lst):
    d = {}
    for k in sorted(lst, key=lambda k: k[0]): d[k[0]] = k
    return [d[f] for f in sorted(d)]


bone("knife", rotate=chan(dedupe(kr), ("value",)), translate=chan(dedupe(kt), ("x", "y")))

# ---- 5 lát: hiện sát nhau giữa dưa + bật ra dàn dọc trục dưa đúng lúc lưỡi dao lướt tới; hàng lát CONG NHẸ (giữa võng xuống SAG), nằm lại trên thớt
NRM = (-AX[1], AX[0])                    # pháp tuyến trục dưa (hướng lên)
for i in range(NS):
    nm = "slice%d" % (i + 1); k = i - (NS - 1) / 2.0; kk = k / ((NS - 1) / 2.0)        # kk: -1..1
    cpos = (CUC_POS[0] + AX[0] * COMPACT * k, CUC_POS[1] + AX[1] * COMPACT * k)           # lúc mới tách: sát nhau
    sag = -SAG * (1.0 - kk * kk)                                                           # giữa võng xuống, hai đầu nằm trên đường thẳng
    fpos = (CUC_POS[0] + AX[0] * SPREAD * k + NRM[0] * sag, CUC_POS[1] + AX[1] * SPREAD * k + NRM[1] * sag)
    opos = (fpos[0] + (fpos[0] - cpos[0]) * 0.12, fpos[1] + (fpos[1] - cpos[1]) * 0.12)
    frot = kk * 7.0                                                                        # trái nghiêng xuống, phải ngóc lên theo độ cong
    ti = max(t_knife_at(k * COMPACT - 10), SW0 + 0.5)
    bone(nm,
         translate=chan([(ti, *cpos, "out"), (ti + 2, *opos, "io"), (ti + 4, *fpos)], ("x", "y")),
         scale=chan([(ti, 0.78, 0.78, "out"), (ti + 2, SLICE_FLAT * 1.08, SLICE_FLAT * 1.08, "io"), (ti + 4, SLICE_FLAT, SLICE_FLAT)], ("x", "y")),
         rotate=chan([(ti, 0.0, "out"), (ti + 2, frot * 1.5, "io"), (ti + 4, frot)], ("value",)))
    attach(nm, [(0, None), (ti, "slice%d" % (i % 3 + 1))])

ANIM = {"bones": {}, "slots": SA, "drawOrder": DO}


def to_relative(ch_bones):
    """Spine key là TƯƠNG ĐỐI với setup: key viết theo toạ độ tuyệt đối ở trên -> trừ (dời / xoay) hoặc chia (scale) giá trị setup.
    Riêng `cuc`: xoay + scale đã viết dạng tương đối (cộng thêm / nhân thêm), chỉ đổi dời."""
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
print("Đã ghi", OUT, "|", len(bones), "xương,", len(slots), "slot | anim cut %d F = %.2f s | dao tụt %d slot khi chém" % (N, N / FPS, -KNIFE_UNDER))
