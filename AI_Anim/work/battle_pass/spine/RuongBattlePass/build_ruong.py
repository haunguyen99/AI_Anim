"""Dựng rig Spine cho rương battle pass (Ruong_battle_pass_anim_new2.psd, canvas 1092x1024, bản v2 2026-11-30). Ảnh: images/ (extract_layers.py).
Chạy: .venv/Scripts/python.exe -I work/battle_pass/spine/RuongBattlePass/build_ruong.py [out.json]
Toạ độ canvas PSD (y xuống) -> Spine (gốc root = giữa đáy chân rương, y lên). Giữ anim đã có trong file khi dựng lại.
CẢNH BÁO: từ lần dựng thứ hai KHÔNG chạy đè khi người dùng đã sửa lưới / weight trên Spine Live (đọc `spine_live_cmd.py history`
trước; script từ chối nếu file đã có và không đặt RUONG_REBUILD=1). Bản v1 (PSD cũ, có clipping + vòng ring) ở `_v1/`.

PSD = bảng tham chiếu 3 trạng thái cửa xếp chồng -> mỗi trạng thái cửa là một nhóm slot riêng (đổi bằng attachment), setup = cửa đóng + núm.
Mỗi đồng xu / chồng xu MỘT XƯƠNG riêng (16 xương, theo hình minh hoạ người dùng: mỗi vạch đen = một xương nằm ngang giữa đồng xu; chồng 5 / chồng 4 xu ở
phía sau là một layer nên một xương, đặt ở đồng trên cùng như hình). Xương ngang góc 0, mọi xương xu xoay quanh tâm đồng xu.
  root > chest (thân rương: squash / nghiêng cả rương + xu trong rương + 3 cửa)
           > coin_stack5 / coin_stack4 / coin_col1..4 / coin_tilt / coin_mid1..3     (xu trong rương, nằm DƯỚI chest_front nên "ở trong" rương)
           > door_c (cửa đóng, bản lề trái) > door_c_tip (mép tự do) ; door_c > dial_c (NÚM, inherit noScale: scale cửa không làm núm phình / dẹt)
           > door_h (cửa mở vừa, bản lề trái) > door_h_tip > bolt_h1..3 ; door_h > knob_h (NÚM LỒI, noScale)
           > door_o (cửa mở hẳn, bản lề PHẢI, xương hướng sang trái) > door_o_tip > bolt_o1..3
  root > coin_bl1 / coin_bl2 / coin_fr1..3 / coin_ftilt   (xu ngoài, đứng yên theo đất khi rương squash)
Cửa = lưới 2 xương bản lề -> mép tự do (smoothstep dọc ngang cửa): scaleX bản lề giả "quay cánh cửa", xoay tip = cửa rung.
noScale: con vẫn đi theo vị trí + góc của cha (vị trí scale theo cha) nhưng KHÔNG nhận scale của cha.
"""
import json, math, os, sys
import numpy as np, cv2
from PIL import Image
from scipy.spatial import Delaunay

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
FPS = 30
OX, OY = 595, 906           # canvas (px, py) -> spine (px - OX, OY - py): gốc = giữa đáy chân rương (thân alpha x 225-966, y tới 907)
LJ = json.load(open(os.path.join(HERE, "layers.json"), encoding="utf8"))
LAY = LJ["layers"]


def S(px, py): return (px - OX, OY - py)


def ctr(name):
    x0, y0, x1, y1 = LAY[name]["bbox"]; return ((x0 + x1) / 2.0, (y0 + y1) / 2.0)


# ---------------------------------------------------------------- xương
BONES, BW = [], {}
COV = {}      # tên mesh -> tỉ lệ pixel đục được lưới phủ


def bone(name, parent, cx, cy, ang=0.0, length=40, to=None, **kw):
    """vị trí canvas (cx, cy); góc THẾ GIỚI `ang` (độ, 0 = +x, ngược chiều kim đồng hồ, 90 = lên) hoặc `to` = điểm canvas bone chỉ tới"""
    wx, wy = S(cx, cy)
    if to is not None:
        tx, ty = S(*to); ang = math.degrees(math.atan2(ty - wy, tx - wx)); length = math.hypot(tx - wx, ty - wy)
    if parent is None:
        x, y, rot = wx, wy, ang
    else:
        pwx, pwy, pa = BW[parent]
        dx, dy = wx - pwx, wy - pwy; c, s = math.cos(math.radians(pa)), math.sin(math.radians(pa))
        x, y, rot = dx * c + dy * s, -dx * s + dy * c, ang - pa
    BW[name] = (wx, wy, ang)
    b = {"name": name, "length": round(length, 2), "x": round(x, 3), "y": round(y, 3), "rotation": round(rot, 3)}
    if parent: b["parent"] = parent
    b.update(kw); BONES.append(b)


