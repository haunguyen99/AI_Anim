"""Anim `rig_demo` của RuongBattlePass v2 (viết riêng vì rig có 3 trạng thái cửa đổi bằng attachment, rig_demo.py chung không đổi được).
Chạy: .venv/Scripts/python.exe -I work/battle_pass/spine/RuongBattlePass/build_demo.py   (chỉ ghi anim, KHÔNG đụng lưới / weight)
Thứ tự (người xem thấy lần lượt từng bộ phận, tên đoạn ở STEPS):
  A cửa đóng: rương squash, cửa quay (scaleX quanh bản lề) -> NÚM dial_c KHÔNG scale theo (noScale), mép cửa rung, núm xoay
  B cửa mở vừa: cửa quay (núm knob_h không scale), mép rung + núm lắc, 3 chốt bật ra lần lượt
  C cửa mở hẳn: cửa quay, mép rung, 3 chốt bật ra
  D không cửa: 10 xu trong rương, MỖI ĐỒNG MỘT XƯƠNG, lần lượt xoay + nhảy lên
  E 6 xu ngoài rương: lần lượt xoay + nhảy
  F cả rig cùng chuyển (về cửa đóng): rương squash, mọi xương lắc lệch pha, cuối trả setup đúng F0.
"""
import json, math, os, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "spine")); sys.path.insert(0, os.path.join(ROOT, "tools"))
import anim_kit as K
from key_reduce import reduce_keys
sys.stdout.reconfigure(encoding="utf-8")
JS = os.path.join(HERE, "ruong.json"); REL = "work/battle_pass/spine/RuongBattlePass/ruong.json"
FPS = 30
SK = json.load(open(JS, encoding="utf-8"))
BONES = [b["name"] for b in SK["bones"]]
SETUP_ATT = {s["name"]: s.get("attachment") for s in SK["slots"]}
INNER = [b for b in BONES if b in ("coin_stack5", "coin_stack4", "coin_col1", "coin_col2", "coin_col3", "coin_col4", "coin_tilt", "coin_mid1", "coin_mid2", "coin_mid3")]
OUTER = [b for b in BONES if b in ("coin_bl1", "coin_bl2", "coin_fr1", "coin_fr2", "coin_fr3", "coin_ftilt")]
assert len(INNER) == 10 and len(OUTER) == 6

STATE = {   # trạng thái cửa -> slot hiện (xu, thân luôn hiện)
    "closed": ["door_c", "dial_c"],
    "half": ["door_h", "knob_h", "bolt_h1", "bolt_h2", "bolt_h3"],
    "open": ["door_o", "bolt_o1", "bolt_o2", "bolt_o3"],
    "none": [],
}
DOOR_SLOTS = sorted({s for v in STATE.values() for s in v})

STEPS = []   # (tên, trạng thái cửa, f0, n)
t = 0
def step(name, state, n):
    global t
    STEPS.append((name, state, t, n)); t += n
    return STEPS[-1]

A1 = step("A chest squash", "closed", 20); A2 = step("A door_c swing (dial không scale)", "closed", 24); A3 = step("A door_c_tip", "closed", 16)
A4 = step("A dial_c", "closed", 16)
B1 = step("B door_h swing (knob không scale)", "half", 24); B2 = step("B door_h_tip + knob_h", "half", 20); B3 = step("B bolts_h", "half", 24)
C1 = step("C door_o swing", "open", 20); C2 = step("C door_o_tip", "open", 16); C3 = step("C bolts_o", "open", 24)
D = [step(f"D {b}", "none", 14) for b in INNER]
E = [step(f"E {b}", "none", 14) for b in OUTER]
F1 = step("F all together", "closed", 40)
N = t; F = N + 1
rot = {b: [0.0] * F for b in BONES}; tx = {b: [0.0] * F for b in BONES}; ty = {b: [0.0] * F for b in BONES}
sx = {b: [1.0] * F for b in BONES}; sy = {b: [1.0] * F for b in BONES}


def seg(s): return range(s[2], s[2] + s[3] + 1)
def u_of(s, f): return (f - s[2]) / s[3]
def bump(u): return math.sin(math.pi * u)
def wave(u, n=1, ph=0.0): return math.sin(2 * math.pi * (n * u - ph)) * math.sin(math.pi * u) ** 0.5


for f in seg(A1):
    u = u_of(A1, f); w = wave(u); c = math.cos(2 * math.pi * u)
    rot["chest"][f] = 3.5 * w; sy["chest"][f] = 1 - 0.07 * bump(u) * c; sx["chest"][f] = 1 + 0.035 * bump(u) * c
for f in seg(A2):
    u = u_of(A2, f); sx["door_c"][f] = 1 - 0.7 * bump(u)           # bản lề trái 100% -> 30% -> 100%; dial_c là con noScale nên giữ nguyên kích thước
