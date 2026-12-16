"""Lõi dựng rig Spine 4.2 từ images/*.png + layers.json. cfg: OX, OY, SKEL=(x,y,w,h), make(h) -> (BONES, LAYERS).
BONES = [(tên, cha, đầu(x,y nguồn), đuôi)], LAYERS = {layer: (xương chính, 'mesh'|'region', hàm weight)}.
Toạ độ nguồn = điểm ảnh gốc (y xuống); Spine world = (x - OX, OY - y)."""
import json, math, os, sys, types
import numpy as np, cv2
from PIL import Image
from scipy.spatial import Delaunay


def build(cfg, here, out):
    LJ = json.load(open(os.path.join(here, "layers.json"))); DRAW, LAY = LJ["draw"], LJ["layers"]
    OX, OY = cfg.OX, cfg.OY
    W = lambda p: (p[0] - OX, OY - p[1])
    h = types.SimpleNamespace(); BD = {}
    def face(n, parent, p): return (n, parent, p, (p[0] + 6, p[1]))
    h.face = face
    wangle = lambda n: math.degrees(math.atan2(-(BD[n][3][1] - BD[n][2][1]), BD[n][3][0] - BD[n][2][0]))
    wlen = lambda n: math.hypot(BD[n][3][0] - BD[n][2][0], BD[n][3][1] - BD[n][2][1])
    def to_bone(n, p):
        hx, hy = W(BD[n][2]); px, py = W(p); a = math.radians(wangle(n)); dx, dy = px - hx, py - hy
        return (dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a))
    def ss(a, b, x):
        t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
    def chain(b0, b1, r):
        def f(p):
            J = BD[b0][3]; d0 = np.array(BD[b0][3]) - np.array(BD[b0][2]); d1 = np.array(BD[b1][3]) - np.array(BD[b1][2])
            u = d0 / np.linalg.norm(d0) + d1 / np.linalg.norm(d1); u /= np.linalg.norm(u)
            w1 = ss(-r, r, float(np.dot(np.array(p) - np.array(J), u))); return {b0: 1 - w1, b1: w1}
        return f
    def chainN(bs, r):
        """chuỗi 3+ xương nối tiếp: mỗi khớp một mặt phẳng phân giác"""
        def f(p):
            planes = []
            for a, b in zip(bs[:-1], bs[1:]):
                J = np.array(BD[a][3]); d0 = np.array(BD[a][3]) - np.array(BD[a][2]); d1 = np.array(BD[b][3]) - np.array(BD[b][2])
                u = d0 / np.linalg.norm(d0) + d1 / np.linalg.norm(d1); planes.append((J, u / np.linalg.norm(u)))
            t = [ss(-r, r, float(np.dot(np.array(p) - J, u))) for J, u in planes]
            w = {}; rest = 1.0
            for i, b in enumerate(bs[:-1]):
                w[b] = rest * (1 - t[i]); rest *= t[i]
            w[bs[-1]] = rest; return w
        return f
    def vband(top, bot, bt, bb):
        """hai xương theo độ cao y: trên = bt, dưới = bb (ss từ bot -> top)"""
        return lambda p: {bb: 1 - (1 - ss(top, bot, p[1])), bt: 1 - ss(top, bot, p[1])} if False else {bt: ss(bot, top, p[1]), bb: 1 - ss(bot, top, p[1])}
    h.chain, h.chainN, h.vband, h.ss = chain, chainN, vband, ss
    BONES, LAYERS = cfg.make(h)
    BI = {b[0]: i for i, b in enumerate(BONES)}; BD.update({b[0]: b for b in BONES})

    def bone_json():
        out = []
        for n, par, hd, tl in BONES:
            b = {"name": n}
            if par is None: b.update(x=round(W(hd)[0], 3), y=round(W(hd)[1], 3), rotation=round(wangle(n), 3), length=round(wlen(n), 3))
            else:
                x, y = to_bone(par, hd); b.update(parent=par, x=round(x, 3), y=round(y, 3), rotation=round(wangle(n) - wangle(par), 3), length=round(wlen(n), 3))
            out.append(b)
        return out
    def build_mesh(name, wfun, step=11.0, edge_max=14.0):
        im = np.array(Image.open(os.path.join(here, "images", name + ".png"))); a = im[..., 3]; hh, ww = a.shape
        m = np.pad((a > 40).astype(np.uint8), 3); m = cv2.dilate(m, np.ones((5, 5), np.uint8))
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea)
        ap = cv2.approxPolyDP(c, 0.6, True)[:, 0, :].astype(float) - 3
        hull = []
        for i in range(len(ap)):
            p, q = ap[i], ap[(i + 1) % len(ap)]; n = max(1, int(math.ceil(np.linalg.norm(q - p) / edge_max)))
            for k in range(n): hull.append(p + (q - p) * k / n)
        hull = np.array(hull); pts = hull.tolist()
        dist = cv2.distanceTransform((np.pad(a, 3) > 40).astype(np.uint8), cv2.DIST_L2, 3)[3:-3, 3:-3]
        for yy in np.arange(step / 2, hh, step):
            for xx in np.arange(step / 2, ww, step):
                if dist[int(yy), int(xx)] > 4.5: pts.append([xx, yy])
        pts = np.array(pts); tri = Delaunay(pts)
        poly32 = ap.astype(np.float32).reshape(-1, 1, 2)
        inside = lambda q: cv2.pointPolygonTest(poly32, (float(q[0]), float(q[1])), True) >= -3.0
        T = []
        for s in tri.simplices:
            P = pts[s]
            if inside(P.mean(0)) and all(inside((P[i] + P[(i + 1) % 3]) / 2) for i in range(3)): T += [int(s[0]), int(s[1]), int(s[2])]
        Ly = LAY[name]; ox, oy = Ly["x"], Ly["y"]; verts = []; nh = len(hull)
        for (x, y) in pts:
            sp = (ox + x, oy + y); wts = wfun(sp)
            wts = {k: v for k, v in sorted(wts.items(), key=lambda kv: -kv[1])[:4] if v > 0.01}
            s_ = sum(wts.values()); row = [len(wts)]
            for k, v in wts.items():
                bx, by = to_bone(k, sp); row += [BI[k], round(bx, 3), round(by, 3), round(v / s_, 4)]
            verts += row
        uvs = []
        for (x, y) in pts: uvs += [round(x / ww, 5), round(y / hh, 5)]
        edges = []
        for i in range(nh): edges += [i * 2, ((i + 1) % nh) * 2]
        return {"type": "mesh", "path": name, "uvs": uvs, "triangles": T, "vertices": verts, "hull": nh, "edges": edges, "width": ww, "height": hh}, len(pts), len(T) // 3
    def region(name, bone):
        Ly = LAY[name]; cx, cy = Ly["x"] + Ly["w"] / 2, Ly["y"] + Ly["h"] / 2; x, y = to_bone(bone, (cx, cy))
        return {"type": "region", "path": name, "x": round(x, 3), "y": round(y, 3), "rotation": round(-wangle(bone), 3), "width": Ly["w"], "height": Ly["h"]}
    slots, atts = [], {}
    for name in DRAW:
        bone, kind, wf = LAYERS[name]; slots.append({"name": name, "bone": bone, "attachment": name})
        if kind == "mesh": att, nv, nt = build_mesh(name, wf); print("%-10s mesh %3d đỉnh %3d tam giác" % (name, nv, nt))
        else: att = region(name, bone); print("%-10s region" % name)
        atts[name] = {name: att}
    sx, sy, sw, sh = cfg.SKEL
    sk = {"skeleton": {"hash": "", "spine": "4.2.43", "x": sx, "y": sy, "width": sw, "height": sh, "images": "./images/", "audio": ""},
          "bones": bone_json(), "slots": slots, "skins": [{"name": "default", "attachments": atts}], "animations": {}}
    json.dump(sk, open(out, "w"), ensure_ascii=False, indent=1)
