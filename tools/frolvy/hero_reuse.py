"""Dùng lại bộ xương và skin của hero cũ khi model mới trùng thân (Hậu duyệt 2026-12-24).

  python -I tools/frolvy/hero_reuse.py so   <model mới .fbx> [...] --hero <rig hero .fbx | thư mục> [--hero ...]
        bảng so thân với từng hero: từng vùng khớp trùng bao nhiêu %, kết luận KHỚP / KHỚP MỘT PHẦN / KHÔNG
  python -I tools/frolvy/hero_reuse.py chep <model mới .fbx> [...] --hero <rig hero .fbx> --out <thư mục> [--vu-khi R|L|RL] [--cung "<mảnh>=<khớp>"] [--them <bảng khớp thêm .json>] [--du-mot-phan]
        ghi: xuong.json (khớp hero, mét), <tên>.fvfit (fit để Build), skin.json (weight từng đỉnh + nguồn), BAO_CAO.md (phần phải làm riêng)
  python -I tools/frolvy/hero_reuse.py dung <thư mục --out> --port <cổng Frolvy RIÊNG> --save <file .fv mới>
        trong Frolvy trống: nhập mesh, Build Rig, dựng bộ xương hero theo DEF, bind, ghi weight, lưu, mở lại kiểm

"Trùng" = đỉnh mới cách một đỉnh hero ≤ 1 mm (--mm đổi được), sau khi đưa cả hai về mét, Y lên. Chỉ áp cho model dùng chung thân (cùng tỉ lệ, cùng tư thế gốc).
Không đoán khớp cho váy, tóc, vũ khí: phần đó chỉ được weight TẠM (lấy từ mặt thân gần nhất) và ghi rõ trong BAO_CAO.md.
--them: [["Ten","Cha",[x,y,z],"nhãn","right|centre|one",bán_kính], ...] mét, tọa độ bên phải, để thêm chuỗi váy / tóc / đạo cụ vào fit.
        right = Build tự nhân sang trái, one = chỉ một bên (bên --vu-khi, mặc định phải), centre = giữa; khớp cuối chuỗi để nhãn "". Tên cha là tên trong fit (Root, Head, Chest, Weapon...).
"""
import argparse, json, math, os, re, sys
from collections import defaultdict
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.join(ROOT, "tools", "fbx"), os.path.join(ROOT, "work", "pose_lab", "fbx")]
import fbxanim, fbxread  # noqa: E402

# vùng khớp để kết luận (tên AdvancedSkeleton, bỏ đuôi _L / _R / _M)
BODY = ["Root", "Spine1", "Chest", "Neck", "Head", "Scapula", "Shoulder", "Elbow", "Wrist", "Hip", "Knee", "Ankle", "Toes"]


