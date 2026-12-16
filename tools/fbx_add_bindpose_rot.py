"""Thêm BindPose cho FBX ASCII xuất từ Frolvy khi xương CÓ xoay (PreRotation / Lcl Rotation khác 0).
fbx_add_bindpose.py chỉ chạy được với xương không xoay (Pet); bộ xương team kiểu Windy có xoay nên cần bản này.
Pose = ma trận thế giới của từng xương (T * Rpre * Rlcl, scale 1) tại pose hiện tại của file (frame 0, tư thế bind),
mỗi mesh = ma trận đơn vị. Frolvy không ghi Pose; Unity đọc bindpose = 0 thì mesh skin vỡ (Pebble Turtle 2026-11-12).
usage: python3 -I tools/fbx_add_bindpose_rot.py in.fbx out.fbx"""
import importlib.util, math, os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("k", os.path.join(here, "fbx_ascii_keep.py"))
k = importlib.util.module_from_spec(spec); spec.loader.exec_module(k)


def rot(deg):                                   # FBX Euler XYZ: R = Rz * Ry * Rx
    x, y, z = [math.radians(a) for a in deg]
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    Rx = [[1, 0, 0], [0, cx, -sx], [0, sx, cx]]; Ry = [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]; Rz = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]
    return mm(Rz, mm(Ry, Rx))


def mm(A, B):
    return [[sum(A[i][n] * B[n][j] for n in range(3)) for j in range(3)] for i in range(3)]


def mv(A, v):
    return [sum(A[i][n] * v[n] for n in range(3)) for i in range(3)]


t = open(sys.argv[1], encoding="utf-8").read()
lines, objs, conns = k.parse(t)
models = {o["id"]: o for o in objs if o["type"] == "Model"}
parent = {a: b for _, kind, a, b in conns if kind == "OO" and a in models and b in models}


def prop(o, name, default):
    blk = "\n".join(lines[o["span"][0]:o["span"][1] + 1])
    m = re.search(r'P: "%s"[^\n]*"A",([^\n]*)' % re.escape(name), blk)
    return [float(x) for x in m.group(1).split(",")] if m else default


cache = {}


def world(i):
    if i in cache:
        return cache[i]
    o = models[i]
    T = prop(o, "Lcl Translation", [0, 0, 0]); R = rot(prop(o, "Lcl Rotation", [0, 0, 0])); Pre = prop(o, "PreRotation", None)
    S = prop(o, "Lcl Scaling", [1, 1, 1])
    assert all(abs(s - 1) < 1e-6 for s in S), ("scale not 1", o["name"])
    if Pre:
        R = mm(rot(Pre), R)
    j = parent.get(i)
    if j is None:
        out = (R, T)
    else:
        Rp, Tp = world(j)
        Tw = mv(Rp, T)
        out = (mm(Rp, R), [Tp[n] + Tw[n] for n in range(3)])
    cache[i] = out
    return out


nodes = []
for i, o in models.items():
    if o["sub"] == "Mesh":
        m = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
    else:
        R, T = world(i)
        m = [R[0][0], R[1][0], R[2][0], 0, R[0][1], R[1][1], R[2][1], 0, R[0][2], R[1][2], R[2][2], 0, T[0], T[1], T[2], 1]
    nodes.append("\t\tPoseNode:  {\n\t\t\tNode: %d\n\t\t\tMatrix: *16 {\n\t\t\t\ta: %s\n\t\t\t}\n\t\t}\n" % (i, ",".join("%.6f" % x for x in m)))
pose = '\tPose: 1999999, "Pose::BIND_POSES", "BindPose" {\n\t\tType: "BindPose"\n\t\tVersion: 100\n\t\tNbPoseNodes: %d\n%s\t}\n' % (len(nodes), "".join(nodes))
text = "\n".join(lines)
text = re.sub(r'(\nObjects:  \{\n)', lambda m: m.group(1) + pose, text, count=1)
text = re.sub(r'(\tObjectType: "GlobalSettings" \{\s*\n\t\tCount: 1\n\t\})', lambda m: m.group(1) + '\n\tObjectType: "Pose" {\n\t\tCount: 1\n\t}', text, count=1)
m = re.search(r'Definitions:  \{\n\tVersion: 100\n\tCount: (\d+)', text)
text = text.replace(m.group(0), m.group(0).replace("Count: " + m.group(1), "Count: %d" % (int(m.group(1)) + 1)), 1)
open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(text)
print("pose nodes", len(nodes))
