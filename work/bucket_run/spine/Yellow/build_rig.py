"""Dựng rig Spine 4.2 cho nhân vật vàng (xô chạy) từ images/*.png + layers.json (do split_yellow.py ra).
Toạ độ nguồn = điểm ảnh gốc (y xuống); Spine world = (x - OX, OY - y). Chạy:  ~/venvs/anim/bin/python -I build_rig.py
Xương: root > hip > body (> grain, mắt / miệng / ria..., tay sau, tay trước), hip > đùi / bàn chân trước + sau."""
import json, math, os, sys
import numpy as np, cv2
from PIL import Image
from scipy.spatial import Delaunay
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "tools"))
OX, OY = 400.0, 206.0
LJ = json.load(open(os.path.join(HERE, "layers.json")))
DRAW, LAY = LJ["draw"], LJ["layers"]
W = lambda p: (p[0] - OX, OY - p[1])

# ---------------------------------------------------------------- xương: (tên, cha, đầu, đuôi) toạ độ nguồn
def face(n, parent, p): return (n, parent, p, (p[0] + 6, p[1]))
BONES = [
    ("root", None, (400, 206), (400, 196)),
    ("hip", "root", (392, 146), (392, 126)),
    ("body", "hip", (392, 126), (392, 42)),
    ("grain", "body", (392, 40), (392, 10)),
    face("eye", "body", (435, 77)), face("pupil", "eye", (443, 78)), face("brow", "body", (433, 54)),
    face("mustache", "body", (436, 100)), face("nose", "body", (452, 91)), face("mouth", "body", (439, 119)),
    ("upper_B", "body", (354, 94), (310, 110)), ("forearm_B", "upper_B", (310, 110), (327, 123)),
    ("arm_F", "body", (426, 125), (468, 121)), ("hand_F", "arm_F", (468, 121), (482, 111)),
    ("thigh_F", "hip", (409, 128), (424, 184)), ("foot_F", "thigh_F", (424, 184), (462, 172)),
    ("thigh_B", "hip", (372, 134), (340, 166)), ("foot_B", "thigh_B", (340, 166), (314, 182)),
]
BI = {b[0]: i for i, b in enumerate(BONES)}
BD = {b[0]: b for b in BONES}
def wangle(n):
    _, _, h, t = BD[n]; return math.degrees(math.atan2(-(t[1] - h[1]), t[0] - h[0]))
def wlen(n):
    _, _, h, t = BD[n]; return math.hypot(t[0] - h[0], t[1] - h[1])
def to_bone(n, p):
    """điểm nguồn -> toạ độ trong hệ xương n (ở setup)"""
    hx, hy = W(BD[n][2]); px, py = W(p); a = math.radians(wangle(n)); dx, dy = px - hx, py - hy
    return (dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a))
def bone_json():
    out = []
    for n, par, h, t in BONES:
        b = {"name": n}
        if par is None:
            b.update(x=round(W(h)[0], 3), y=round(W(h)[1], 3), rotation=round(wangle(n), 3), length=round(wlen(n), 3))
        else:
            x, y = to_bone(par, h)                      # đầu xương con trong hệ xương cha
            b.update(parent=par, x=round(x, 3), y=round(y, 3), rotation=round(wangle(n) - wangle(par), 3), length=round(wlen(n), 3))
        out.append(b)
    return out

# ---------------------------------------------------------------- weight
def ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def chain(b0, b1, r):
    """hai xương nối tiếp: chia weight bằng mặt phẳng vuông góc phân giác tại khớp (đuôi b0), nửa rộng r px"""
    J = BD[b0][3]
    d0 = np.array(BD[b0][3]) - np.array(BD[b0][2]); d1 = np.array(BD[b1][3]) - np.array(BD[b1][2])
    u = d0 / np.linalg.norm(d0) + d1 / np.linalg.norm(d1); u /= np.linalg.norm(u)
    def f(p):
        w1 = ss(-r, r, float(np.dot(np.array(p) - np.array(J), u))); return {b0: 1 - w1, b1: w1}
    return f
def body_w(p):
    w_body = ss(110.0, 146.0, p[1]); w_body = 1 - w_body; return {"hip": 1 - w_body, "body": w_body}
