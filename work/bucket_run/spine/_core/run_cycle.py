"""Anim `run` (chạy tại chỗ, loop) cho 3 xô chạy. Chạy:  ~/venvs/anim/bin/python -I run_cycle.py Blue|Purple|Yellow [--dry]
Mọi giá trị là ĐỘ LỆCH so với tư thế setup (setup = tư thế bước dài của ảnh gốc, pha 0 = chân trước ra trước, chân sau ra sau).
Pha φ = 2π f / T. Chân / tay đối pha (φ + π); nảy thân 2 lần mỗi chu kỳ (thấp ở 2 tư thế chạm đất φ = 0, π; cao ở tư thế qua φ = π/2, 3π/2);
vật mềm (hạt, tai nghe, tóc, bàn tay) trễ pha so với thân. Lên key bằng key_reduce (ít key, nối vòng)."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "spine")); sys.path.insert(0, os.path.join(ROOT, "tools"))
import anim_kit as K
from key_reduce import reduce_keys
FPS = 30
# T = số frame một chu kỳ (hai bước); k = hệ số biên độ chân tay; bob = nảy thân (px)
CHAR = {"Blue": dict(T=20, k=1.0, bob=3.0), "Purple": dict(T=24, k=1.0, bob=3.2), "Yellow": dict(T=28, k=1.0, bob=3.6)}

def build(sk, P):
    T, k, bob = P["T"], P["k"], P["bob"]
    names = {b["name"] for b in sk["bones"]}
    pi = math.pi; c = math.cos; s = math.sin
    R = {}; TR = {}; SC = {}
    def rot(n, f):
        if n in names: R[n] = [f(2 * pi * i / T) for i in range(T + 1)]
    def trn(n, fx, fy):
        if n in names: TR[n] = ([fx(2 * pi * i / T) for i in range(T + 1)], [fy(2 * pi * i / T) for i in range(T + 1)])
    def scl(n, fx, fy):
        if n in names: SC[n] = ([fx(2 * pi * i / T) for i in range(T + 1)], [fy(2 * pi * i / T) for i in range(T + 1)])
    # thân: nảy (x cục bộ của hip = hướng lên), nén ở chạm đất, giãn ở tư thế qua
    trn("hip", lambda p: bob * (1 - c(2 * p)) / 2, lambda p: 0)
    rot("hip", lambda p: 2.5 * k * c(p))                                   # xoay hông theo bước
    rot("body", lambda p: -2.2 * c(2 * p) - 1.5 * c(p))                    # ngả tới ở lúc đẩy, vặn ngược hông
    scl("body", lambda p: 0.975 + 0.05 * (1 - c(2 * p)) / 2, lambda p: 1.0 - 0.012 * (1 - c(2 * p)) / 2)
    rot("grain", lambda p: 5.0 * s(2 * p - 1.1))
    trn("grain", lambda p: 1.2 * s(2 * p - 1.6), lambda p: 0)
    # chân: đối pha. thigh_F: pha 0 ra trước (setup), π ra sau; thigh_B ngược lại
    rot("thigh_F", lambda p: -37 * k * (1 - c(p)) + 6 * k * s(2 * p))
    rot("thigh_B", lambda p: +37 * k * (1 - c(p)) - 6 * k * s(2 * p))
    rot("foot_F", lambda p: 22 * k * c(p - 1.0) - 10 * k)
    rot("foot_B", lambda p: 22 * k * c(p + pi - 1.0) - 10 * k)
    # tay: đối pha với chân cùng bên
    rot("upper_B", lambda p: 48 * k * (1 - c(p)) / 2)
    rot("forearm_B", lambda p: 26 * k * (1 - c(p - 0.8)) / 2 - 8 * k)
    rot("arm_F", lambda p: 20 * k * (1 - c(p)) / 2)
    rot("hand_F", lambda p: 14 * k * s(p - 0.6))
    # mặt, tóc, tai nghe: trễ pha
    rot("hp", lambda p: 2.2 * s(2 * p - 0.9)); trn("hp", lambda p: 0, lambda p: 0.8 * s(2 * p - 1.2))
    for i, (n, a, lag) in enumerate([("hair1", 5.0, 0.9), ("hair2", 8.0, 1.7), ("hair3", 11.0, 2.5)]):
        rot(n, lambda p, a=a, lag=lag: a * s(2 * p - lag) + 0.5 * a * s(p - lag))
    rot("brow", lambda p: 3.0 * s(2 * p - 0.8)); trn("brow", lambda p: 0, lambda p: 0.6 * s(2 * p - 1.0))
    trn("mouth", lambda p: 0, lambda p: 0.9 * s(2 * p - 1.4)); rot("mouth", lambda p: 2.0 * s(2 * p - 1.4))
    trn("pupil", lambda p: 0.5 * s(2 * p - 0.6), lambda p: 0.5 * s(2 * p - 1.2))
    trn("nose", lambda p: 0, lambda p: 0.5 * s(2 * p - 1.0))
    anim = {"bones": {}}
    for n in sorted(set(R) | set(TR) | set(SC), key=lambda x: [b["name"] for b in sk["bones"]].index(x)):
        tl = {}
        if n in R: tl["rotate"] = reduce_keys([R[n]], ["value"], 0.1, True)
        if n in TR: tl["translate"] = reduce_keys([TR[n][0], TR[n][1]], ["x", "y"], 0.12, True)
        if n in SC: tl["scale"] = reduce_keys([SC[n][0], SC[n][1]], ["x", "y"], 0.002, True)
        anim["bones"][n] = tl
    return anim

if __name__ == "__main__":
    name = sys.argv[1]; path = os.path.join(HERE, "..", name, name + ".json")
    sk = K.load(path); anim = build(sk, CHAR[name])
    if "--dry" in sys.argv: print(json.dumps(anim)[:300]); sys.exit()
    # luật Spine Live: kiểm key người dùng sửa trong anim `run` trước khi ghi đè
    old = sk.get("animations", {}).get("run")
    K.write_anim(path, "run", anim, "Claude gen run (chạy tại chỗ)", skel=sk)
    import urllib.request
    rel = os.path.relpath(os.path.abspath(path), ROOT).replace(os.sep, "/")
    try:
        urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8781/api/spine/anim", json.dumps({"json": rel, "op": "meta", "name": "run", "loop": True}).encode(), {"Content-Type": "application/json"}), timeout=3).read()
    except Exception as e: print("meta loop:", e)
    print(name, "run", CHAR[name]["T"], "F,", sum(len(v) for t in anim["bones"].values() for v in t.values()), "key")
