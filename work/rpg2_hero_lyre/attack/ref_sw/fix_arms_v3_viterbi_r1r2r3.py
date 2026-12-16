# Sửa tay sau khi giảm xoay ngực: giữ quỹ đạo cổ tay / khuỷu / hướng bàn tay như bản đầy đủ (K=1, R_H=0.8) trừ phần hông dời,
# giải lại Shoulder + Elbow (IK 2 xương, giữ cuộn xương của bản đầy đủ), Wrist giữ hướng bàn tay thế giới.
# Chạy: PYTHONPATH=. python3 fix_arms.py   -> ref_sw/targets_arms.json
import json, math, re
STRAIGHT_X = 0.0   # lệch ngang (cm) của cổ tay trái so với vai lúc ném; 0 = thẳng trước vai
src = open('clone_ma_sw.py').read()
def run(K, RH):
    s = src.replace("K_ROT = 0.7 ", "K_ROT = %r " % K, 1).replace("R_H = 0.6 ", "R_H = %r " % RH, 1)
    s = s.replace("ref_sw/targets1.json", "ref_sw/_tmpA.json").replace("ref_sw/aux1.json", "ref_sw/_tmpA2.json")
    ns = {'__name__': 'x'}
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()): exec(s, ns)
    return ns
A = run(1.0, 0.8); B = run(0.7, 0.6)
g = B
mm, T, mv, add, sub, sc, unit, norm, dot, cross, Eul, unE, axis_angle, rot_between = [g[k] for k in ('mm','T','mv','add','sub','sc','unit','norm','dot','cross','Eul','unE','axis_angle','rot_between')]
Rm, Pm = g['Rm'], g['Pm']; JW = g['JW']; Q = g['Q']; refL = g['refL']
def pos0(j): return Pm(JW[j])
PAR = {'Scapula_R':'Chest_M','Shoulder_R':'Scapula_R','Elbow_R':'Shoulder_R','Wrist_R':'Elbow_R','Scapula_L':'Chest_M','Shoulder_L':'Scapula_L','Elbow_L':'Shoulder_L','Wrist_L':'Elbow_L'}
OFF = {j: mv(T(Rm(JW[p])), sub(pos0(j), pos0(p))) for j, p in PAR.items()}
L0 = {j: mm(T(Rm(JW[p])), Rm(JW[j])) for j, p in PAR.items()}
def Dloc(j, f): return mm(T(refL(j, 0)), refL(j, f))
def root_pos(ns, f):
    r = add(Pm(JW['Root_M']), ns['root_t'][f]); r[1] -= ns['crouch'][f]; return r
def fk(ns, f, side, Dover=None):
    """thế giới (rot, pos) của Chest, Scapula, Shoulder, Elbow, Wrist theo cấu hình ns; Dover: {khớp: D} thay D cục bộ."""
    Wc = ns['WCH']['Chest_M'][f]
    # vị trí Chest: Root + chuỗi
    P = {'Root_M': root_pos(ns, f)}; W = {'Root_M': ns['WCH']['Root_M'][f]}
    chain = ['Root_M', 'Spine1_M', 'Chest_M']
    for a, b in zip(chain, chain[1:]):
        offb = mv(T(Rm(JW[a])), sub(pos0(b), pos0(a))); W[b] = ns['WCH'][b][f]; P[b] = add(P[a], mv(W[a], offb))
    seq = ['Scapula_' + side, 'Shoulder_' + side, 'Elbow_' + side, 'Wrist_' + side]
    prev = 'Chest_M'
    for j in seq:
        D = Dover[j] if (Dover and j in Dover) else Dloc(j, f)
        W[j] = mm(W[prev], mm(L0[j], D)); P[j] = add(P[prev], mv(W[prev], OFF[j])); prev = j
    return W, P
# kiểm mô hình offline với B so với scene
V = json.load(open('ref_sw/v3_joints_s2.json'))
err = 0
for f in (6, 16, 25):
    for side in 'LR':
        W, P = fk(B, f, side)
        for j in ('Shoulder_', 'Elbow_', 'Wrist_'):
            err = max(err, norm(sub(P[j + side], V[str(f)][j + side])))
print('kiem mo hinh offline vs scene (cm lech lon nhat):', round(err, 2))
l1 = {s: norm(sub(pos0('Elbow_' + s), pos0('Shoulder_' + s))) for s in 'LR'}
l2 = {s: norm(sub(pos0('Wrist_' + s), pos0('Elbow_' + s))) for s in 'LR'}

