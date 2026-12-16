# Soi giải phẫu từng frame cho Hero_Lyre Attack (thuần Python). Vào: ref_sw/anat_world43.json (ma trận thế giới 4x4 cột từng khớp, 41 frame).
# Đo: khuỷu/gối (gập, duỗi quá, hướng gối), xoắn/gập từng khớp so idle f0 (giới hạn tools/joint_rules/biped.json, tự nới tới giá trị idle),
# xoắn ống tay, chân (độ dài, chạm đất, trượt), tay xuyên thân, đàn, tốc độ xoay mỗi frame. PYTHONPATH=. python3 anatomy_check.py
import json, math
W = {int(f): d for f, d in json.load(open('ref_sw/anat_world43.json')).items()}
LIM = json.load(open('/home/ngocvb/Projects/AI_animation/tools/joint_rules/biped.json'))['limits']['defaults']
def R(m): return [[m[c * 4 + r] for c in range(3)] for r in range(3)]
def P(m): return m[12:15]
def mm(a, b): return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def T(a): return [[a[j][i] for j in range(3)] for i in range(3)]
def sub(a, b): return [x - y for x, y in zip(a, b)]
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def n(a): return math.sqrt(dot(a, a))
def unit(a): k = n(a); return [x / k for x in a]
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def ang(a, b): return math.degrees(math.acos(max(-1, min(1, dot(unit(a), unit(b))))))
def quat(M):
    t = M[0][0] + M[1][1] + M[2][2]
    if t > 0:
        s = math.sqrt(t + 1) * 2; return [(M[2][1] - M[1][2]) / s, (M[0][2] - M[2][0]) / s, (M[1][0] - M[0][1]) / s, s / 4]
    i = max(range(3), key=lambda k: M[k][k]); j, k = (i + 1) % 3, (i + 2) % 3
    s = math.sqrt(max(M[i][i] - M[j][j] - M[k][k] + 1, 1e-12)) * 2; q = [0, 0, 0, 0]
    q[i] = s / 4; q[j] = (M[j][i] + M[i][j]) / s; q[k] = (M[k][i] + M[i][k]) / s; q[3] = (M[k][j] - M[j][k]) / s; return q
def swing_twist(D):
    """D: xoay cục bộ (trục xương = +X). Trả (twist độ quanh X, gập quanh Z, dạng quanh Y) theo phân rã swing-twist."""
    q = quat(D)
    tw = 2 * math.degrees(math.atan2(q[0], q[3])); tw = (tw + 180) % 360 - 180
    a = math.atan2(q[0], q[3]); tq = [math.sin(a), 0, 0, math.cos(a)]   # xoắn thuần quanh X
    # swing = D * twist^-1
    tm = [[1, 0, 0], [0, math.cos(2 * a), -math.sin(2 * a)], [0, math.sin(2 * a), math.cos(2 * a)]]
    S = mm(D, T(tm))
    # swing đưa +X tới S*X: gập quanh Z = góc của hình chiếu xuống mặt XY, dạng quanh Y = mặt XZ
    v = [S[0][0], S[1][0], S[2][0]]
    flex = math.degrees(math.atan2(v[1], v[0])); abd = math.degrees(math.atan2(-v[2], v[0]))
    return tw, flex, abd
PAR = {'Spine1_M': 'Root_M', 'Chest_M': 'Spine1_M', 'Neck_M': 'Chest_M', 'Head_M': 'Neck_M', 'Scapula_R': 'Chest_M', 'Shoulder_R': 'Scapula_R', 'Elbow_R': 'Shoulder_R', 'Wrist_R': 'Elbow_R',
       'Scapula_L': 'Chest_M', 'Shoulder_L': 'Scapula_L', 'Elbow_L': 'Shoulder_L', 'Wrist_L': 'Elbow_L', 'Hip_R': 'Root_M', 'Knee_R': 'Hip_R', 'Ankle_R': 'Knee_R', 'Hip_L': 'Root_M', 'Knee_L': 'Hip_L', 'Ankle_L': 'Knee_L'}
def local(f, j): return mm(T(R(W[f][PAR[j]])), R(W[f][j]))
def delta(f, j): return mm(T(local(0, j)), local(f, j))      # so với idle f0

QD = json.load(open('ref_sw/v3_Q.json')); JWD = json.load(open('ref_sw/v3_idle.json'))['joints']
def Eul(v):
    def Rax(ax, a):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return [[[1, 0, 0], [0, c, -s], [0, s, c]], [[c, 0, s], [0, 1, 0], [-s, 0, c]], [[c, -s, 0], [s, c, 0], [0, 0, 1]]][ax]
    return mm(Rax(2, v[2]), mm(Rax(1, v[1]), Rax(0, v[0])))