LAYERS = {   # tên layer -> (xương chính, loại, hàm weight)
    "leg_B": ("thigh_B", "mesh", chain("thigh_B", "foot_B", 7)), "shoe_B": ("foot_B", "mesh", chain("thigh_B", "foot_B", 3)),
    "leg_F": ("thigh_F", "mesh", chain("thigh_F", "foot_F", 7)), "shoe_F": ("foot_F", "mesh", chain("thigh_F", "foot_F", 3)),
    "forearm_F": ("arm_F", "mesh", chain("arm_F", "hand_F", 5)), "fist_F": ("hand_F", "mesh", chain("arm_F", "hand_F", 3)),
    "body": ("body", "mesh", body_w),
    "forearm_B": ("forearm_B", "mesh", chain("upper_B", "forearm_B", 9)), "arm_B": ("upper_B", "mesh", chain("upper_B", "forearm_B", 9)),
    "grain": ("grain", "region", None), "eye": ("eye", "region", None), "pupil": ("pupil", "region", None), "mouth": ("mouth", "region", None),
    "mustache": ("mustache", "region", None), "nose": ("nose", "region", None), "brow": ("brow", "region", None),
}

# ---------------------------------------------------------------- lưới
def build_mesh(name, wfun, step=11.0, edge_max=14.0):
    im = np.array(Image.open(os.path.join(HERE, "images", name + ".png"))); a = im[..., 3]; h, w = a.shape
    m = np.pad((a > 40).astype(np.uint8), 3); m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)
    ap = cv2.approxPolyDP(c, 0.6, True)[:, 0, :].astype(float) - 3           # về toạ độ ảnh
    hull = []
    for i in range(len(ap)):
        p, q = ap[i], ap[(i + 1) % len(ap)]; n = max(1, int(math.ceil(np.linalg.norm(q - p) / edge_max)))
        for k in range(n): hull.append(p + (q - p) * k / n)
    hull = np.array(hull)
    pts = hull.tolist()
    dist = cv2.distanceTransform((np.pad(a, 3) > 40).astype(np.uint8), cv2.DIST_L2, 3)[3:-3, 3:-3]
    for yy in np.arange(step / 2, h, step):
        for xx in np.arange(step / 2, w, step):
            if dist[int(yy), int(xx)] > 4.5: pts.append([xx, yy])
    pts = np.array(pts); tri = Delaunay(pts)
    inside = lambda q: cv2.pointPolygonTest(ap.astype(np.float32).reshape(-1, 1, 2), (float(q[0]), float(q[1])), True) >= -3.0
    T = []
    for s in tri.simplices:
        P = pts[s]; ok = inside(P.mean(0)) and all(inside((P[i] + P[(i + 1) % 3]) / 2) for i in range(3))
        if ok: T += [int(s[0]), int(s[1]), int(s[2])]
    L = LAY[name]; ox, oy = L["x"], L["y"]
    verts = []; nh = len(hull)
    for (x, y) in pts:
        src_p = (ox + x, oy + y); wts = wfun(src_p)
        wts = {k: v for k, v in sorted(wts.items(), key=lambda kv: -kv[1])[:4] if v > 0.01}
        s = sum(wts.values()); row = [len(wts)]
        for k, v in wts.items():
            bx, by = to_bone(k, src_p); row += [BI[k], round(bx, 3), round(by, 3), round(v / s, 4)]
        verts += row
    uvs = []
    for (x, y) in pts: uvs += [round(x / w, 5), round(y / h, 5)]
    edges = []
    for i in range(nh): edges += [i * 2, ((i + 1) % nh) * 2]
    return {"type": "mesh", "path": name, "uvs": uvs, "triangles": T, "vertices": verts, "hull": nh, "edges": edges, "width": w, "height": h}, len(pts), len(T) // 3

def region(name, bone):
    L = LAY[name]; cx, cy = L["x"] + L["w"] / 2, L["y"] + L["h"] / 2
    x, y = to_bone(bone, (cx, cy))
    return {"type": "region", "path": name, "x": round(x, 3), "y": round(y, 3), "rotation": round(-wangle(bone), 3), "width": L["w"], "height": L["h"]}

def build(out):
    slots, atts = [], {}
    for name in DRAW:
        bone, kind, wf = LAYERS[name]
        slots.append({"name": name, "bone": bone, "attachment": name})
        if kind == "mesh":
            att, nv, nt = build_mesh(name, wf); print("%-10s mesh %3d đỉnh %3d tam giác" % (name, nv, nt))
        else:
            att = region(name, bone); print("%-10s region" % name)
        atts[name] = {name: att}
    sk = {"skeleton": {"hash": "", "spine": "4.2.43", "x": -110, "y": -5, "width": 230, "height": 215, "images": "./images/", "audio": ""},
          "bones": bone_json(), "slots": slots, "skins": [{"name": "default", "attachments": atts}], "animations": {}}
    json.dump(sk, open(out, "w"), ensure_ascii=False, indent=1)
if __name__ == "__main__":
    out = os.path.join(HERE, "Yellow.json")
    if os.path.exists(out) and not os.environ.get("REBUILD"):
        sys.exit("Yellow.json đã có (có thể người dùng đã sửa trên Spine Live): đặt REBUILD=1 để dựng lại")
    build(out)