def to_local(name, wx, wy):
    bx, by, a = BW[name]; dx, dy = wx - bx, wy - by
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return dx * c + dy * s, -dx * s + dy * c


INNER = ["coin_stack5", "coin_stack4", "coin_col1", "coin_col2", "coin_col3", "coin_col4", "coin_tilt", "coin_mid1", "coin_mid2", "coin_mid3"]   # trong rương: cha chest
OUTER = ["coin_bl1", "coin_bl2", "coin_fr1", "coin_fr2", "coin_fr3", "coin_ftilt"]                                                              # ngoài: cha root
HINGE_C = (257, 519)       # cửa đóng: mép trái ảnh x 257, phải 663, giữa dọc 273-765
HINGE_H = (253, 496.5)     # cửa mở vừa: x 253-480, dọc 272-721
HINGE_O = (280, 502.5)     # cửa mở hẳn: bản lề bên PHẢI (x ~280), mép tự do bên trái (x 37), dọc 270-735


def coin_pivot(name):
    """tâm đồng xu; chồng xu (layer cao 335 / 282 = nhiều đồng) lấy tâm ĐỒNG TRÊN CÙNG như vạch đen trên hình minh hoạ"""
    x, y = ctr(name)
    if name in ("coin_stack5", "coin_stack4"): y = LAY[name]["bbox"][1] + 62
    return x, y


def build():
    BONES.clear(); BW.clear()
    bone("root", None, OX, OY, 0, 20)
    bone("chest", "root", OX, OY, 0, 300)
    for n in INNER: bone(n, "chest", *coin_pivot(n), 0, 70)
    bone("door_c", "chest", *HINGE_C, 0, 203)
    bone("door_c_tip", "door_c", 460, HINGE_C[1], 0, 203)
    bone("dial_c", "door_c", *LAY["dial_c"]["center"], 0, 70, inherit="noScale")
    bone("door_h", "chest", *HINGE_H, 0, 113)
    bone("door_h_tip", "door_h", 366, HINGE_H[1], 0, 113)
    bone("knob_h", "door_h", *ctr("knob_h"), 0, 80, inherit="noScale")
    for i in (1, 2, 3): bone(f"bolt_h{i}", "door_h_tip", *ctr(f"bolt_h{i}"), 0, 40)
    bone("door_o", "chest", *HINGE_O, 180, 121)
    bone("door_o_tip", "door_o", 159, HINGE_O[1], 180, 121)
    for i in (1, 2, 3): bone(f"bolt_o{i}", "door_o_tip", *ctr(f"bolt_o{i}"), 0, 40)
    for n in OUTER: bone(n, "root", *ctr(n), 0, 70)