def read(path):
    """{'meshes': {tên: {P (n,3) mét, F, S, W [ {khớp: w} ] | None}}, 'joints': {tên: (cha, 4x4 mét)}}, cây khớp theo tư thế bind."""
    _, top = fbxread.read(path)
    sec = {n[0]: n for n in top}
    unit = 1.0; up = 1
    for k in sec["GlobalSettings"][2]:
        if k[0] == "Properties70":
            for p in k[2]:
                if p[1][0] == "UnitScaleFactor": unit = float(p[1][4])
                if p[1][0] == "UpAxis": up = int(p[1][4])
    if up != 1: sys.exit(f"{path}: trục lên không phải Y, xuất lại FBX trục Y lên.")
    k = unit / 100.0      # đơn vị file -> mét
    models, par = fbxanim.load(path)
    W = {}
    def world(i):
        if i not in W: W[i] = (world(par[i]) if i in par else np.eye(4)) @ fbxanim.local(models[i], 0.0)
        return W[i]
    objs = {o[1][0]: o for o in sec["Objects"][2]}; kids = defaultdict(list)
    for c in sec["Connections"][2]:
        if c[1][0] == "OO": kids[c[1][2]].append(c[1][1])
    out = {"meshes": {}, "joints": {}}; bind = {}
    for i, o in objs.items():
        if o[0] != "Geometry" or o[1][2] != "Mesh": continue
        mid = next((m for m, ch in kids.items() if i in ch and m in models), None)
        if mid is None: continue
        d = {x[0]: x[1] for x in o[2]}
        M = world(mid).copy(); g = models[mid]["props"]
        G = np.eye(4); G[:3, :3] = fbxanim.euler_xyz(g.get("GeometricRotation", [0, 0, 0])[:3]) @ np.diag(g.get("GeometricScaling", [1, 1, 1])[:3]); G[:3, 3] = g.get("GeometricTranslation", [0, 0, 0])[:3]
        P = np.array(d["Vertices"][0], float).reshape(-1, 3); wt = None
        for s in kids[i]:
            if objs.get(s, [0, 0, 0])[0] != "Deformer" or objs[s][1][2] != "Skin": continue
            wt = [defaultdict(float) for _ in P]
            for c in kids[s]:
                e = {x[0]: x[1] for x in objs[c][2]}; b = next((j for j in kids[c] if j in models), None)
                if b is None: continue
                if "TransformLink" in e: bind[b] = np.array(e["TransformLink"][0], float).reshape(4, 4).T
                if "Transform" in e and "TransformLink" in e: M_bind = bind[b] @ np.array(e["Transform"][0], float).reshape(4, 4).T; M = M_bind
                for v, w in zip(e.get("Indexes", [[]])[0], e.get("Weights", [[]])[0]): wt[v][models[b]["name"]] += w
        Mg = M @ G
        P = (np.c_[P, np.ones(len(P))] @ Mg.T)[:, :3] * k
        F, S, cur = [], [], 0
        for v in d["PolygonVertexIndex"][0]:
            cur += 1; F.append(int(v) if v >= 0 else int(-v - 1))
            if v < 0: S.append(cur); cur = 0
        n = models[mid]["name"].split("::")[-1]
        while n in out["meshes"]: n += "_"
        out["meshes"][n] = {"P": P, "F": F, "S": S, "W": [dict(x) for x in wt] if wt else None}
    for i, m in models.items():
        if m["type"] != "LimbNode": continue
        M = np.array(bind[i] if i in bind else world(i)); M = M.copy(); M[:3, 3] *= k
        p = par.get(i); out["joints"][m["name"]] = (models[p]["name"] if p in models and models[p]["type"] == "LimbNode" else None, M)
    return out


def near(A, B, r):
    """Với mỗi điểm của A: (khoảng cách, chỉ số) điểm B gần nhất trong bán kính r (lưới ô), không có thì (inf, -1)."""
    cell = defaultdict(list)
    for i, c in enumerate(np.floor(B / r).astype(int)): cell[tuple(c)].append(i)
    D = np.full(len(A), np.inf); I = np.full(len(A), -1)
    for i, (p, c) in enumerate(zip(A, np.floor(A / r).astype(int))):
        ids = [j for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) for j in cell.get((c[0] + x, c[1] + y, c[2] + z), ())]
        if ids:
            d = np.linalg.norm(B[ids] - p, axis=1); j = int(d.argmin())
            if d[j] <= r: D[i], I[i] = d[j], ids[j]
    return D, I


def shells(m):
    """Mảnh rời, gộp đỉnh trùng vị trí (FBX tách đỉnh ở đường may)."""
    n = len(m["P"]); par = list(range(n))
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    k = 0
    for s in m["S"]:
        c = m["F"][k:k + s]; k += s
        for b in c[1:]: par[f(b)] = f(c[0])
    seen = {}
    for i, p in enumerate(np.round(m["P"], 5)):
        t = tuple(p)
        if t in seen: par[f(i)] = f(seen[t])
        else: seen[t] = i
    G = defaultdict(list)
    for i in range(n): G[f(i)].append(i)
    return sorted(G.values(), key=len, reverse=True)


def base(j): return re.sub(r"(Part\d+)?_[LRM]$", "", j)


def scale_to_m(r):
    """FBX ghi sai đơn vị (cao 1,85 cm hoặc 185 m): đưa về mét theo bội 100."""
    h = max(m["P"][:, 1].max() for m in r["meshes"].values())
    k = 100.0 if h < 0.1 else 0.01 if h > 30 else 1.0
    if k != 1.0:
        for m in r["meshes"].values(): m["P"] = m["P"] * k
        for M in (M for _, M in r["joints"].values()): M[:3, 3] *= k
    return k


