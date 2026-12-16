# Đo xoắn quanh trục xương (swing-twist quanh +X khớp) của Shoulder / Elbow / Wrist, so với idle f0. PYTHONPATH=. python3 twist_check.py
import json, math
src = open('clone_ma_sw.py').read().split('# ---------- FK ----------')[0]
exec(src)
tgt = json.load(open('ref_sw/targets1.json')); tgt.update(json.load(open('ref_sw/targets_arms.json')))
def quat(M):
    t = M[0][0] + M[1][1] + M[2][2]
    if t > 0:
        s = math.sqrt(t + 1) * 2; return [(M[2][1] - M[1][2]) / s, (M[0][2] - M[2][0]) / s, (M[1][0] - M[0][1]) / s, s / 4]
    i = max(range(3), key=lambda k: M[k][k]); j, k = (i + 1) % 3, (i + 2) % 3
    s = math.sqrt(M[i][i] - M[j][j] - M[k][k] + 1) * 2; q = [0, 0, 0, 0]
    q[i] = s / 4; q[j] = (M[j][i] + M[i][j]) / s; q[k] = (M[k][i] + M[i][k]) / s; q[3] = (M[k][j] - M[j][k]) / s; return q
def twist_deg(M):   # xoắn quanh +X của ma trận cục bộ M
    q = quat(M); a = 2 * math.degrees(math.atan2(q[0], q[3])); return (a + 180) % 360 - 180
def Dloc(ctl_j, f):
    q = Q[ctl_j]; return mm(Qm_of(q), mm(Eul(tgt[q['ctl']][str(f)]), T(Qm_of(q))))
def Qm_of(q): return q['Q']
def Dfrom(j, f):
    q = Q[j]; E0 = Eul(q['e0']); Ef = Eul(tgt[q['ctl']][str(f)])
    # E(e)=E(e0) X  -> X = E0^T E ; D = Q X Q^T
    X = mm(T(E0), Ef); return mm(q['Q'], mm(X, T(q['Q'])))
if __name__ == '__main__':
    for side in 'LR':
        print('tay', side, 'xoắn (độ) quanh trục xương so với idle: [Shoulder, Elbow, Wrist] | tổng')
        for f in range(0, 41, 2):
            tw = [round(twist_deg(Dfrom(j + '_' + side, f))) for j in ('Shoulder', 'Elbow', 'Wrist')]
            print(' ', f, tw, sum(tw))