# ---------------------------------------------------------------- lưới
def ss(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def mesh_points(mask, eps=1.5, max_edge=40, step=80, extra=()):
    m = cv2.dilate(mask.astype(np.uint8), np.ones((5, 5), np.uint8))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)
    ap = cv2.approxPolyDP(c, eps, True)[:, 0, :].astype(float)
    hull = []
    for i in range(len(ap)):
        a, b = ap[i], ap[(i + 1) % len(ap)]
        n = max(1, int(math.ceil(np.linalg.norm(b - a) / max_edge)))
        for k in range(n): hull.append(a + (b - a) * k / n)
    hull = np.array(hull)
    inner = cv2.erode(mask.astype(np.uint8), np.ones((15, 15), np.uint8))
    ys, xs = np.mgrid[0:mask.shape[0]:step, 0:mask.shape[1]:step]
    pts = [(x + (y // step % 2) * step / 2, y) for y, x in zip(ys.ravel(), xs.ravel())]
    pts += [tuple(p) for p in extra]
    pts = [p for p in pts if 0 <= p[0] < mask.shape[1] and 0 <= p[1] < mask.shape[0] and inner[int(p[1]), int(p[0])]]
    return hull, np.array(pts, float).reshape(-1, 2), cv2.dilate(m, np.ones((9, 9), np.uint8))


def tri_filter(allp, m):
    tri = Delaunay(allp).simplices; keep = []
    h, w = m.shape
    def inside(p): return 0 <= int(p[0]) < w and 0 <= int(p[1]) < h and m[int(p[1]), int(p[0])] > 0
    for t in tri:
        a, b, c = allp[t]
        if all(inside(q) for q in ((a + b + c) / 3, (a + b) / 2, (b + c) / 2, (a + c) / 2)): keep.append([int(i) for i in t])
    return keep


def make_mesh(name, weight_fn, **kw):
    img = np.array(Image.open(os.path.join(HERE, "images", name + ".png")))
    h, w = img.shape[:2]; px0, py0 = LAY[name]["bbox"][:2]
    mask = img[..., 3] > 8
    hull, inner, m = mesh_points(mask, **kw)
    allp = np.vstack([hull, inner]) if len(inner) else hull
    tris = tri_filter(allp, m)
    used = sorted(set(i for t in tris for i in t))
    remap = {o: n for n, o in enumerate([i for i in range(len(hull)) if i in used] + [i for i in used if i >= len(hull)])}
    order = sorted(remap, key=lambda o: remap[o]); allp = allp[order]
    nh = sum(1 for o in order if o < len(hull)); tris = [[remap[i] for i in t] for t in tris]
    cov_m = np.zeros(mask.shape, np.uint8)       # kiểm phủ: phần ảnh đục (alpha > 8) nằm trong tam giác lưới
    for t in tris: cv2.fillPoly(cov_m, [np.round(allp[t]).astype(np.int32)], 1)
    COV[name] = float((cov_m.astype(bool) & mask).sum() / max(1, mask.sum()))
    uvs, verts = [], []
    wsum = {}
    for (x, y) in allp:
        uvs += [round(x / w, 5), round(y / h, 5)]
        cx, cy = px0 + x, py0 + y
        wx, wy = S(cx, cy)
        ws = weight_fn(cx, cy)
        tot = sum(v for _, v in ws); ws = [(b, v / tot) for b, v in ws if v / tot > 0.01]
        tot = sum(v for _, v in ws); ws = [(b, v / tot) for b, v in ws]
        verts.append(len(ws))
        for b, v in ws:
            lx, ly = to_local(b, wx, wy)
            verts += [BIDX[b], round(lx, 3), round(ly, 3), round(v, 4)]
            wsum[b] = wsum.get(b, 0) + v
    edges = []
    for i in range(nh): edges += [i * 2, ((i + 1) % nh) * 2]
    return {"type": "mesh", "uvs": uvs, "triangles": [i for t in tris for i in t], "vertices": verts, "hull": nh,
            "edges": edges, "width": w, "height": h}, len(allp), len(tris), wsum


# ---------------------------------------------------------------- weight (cx, cy = canvas PSD)
def one(b): return lambda cx, cy: [(b, 1.0)]


def hinge_tip(xh, xf, bh, bt):
    """cánh cửa: bản lề (100% ở mép bản lề) -> mép tự do (100% ở mép tự do), smoothstep theo trục ngang; xf < xh cũng được"""
    def f(cx, cy):
        t = ss((cx - xh) / (xf - xh)); return [(bh, 1 - t + 1e-6), (bt, t + 1e-6)]
    return f


def with_local(local, base):
    """local = [(bone, w)] tổng <= 1, phần còn lại chia theo base(cx, cy)"""
    def f(cx, cy):
        loc = [(b, w(cx, cy)) for b, w in local]; t = sum(w for _, w in loc)
        if t > 1: loc = [(b, w / t) for b, w in loc]; t = 1.0
        return [(b, w) for b, w in loc if w > 0] + [(b, w * (1 - t)) for b, w in base(cx, cy)]
    return f


def disc(center, r_full, r_zero):
    return lambda cx, cy: 1 - ss((math.hypot(cx - center[0], cy - center[1]) - r_full) / (r_zero - r_full))


def one(b): return lambda cx, cy: [(b, 1.0)]


def hinge_tip(xh, xf, bh, bt):
    """cánh cửa: bản lề (100% ở mép bản lề) -> mép tự do (100% ở mép tự do), smoothstep theo trục ngang; xf < xh cũng được"""
    def f(cx, cy):
        t = ss((cx - xh) / (xf - xh)); return [(bh, 1 - t + 1e-6), (bt, t + 1e-6)]
    return f


# slot (thứ tự vẽ = thứ tự layer PSD, dưới -> trên) -> (xương của slot, hàm weight, tham số lưới)
SLOTS = [
    ("chest_body", "chest", one("chest"), dict(max_edge=110, step=150)),
    *[(n, n, one(n), dict(max_edge=60, step=85)) for n in ["coin_stack5", "coin_stack4", "coin_col1", "coin_col2", "coin_col3", "coin_col4", "coin_tilt",
                                                            "coin_mid1", "coin_mid2", "coin_mid3", "coin_bl1"]],
    ("chest_front", "chest", one("chest"), dict(max_edge=90, step=140)),
    ("door_c", "door_c", hinge_tip(HINGE_C[0], 663, "door_c", "door_c_tip"), dict(max_edge=70, step=90)),
    ("dial_c", "dial_c", one("dial_c"), dict(max_edge=45, step=60)),
    ("door_o", "door_o", hinge_tip(HINGE_O[0], 37, "door_o", "door_o_tip"), dict(max_edge=60, step=70)),
    *[(f"bolt_o{i}", f"bolt_o{i}", one(f"bolt_o{i}"), dict(max_edge=30, step=45)) for i in (1, 2, 3)],
    ("door_h", "door_h", hinge_tip(HINGE_H[0], 480, "door_h", "door_h_tip"), dict(max_edge=45, step=65)),
    ("knob_h", "knob_h", one("knob_h"), dict(max_edge=50, step=70)),
    *[(f"bolt_h{i}", f"bolt_h{i}", one(f"bolt_h{i}"), dict(max_edge=30, step=45)) for i in (1, 2, 3)],
    *[(n, n, one(n), dict(max_edge=60, step=85)) for n in ["coin_bl2", "coin_fr3", "coin_fr2", "coin_fr1", "coin_ftilt"]],
]
# setup pose = cửa đóng (+ núm): hai trạng thái cửa còn lại ẩn (đổi bằng attachment, xem rig_demo; tab Setup của Spine Live hiện đủ)
HIDDEN = {"door_o", "bolt_o1", "bolt_o2", "bolt_o3", "door_h", "knob_h", "bolt_h1", "bolt_h2", "bolt_h3"}


def build_all():
    build()
    global BIDX
    BIDX = {b["name"]: i for i, b in enumerate(BONES)}
    skin, info, slots = {}, {}, []
    for nm, sb, fn, kw in SLOTS:
        att, nv, nt, ws = make_mesh(nm, fn, **kw); skin[nm] = {nm: att}; info[nm] = (nv, nt, ws)
        s = {"name": nm, "bone": sb}
        if nm not in HIDDEN: s["attachment"] = nm
        slots.append(s)
    sk = {"skeleton": {"spine": "4.2.43", "fps": FPS, "images": "./images/"}, "bones": BONES, "slots": slots,
          "skins": [{"name": "default", "attachments": skin}], "animations": {}}
    return sk, info


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "ruong.json")
    prev = json.load(open(out, encoding="utf8")) if os.path.exists(out) else None
    if prev and not os.environ.get("RUONG_REBUILD"):
        sys.exit("File %s đã có: người dùng có thể đã sửa lưới / weight. Đọc spine_live_cmd.py history rồi mới đặt RUONG_REBUILD=1." % out)
    sk, info = build_all()
    if prev and prev.get("animations"): sk["animations"] = prev["animations"]      # giữ anim đã có (rig_demo sẽ được build_demo.py dựng lại)
    if not os.environ.get("ANIM_KIT_DRY"):
        try:
            import spine_live_cmd
            spine_live_cmd.claude_backup(out, "Claude dựng rig RuongBattlePass v2 (PSD mới)")
        except Exception as e:
            print("(không ghi được backup Spine Live:", e, ")")
    json.dump(sk, open(out, "w", encoding="utf8"), indent=1, ensure_ascii=False)
    low = {k: round(v, 4) for k, v in COV.items() if v < 0.99}
    print("Phủ lưới (pixel đục nằm trong tam giác): min %.4f | mesh < 99%%: %s" % (min(COV.values()), low or "không có"))
    print("Đã ghi", out, "|", len(sk["bones"]), "xương,", len(sk["slots"]), "slot")
    for k, (nv, nt, ws) in info.items():
        print(f"  {k:12s} {nv:3d} đỉnh / {nt:3d} tam giác | weight:", {b: round(v, 1) for b, v in sorted(ws.items(), key=lambda t: -t[1])})