def load(paths):
    """Gộp nhiều FBX của model mới thành một (khoá mesh = <file>/<mesh>)."""
    out = {"meshes": {}, "joints": {}, "files": []}
    for p in paths:
        r = read(p); scale_to_m(r); out["files"].append(os.path.abspath(p))
        for n, m in r["meshes"].items(): out["meshes"][os.path.splitext(os.path.basename(p))[0] + "/" + n] = m
        out["joints"].update(r["joints"])
    if not out["meshes"]: sys.exit("Không thấy mesh nào trong " + ", ".join(paths))
    return out


LIMB = ("Head", "Shoulder", "Elbow", "Wrist", "Hip", "Knee", "Ankle")
TORSO = ("Root", "Spine1", "Chest", "Neck", "Scapula")


def compare(new, hero, tol):
    """{khớp: (số đỉnh hero có đỉnh trùng ở model mới, tổng)} theo khớp ăn nhiều nhất, độ lệch lớn nhất (mm)."""
    NP = np.concatenate([m["P"] for m in new["meshes"].values()])
    hit, tot, ds = defaultdict(int), defaultdict(int), []
    for m in hero["meshes"].values():
        if not m["W"]: continue
        D, _ = near(m["P"], NP, tol)
        for d, w in zip(D, m["W"]):
            if not w: continue
            j = re.sub(r"Part\d+(?=_[LRM]$)", "", max(w, key=w.get)); tot[j] += 1
            if np.isfinite(d): hit[j] += 1; ds.append(d)
    return {j: (hit[j], tot[j]) for j in tot}, (max(ds) * 1000 if ds else None)


def region_ok(c, r):
    """Vùng đạt khi MỖI bên có ≥ 4 đỉnh trùng và (≥ 30 % hoặc ≥ 10 đỉnh): hero cũ có thể mặc thêm đồ ở vùng đó nên không đòi 100 %."""
    v = [c[k] for k in ((r + "_M",) if r + "_M" in c else (r + "_L", r + "_R")) if k in c]
    return bool(v) and len(v) == (1 if r + "_M" in c else 2) and all(a >= 4 and (a / b >= .30 or a >= 10) for a, b in v)


def verdict(c):
    limb = [r for r in LIMB if region_ok(c, r)]; torso = [r for r in TORSO if region_ok(c, r)]
    bad = [r for r in LIMB if r not in limb] + ([] if len(torso) >= 2 else ["thân (hông, ngực)"])
    return ("KHỚP" if not bad else "KHỚP MỘT PHẦN" if len(limb) >= 3 else "KHÔNG"), bad


# ------------------------------------------------------------------ chép khớp + skin
def tris(m):
    k, o = 0, []
    for s in m["S"]:
        f = m["F"][k:k + s]; k += s; o += [(f[0], f[i], f[i + 1]) for i in range(1, s - 1)]
    return np.array(o, int).reshape(-1, 3)


def closest(p, A, B, C):
    """Điểm gần nhất của p trên từng tam giác: (khoảng cách², v, w) barycentric (Ericson)."""
    ab, ac, ap = B - A, C - A, p - A; e = 1e-18
    d1, d2 = (ab * ap).sum(1), (ac * ap).sum(1); bp = p - B; d3, d4 = (ab * bp).sum(1), (ac * bp).sum(1); cp = p - C; d5, d6 = (ab * cp).sum(1), (ac * cp).sum(1)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
    den = va + vb + vc; den = np.where(abs(den) < e, e, den); v, w = vb / den, vc / den
    c = (va <= 0) & (d4 - d3 >= 0) & (d5 - d6 >= 0); t = (d4 - d3) / np.maximum((d4 - d3) + (d5 - d6), e); v, w = np.where(c, 1 - t, v), np.where(c, t, w)
    c = (vb <= 0) & (d2 >= 0) & (d6 <= 0); t = d2 / np.maximum(d2 - d6, e); v, w = np.where(c, 0, v), np.where(c, t, w)
    c = (vc <= 0) & (d1 >= 0) & (d3 <= 0); t = d1 / np.maximum(d1 - d3, e); v, w = np.where(c, t, v), np.where(c, 0, w)
    c = (d6 >= 0) & (d5 <= d6); v, w = np.where(c, 0, v), np.where(c, 1, w)
    c = (d3 >= 0) & (d4 <= d3); v, w = np.where(c, 1, v), np.where(c, 0, w)
    c = (d1 <= 0) & (d2 <= 0); v, w = np.where(c, 0, v), np.where(c, 0, w)
    q = A + v[:, None] * ab + w[:, None] * ac
    return ((q - p) ** 2).sum(1), v, w


