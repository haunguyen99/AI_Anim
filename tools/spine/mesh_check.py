"""Soát lật / đè lưới của mọi mesh trong một anim (hoặc một tư thế bẻ thử), không cần trang Spine Live.

  python -I tools/spine/mesh_check.py <json> --anim idle                 mọi frame
  python -I tools/spine/mesh_check.py <json> --pose arm_R1=45,head=-10   góc local cộng thêm; "hip.y=-20" = dời
Tỉ lệ = diện tích có dấu của tam giác so với tư thế gốc: < 0 lật, < 0.2 sắp đè, > 2.5 giãn mạnh. In tam giác tệ nhất (toạ độ skeleton).
Tính: xoay / dời / scale, inherit noScale, IK 2 xương. Cả lưới lật gương (scale âm) không tính là lỗi. KHÔNG tính: physics, path, transform constraint, deform, inherit khác.
"""
import argparse
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim_kit as K  # noqa: E402


def worlds(sk, rot, tr, sc):
    """ma trận thế giới 3x3 của mọi xương; rot / tr / sc(tên) = phần cộng thêm / nhân thêm của anim."""
    B = {b["name"]: b for b in sk["bones"]}
    ang = {n: b.get("rotation", 0) + rot(n) for n, b in B.items()}

    def run():
        M = {}
        for b in sk["bones"]:
            n = b["name"]
            a, t, s = math.radians(ang[n]), tr(n), sc(n)
            s = s[0] * b.get("scaleX", 1), s[1] * b.get("scaleY", 1)
            c, z = math.cos(a), math.sin(a)
            m = np.array([[c * s[0], -z * s[1], b.get("x", 0) + t[0]], [z * s[0], c * s[1], b.get("y", 0) + t[1]], [0, 0, 1.]])
            p = M.get(b.get("parent"))
            if p is None:
                M[n] = m
            elif b.get("inherit", "normal") == "normal":
                M[n] = p @ m
            else:   # noScale: vị trí theo cha, trục cha bỏ scale
                q = p.copy()
                u = p[:2, 0] / max(np.hypot(*p[:2, 0]), 1e-9)
                q[:2, 0], q[:2, 1] = u, (-u[1], u[0])
                M[n] = q @ m
                M[n][:2, 2] = (p @ m[:, 2])[:2]
        return M
    M = run()
    for k in sorted(sk.get("ik", []), key=lambda i: i.get("order", 0)):
        if len(k["bones"]) != 2:
            continue
        a, b = k["bones"]
        x, e, h = M[k["target"]][:2, 2], M[b][:2, 2], M[a][:2, 2]
        l1, l2 = math.dist(h, e), B[b]["length"] * np.hypot(*M[b][:2, 0])
        d = min(max(math.dist(h, x), abs(l1 - l2) + 1e-6), l1 + l2 - 1e-6)
        A = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
        sg = -1 if k.get("bendPositive", True) else 1
        w1 = math.atan2(x[1] - h[1], x[0] - h[0]) + sg * A
        cur = math.atan2(e[1] - h[1], e[0] - h[0])
        ang[a] += math.degrees(w1 - cur)
        M = run()
        e = M[b][:2, 2]
        ang[b] += math.degrees(math.atan2(x[1] - e[1], x[0] - e[0]) - math.atan2(M[b][1, 0], M[b][0, 0]))
        M = run()
    return [M[b["name"]] for b in sk["bones"]]


def verts(at, M):
    v, o, i = at["vertices"], [], 0
    while i < len(v):
        n = v[i]
        i += 1
        p = np.zeros(2)
        for _ in range(n):
            j, x, y, w = v[i:i + 4]
            p += w * (M[j] @ [x, y, 1])[:2]
            i += 4
        o.append(p)
    return np.array(o)


def area(P, T):
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    return .5 * ((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0])


def check(sk, poses):
    """poses: danh sách ma trận từ worlds() -> {slot: số liệu}."""
    M0 = worlds(sk, lambda n: 0, lambda n: (0, 0), lambda n: (1, 1))
    out = {}
    for s, ats in sk["skins"][0]["attachments"].items():
        for at in ats.values():
            if at.get("type") != "mesh" or len(at["vertices"]) == len(at["uvs"]):
                continue
            T = np.array(at["triangles"]).reshape(-1, 3)
            P0 = verts(at, M0)
            a0 = area(P0, T)
            T, a0 = T[np.abs(a0) > 8], a0[np.abs(a0) > 8]
            q = np.array([area(verts(at, M), T) / a0 for M in poses])
            md = np.median(q, 1)   # cả lưới lật gương cố ý (đầu ngoái: scale âm): xét theo chiều của số đông, bỏ frame đang đi qua 0
            q = np.where(np.abs(md[:, None]) < .35, 1., np.where(md[:, None] < 0, -q, q))
            f, t = np.unravel_index(q.argmin(), q.shape)
            out[s] = dict(tris=len(T), lat=int((q < 0).any(0).sum()), de=int((q < .2).any(0).sum()), nho=round(float(q.min()), 2),
                          lon=round(float(q.max()), 2), frame=int(f), tai=[round(float(z)) for z in P0[T[t]].mean(0)])
    return out


def anim_poses(sk, name):
    A = sk["animations"][name]
    N = round(K.anim_len(A) * K.FPS)
    g = {}
    for b, tl in A.get("bones", {}).items():
        if "rotate" in tl:
            g[b, "r"] = K.spine_curve([dict(k, value=k.get("value", 0)) for k in tl["rotate"]])
        for k, d in (("translate", 0), ("scale", 1)):
            if k in tl:
                ks = [dict(q, x=q.get("x", d), y=q.get("y", d)) for q in tl[k]]
                g[b, k] = K.spine_curve(ks, "x"), K.spine_curve(ks, "y")
    pair = lambda k, d, f: (lambda b: tuple(h(f) for h in g[b, k]) if (b, k) in g else (d, d))
    return [worlds(sk, lambda b: g[b, "r"](f) if (b, "r") in g else 0, pair("translate", 0, f), pair("scale", 1, f)) for f in range(N + 1)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("json")
    ap.add_argument("--anim")
    ap.add_argument("--pose", action="append", default=[])
    a = ap.parse_args()
    sk = K.load(a.json)
    jobs = [(a.anim, anim_poses(sk, a.anim))] if a.anim else []
    names = {b["name"] for b in sk["bones"]}
    for p in a.pose:
        r, t = {}, {}
        for z in p.split(","):
            k, v = z.split("=")
            b, _, ax = k.partition(".")
            if b not in names:
                raise SystemExit("không có xương " + b)
            if ax:
                x, y = t.get(b, (0, 0))
                t[b] = (float(v), y) if ax == "x" else (x, float(v))
            else:
                r[b] = float(v)
        jobs.append((p, [worlds(sk, lambda n: r.get(n, 0), lambda n: t.get(n, (0, 0)), lambda n: (1, 1))]))
    bad = 0
    for nm, ps in jobs:
        res = check(sk, ps)
        bad += sum(v["lat"] for v in res.values())
        print("%s (%d tư thế): %d lật, %d đè" % (nm, len(ps), sum(v["lat"] for v in res.values()), sum(v["de"] for v in res.values())))
        for s, v in sorted(res.items(), key=lambda i: i[1]["nho"]):
            print("  %-16s %3d tam giác · lật %d · đè %d · tỉ lệ %.2f..%.2f · tệ nhất F%d tại %s" % (s, v["tris"], v["lat"], v["de"], v["nho"], v["lon"], v["frame"], v["tai"]))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
