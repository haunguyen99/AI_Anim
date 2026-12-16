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
W_R3 = 0.3         # phạt lệch hướng bàn tay so với bản đầy đủ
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
            st = sm(14, 17, f) * (1 - sm(27, 32, f))
            dx, dz = tw[0] - S[0], tw[2] - S[2]; hd = math.hypot(dx, dz); az = math.atan2(dx, dz)
            wind = 0.0 * sm(9, 14, f) * (1 - sm(14, 16, f))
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
        FR[f] = dict(S=S, Wend=W_end, xx=x, hh=h, pv=pv, uu=u, u1=u1_B, u2=u2_B, Wsh0=Wsh0, Wel0=Wel0, Wwr0=Wwr0, Wsc=Wsc, wx=[Wwr0[0][0], Wwr0[1][0], Wwr0[2][0]])
        maxpos = max(maxpos, norm(sub(W_end, tw)))
    print(side, 'khong vuon toi (cm lech max):', round(maxpos, 2))
    if True:
        # ===== khuỷu bản lề (cả hai tay): D_elbow = Rh(dphi) * Rx(tau) (gập quanh trục bản lề của khuỷu + xoắn quanh xương), vai suy ra từ mặt phẳng gập =====
        b1 = unit(OFF[el]); b2 = unit(OFF[wr]); Lel0 = L0[el]
        hax = [Q[el]['Q'][r][1] for r in range(3)]            # trục bản lề = cột thứ hai của Q (ctrl ry), trong khung khớp
        def c_of(dphi): return mv(Lel0, mv(axis_angle(hax, math.radians(dphi)), b2))
        def gap(dphi, th): return math.degrees(math.acos(max(-1, min(1, dot(b1, c_of(dphi)))))) - th
        taus = [-90.0 + 10.0 * i for i in range(19)]; r3s = [-90.0 + 15.0 * i for i in range(13)]
        HF = {}; prevphi = 0.0; psis = [-180.0 + 6.0 * i for i in range(60)]
        def wsh_of(f, psi, dphi):
            F = FR[f]; u = F['uu']
            pvr = mv(axis_angle(u, math.radians(psi)), F['pv'])
            Ep = add(add(F['S'], sc(u, F['xx'])), sc(pvr, F['hh']))
            u1 = unit(sub(Ep, F['S'])); u2 = unit(sub(F['Wend'], Ep))
            c = c_of(dphi)
            if norm(cross(b1, c)) < 1e-4 or norm(cross(u1, u2)) < 1e-4: return F['Wsh0']
            nb = unit(cross(b1, c)); nu = unit(cross(u1, u2))
            Fb = [[b1[i], nb[i], cross(b1, nb)[i]] for i in range(3)]; Fu = [[u1[i], nu[i], cross(u1, nu)[i]] for i in range(3)]
            return mm(Fu, T(Fb))
        def torso_axis(f):
            Wb, Pb = fk(B, f, side); rt = root_pos(B, f); ch = Pb['Chest_M']; sp = Pb['Spine1_M']
            neck = [ch[i] + (ch[i] - sp[i]) for i in range(3)]
            return rt, ch, neck
        def seg_d(p, a, b):
            ab = sub(b, a); t = max(0.0, min(1.0, dot(sub(p, a), ab) / dot(ab, ab))); c = [a[i] + ab[i] * t for i in range(3)]; return norm(sub(p, c))
        W_BODY = 3.0; D_BODY = 24.0
        DPHI = {}
        for f in range(0, 41):
            F = FR[f]; th = math.degrees(math.acos(max(-1, min(1, dot(F['u1'], F['u2'])))))
            cands = []
            xs = [i * 0.5 - 180 for i in range(721)]; gs = [gap(x, th) for x in xs]
            for i in range(720):
                if gs[i] == 0 or gs[i] * gs[i + 1] < 0:
                    lo, hi = xs[i], xs[i + 1]
                    for _ in range(30):
                        mid = (lo + hi) / 2
                        if gap(lo, th) * gap(mid, th) <= 0: hi = mid
                        else: lo = mid
                    cands.append((lo + hi) / 2)
            dphi = min(cands, key=lambda x: abs(wrapd(x - prevphi))) if cands else prevphi
            prevphi = dphi; DPHI[f] = dphi
        # DP chọn góc xoay khuỷu quanh trục vai-cổ tay (psi): ít xoắn Shoulder, ít lệch khỏi khuỷu bản đầy đủ
        W_PSI = 0.02; W_DISP = 3.0
        nP = len(psis); iz = psis.index(0.0)
        Vp = [1e30] * nP; Vp[iz] = 0.0; bp = {}
        for f in range(1, 40):
            n2 = [0.0] * nP; ar = [0] * nP
            for j in range(nP):
                best = 1e30; bi = 0
                for i in range(nP):
                    if Vp[i] >= 1e29: continue
                    d = wrapd((j - i) * 6.0); v = Vp[i] + LAMBDA * d * d
                    if v < best: best = v; bi = i
                n2[j] = best; ar[j] = bi
            NV = []
            for j in range(nP):
                Wsh = wsh_of(f, psis[j], DPHI[f]); F = FR[f]
                Dsh = mm(T(L0[sh]), mm(T(F['Wsc']), Wsh)); t1 = twist_deg(Dsh)
                u_ = F['uu']; pvr_ = mv(axis_angle(u_, math.radians(psis[j])), F['pv']); Ep_ = add(add(F['S'], sc(u_, F['xx'])), sc(pvr_, F['hh']))
                rt_, ch_, nk_ = torso_axis(f); dB = min(seg_d(Ep_, rt_, ch_), seg_d(Ep_, ch_, nk_))
                NV.append(n2[j] + t1 * t1 + W_PSI * psis[j] ** 2 + W_DISP * (F['hh'] * math.radians(psis[j])) ** 2 + W_BODY * max(0.0, D_BODY - dB) ** 2)
            bp[f] = ar; Vp = NV
        best = 1e30; bi = 0
        for i in range(nP):
            d = wrapd((iz - i) * 6.0); v = Vp[i] + LAMBDA * d * d
            if v < best: best = v; bi = i
        psi_path = {39: bi}
        for f in range(39, 1, -1): psi_path[f - 1] = bp[f][psi_path[f]]
        psi_path[0] = 0; psi_path[40] = 0
        print('  psi(deg) f8-28:', [(f, psis[psi_path[f]] if f not in (0,40) else 0) for f in range(8, 29, 2)])
        for f in range(0, 41):
            ps = 0.0 if f in (0, 40) else psis[psi_path[f]]
            HF[f] = (DPHI[f], wsh_of(f, ps, DPHI[f]))
        def hstate(f, tau, r3):
            dphi, Wsh = HF[f]; F = FR[f]
            Del_loc = mm(axis_angle(hax, math.radians(dphi)), axis_angle(b2, math.radians(tau)))
            Wel = mm(Wsh, mm(Lel0, Del_loc))
            Wwr = mm(axis_angle(F['wx'], math.radians(r3)), F['Wwr0'])
            Dsh = mm(T(L0[sh]), mm(T(F['Wsc']), Wsh)); Dwr = mm(T(L0[wr]), mm(T(Wel), Wwr))
            return Wsh, Wel, Wwr, Dsh, Del_loc, Dwr
        nT, nR = len(taus), len(r3s)
        V = [1e30] * (nT * nR); V[taus.index(0.0) * nR + r3s.index(0.0)] = 0.0; back = {}
        for f in range(1, 40):
            V1, a1 = mintrans(V, [nT, nR], 0, False, LAMBDA, 10.0); V2, a2 = mintrans(V1, [nT, nR], 1, False, LAMBDA, 15.0)
            NV = [0.0] * (nT * nR)
            for i in range(nT):
                for k in range(nR):
                    Wsh, Wel, Wwr, Dsh, Dl, Dwr = hstate(f, taus[i], r3s[k])
                    t2 = twist_deg(Dl); t3 = twist_deg(Dwr)
                    NV[i * nR + k] = V2[i * nR + k] + t2 * t2 + t3 * t3 + (W_R3 if side == 'L' else 1.5) * r3s[k] ** 2
            back[f] = (a1, a2); V = NV
        V1, a1 = mintrans(V, [nT, nR], 0, False, LAMBDA, 10.0); V2, a2 = mintrans(V1, [nT, nR], 1, False, LAMBDA, 15.0); back[40] = (a1, a2)
        path = {40: (taus.index(0.0), r3s.index(0.0))}
        for f in range(40, 0, -1):
            a1, a2 = back[f]; i, k = path[f]
            k0 = a2[i * nR + k]; i0 = a1[i * nR + k0]; path[f - 1] = (i0, k0)
        path[0] = (taus.index(0.0), r3s.index(0.0))
        prev = {j: Q[j]['e0'] for j in (sh, el, wr)}; out = {j: {} for j in (sh, el, wr)}; tw_log = []
        for f in range(0, 41):
            i, k = path[f]
            if f in (0, 40): i, k = taus.index(0.0), r3s.index(0.0)
            Wsh, Wel, Wwr, Dsh, Dl, Dwr = hstate(f, taus[i], r3s[k])
            if f in (0, 40): Dsh = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]; Dl = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]; Dwr = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
            for jn, Dm in ((sh, Dsh), (el, Dl), (wr, Dwr)):
                Qm = Q[jn]['Q']; E0 = Eul(Q[jn]['e0'])
                e = unE(mm(E0, mm(T(Qm), mm(Dm, Qm))), prev[jn]); prev[jn] = e; out[jn][f] = e
            tw_log.append((f, round(twist_deg(Dsh)), round(twist_deg(Dl)), round(twist_deg(Dwr)), round(taus[i]), round(r3s[k]), round(HF[f][0])))
        res.update({Q[jn]['ctl']: {str(f): v for f, v in out[jn].items()} for jn in out})
        print('  [hinge] xoan [Shoulder,Elbow,Wrist,tau,r3,dphi]:', [t for t in tw_log if 8 <= t[0] <= 28])
        continue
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