def norm(d, n=4, mn=.01):
    it = sorted(((j, w) for j, w in d.items() if w >= mn), key=lambda t: -t[1])[:n]; s = sum(w for _, w in it)
    return {j: w / s for j, w in it}


LEG = ("Hip", "Knee", "Ankle", "Toes")


def split_joints(hero, cover):
    """Khớp thân giữ lại; khớp đạo cụ (con của root); chuỗi phụ riêng của hero cũ (bỏ, weight dồn về cha) trừ khi model mới cũng có phần đó."""
    J = hero["joints"]; keep, prop, drop = [], [], {}
    def up(n):
        while n:
            yield n
            n = J[n][0]
    top = next((n for n, (p, _) in J.items() if p is None), None)
    for n in J:
        b = base(n); anc = list(up(n))[1:]
        body = b in BODY or re.fullmatch(r"Spine\d+|HeadEnd|ToesEnd|FootSide\w+|Heel", b) or n == top or any(base(a) == "Wrist" for a in anc)
        if body: keep.append(n)
        elif J[n][0] == top: prop.append(n)
        else:
            a, t = cover.get(n, (0, 0)); fam = [cover.get(m, (0, 0)) for m in J if n in up(m)]
            if sum(x for x, _ in fam) >= .3 * max(1, sum(y for _, y in fam)): keep.append(n)
            else: drop[n] = next(x for x in anc if base(x) in BODY or x == top)
    return keep, prop, drop


def skin(new, hero, keep, drop, rigid, tol=.002, close=.03):
    """Weight từng đỉnh + nguồn: 'trung' (mặt hero ≤ 2 mm), 'gan' (≤ 3 cm, đồ ôm sát), 'tam' (lấy tạm phần đã có gần nhất), 'cung' (gán cứng)."""
    A, B, C, SW = [], [], [], []; NP = np.concatenate([m["P"] for m in new["meshes"].values()])
    for m in hero["meshes"].values():
        if not m["W"] or len({j for w in m["W"] for j in w}) < 5: continue      # vũ khí hero cũ: bỏ
        W = []
        for r in m["W"]:
            d = defaultdict(float)
            for j, w in r.items():
                j = drop.get(j, j); b = base(j)
                j = {"HeadEnd": "Head_M", "ToesEnd": "Toes" + j[-2:]}.get(b, j)
                if j in keep: d[j] += w
            W.append(dict(d))
        hit = np.isfinite(near(m["P"], NP, tol)[0]); body = set()                # chỉ lấy nguồn từ mảnh hero có ở model mới (thân), không từ áo choàng, cổ áo của hero cũ
        for ids in shells(m):
            if hit[ids].mean() >= .3: body.update(ids)
        T = tris(m); T = T[[all(W[i] and i in body for i in t) for t in T]]
        A.append(m["P"][T[:, 0]]); B.append(m["P"][T[:, 1]]); C.append(m["P"][T[:, 2]]); SW += [(W[a], W[b], W[c]) for a, b, c in T]
    A, B, C = map(np.concatenate, (A, B, C))
    def at(p):
        d, v, w = closest(p, A, B, C); i = int(d.argmin()); o = defaultdict(float)
        for r, k in zip(SW[i], (1 - v[i] - w[i], v[i], w[i])):
            for j, x in r.items(): o[j] += x * k
        big = base(max(o, key=o.get)); q = {}
        for j, x in o.items():                                                   # gỡ rò: bên kia người, chân ăn vào tay
            if abs(p[0]) > .012 and ((j.endswith("_L") and p[0] < 0) or (j.endswith("_R") and p[0] > 0)): continue
            if base(j).startswith(LEG) and not base(big).startswith(LEG) and p[1] > 1.0 * TOP / 1.85: continue
            q[j] = x
        return norm(q or o), math.sqrt(d[i])
    TOP = max(m["P"][:, 1].max() for m in hero["meshes"].values())
    out, parts = {}, []
    for name, m in new["meshes"].items():
        W, src = [None] * len(m["P"]), [None] * len(m["P"])
        for k, ids in enumerate(shells(m)):
            key = f"{name}#{k}"; P = m["P"][ids]
            r = [at(p) for p in P]; same = sum(d <= tol for _, d in r); nearby = sum(d <= close for _, d in r)
            if key in rigid or name in rigid:
                j = rigid.get(key) or rigid[name]
                for i in ids: W[i], src[i] = {j: 1.}, "cung"
                kind = "gán cứng " + j
            elif same >= .95 * len(ids): kind = "chép xong"
            elif same >= .30 * len(ids): kind = "chép, có chỗ khác hero"
            elif nearby >= .95 * len(ids) and same: kind = "ôm sát, chép theo mặt gần"
            else: kind = "LÀM RIÊNG"
            if not kind.startswith("gán"):
                for i, (w, d) in zip(ids, r):
                    if kind == "LÀM RIÊNG": break                        # tóc, váy chạm thân ở vài điểm: không coi là trùng
                    if d <= tol: W[i], src[i] = w, "trung"
                    elif d <= close: W[i], src[i] = w, "gan"
            parts.append({"manh": key, "dinh": len(ids), "trung": same, "loai": kind, "min": P.min(0).round(3).tolist(), "max": P.max(0).round(3).tolist(), "ids": ids})
        out[name] = {"P": m["P"], "W": W, "src": src}
    KP = np.array([p for o in out.values() for p, w, s in zip(o["P"], o["W"], o["src"]) if s in ("trung", "gan")]); KW = [w for o in out.values() for w, s in zip(o["W"], o["src"]) if s in ("trung", "gan")]
    if not len(KP): sys.exit("Không có đỉnh nào trùng thân hero: không chép được.")
    for q in parts:
        o = out[q["manh"].rsplit("#", 1)[0]]; ids = q.pop("ids"); miss = [i for i in ids if o["W"][i] is None]
        if not miss: continue
        small = np.ptp(o["P"][ids], axis=0).max() < .06
        c = KW[int(np.linalg.norm(KP - o["P"][ids].mean(0), axis=1).argmin())]
        for i in miss: o["W"][i] = c if small else KW[int(np.linalg.norm(KP - o["P"][i], axis=1).argmin())]; o["src"][i] = "tam"
        q["tam"] = len(miss); q["tam_theo"] = max(c, key=c.get)
    return out, parts


