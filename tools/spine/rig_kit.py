"""Dựng skeleton Spine 4.2 từ thư mục layer (PNG + layers.json của Asset Split) và một bảng khai báo ngắn. Rút từ ca người đứng
cầm kiếm + khiên 2026-12-23 (55 xương, 8 lưới, 2 IK chân; idle được duyệt lượt đầu). Mẫu: .claude/skills/spine2d/examples/stand_rig_cfg.py

Cấu hình (module Python), toạ độ = pixel concept, y xuống:
  PATH, LAYERS     file JSON ra; thư mục PNG + layers.json
  SIZE, ORIGIN     cỡ khung (W, H) = cỡ ảnh dùng trong rig; gốc skeleton (vd giữa hai chân trên mặt đất)
  BONES            [(tên, cha, gốc, ngọn | None, inherit | None)], cha trước con. ngọn None = xương không chiều dài, góc 0
  ANGLE            {xương: góc thế giới} cho xương không có ngọn (mặt: đầu + mắt + mày + miệng cùng góc dọc mặt)
  LENGTH           {xương không ngọn: độ dài hiển thị} (tuỳ chọn)
  BIND             {layer: xương} -> region cứng
  MESH             {layer: (hàm weight(p) -> {xương: w}, eps viền, cạnh viền tối đa, bước điểm trong, xương của slot)}
  SWAP             {slot: [layer ẩn dùng làm ảnh đổi]} (mắt nhắm)
  BLEND            {slot: "additive"} (tuỳ chọn; mặc định đọc "blend" trong layers.json)
  EXTRA            {layer: [điểm lưới đặt sẵn]} (tuỳ chọn, vd rails() dọc nan cánh)
  FATTEN           6 = nắn tam giác dẹt ở viền thẳng (nhiều layer dài, viền thẳng); bỏ trống thì giữ lưới như cũ
  IK               [(tên, xương 1, xương 2, xương đích)]; bendPositive tự tính để tư thế gốc không đổi
build(cfg): giữ anim đang có trong PATH, ghi bản Hoàn tác, in số đỉnh / px ngoài lưới / tổng weight.
Hàm weight: Rig.chain (dọc chuỗi), chains (vải nhiều dải), fan (cánh nhiều nan), field (cổ + đuôi, chuỗi cong), path (chân thú liền ảnh), geo (đuôi cong chữ S), mix, smoothstep. Dựng xong: chạy rig_demo.py rồi snap.
"""
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy.spatial import Delaunay

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def smoothstep(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def mix(ws, most=4):
    """[(hệ số, {xương: w})] -> tối đa `most` xương, tổng 1."""
    o = {}
    for k, w in ws:
        for n, v in w.items():
            o[n] = o.get(n, 0) + k * v
    o = dict(sorted(((n, v) for n, v in o.items() if v > .012), key=lambda t: -t[1])[:most])
    t = sum(o.values())
    return {n: v / t for n, v in o.items()}


def _along(L, names, s, blend):
    """weight tại độ dài cung s dọc chuỗi: names = [cha] + các đốt, L = độ dài các đốt."""
    v, at, o = [1.], 0, {}
    for i in range(len(L)):
        h = blend * min(L[i], L[i - 1] if i else L[i])
        v.append(smoothstep(at - (h if i else 0), at + h, s))
        at += L[i]
    for i, b in enumerate(names):
        o[b] = o.get(b, 0) + v[i] * (1 - (v[i + 1] if i + 1 < len(v) else 0))
    return o


def path(p, pts, bones, blend=.36):
    """weight dọc đường gấp khúc các KHỚP (pts nhiều hơn bones một điểm), không cần xương nối đầu đuôi hay cùng chiều:
    chân thú liền một ảnh với đốt bàn chân sau gắn ngược từ dưới lên."""
    p, P = np.array(p, float), [np.array(q, float) for q in pts]
    L = [float(np.linalg.norm(b - a)) for a, b in zip(P, P[1:])]
    best, acc = None, 0
    for a, b, l in zip(P, P[1:], L):
        t = min(1, max(0, float(np.dot(p - a, b - a)) / l ** 2))
        r = float(np.linalg.norm(p - a - (b - a) * t))
        if best is None or r < best[1]:
            best = (acc + t * l, r)
        acc += l
    v, at = [1.], 0
    for i in range(1, len(L)):
        at += L[i - 1]
        h = blend * min(L[i - 1], L[i])
        v.append(smoothstep(at - h, at + h, best[0]))
    v.append(0)
    o = {}
    for i, b in enumerate(bones):
        o[b] = o.get(b, 0) + v[i] - v[i + 1]
    return mix([(1, o)])


def geo(layers, layer, size, pts, bones, parent, blend=.45, q=4):
    """-> hàm weight chuỗi theo khoảng cách ĐI TRONG HÌNH (Dijkstra trong alpha): đuôi xù cong chữ S, tóc cuộn, nơi hai khúc nằm sát nhau."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    from scipy.spatial import cKDTree
    m = json.load(open(os.path.join(layers, "layers.json"), encoding="utf-8"))
    l = next(x for x in m["layers"] if x["name"] == layer)
    a = np.zeros((m["height"], m["width"]), np.uint8)
    a[l["y"]:l["y"] + l["h"], l["x"]:l["x"] + l["w"]] = np.asarray(Image.open(os.path.join(layers, l["file"])).convert("RGBA"))[..., 3]
    M = np.asarray(Image.fromarray(a).resize((size[0] // q, size[1] // q))) > 60
    h, w = M.shape
    M = M.copy()
    ids = np.arange(h * w).reshape(h, w)
    P, acc, src = [np.array(z, float) for z in pts], 0, {}
    for u, v in zip(P, P[1:]):
        n = max(1, int(np.linalg.norm(v - u) / 2))
        for i in range(n + 1):
            z = u + (v - u) * i / n
            y, x = min(h - 1, max(0, int(z[1] / q))), min(w - 1, max(0, int(z[0] / q)))
            M[y, x] = True
            src.setdefault(int(ids[y, x]), acc + float(np.linalg.norm(z - u)))
        acc += float(np.linalg.norm(v - u))
    r, c, d = [], [], []
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        A = (slice(0, h - dy), slice(max(0, -dx), w - max(0, dx)))
        B = (slice(dy, h), slice(max(0, dx), w + min(0, dx)))
        e = M[A] & M[B]
        r.append(ids[A][e]), c.append(ids[B][e]), d.append(np.full(int(e.sum()), math.hypot(dx, dy)))
    G = coo_matrix((np.concatenate(d), (np.concatenate(r), np.concatenate(c))), (h * w, h * w)).tocsr()
    _, _, near = dijkstra(G, directed=False, indices=np.array(list(src)), min_only=True, return_predecessors=True)
    ok = np.argwhere((near >= 0).reshape(h, w))
    sv = np.array([src[int(near[y * w + x])] for y, x in ok])
    T = cKDTree(ok[:, ::-1] * q + q / 2)
    L = [float(np.linalg.norm(v - u)) for u, v in zip(P, P[1:])]

    def f(p):
        dd, ii = T.query(p, k=12)
        return mix([(1, _along(L, [parent] + list(bones), float(np.average(sv[ii], weights=1 / (dd + 4))), blend))])
    return f


def rails(line, off, gap=34):
    """hai hàng điểm lưới dọc nan / viền cứng (line = các điểm trên tâm nan, đo từ ảnh): đưa vào EXTRA để nan không lượn sóng khi xoay."""
    P = np.array(line, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    n = max(3, int(s[-1] / gap))
    P = np.c_[np.interp(np.linspace(0, s[-1], n), s, P[:, 0]), np.interp(np.linspace(0, s[-1], n), s, P[:, 1])]
    T = np.gradient(P, axis=0)
    T /= np.hypot(*T.T)[:, None]
    N = np.c_[-T[:, 1], T[:, 0]]
    return [tuple(z) for z in np.r_[(P + N * off)[1:-1], (P - N * off)[1:-1]]]


class Rig:
    def __init__(self, bones, origin, angle=None, length=None):
        self.ox, self.oy = origin
        self.P, self.A, self.L, self.seg = {}, {}, {}, {}
        self.bones = []
        for n, p, a, t, inh in bones:
            x, y = self.world(a)
            if t:
                tx, ty = self.world(t)
                ang, ln = math.degrees(math.atan2(ty - y, tx - x)), math.hypot(tx - x, ty - y)
                self.seg[n] = (np.array(a, float), np.array(t, float))
            else:
                ang, ln = float((angle or {}).get(n, 0)), 0
            self.P[n], self.A[n], self.L[n] = (x, y), ang, ln
            b = {"name": n}
            if p:
                lx, ly = self.local(p, x, y)
                b.update(parent=p, x=round(lx, 3), y=round(ly, 3), rotation=round((ang - self.A[p] + 180) % 360 - 180, 3))
            if ln or (length or {}).get(n):
                b["length"] = round(ln, 3) if ln else length[n]
            if inh:
                b["inherit"] = inh
            self.bones.append(b)
        self.idx = {b["name"]: i for i, b in enumerate(self.bones)}

    def world(self, p):
        return p[0] - self.ox, self.oy - p[1]

    def local(self, n, x, y):
        c, s = math.cos(math.radians(self.A[n])), math.sin(math.radians(self.A[n]))
        dx, dy = x - self.P[n][0], y - self.P[n][1]
        return c * dx + s * dy, -s * dx + c * dy

    def chain(self, p, names, parent, blend=.38):
        """weight dọc chuỗi tại điểm p, chuyển mượt quanh mỗi khớp; gốc chuỗi thuộc parent. Trả (weights, khoảng cách tới chuỗi)."""
        p, L = np.array(p, float), [self.L[n] for n in names]
        best, acc = None, 0
        for i, n in enumerate(names):
            a, b = self.seg[n]
            d = b - a
            t = min(1, max(0, float(np.dot(p - a, d) / np.dot(d, d))))
            r = float(np.hypot(*(p - a - d * t)))
            if best is None or r < best[1]:
                best = (acc + t * L[i], r)
            acc += L[i]
        s, r = best
        vals, at = [1.], 0
        for i in range(len(L)):
            h = blend * min(L[i], L[i - 1] if i else L[i])
            vals.append(smoothstep(at - (h if i else 0), at + h, s))
            at += L[i]
        nm = [parent] + list(names)
        o = {}   # parent có thể trùng tên đốt đầu: phải cộng dồn, không thì gốc chuỗi mất weight
        for i, n in enumerate(nm):
            o[n] = o.get(n, 0) + vals[i] * (1 - (vals[i + 1] if i + 1 < len(vals) else 0))
        return o, r

    def field(self, p, fwd, back, parent, blend=.8, power=3, n=12):
        """MỘT trường liên tục cho hai chuỗi chung gốc (cổ `back` + đuôi `fwd`) hoặc chuỗi cong mạnh: chain() lấy đoạn gần nhất nên weight
        nhảy bậc ở lòng khúc cong (rồng: bẻ cổ -15 độ mỗi đốt 7 tam giác lật -> 1)."""
        key = (tuple(fwd), tuple(back))
        if key not in self.__dict__.setdefault("_f", {}):
            Q, S = [], []
            for names, sg in ((back, -1), (fwd, 1)):
                acc = 0
                for b in names:
                    a, e = self.seg[b]
                    for t in (np.arange(n) + .5) / n:
                        Q.append(a + (e - a) * t)
                        S.append((sg * (acc + t * self.L[b]), self.L[b] / n))
                    acc += self.L[b]
            self._f[key] = np.array(Q), np.array(S)
        Q, S = self._f[key]
        d = np.hypot(*(Q - np.array(p, float)).T) + 4
        w = S[:, 1] * (d.min() / d) ** power
        s = float((w * S[:, 0]).sum() / w.sum())
        names = fwd if s > 0 else back
        return mix([(1, _along([self.L[b] for b in names], [parent] + list(names), abs(s), blend))])

    def fan(self, p, rays, half=14, blend=.12):
        """màng cánh nhiều nan: rays = [chuỗi xương] xếp theo thứ tự quanh cổ cánh (gồm cả cánh tay). Điểm chỉ ăn hai nan KỀ nhau,
        cách nan < half px thì cứng 100 %. Đừng dùng chains() cho cánh: nan xa vẫn kéo, xương cong (27 tam giác lật -> 0)."""
        r = [self.chain(p, g, g[0], blend) for g in rays]
        d = [max(0, x[1] - half) for x in r]
        i = min(range(len(r) - 1), key=lambda j: r[j][1] + r[j + 1][1])
        u = d[i] / max(d[i] + d[i + 1], 1e-6)
        return mix([(1 - u, r[i][0]), (u, r[i + 1][0])])

    def chains(self, p, groups, parent, soft=25, power=3):
        """nhiều chuỗi song song (áo choàng 3 dải): trộn theo nghịch đảo khoảng cách."""
        r = [self.chain(p, g, parent) for g in groups]
        k = [1 / (d + soft) ** power for _, d in r]
        return mix([(a / sum(k), w) for a, (w, _) in zip(k, r)])


def images(layers, size, out):
    """thu layer về SIZE (premultiplied), cắt sát + 2 px, đệm màu mép. Trả ({tên: (x, y, w, h)}, {tên: alpha}, meta)."""
    W, H = size
    meta = json.load(open(os.path.join(layers, "layers.json"), encoding="utf-8"))
    os.makedirs(out, exist_ok=True)
    box, alpha = {}, {}
    for l in meta["layers"]:
        a = np.asarray(Image.open(os.path.join(layers, l["file"])).convert("RGBA")).astype(np.float32)
        a[..., :3] *= a[..., 3:] / 255
        c = np.zeros((meta["height"], meta["width"], 4), np.float32)
        c[l["y"]:l["y"] + l["h"], l["x"]:l["x"] + l["w"]] = a
        c = cv2.resize(c, (W, H), interpolation=cv2.INTER_AREA)
        al = c[..., 3:] / 255
        q = np.dstack([np.where(al > .004, c[..., :3] / np.maximum(al, .004), 0), c[..., 3]]).clip(0, 255).round().astype(np.uint8)
        ys, xs = np.where(q[..., 3] > 2)
        x0, y0, x1, y1 = max(xs.min() - 2, 0), max(ys.min() - 2, 0), min(xs.max() + 3, W), min(ys.max() + 3, H)
        o = q[y0:y1, x0:x1].copy()
        k = (o[..., 3] < 8)[..., None]
        o[..., :3] = np.where(k, cv2.dilate(np.where(k, 0, o[..., :3]).astype(np.uint8), np.ones((5, 5))), o[..., :3])
        Image.fromarray(o).save(os.path.join(out, l["name"] + ".png"))
        box[l["name"]], alpha[l["name"]] = (int(x0), int(y0), int(x1 - x0), int(y1 - y0)), q[..., 3]
    return box, alpha, meta


def mesh(rig, name, box, alpha, weight, eps, edge, step, extra=()):
    """lưới bám viền alpha (approxPolyDP) + điểm trong so le; mọi cạnh viền có mặt trong tam giác."""
    x0, y0, w, h = box
    pad = 6
    a = np.zeros((h + 2 * pad, w + 2 * pad), np.uint8)
    a[pad:-pad, pad:-pad] = alpha[y0:y0 + h, x0:x0 + w] > 6
    m = cv2.dilate(cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    ct = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)
    hu = cv2.approxPolyDP(ct, eps * .75, True)[:, 0].astype(float)
    pts = []
    for p, q in zip(hu, np.roll(hu, -1, 0)):
        k = max(1, int(math.ceil(np.hypot(*(q - p)) / edge)))
        pts += [p + (q - p) * i / k for i in range(k)]
    dt = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    inn = [(xx, yy) for r, yy in enumerate(np.arange(step / 2, m.shape[0], step * .87))
           for xx in np.arange(step / 2 * (1 + r % 2), m.shape[1], step) if dt[min(int(yy), m.shape[0] - 1), min(int(xx), m.shape[1] - 1)] > step * .42]
    ex = [(q[0] - x0 + pad, q[1] - y0 + pad) for q in extra]
    ex = [q for q in ex if 0 <= q[0] < m.shape[1] and 0 <= q[1] < m.shape[0] and dt[int(q[1]), int(q[0])] > 3
          and min(np.hypot(q[0] - z[0], q[1] - z[1]) for z in pts) > 7]
    if ex:
        inn = ex + [q for q in inn if min(np.hypot(q[0] - z[0], q[1] - z[1]) for z in ex) > step * .6]
    for _ in range(8):   # cạnh viền bị Delaunay bỏ sót ở chỗ lõm -> chèn điểm giữa rồi chia lại
        V = np.array(list(pts) + inn)
        poly = np.zeros_like(m)
        cv2.fillPoly(poly, [np.round(np.array(pts)).astype(np.int32)], 1)
        poly = cv2.dilate(poly, np.ones((3, 3), np.uint8))
        T = []
        for t in Delaunay(V).simplices:
            c = V[t]
            u, v = c[1] - c[0], c[2] - c[0]
            if abs(u[0] * v[1] - u[1] * v[0]) < 3:
                continue
            z = np.zeros_like(m)
            cv2.fillConvexPoly(z, np.round(c).astype(np.int32), 1)
            if (z & poly).sum() > .72 * z.sum():
                T.append(t)
        E = {tuple(sorted((int(t[i]), int(t[(i + 1) % 3])))) for t in T for i in range(3)}
        N = len(pts)
        miss = {i for i in range(N) if tuple(sorted((i, (i + 1) % N))) not in E}
        if not miss:
            break
        pts = [z for i, p in enumerate(pts) for z in ([p, (np.array(p) + pts[(i + 1) % N]) / 2] if i in miss else [p])]
    cov = np.zeros_like(m)
    for t in T:
        cv2.fillConvexPoly(cov, np.round(V[t]).astype(np.int32), 1)
    V = V - pad + (x0, y0)
    vs, tot = [], {}
    for p in V:
        ws = weight(p)
        if not ws or abs(sum(ws.values()) - 1) > .02:   # đỉnh 0 xương bị kéo về gốc skeleton thành gai
            raise SystemExit("%s: đỉnh (%d, %d) có tổng weight %.3f" % (name, p[0], p[1], sum(ws.values())))
        vs.append(len(ws))
        for b, k in ws.items():
            lx, ly = rig.local(b, *rig.world(p))
            vs += [rig.idx[b], round(float(lx), 3), round(float(ly), 3), round(float(k), 4)]
            tot[b] = tot.get(b, 0) + float(k)
    print("%-14s %d đỉnh (%d viền) %d tam giác, px ngoài lưới %d, cạnh viền thiếu %d | %s" % (
        name, len(V), len(pts), len(T), int(((a > 0) & (cov == 0)).sum()), len(miss), {k: round(v, 1) for k, v in tot.items()}))
    return {"type": "mesh", "uvs": [round(float(z), 5) for p in V for z in ((p[0] - x0) / w, (p[1] - y0) / h)],
            "triangles": [int(i) for t in T for i in (t[0], t[2], t[1])], "vertices": vs, "hull": len(pts),
            "edges": [z for i in range(len(pts)) for z in (i * 2, (i + 1) % len(pts) * 2)], "width": w, "height": h}


def fatten(rig, m, box, weight, want=6., rounds=12):
    """tam giác dẹt ở viền gần thẳng (cao < want px) lật khi xoay 1-2 độ: đẩy đỉnh đối diện cạnh dài nhất ra xa, tính lại uv + weight, không cho tam giác khác lật.
    Bật bằng FATTEN = 6 trong cấu hình (hai nhân vật 90-110 layer, 2026-12-24)."""
    x0, y0, w, h = box
    V = np.array(m["uvs"]).reshape(-1, 2) * (w, h) + (x0, y0)
    T = np.array(m["triangles"]).reshape(-1, 3)

    def area(V):
        a, b = V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]
        return a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]

    def height(V):
        return np.abs(area(V)) / np.maximum(np.max([np.hypot(*(V[T[:, i]] - V[T[:, (i + 1) % 3]]).T) for i in range(3)], 0), 1e-6)
    sg, n = np.sign(area(V)), 0
    for _ in range(rounds):
        hs = height(V)
        bad = np.where(hs < want - .05)[0]
        if not len(bad):
            break
        for t in bad[np.argsort(hs[bad])]:
            i = max(range(3), key=lambda i: np.hypot(*(V[T[t][(i + 1) % 3]] - V[T[t][(i + 2) % 3]])))
            p, a, b = T[t][i], T[t][(i + 1) % 3], T[t][(i + 2) % 3]
            d = V[b] - V[a]
            u = np.array([-d[1], d[0]]) / max(np.hypot(*d), 1e-6)
            q = float(np.dot(V[p] - V[a], u))
            Q = V.copy()
            Q[p] = V[p] + (u if q >= 0 else -u) * (want - abs(q))
            near = (T == p).any(1)
            if (np.sign(area(Q)) == sg).all() and height(Q)[near].min() > height(V)[near].min():
                V, n = Q, n + 1
    vs = []
    for p in V:
        ws = weight(p)
        vs.append(len(ws))
        for b, k in ws.items():
            lx, ly = rig.local(b, *rig.world(p))
            vs += [rig.idx[b], round(float(lx), 3), round(float(ly), 3), round(float(k), 4)]
    m["uvs"] = [round(float(z), 5) for p in V for z in ((p[0] - x0) / w, (p[1] - y0) / h)]
    m["vertices"] = vs
    return n, round(float(height(V).min()), 1)


def build(cfg):
    rig = getattr(cfg, "RIG", None) or Rig(cfg.BONES, cfg.ORIGIN, getattr(cfg, "ANGLE", None), getattr(cfg, "LENGTH", None))
    box, alpha, meta = images(cfg.LAYERS, cfg.SIZE, os.path.join(os.path.dirname(cfg.PATH), "images"))

    def region(n, b):
        x0, y0, w, h = box[n]
        lx, ly = rig.local(b, *rig.world((x0 + w / 2, y0 + h / 2)))
        return {"x": round(lx, 3), "y": round(ly, 3), "rotation": round(-rig.A[b], 3), "width": w, "height": h}
    swap = getattr(cfg, "SWAP", {})
    hidden = {x for v in swap.values() for x in v}
    slots, att = [], {}
    for l in meta["layers"]:
        n = l["name"]
        if n in hidden:
            continue
        if n in cfg.MESH:
            fn, eps, edge, step, bone = cfg.MESH[n]
            att[n] = {n: mesh(rig, n, box[n], alpha[n], fn, eps, edge, step, getattr(cfg, "EXTRA", {}).get(n, ()))}
            if getattr(cfg, "FATTEN", 0):
                print("               nắn tam giác dẹt: %d đỉnh, dẹt nhất còn cao %.1f px" % fatten(rig, att[n][n], box[n], fn, cfg.FATTEN))
        elif n in cfg.BIND:
            bone = cfg.BIND[n]
            att[n] = {n: region(n, bone)}
        else:
            raise SystemExit("layer chưa khai báo trong BIND / MESH / SWAP: " + n)
        slots.append({"name": n, "bone": bone, "attachment": n})
        bm = getattr(cfg, "BLEND", {}).get(n) or l.get("blend", "normal")
        if bm != "normal":
            slots[-1]["blend"] = bm
        for x in swap.get(n, []):
            att[n][x] = region(x, bone)
    ik = []
    for i, (nm, a, b, t) in enumerate(getattr(cfg, "IK", [])):
        inh = {q["name"]: q["inherit"] for q in rig.bones if q.get("inherit")}
        if a in inh or b in inh:   # runtime 4.2 bỏ qua IK trong im lặng, measure vẫn báo 0 độ
            raise SystemExit("IK %s bị runtime bỏ qua: xương %s phải inherit normal. Cần noScale thì đặt lên một xương đệm làm cha của %s." % (nm, a if a in inh else b, a))
        x, k, e = rig.P[a], rig.P[b], rig.P[t]
        ik.append({"name": nm, "order": i, "bones": [a, b], "target": t,
                   "bendPositive": (k[0] - x[0]) * (e[1] - k[1]) - (k[1] - x[1]) * (e[0] - k[0]) > 0})
        slack = rig.L[a] + rig.L[b] - math.dist(x, e)
        d = math.dist(x, e)
        knee = lambda c: math.sqrt(max(rig.L[a] ** 2 - ((rig.L[a] ** 2 - rig.L[b] ** 2 + c * c) / (2 * c)) ** 2, 0))
        print("IK %s: chi còn chùng %.1f px; rút ngắn 3 px thì khớp giữa dịch ~%.0f px%s" % (
            nm, slack, knee(d - 3) - knee(min(d, rig.L[a] + rig.L[b])), " -> gần duỗi thẳng: chỉ nhún XUỐNG, dịch > 12 px thì để hông đứng yên" if slack < 8 else ""))
    old = json.load(open(cfg.PATH, encoding="utf-8")).get("animations", {}) if os.path.exists(cfg.PATH) else {}
    if os.path.exists(cfg.PATH) and not os.environ.get("ANIM_KIT_DRY"):
        import spine_live_cmd
        spine_live_cmd.claude_backup(cfg.PATH, "Claude dựng rig")
    W, H = cfg.SIZE
    sk = {"skeleton": {"spine": "4.2.43", "x": -rig.ox, "y": rig.oy - H, "width": W, "height": H, "images": "./images/", "audio": ""},
          "bones": rig.bones, "slots": slots, "ik": ik, "skins": [{"name": "default", "attachments": att}], "animations": old}
    with open(cfg.PATH, "w", encoding="utf-8") as f:
        json.dump(sk, f, ensure_ascii=False, indent=1)
    print("%d xương, %d slot, %d IK -> %s" % (len(rig.bones), len(slots), len(ik), cfg.PATH))
    return sk