REST = {}
for j, q in QD.items():
    if j in PAR:
        Lid = mm(T(R(JWD[PAR[j]])), R(JWD[j]))
        QEQ = mm(q['Q'], mm(T(Eul(q['e0'])), T(q['Q'])))
        REST[j] = mm(Lid, QEQ)
def delta_idle(f, j): return mm(T(local(0, j)), local(f, j))
def delta(f, j):
    if j in REST: return mm(T(REST[j]), local(f, j))      # so với REST (zero control) = đúng quy ước hộp giới hạn
    return delta_idle(f, j)
issues = []
def flag(f, what): issues.append((f, what))
# ---- 1. xoắn / gập khớp so với idle + giới hạn ----
def limit(j):
    b = j[:-2] if j[-2:] in ('_L', '_R') else j
    return LIM.get(j) or LIM.get(b)
print('== Khớp: gập / dạng / xoắn (độ) so với REST; lệch tối đa so với idle; cờ khi vượt giới hạn đã nới tới idle ==')
worst = {}
for j in PAR:
    L = limit(j)
    tw0, fl0, ab0 = swing_twist(delta(0, j)); v0 = (fl0, ab0, tw0)
    mx = [0, 0, 0]
    for f in range(44):
        tw, fl, ab = swing_twist(delta(f, j))
        for i, v in enumerate((fl, ab, tw)):
            if abs(v - v0[i]) > abs(mx[i]): mx[i] = v - v0[i]
        if L and j in REST:
            for i, (v, lo, hi, nm) in enumerate(((fl, L[0], L[1], 'gập'), (ab, L[2], L[3], 'dạng'), (tw, L[4], L[5], 'xoắn'))):
                lo2 = min(lo, v0[i]); hi2 = max(hi, v0[i])          # nới tới giá trị idle (P0)
                if v < lo2 - 3 or v > hi2 + 3: flag(f, '%s %s %.0f° (idle %.0f, giới hạn %d..%d)' % (j, nm, v, v0[i], lo, hi))
    worst[j] = mx
    print('%-11s lệch so idle: gập %4.0f  dạng %4.0f  xoắn %4.0f' % (j, mx[0], mx[1], mx[2]), '| idle(rest)', [round(x) for x in v0], '| giới hạn', L)
# ---- 2. khuỷu / gối ----
print('\n== Khuỷu / gối: góc gập (180 = duỗi thẳng) ==')
for s in 'LR':
    for jn, a, b, c in (('Elbow', 'Shoulder', 'Elbow', 'Wrist'), ('Knee', 'Hip', 'Knee', 'Ankle')):
        A, B, C = a + '_' + s, b + '_' + s, c + '_' + s
        vals = []
        for f in range(44):
            vals.append(ang(sub(P(W[f][A]), P(W[f][B])), sub(P(W[f][C]), P(W[f][B]))))
            if vals[-1] > 176: flag(f, '%s_%s duỗi quá thẳng %.0f°' % (jn, s, vals[-1]))
            if jn == 'Elbow' and vals[-1] < 40: flag(f, 'Elbow_%s gập quá %.0f°' % (s, vals[-1]))
            if jn == 'Knee' and vals[-1] < 60: flag(f, 'Knee_%s gập quá %.0f°' % (s, vals[-1]))
        print('%s_%s min %3.0f max %3.0f | f0 %3.0f' % (jn, s, min(vals), max(vals), vals[0]))
# hướng gối: gối nhô ra trước theo hướng bàn chân
print('\n== Hướng gối so với mũi chân (độ lệch ngang; > 60 = gối vẹo) ==')
for s in 'LR':
    bad = []
    for f in range(44):
        hip, kn, an, toe = [P(W[f][x + '_' + s]) for x in ('Hip', 'Knee', 'Ankle', 'Toes')]
        u = unit(sub(an, hip)); kv = sub(kn, hip); kp = sub(kv, [x * dot(kv, u) for x in u])
        fw = sub(toe, an); fw = [fw[0], 0, fw[2]]; kp = [kp[0], 0, kp[2]]
        if n(kp) > 1.5 and n(fw) > 1:
            a = ang(kp, fw); bad.append((f, round(a)))
            if a > 70: flag(f, 'Knee_%s hướng lệch mũi chân %.0f°' % (s, a))
    print(s, 'max', max(b for f, b in bad) if bad else '-', [x for x in bad if x[1] > 70][:8])