LABEL = {"Root": ("root", .045), "Chest": ("chest", .04), "Neck": ("neck", .022), "Head": ("head", .035), "HeadEnd": ("", .02), "Scapula": ("clavicle", .018), "Shoulder": ("shoulder", .028),
         "Elbow": ("elbow", .024), "Wrist": ("wrist", .02), "Hip": ("thigh", .03), "Knee": ("knee", .026), "Ankle": ("ankle", .022), "Toes": ("toe", .016), "ToesEnd": ("", .01)}


def fit_rows(hero, keep, new, weapon, extra):
    """Bảng fit (giữa + phải) từ khớp hero, và khớp hero -> khớp DEF mà nó sẽ theo."""
    J = hero["joints"]; at = lambda n: [float(x) for x in J[n][1][:3, 3]]; rows, follow = [], {}
    side = lambda n: n[-2:] if n[-2:] in ("_L", "_R", "_M") else "_M"
    miss = [r for r in BODY if not any(base(n) == r for n in J)]
    if miss: sys.exit("Khung xương hero không theo tên AdvancedSkeleton, thiếu: " + ", ".join(miss))
    def real_parent(n):
        p = J[n][0]
        while p and re.search(r"Part\d+", p): p = J[p][0]
        return p
    kids = defaultdict(list)
    for n in keep:
        if not re.search(r"Part\d+", n): kids[real_parent(n)].append(n)
    fit = {}                                                      # khớp hero -> tên fit
    def add(n, name, label, r):
        s = side(n); fit[n] = name; follow[n] = "DEF_" + name + s
        if s != "_L":
            p = real_parent(n); rows.append([name, fit.get(p) if name != "Root" else None, at(n), label, "centre" if s == "_M" else "right", r])
    def finger(n, stem, i):
        nx = kids[n]; add(n, f"{stem}{i}", ("thumb" if "Thumb" in stem else "finger") if nx else "", .012 if nx else .007)
        for m in nx: finger(m, stem, i + 1)
    def walk(n):
        b = base(n)
        if b in LABEL or re.fullmatch(r"Spine\d+", b): add(n, b, *LABEL.get(b, ("spine", .035)))
        elif b in ("Heel", "FootSideOuter", "FootSideInner"): pass
        else: add(n, re.sub(r"_[LRM]$", "", n), "prop" if kids[n] else "", .014)
        for m in sorted(kids[n], key=lambda m: "Thumb" in m):     # ngón giữa trước ngón cái
            if b == "Wrist": finger(m, re.sub(r"\d+$", "", base(m)) or "Finger", 1)
            else: walk(m)
    walk(next(n for n in keep if base(n) == "Root"))
    for n in keep:
        if n in follow: continue
        q = re.match(r"(\w+?)Part\d+(_[LR])$", n)
        follow[n] = "CTL_Main" if J[n][0] is None else (f"DEF_Elbow{q[2]}_Twist_01" if q[1] == "Elbow" else f"DEF_{q[1]}{q[2]}") if q else follow.get(J[n][0], "DEF_Root_M")
    # mép bàn chân, gót: đo trên model mới
    P = np.concatenate([m["P"] for m in new["meshes"].values()]); P = P[(P[:, 0] < 0) & (P[:, 0] > 3 * at("Ankle_R")[0]) & (P[:, 1] < .02)]; z = at("Toes_R")[2]
    if len(P) < 4: sys.exit("Không thấy đế giày ở sàn (y = 0): model phải đứng trên sàn.")
    rows += [["FootSideOuter", "Toes", [float(P[:, 0].min()), 0., z], "foot_outer", "right", .01], ["FootSideInner", "Toes", [float(P[:, 0].max()), 0., z], "foot_inner", "right", .01],
             ["Heel", "Ankle", [at("Ankle_R")[0], 0., float(P[:, 2].min())], "heel", "right", .012]]
    if weapon:                                                    # {"R": khớp đạo cụ, "L": ...}
        n = weapon.get("R") or weapon["L"]; x, y, zz = at(n); x = -abs(x)
        rows += [["Weapon", "Wrist", [x, y, zz], "prop", "right", .02], ["WeaponEnd", "Weapon", [x, y, zz + .3], "", "right", .01]]
        for s, n in weapon.items(): follow[n] = "DEF_Weapon_" + s
    rows += [[*r[:4], "right" if r[4] == "one" else r[4], r[5]] for r in extra]
    names = [r[0] for r in rows]
    for r in rows:
        if r[1] is not None and r[1] not in names: sys.exit(f"Khớp thêm {r[0]}: không có cha {r[1]}")
    return rows, follow