for f in seg(A3):
    rot["door_c_tip"][f] = 12 * wave(u_of(A3, f))
for f in seg(A4):
    rot["dial_c"][f] = 40 * wave(u_of(A4, f))
for f in seg(B1):
    sx["door_h"][f] = 1 - 0.6 * bump(u_of(B1, f))
for f in seg(B2):
    u = u_of(B2, f); rot["door_h_tip"][f] = 10 * wave(u); rot["knob_h"][f] = 22 * wave(u, 1, 0.1)
for f in seg(B3):
    u = u_of(B3, f)
    for i in range(3):
        v = min(1.0, max(0.0, (u - 0.2 * i) / 0.4)); tx[f"bolt_h{i + 1}"][f] = 16 * bump(v)
for f in seg(C1):
    sx["door_o"][f] = 1 - 0.6 * bump(u_of(C1, f))
for f in seg(C2):
    rot["door_o_tip"][f] = 10 * wave(u_of(C2, f))
for f in seg(C3):
    u = u_of(C3, f)
    for i in range(3):
        v = min(1.0, max(0.0, (u - 0.2 * i) / 0.4)); tx[f"bolt_o{i + 1}"][f] = 16 * bump(v)     # cha door_o_tip hướng 180 -> x local dương = sang TRÁI thế giới (ra ngoài mép tự do)
for k, b in enumerate(INNER):                      # mỗi đồng xu một đoạn: xoay + nhảy lên (root / chest góc 0 nên ty = lên trong thế giới)
    for f in seg(D[k]):
        u = u_of(D[k], f); rot[b][f] = 25 * wave(u); ty[b][f] = 30 * bump(u)
for k, b in enumerate(OUTER):
    for f in seg(E[k]):
        u = u_of(E[k], f); rot[b][f] = 25 * wave(u); ty[b][f] = 28 * bump(u)
for f in seg(F1):
    u = u_of(F1, f); e = bump(u); c2 = math.cos(4 * math.pi * u)
    sy["chest"][f] = 1 - 0.06 * e * c2; sx["chest"][f] = 1 + 0.03 * e * c2; rot["chest"][f] = 3 * e * math.sin(4 * math.pi * u)
    for i, b in enumerate(BONES):
        if b in INNER or b in OUTER or b == "dial_c": rot[b][f] += 10 * e * math.sin(2 * math.pi * (2 * u - 0.07 * i))
    sx["door_c"][f] = 1 - 0.25 * e * (0.5 - 0.5 * c2)
z = lambda v: abs(v) < 1e-9
for b in rot:   # F0 == F cuối (loop): mọi kênh bằng setup ở hai đầu
    assert z(rot[b][0]) and z(rot[b][-1]) and z(tx[b][-1]) and z(ty[b][-1]) and z(sx[b][-1] - 1) and z(sy[b][-1] - 1), b


def build():
    bones = {}
    for b in BONES:
        tl = {}
        if any(abs(v) > 1e-6 for v in rot[b]): tl["rotate"] = reduce_keys([rot[b]], ["value"], 0.12, True)
        if any(abs(v) > 1e-6 for v in tx[b] + ty[b]): tl["translate"] = reduce_keys([tx[b], ty[b]], ["x", "y"], 0.25, True)
        if any(abs(v - 1) > 1e-6 for v in sx[b] + sy[b]): tl["scale"] = reduce_keys([sx[b], sy[b]], ["x", "y"], 0.002, True)
        if tl: bones[b] = tl
    slots = {}
    for s in DOOR_SLOTS:        # đổi trạng thái cửa theo STEPS; F0 = setup (cửa đóng)
        keys = []; prev = None
        for name, state, f0, n in STEPS:
            cur = s if s in STATE[state] else None
            if cur != prev:
                keys.append({"time": K.ktime(f0 / FPS, FPS), **({"name": cur} if cur else {})}); prev = cur
        slots[s] = {"attachment": keys}
    return {"bones": bones, "slots": slots}


if __name__ == "__main__":
    anim = build()
    K.write_anim(JS, "rig_demo", anim, "Claude gen rig_demo (RuongBattlePass v2)", skel=SK)
    try:
        urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{os.environ.get('SPINE_PORT', '8781')}/api/spine/anim", json.dumps({"json": REL, "op": "meta", "name": "rig_demo", "loop": True}).encode(),
                               {"Content-Type": "application/json"}), timeout=3).read()
    except Exception:
        pass
    print("rig_demo:", N, "F =", round(N / FPS, 2), "s |", len(anim["bones"]), "xương có key")
    for name, state, f0, n in STEPS: print(f"  F{f0:3d}-{f0 + n:3d}  {name:36s} cửa: {state}")
