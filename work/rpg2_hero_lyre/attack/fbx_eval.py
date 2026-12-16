# Đánh giá FBX nhị phân đã parse (fbx_bin.py): thế giới từng joint theo frame. Thuần Python.
import json, math, bisect
TICK = 46186158000
ORD = ["XYZ", "XZY", "YZX", "YXZ", "ZXY", "ZYX"]
def mm(a, b): return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def tr(a): return [[a[j][i] for j in range(3)] for i in range(3)]
def eul(r, order=0):
    rx, ry, rz = [math.radians(x) for x in r]
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    M = {"X": [[1, 0, 0], [0, cx, -sx], [0, sx, cx]], "Y": [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], "Z": [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]}
    o = ORD[int(order)]
    return mm(M[o[2]], mm(M[o[1]], M[o[0]]))
def interp(t, v, x):
    if x <= t[0]: return v[0]
    if x >= t[-1]: return v[-1]
    i = bisect.bisect_right(t, x) - 1
    return v[i] + (v[i + 1] - v[i]) * (x - t[i]) / (t[i + 1] - t[i])
def load(path):
    ver, top = json.load(open(path))
    obj = [n for n in top if n[0] == 'Objects'][0][2]
    con = [n for n in top if n[0] == 'Connections'][0][2]
    models, curves, nodes = {}, {}, {}
    for n in obj:
        if n[0] == 'Model':
            props = {}
            for p in [k for k in n[2] if k[0] == 'Properties70'][0][2]:
                if p[0] == 'P': props[p[1][0]] = [x for x in p[1][4:] if isinstance(x, (int, float))]
            models[n[1][0]] = dict(id=n[1][0], name=n[1][1].split('\x00')[0], props=props)
        elif n[0] == 'AnimationCurve':
            kt = [k for k in n[2] if k[0] == 'KeyTime'][0][1][0]; kv = [k for k in n[2] if k[0] == 'KeyValueFloat'][0][1][0]
            curves[n[1][0]] = ([x / TICK for x in kt], kv)
        elif n[0] == 'AnimationCurveNode': nodes[n[1][0]] = n[1][1]
    par, nprop, cof = {}, {}, {}
    for c in con:
        kind, a, b = c[1][0], c[1][1], c[1][2]
        p = c[1][3] if len(c[1]) > 3 else None
        if kind == 'OO' and a in models and b in models: par[a] = b
        if kind == 'OP' and a in nodes and b in models: nprop[a] = (b, p)
        if kind == 'OP' and a in curves and b in nodes: cof.setdefault(b, {})[p] = a
    for nid, (mid, prop) in nprop.items():
        ch = cof.get(nid, {})
        if all(k in ch for k in ('d|X', 'd|Y', 'd|Z')):
            models[mid].setdefault('anim', {})[prop] = [curves[ch[k]] for k in ('d|X', 'd|Y', 'd|Z')]
    byname = {m['name']: m for m in models.values()}
    return models, par, byname
def val(m, prop, sec, d):
    v = list(m['props'].get(prop, d))[:3]
    a = m.get('anim', {}).get(prop)
    if a:
        for i in range(3): v[i] = interp(a[i][0], a[i][1], sec)
    return v
def local(m, sec):
    T = val(m, 'Lcl Translation', sec, [0, 0, 0]); R = val(m, 'Lcl Rotation', sec, [0, 0, 0]); S = val(m, 'Lcl Scaling', sec, [1, 1, 1])
    pre = eul(m['props'].get('PreRotation', [0, 0, 0])[:3]); post = eul(m['props'].get('PostRotation', [0, 0, 0])[:3])
    Rm = mm(pre, mm(eul(R, m['props'].get('RotationOrder', [0])[0]), tr(post)))
    return [[Rm[i][j] * S[j] for j in range(3)] for i in range(3)], T
def world(models, par, m, sec):
    R, T = local(m, sec)
    if m['id'] in par:
        Rp, Tp = world(models, par, models[par[m['id']]], sec)
        return mm(Rp, R), [sum(Rp[i][k] * T[k] for k in range(3)) + Tp[i] for i in range(3)]
    return R, T