def sides(r, ben): return ["_M"] if r[4] == "centre" else [ben] if r[4] == "one" else ["_L", "_R"]


def fit_doc(name, rows):
    order = [r[0] for r in rows]; w, out = {}, []
    for n, p, a, lab, sd, r in rows:
        w[n] = a; b = w[p] if p else (0, 0, 0)
        out.append({"name": n, "parent": -1 if p is None else order.index(p), "translate": [round(a[i] - b[i], 6) for i in range(3)], "rotate": [0., 0., 0., 1.], "scale": [1., 1., 1.], "radius": r,
                    "orient": [0., 0., 0.], "rotation_order": 0, "side": sd, "label": lab, "draw_style": "bone", "draw_label": False, "scale_compensate": False})
    return {"format": "AnimationDCC fit skeleton", "version": 1, "name": name, "joints": out}


def heroes(paths):
    for p in paths:
        fs = [os.path.join(p, f) for f in sorted(os.listdir(p)) if f.lower().endswith(".fbx")] if os.path.isdir(p) else [p]
        for f in fs:
            try: h = read(f)
            except (KeyError, IndexError, ValueError, AssertionError) as e: print(f"  bỏ qua {os.path.basename(f)}: không đọc được ({type(e).__name__})"); continue
            if any(m["W"] for m in h["meshes"].values()): scale_to_m(h); yield f, h      # file chỉ có anim thì bỏ