def quat(M):
    t = M[0][0] + M[1][1] + M[2][2]
    if t > 0:
        s = math.sqrt(t + 1) * 2; return [(M[2][1] - M[1][2]) / s, (M[0][2] - M[2][0]) / s, (M[1][0] - M[0][1]) / s, s / 4]
    i = max(range(3), key=lambda k: M[k][k]); j, k = (i + 1) % 3, (i + 2) % 3
    s = math.sqrt(max(M[i][i] - M[j][j] - M[k][k] + 1, 1e-12)) * 2; q = [0, 0, 0, 0]
    q[i] = s / 4; q[j] = (M[j][i] + M[i][j]) / s; q[k] = (M[k][i] + M[i][k]) / s; q[3] = (M[k][j] - M[j][k]) / s; return q
def twist_deg(M):
    q = quat(M); a = 2 * math.degrees(math.atan2(q[0], q[3])); return (a + 180) % 360 - 180
LAMBDA = 0.35      # phạt đổi cuộn giữa hai frame (độ^2)
W_R3 = 0.1         # phạt lệch hướng bàn tay so với bản đầy đủ
N12 = 30           # lưới cuộn 12 độ
STEP = 12.0
def grid1(): return [-180.0 + STEP * i for i in range(N12)]
def wrapd(d): return (d + 180.0) % 360.0 - 180.0
def mintrans(V, dims, axis, wrap, lam, step):
    """min-plus theo một trục với phạt lam*(delta)^2; trả (giá trị mới, vị trí nguồn)."""
    n = dims[axis]; stride = 1
    for k in range(axis + 1, len(dims)): stride *= dims[k]
    total = 1
    for k in dims: total *= k
    out = [0.0] * total; arg = [0] * total
    for base in range(total):
        # chỉ xử lý đầu dòng (chỉ số trục = 0)
        if (base // stride) % n != 0: continue
        for j in range(n):
            best = 1e30; bi = 0
            for i in range(n):
                d = (j - i) * step
                if wrap: d = wrapd(d)
                v = V[base + i * stride] + lam * d * d
                if v < best: best = v; bi = i
            out[base + j * stride] = best; arg[base + j * stride] = bi
    return out, arg
res = {}
for side in 'LR':
    sh, el, wr = 'Shoulder_' + side, 'Elbow_' + side, 'Wrist_' + side
    r3list = [-90.0 + 15.0 * i for i in range(13)] if side == 'L' else [0.0]
    G = grid1(); n3 = len(r3list); dims = [N12, N12, n3]
    # ---- dữ liệu từng frame ----
    FR = {}
    maxpos = 0
    for f in range(0, 41):
        WA, PA = fk(A, f, side)
        shift = sub(root_pos(B, f), root_pos(A, f))
        tw = add(PA[wr], shift); te_pole = add(PA[el], shift)
        WBc, PBc = fk(B, f, side)
        S = PBc[sh]; Wsc = WBc['Scapula_' + side]
        if side == 'L':
            sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0.0, min(1.0, (x - a) / float(b - a))))
            st = sm(9, 14, f) * (1 - sm(27, 32, f))
            dx, dz = tw[0] - S[0], tw[2] - S[2]; hd = math.hypot(dx, dz); az = math.atan2(dx, dz)
            wind = 0.5 * sm(9, 14, f) * (1 - sm(14, 16, f))
            hd = hd * (1 - wind); az2 = az * (1 - st)
            tw = [S[0] + hd * math.sin(az2) + STRAIGHT_X * st, tw[1], S[2] + hd * math.cos(az2)]
        d = sub(tw, S); dist = norm(d); a, b = l1[side], l2[side]
        dist_c = min(max(dist, abs(a - b) + 1e-3), 0.965 * (a + b)); u = unit(d)
        x = (a * a - b * b + dist_c * dist_c) / (2 * dist_c); h = math.sqrt(max(a * a - x * x, 0))
        pv = sub(te_pole, S); pv = unit(sub(pv, sc(u, dot(pv, u))))
        E = add(add(S, sc(u, x)), sc(pv, h)); W_end = add(S, sc(u, dist_c))
        u1_A = unit(sub(PA[el], PA[sh])); u2_A = unit(sub(PA[wr], PA[el]))
        u1_B = unit(sub(E, S)); u2_B = unit(sub(W_end, E))
        Wsh0 = mm(rot_between(u1_A, u1_B), WA[sh]); Wel0 = mm(rot_between(u2_A, u2_B), WA[el]); Wwr0 = WA[wr]
        FR[f] = dict(u1=u1_B, u2=u2_B, Wsh0=Wsh0, Wel0=Wel0, Wwr0=Wwr0, Wsc=Wsc, wx=[Wwr0[0][0], Wwr0[1][0], Wwr0[2][0]])
        maxpos = max(maxpos, norm(sub(W_end, tw)))
    print(side, 'khong vuon toi (cm lech max):', round(maxpos, 2))
    def eval_state(f, r1, r2, r3):
        F = FR[f]
        Wsh = mm(axis_angle(F['u1'], math.radians(r1)), F['Wsh0'])
        Wel = mm(axis_angle(F['u2'], math.radians(r2)), F['Wel0'])
        Wwr = mm(axis_angle(F['wx'], math.radians(r3)), F['Wwr0'])
        Dsh = mm(T(L0[sh]), mm(T(F['Wsc']), Wsh)); Del = mm(T(L0[el]), mm(T(Wsh), Wel)); Dwr = mm(T(L0[wr]), mm(T(Wel), Wwr))
        return Wsh, Wel, Wwr, (twist_deg(Dsh), twist_deg(Del), twist_deg(Dwr))
    # ---- quy hoạch động (Viterbi) qua f1..f39, f0 và f40 = cuộn 0 ----
    iz1 = G.index(0.0); iz3 = r3list.index(0.0)
    def idx(i, j, k): return (i * N12 + j) * n3 + k
    INF = 1e30
    V = [INF] * (N12 * N12 * n3); V[idx(iz1, iz1, iz3)] = 0.0       # trạng thái trước f1 = cuộn 0
    back = {}
    for f in range(1, 40):
        # chuyển: min-plus 3 trục
        V1, a1 = mintrans(V, dims, 0, True, LAMBDA, STEP)
        V2, a2 = mintrans(V1, dims, 1, True, LAMBDA, STEP)
        V3, a3 = mintrans(V2, dims, 2, False, LAMBDA, 15.0)
        newV = [0.0] * len(V3)
        for i in range(N12):
            for j in range(N12):
                for k in range(n3):
                    t1, t2, t3 = eval_state(f, G[i], G[j], r3list[k])[3]
                    newV[idx(i, j, k)] = V3[idx(i, j, k)] + t1 * t1 + t2 * t2 + t3 * t3 + W_R3 * r3list[k] ** 2
        back[f] = (a1, a2, a3); V = newV
    # kết thúc: phải về cuộn 0 ở f40
    V1, a1 = mintrans(V, dims, 0, True, LAMBDA, STEP); V2, a2 = mintrans(V1, dims, 1, True, LAMBDA, STEP); V3, a3 = mintrans(V2, dims, 2, False, LAMBDA, 15.0)
    back[40] = (a1, a2, a3)
    state = idx(iz1, iz1, iz3); path = {40: (iz1, iz1, iz3)}
    for f in range(40, 0, -1):
        a1, a2, a3 = back[f]
        # đi ngược: V3 <- (axis3 argmin) <- V2 <- (axis2) <- V1 <- (axis1) <- V
        i, j, k = path[f]
        k0 = a3[idx(i, j, k)]; j0 = a2[idx(i, j, k0)]; i0 = a1[idx(i, j0, k0)]
        path[f - 1] = (i0, j0, k0)
    # path[f] = trạng thái tại frame f (f=0 là trước f1)
    path[0] = (iz1, iz1, iz3)
    # ---- ghi control ----
    prev = {j: Q[j]['e0'] for j in (sh, el, wr)}
    out = {j: {} for j in (sh, el, wr)}; tw_log = []
    for f in range(0, 41):
        i, j_, k = path[f] if f < 40 else (iz1, iz1, iz3)
        if f in (0, 40): i, j_, k = iz1, iz1, iz3
        Wsh, Wel, Wwr, tws = eval_state(f, G[i], G[j_], r3list[k]) if f not in (0, 40) else eval_state(f, 0.0, 0.0, 0.0)
        Wsc = FR[f]['Wsc']
        Dsh = mm(T(L0[sh]), mm(T(Wsc), Wsh)); Del = mm(T(L0[el]), mm(T(Wsh), Wel)); Dwr = mm(T(L0[wr]), mm(T(Wel), Wwr))
        for jn, Dm in ((sh, Dsh), (el, Del), (wr, Dwr)):
            Qm = Q[jn]['Q']; E0 = Eul(Q[jn]['e0'])
            e = unE(mm(E0, mm(T(Qm), mm(Dm, Qm))), prev[jn]); prev[jn] = e; out[jn][f] = e
        tw_log.append((f, round(tws[0]), round(tws[1]), round(tws[2]), round(r3list[k])))
    res.update({Q[jn]['ctl']: {str(f): v for f, v in out[jn].items()} for jn in out})
    print('  xoan [Shoulder,Elbow,Wrist,r3]:', [t for t in tw_log if 8 <= t[0] <= 28])
json.dump(res, open('ref_sw/targets_arms.json', 'w'))
for k, v in res.items():
    print(k, 'max jump/frame', round(max(abs(wrapd(v[str(f + 1)][i] - v[str(f)][i])) for f in range(40) for i in range(3))))
