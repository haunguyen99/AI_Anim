"""Redraw Frolvy rig controls at set sizes (second time this was needed -> one tool; Hero Axe 2026-11-12, Pyromancer
2026-11-13: snug rings caught props / cm models -> chest 1.2 m, neck 5 cm, ankle ring centred between the feet).

    import ctl_rings as CR
    CR.apply(api, {"CTL_Chest_M": 72, "CTL_Shoulder_*": 24, ...}, keep={"CTL_IKWrist_*": "hand", "CTL_IKAnkle_*": "self"})
    CR.tidy(api)       # centre rings to x = 0, left = mirror of right

Sizes are diameters in scene units. A ring control (circle, any CV count) is redrawn as a circle of that diameter in
its own plane (the local axis its CVs spread least along = the normal), centred on the control's pivot. Controls in
`keep` keep their shape and are only scaled: "self" about their own shape centre, "hand" about the centre of
DEF_Wrist..DEF_MiddleFinger4 (IK hand boxes). Each changed control gets snug = 1 / fitScale = 6 so Snug / Fit Controls
leave it alone. Python only (Frolvy has no numpy)."""
import math


def _world(api, c):
    m = api.world_matrix(c); p = api.curve_points(c)
    W = [[m[0]*p[i]+m[4]*p[i+1]+m[8]*p[i+2]+m[12], m[1]*p[i]+m[5]*p[i+1]+m[9]*p[i+2]+m[13],
          m[2]*p[i]+m[6]*p[i+1]+m[10]*p[i+2]+m[14]] for i in range(0, len(p), 3)]
    return m, p, W


def _to_local(m, w):
    d = [w[k] - m[12 + k] for k in range(3)]
    sc = [math.sqrt(sum(m[c*4+r] ** 2 for r in range(3))) or 1.0 for c in range(3)]
    return [sum(m[c*4+r] * d[r] for r in range(3)) / (sc[c] ** 2) for c in range(3)]


def _names(api, key):
    have = set(api.ls("Curve"))
    return [n for n in ([key.replace("*", s) for s in ("L", "R")] if "*" in key else [key]) if n in have]


def _mark(api, c):
    for a, v in (("snug", 1.0), ("fitScale", 6.0)):
        if api.attr_info(c, a):
            api.set_attr(c + "." + a, v)
        else:
            api.add_attr(c, a, v, 0, 0, "float", "", False)


def span(api, c):
    _, _, W = _world(api, c)
    return max(max(w[k] for w in W) - min(w[k] for w in W) for k in range(3))


def apply(api, sizes, keep=None):
    keep = keep or {}
    kept = {n: how for key, how in keep.items() for n in _names(api, key)}
    done = []
    for key, size in sizes.items():
        for c in _names(api, key):
            m, p, W = _world(api, c); n = len(p) // 3
            old = max(max(w[k] for w in W) - min(w[k] for w in W) for k in range(3))
            L = [p[i:i + 3] for i in range(0, len(p), 3)]
            if c in kept:
                f = size / old if old > 1e-6 else 1.0
                own = [(min(q[k] for q in L) + max(q[k] for q in L)) / 2 for k in range(3)]
                ctr = own
                if kept[c] == "hand":     # move the box onto the hand, not only scale it
                    s = c[-2:]
                    a, b = api.world_matrix("DEF_Wrist" + s), api.world_matrix("DEF_MiddleFinger4" + s)
                    ctr = _to_local(m, [(a[12 + k] + b[12 + k]) / 2 for k in range(3)])
                new = [ctr[k] + (q[k] - own[k]) * f for q in L for k in range(3)]
            else:
                spread = [max(q[k] for q in L) - min(q[k] for q in L) for k in range(3)]
                nrm = spread.index(min(spread)); u, v = [k for k in range(3) if k != nrm]
                sc = [math.sqrt(sum(m[cc*4+r] ** 2 for r in range(3))) or 1.0 for cc in range(3)]
                r = size / 2.0
                closed = n > 2 and math.dist(L[0], L[-1]) < 1e-4 * max(1.0, old)
                steps = n - 1 if closed else n
                new = []
                for i in range(n):
                    t = 2 * math.pi * (i % steps) / steps
                    q = [0.0, 0.0, 0.0]; q[u] = r * math.cos(t) / sc[u]; q[v] = r * math.sin(t) / sc[v]
                    new += q
            api.set_curve_points(c, list(range(n)), new)
            _mark(api, c)
            done.append((c, round(old, 1), size))
    return done


def tidy(api, centre=("CTL_Main", "CTL_Root_M", "CTL_RootX_M", "CTL_Spine1_M", "CTL_Chest_M", "CTL_IKMid_M",
                       "CTL_IKChest_M", "CTL_Neck_M", "CTL_Head_M", "CTL_HipSwinger_M")):
    """Centre rings on x = 0 (bounding-box centre); left controls = mirror of the right ones."""
    names = set(api.ls("Curve")); out = []
    for c in centre:
        if c not in names:
            continue
        m, p, W = _world(api, c)
        cx = (max(w[0] for w in W) + min(w[0] for w in W)) / 2
        api.set_curve_points(c, list(range(len(W))), [x for w in W for x in _to_local(m, [w[0] - cx, w[1], w[2]])])
        out.append((c, round(cx, 2)))
    for c in sorted(names):
        if c.startswith("CTL_") and c.endswith("_R") and c[:-2] + "_L" in names:
            l = c[:-2] + "_L"
            if len(api.curve_points(l)) != len(api.curve_points(c)):
                continue
            _, _, W = _world(api, c); ml = api.world_matrix(l)
            api.set_curve_points(l, list(range(len(W))), [x for w in W for x in _to_local(ml, [-w[0], w[1], w[2]])])
            out.append((l, "mirrored"))
    return out