def cmd_so(a):
    new = load(a.model); res = []
    for f, h in heroes(a.hero):
        c, mx = compare(new, h, a.mm / 1000); v, bad = verdict(c); res.append((v, bad, sum(c[j][0] for j in c if base(j) in BODY), mx, f, c))
    if not res: sys.exit("Không có rig hero nào có skin trong --hero.")
    res.sort(key=lambda r: (["KHỚP", "KHỚP MỘT PHẦN", "KHÔNG"].index(r[0]), -r[2]))
    for v, bad, n, mx, f, c in res:
        print(f"{v:14s} {os.path.basename(f)}: {n} đỉnh thân trùng" + (f", lệch tối đa {mx:.2f} mm" if mx is not None else "") + (f"; chưa trùng: {', '.join(bad)}" if bad and v != "KHÔNG" else ""))
    v, bad, n, mx, f, c = res[0]
    if v != "KHÔNG":
        print(f"\nGần nhất: {os.path.basename(f)}. Trùng theo vùng (trái / phải gộp):")
        for r in LIMB + TORSO:
            q = [c[k] for k in c if base(k) == r]
            if q: print(f"  {r:9s} {sum(x for x, _ in q):4d}/{sum(y for _, y in q):<4d} {'được' if region_ok(c, r) else 'CHƯA ĐỦ'}")
    print({"KHỚP": "\nDùng lại được khớp + skin thân: chạy tiếp `chep`.", "KHỚP MỘT PHẦN": "\nChỉ một phần trùng: xem ảnh hai model chồng nhau rồi người dùng quyết; `chep` cần --du-mot-phan.",
           "KHÔNG": "\nKhông trùng thân: đặt khớp theo số đo (skill frolvy_auto_rig, bước 1)."}[v])


