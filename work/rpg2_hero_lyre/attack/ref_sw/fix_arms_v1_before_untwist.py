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
res = {}
for side in 'LR':
    sh, el, wr = 'Shoulder_' + side, 'Elbow_' + side, 'Wrist_' + side
    qs = {j: Q[j] for j in (sh, el, wr)}
    prev = {j: Q[j]['e0'] for j in (sh, el, wr)}
    out = {j: {} for j in (sh, el, wr)}
    maxpos = 0
    for f in range(0, 41):
        WA, PA = fk(A, f, side)
        shift = sub(root_pos(B, f), root_pos(A, f))        # bản B có hông dời khác bản A
        tw = add(PA[wr], shift); te_pole = add(PA[el], shift)
        # B: thân/vai
        WBc, PBc = fk(B, f, side)   # Scapula theo B (giữ D cục bộ từ ref)
        S = PBc[sh]; Wsc = WBc['Scapula_' + side]
        # tay trái ném thẳng: từ f8 dần đưa cổ tay về đúng đường thẳng trước vai (theo trục z thế giới), giữ tới f26, thả về f27-32
        if side == 'L':
            sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0.0, min(1.0, (x - a) / float(b - a))))
            st = sm(9, 14, f) * (1 - sm(27, 32, f))
            dx, dz = tw[0] - S[0], tw[2] - S[2]; hd = math.hypot(dx, dz); az = math.atan2(dx, dz)
            wind = 0.5 * sm(9, 14, f) * (1 - sm(14, 16, f))      # lấy đà: tay thu gần vai ở f14 rồi ném thẳng ra (giữ biên độ cú ném)
            hd = hd * (1 - wind)
            az2 = az * (1 - st)          # quay quanh trục đứng qua vai về hướng +z, giữ nguyên khoảng cách ngang (không kéo tay vào ngực)
            tw = [S[0] + hd * math.sin(az2) + STRAIGHT_X * st, tw[1], S[2] + hd * math.cos(az2)]
        # IK 2 xương: khuỷu nằm trên mặt phẳng (S, tw, pole)
        d = sub(tw, S); dist = norm(d); a, b = l1[side], l2[side]
        dist_c = min(max(dist, abs(a - b) + 1e-3), 0.965 * (a + b)); u = unit(d)
        x = (a * a - b * b + dist_c * dist_c) / (2 * dist_c); h = math.sqrt(max(a * a - x * x, 0))
        pv = sub(te_pole, S); pv = unit(sub(pv, sc(u, dot(pv, u))))
        E = add(add(S, sc(u, x)), sc(pv, h))
        W_end = add(S, sc(u, dist_c))
        # hướng xương: trục +X của khớp (L) hoặc -X (R? kiểm bằng offset): lấy từ offset con
        ax_up_loc = unit(OFF[el]); ax_fore_loc = unit(OFF[wr])
        u1_A = unit(sub(PA[el], PA[sh])); u2_A = unit(sub(PA[wr], PA[el]))
        u1_B = unit(sub(E, S)); u2_B = unit(sub(W_end, E))
        Wsh_B = mm(rot_between(u1_A, u1_B), WA[sh])
        Wel_B = mm(rot_between(u2_A, u2_B), WA[el])
        Wwr_B = WA[wr]
        # xoay cục bộ cần có
        Dsh = mm(T(L0[sh]), mm(T(Wsc), Wsh_B))
        Del = mm(T(L0[el]), mm(T(Wsh_B), Wel_B))
        Dwr = mm(T(L0[wr]), mm(T(Wel_B), Wwr_B))
        for j, Dm in ((sh, Dsh), (el, Del), (wr, Dwr)):
            Qm = Q[j]['Q']; E0 = Eul(Q[j]['e0'])
            e = unE(mm(E0, mm(T(Qm), mm(Dm, Qm))), prev[j]); prev[j] = e; out[j][f] = e
        maxpos = max(maxpos, norm(sub(W_end, tw)))
    res.update({Q[j]['ctl']: {str(f): v for f, v in out[j].items()} for j in out})
    print(side, 'khong vuon toi (cm lech max):', round(maxpos, 2))
json.dump(res, open('ref_sw/targets_arms.json', 'w'))
for f in (6, 16, 25, 31):
    print(f, {c: [round(x) for x in res[c][str(f)]] for c in ('CTL_Shoulder_L', 'CTL_Elbow_L', 'CTL_Shoulder_R')})