# ---- 3. chân: độ dài, chạm đất, trượt ----
print('\n== Chân: tầm với, chạm đất, trượt ==')
for s in 'LR':
    L = n(sub(P(W[0]['Hip_' + s]), P(W[0]['Knee_' + s]))) + n(sub(P(W[0]['Knee_' + s]), P(W[0]['Ankle_' + s])))
    toe0 = P(W[0]['Toes_' + s])[1]; an0 = P(W[0]['Ankle_' + s])[1]
    mxr = 0; low = 1e9; slide = []
    for f in range(44):
        d = n(sub(P(W[f]['Hip_' + s]), P(W[f]['Ankle_' + s]))); mxr = max(mxr, d / L)
        ty = P(W[f]['Toes_' + s])[1]; ay = P(W[f]['Ankle_' + s])[1]; low = min(low, ty, ay)
        if ty < toe0 - 0.8: flag(f, 'Toes_%s lún đất %.1f cm' % (s, toe0 - ty))
        if f < 40:
            p0, p1 = P(W[f]['Toes_' + s]), P(W[f + 1]['Toes_' + s])
            h = math.hypot(p1[0] - p0[0], p1[2] - p0[2])
            if p0[1] < toe0 + 1.0 and p1[1] < toe0 + 1.0 and h > 2.0: slide.append((f, round(h, 1)))
    print(s, 'độ duỗi lớn nhất %.0f%% chân' % (mxr * 100), '| điểm thấp nhất y=%.1f (idle toe %.1f)' % (low, toe0), '| trượt (cm/frame khi chạm đất):', slide[:12])
    if mxr > 0.985: flag(-1, 'Chân %s duỗi tới %.0f%%' % (s, mxr * 100))
# ---- 4. tay xuyên thân (xấp xỉ bằng khoảng cách tới trục thân) ----
print('\n== Tay / khuỷu so với trục thân (cm; idle ở ngoặc) ==')
def seg_dist(p, a, b):
    ab = sub(b, a); t = max(0, min(1, dot(sub(p, a), ab) / dot(ab, ab))); c = [a[i] + ab[i] * t for i in range(3)]; return n(sub(p, c))
for s in 'LR':
    for j, thr in (('Wrist', 12), ('Elbow', 15), ('MiddleFinger3', 10)):
        key = j + '_' + s; ds = []
        for f in range(44):
            ds.append(min(seg_dist(P(W[f][key]), P(W[f]['Root_M']), P(W[f]['Chest_M'])), seg_dist(P(W[f][key]), P(W[f]['Chest_M']), P(W[f]['Neck_M']))))
        low = [(f, round(d)) for f, d in enumerate(ds) if d < min(thr, ds[0] - 2)]
        print('%-14s min %4.1f (idle %4.1f)' % (key, min(ds), ds[0]), 'dưới ngưỡng:', low[:10])
        for f, d in low: flag(f, '%s sát/xuyên thân %.1f cm' % (key, d))
# ---- 5. đàn ----
print('\n== Đàn ==')
for f in range(44):
    L = P(W[f]['R_hand_sp']); h = P(W[f]['Head_M']); c = P(W[f]['Chest_M'])
    if n(sub(L, h)) < 55: flag(f, 'Đàn cách đầu %.0f cm' % n(sub(L, h)))
print('đàn cách đầu nhỏ nhất %.0f cm, cách ngực %.0f cm' % (min(n(sub(P(W[f]['R_hand_sp']), P(W[f]['Head_M']))) for f in range(44)), min(n(sub(P(W[f]['R_hand_sp']), P(W[f]['Chest_M']))) for f in range(44))))
# ---- 6. tốc độ xoay mỗi frame ----
print('\n== Tốc độ xoay khớp (độ/frame) > 55 ==')
for j in PAR:
    for f in range(43):
        a = delta(f, j); b = delta(f + 1, j); D = mm(T(a), b)
        t = math.degrees(math.acos(max(-1, min(1, (D[0][0] + D[1][1] + D[2][2] - 1) / 2))))
        if t > 55: flag(f, '%s xoay %.0f°/frame (f%d→%d)' % (j, t, f, f + 1))
# ---- tổng hợp ----
print('\n== TỔNG HỢP lỗi theo frame ==')
byf = {}
for f, w in issues: byf.setdefault(f, []).append(w)
for f in sorted(byf):
    print('f%02d' % f if f >= 0 else 'cả clip', '; '.join(byf[f]))
print('số frame có cảnh báo:', len([f for f in byf if f >= 0]), '/ 41')