def cmd_chep(a):
    new = load(a.model); L = list(heroes(a.hero))
    if len(L) != 1: sys.exit("chep cần đúng một --hero (file rig .fbx có skin).")
    f, h = L[0]; c, mx = compare(new, h, a.mm / 1000); v, bad = verdict(c)
    if v == "KHÔNG" or (v != "KHỚP" and not a.du_mot_phan): sys.exit(f"{v}: chưa trùng ở {', '.join(bad)}. Không chép (KHỚP MỘT PHẦN thì thêm --du-mot-phan khi người dùng đồng ý).")
    keep, prop, drop = split_joints(h, c); weapon = {}
    if a.vu_khi:
        for s in a.vu_khi:
            w = h["joints"]["Wrist_" + s][1][:3, 3]; q = sorted(prop, key=lambda n: np.linalg.norm(h["joints"][n][1][:3, 3] - w))
            if not q or np.linalg.norm(h["joints"][q[0]][1][:3, 3] - w) > .4: sys.exit(f"Hero không có khớp vũ khí gần cổ tay {s}: thêm khớp bằng --them.")
            weapon[s] = q[0]
    J = h["joints"]; extra = json.load(open(a.them, encoding="utf8")) if a.them else []
    rows, follow = fit_rows(h, keep, new, weapon, extra)
    for n in prop: follow.setdefault(n, "DEF_Wrist_" + ("L" if J[n][1][0, 3] > 0 else "R"))
    rigid = dict(x.split("=", 1) for x in a.cung)
    ben = "_" + next(iter(weapon), "R")
    chain = {f"{r[0]}{s}" for r in extra if r[3] for s in sides(r, ben)}
    bads = [j for j in rigid.values() if j not in keep + prop and j not in chain]
    if bads: sys.exit(f"--cung: không có khớp {bads}. Có: {sorted(keep + prop) + sorted(chain)}")
    W, parts = skin(new, h, keep, drop, rigid)
    os.makedirs(a.out, exist_ok=True); name = re.sub(r"[^\w]", "_", os.path.splitext(os.path.basename(a.model[0]))[0])
    put = lambda fn, o: json.dump(o, open(os.path.join(a.out, fn), "w", encoding="utf8"), ensure_ascii=False)
    depth = lambda n: 0 if J[n][0] is None else 1 + depth(J[n][0])
    order = sorted((n for n in J if n in keep or n in prop), key=depth)          # cha trước con
    par = lambda n: (lambda p: p if p in order or p is None else drop[p])(J[n][0])
    put("xuong.json", {"khop": [[n, par(n), J[n][1].round(7).tolist(), follow[n]] for n in order], "them": [[r[0], r[1], sides(r, ben)] for r in extra if r[3]], "mot_ben": (["Weapon"] if len(weapon) == 1 else []) + [r[0] for r in extra if r[4] == "one"], "ben": ben,
                       "twist": any(x.endswith("_Twist_01") for x in follow.values())})
    json.dump(fit_doc(name, rows), open(os.path.join(a.out, name + ".fvfit"), "w"), indent=1)
    put("skin.json", {"files": new["files"], "mesh": {n: {"P": o["P"].round(6).tolist(), "W": [[[j, round(w, 5)] for j, w in d.items()] for d in o["W"]], "src": o["src"]} for n, o in W.items()}})
    tot = sum(p["dinh"] for p in parts); cnt = defaultdict(int)
    for o in W.values():
        for s in o["src"]: cnt[s] += 1
    own = [p for p in parts if p["loai"] == "LÀM RIÊNG"]
    R = [f"# Dùng lại xương {os.path.basename(f)}", "", f"Kết luận: **{v}**" + (f" (chưa trùng: {', '.join(bad)})" if bad else "") + f", đỉnh trùng lệch tối đa {mx:.2f} mm.",
         f"Khớp chép: {len(order)}" + (f"; bỏ {len(drop)} khớp phụ riêng của hero cũ ({', '.join(sorted(drop)[:8])}{'...' if len(drop) > 8 else ''})" if drop else "") + ".",
         f"Skin: {cnt['trung']} đỉnh chép đúng thân, {cnt['gan']} đỉnh lấy theo mặt gần (đồ ôm sát), {cnt['cung']} gán cứng, **{cnt['tam']} đỉnh chỉ có weight tạm** / {tot}.", "",
         "## Phải làm riêng (weight đang tạm)", "", "| Mảnh | Đỉnh | Cao từ - tới (m) | Ngang | Đang tạm theo |", "|---|---|---|---|---|"]
    R += [f"| {p['manh']} | {p['dinh']} | {p['min'][1]:.2f} - {p['max'][1]:.2f} | {p['min'][0]:.2f} - {p['max'][0]:.2f} | {p.get('tam_theo', '')} |" for p in own] or ["| (không có) | | | | |"]
    R += ["", "Mảnh cứng: chạy lại `chep` với `--cung \"<mảnh>=<khớp>\"`. Váy, tóc, áo choàng: thêm chuỗi khớp bằng `--them`, rồi chia weight theo `frolvy_rig/references/skin_rules.md`.", "",
          "## Cần nhìn lại", "", "- Khuỷu và gối: mỗi vòng lưới phải cùng một weight (skin_rules.md, \"Khuỷu ít vòng lưới\"). Skin hero cũ có lỗi thì bản chép cũng có.", "- Đáy cổ (nên theo Chest hoặc cứng theo đầu nếu cổ áo che), đũng quần, ống ủng: hero đã duyệt trước đây đều phải sửa tay ba chỗ này sau khi chép.", "- Thử nhấc đùi 60°, gập khuỷu 90°, xoay đầu 30°, hạ và giơ tay."]
    R += [f"- {p['manh']}: {p['loai']} ({p['trung']}/{p['dinh']} đỉnh trùng, cao {p['min'][1]:.2f} - {p['max'][1]:.2f} m)" for p in parts if p["loai"] not in ("LÀM RIÊNG", "chép xong") and not p["loai"].startswith("gán")]
    open(os.path.join(a.out, "BAO_CAO.md"), "w", encoding="utf8").write("\n".join(R) + "\n")
    print("\n".join(R)); print("\nĐã ghi vào", a.out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="cmd", required=True)
    for c in ("so", "chep"):
        q = sp.add_parser(c); q.add_argument("model", nargs="+"); q.add_argument("--hero", action="append", required=True); q.add_argument("--mm", type=float, default=1.0)
        if c == "chep":
            q.add_argument("--out", required=True); q.add_argument("--them"); q.add_argument("--vu-khi", choices=["R", "L", "RL"]); q.add_argument("--cung", action="append", default=[]); q.add_argument("--du-mot-phan", action="store_true")
    q = sp.add_parser("dung"); q.add_argument("out"); q.add_argument("--port", type=int, required=True); q.add_argument("--save", required=True)
    a = ap.parse_args()
    {"so": cmd_so, "chep": cmd_chep, "dung": lambda a: __import__("hero_reuse_frolvy").run(a)}[a.cmd](a)


if __name__ == "__main__":
    main()
