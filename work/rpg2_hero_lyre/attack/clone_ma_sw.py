# Clone anim ref Hero_Scarf_Lyre_SoundWaves (.ma, bản FBX bake từng frame của team) sang rig Hero_Rig_V3 (Hero_Lyre_attack_V3).
# Chạy ngoài Frolvy (thuần Python 3): python3 -I clone_ma_sw.py   (cần PYTHONPATH=. để import fbx_eval)
# Vào : ref_sw/sw.json (FBX parse bằng fbx_bin.py), ref_sw/v3_idle.json + ref_sw/v3_Q.json (đo từ V3 đang mở)
# Ra  : ref_sw/targets1.json  {ctl: {frame: [tx,ty,tz,rx,ry,rz]}}  (thân, tay, chân IK, pole, ngón chân; CHƯA có đàn)
# Nguyên tắc: không đổi idle f0 -> mọi thứ tính theo DELTA so với f0 của ref, đặt lên idle của V3.
#   FK: xoay cục bộ delta D = L0^-1 Lt (khung khớp, hai rig cùng trục xương) -> E(e) = E(e0) Q^T D Q  (Q: khung control so với khung khớp, đo ở V3)
#   Rig ref khác tỉ lệ (chân ngắn 26 cm so với 76 cm) -> dịch chuyển nhân với R_H; hạ hông (crouch) tự giải để chân V3 với tới.
import json, math, sys
import fbx_eval as FE

K_HEAD = 0.75       # hệ số riêng cho đầu/cổ (nhân với K_ROT)
K_ROT = 0.7        # hệ số giảm góc xoay thân (hông/ngực/chân) so với ref: 1.0 = y ref (anh báo quá đà)
R_H = 0.6          # hệ số dịch chuyển (root, bước chân) ref -> V3; 0.8 ~ tỉ lệ V2 anh đã chọn (hông tiến 36 / ref 45)
LEG_MARGIN = 0.97  # chân V3 duỗi tối đa 97% chiều dài
F0, F1 = 0, 40

def mm(a, b): return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def T(a): return [[a[j][i] for j in range(3)] for i in range(3)]
def mv(a, v): return [sum(a[i][k] * v[k] for k in range(3)) for i in range(3)]
def add(a, b): return [x + y for x, y in zip(a, b)]
def sub(a, b): return [x - y for x, y in zip(a, b)]
def sc(a, s): return [x * s for x in a]
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def norm(a): return math.sqrt(dot(a, a))
def unit(a):
    n = norm(a); return [x / n for x in a] if n > 1e-9 else [0, 0, 0]
I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
def Rax(ax, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [[[1, 0, 0], [0, c, -s], [0, s, c]], [[c, 0, s], [0, 1, 0], [-s, 0, c]], [[c, -s, 0], [s, c, 0], [0, 0, 1]]][ax]
def Eul(v):  # Maya XYZ: R = Rz Ry Rx
    return mm(Rax(2, v[2]), mm(Rax(1, v[1]), Rax(0, v[0])))
def unE(M, prev):
    sy = max(-1, min(1, -M[2][0])); ry = math.degrees(math.asin(sy))
    if abs(sy) < 0.99999:
        rx = math.degrees(math.atan2(M[2][1], M[2][2])); rz = math.degrees(math.atan2(M[1][0], M[0][0]))
    else:
        rx = math.degrees(math.atan2(-M[1][2], M[1][1])); rz = 0.0
    c1 = [rx, ry, rz]; c2 = [rx + 180, 180 - ry, rz + 180]
    best = None
    for c in (c1, c2):
        v = [a + 360 * round((p - a) / 360.0) for a, p in zip(c, prev)]
        d = sum(abs(a - p) for a, p in zip(v, prev))
        if best is None or d < best[0]: best = (d, v)
    return best[1]
def axis_angle(ax, ang):
    n = norm(ax)
    if n < 1e-9 or abs(ang) < 1e-9: return I3
    x, y, z = [v / n for v in ax]; c, s, t = math.cos(ang), math.sin(ang), 1 - math.cos(ang)
    return [[t*x*x+c, t*x*y-s*z, t*x*z+s*y], [t*x*y+s*z, t*y*y+c, t*y*z-s*x], [t*x*z-s*y, t*y*z+s*x, t*z*z+c]]
def rot_between(a, b):
    a, b = unit(a), unit(b); ax = cross(a, b); s = norm(ax); c = dot(a, b)
    if s < 1e-9: return I3 if c > 0 else I3
    return axis_angle(ax, math.atan2(s, c))
def smooth(a, b, x):
    x = max(0.0, min(1.0, (x - a) / float(b - a))); return x * x * (3 - 2 * x)
def powrot(M, k):
    tr = M[0][0] + M[1][1] + M[2][2]; a = math.acos(max(-1.0, min(1.0, (tr - 1) / 2)))
    if a < 1e-6: return M
    ax = [M[2][1] - M[1][2], M[0][2] - M[2][0], M[1][0] - M[0][1]]
    return axis_angle(ax, a * k)
def Rm(w): return [[w[c * 4 + r] for c in range(3)] for r in range(3)]   # world_matrix Frolvy (4 cột x 4) -> 3x3
def Pm(w): return list(w[12:15])

models, par, by = FE.load('ref_sw/sw.json')
V = json.load(open('ref_sw/v3_idle.json')); Q = json.load(open('ref_sw/v3_Q.json'))
JW = V['joints']; ND = V['nodes']; VAL = V['vals']

def refL(j, f): return FE.local(by[j], f / 30.0)[0]
def refW(j, f): return FE.world(models, par, by[j], f / 30.0)

# ---------- FK ----------
FK = ['Root_M', 'Spine1_M', 'Chest_M', 'Neck_M', 'Head_M', 'Scapula_R', 'Shoulder_R', 'Elbow_R', 'Wrist_R', 'Scapula_L', 'Shoulder_L', 'Elbow_L', 'Wrist_L', 'Toes_R', 'Toes_L']
out = {}    # ctl -> {f: [6]}
Droot = {}
for j in FK:
    q = Q[j]; Qm = q['Q']; e0 = q['e0']; ctl = q['ctl']; E0 = Eul(e0)
    L0 = refL(j, 0); prev = e0; res = {}
    for f in range(F0, F1 + 1):
        D = mm(T(L0), refL(j, f))
        if j == 'Root_M': D = powrot(D, K_ROT)
        X = mm(T(Qm), mm(D, Qm))
        e = unE(mm(E0, X), prev); prev = e
        res[f] = e
        if j == 'Root_M': Droot[f] = D
    out[ctl] = res

# ---------- Thân trên: theo xoay THẾ GIỚI (delta) để cổ / đầu không bị gập thêm do khác idle ----------
# W_v3(t) = Dw(t) * W_v3(0), Dw = W_ref(t) W_ref(0)^-1 ; rồi suy ra control: E(e) = E(e0) Q^T (L0^T Lt) Q
CHAIN = ['Spine1_M', 'Chest_M', 'Neck_M', 'Head_M']
WCH = {}
Wprev = {f: mm(Rm(JW['Root_M']), Droot[f]) for f in range(F0, F1 + 1)}
WCH['Root_M'] = dict(Wprev)   # thế giới Root_M của V3 (cha của Spine1)
for j in CHAIN:
    q = Q[j]; Qm = q['Q']; e0 = q['e0']; ctl = q['ctl']; E0 = Eul(e0)
    Wv0 = Rm(JW[j]); Wr0 = refW(j, 0)[0]
    # L0 = (cha idle)^T * Wv0 : cha idle = thế giới idle của khớp cha trong V3
    parent_name = {'Spine1_M': 'Root_M', 'Chest_M': 'Spine1_M', 'Neck_M': 'Chest_M', 'Head_M': 'Neck_M'}[j]
    L0 = mm(T(Rm(JW[parent_name])), Wv0)
    prev = e0; res = {}; Wcur = {}
    for f in range(F0, F1 + 1):
        Dw = powrot(mm(refW(j, f)[0], T(Wr0)), K_ROT * (K_HEAD if j in ('Neck_M', 'Head_M') else 1.0))
        Wt = mm(Dw, Wv0); Wcur[f] = Wt
        Lt = mm(T(Wprev[f]), Wt)
        X = mm(T(Qm), mm(mm(T(L0), Lt), Qm))
        e = unE(mm(E0, X), prev); prev = e
        res[f] = e
    out[ctl] = res; Wprev = Wcur; WCH[j] = dict(Wcur)

# ---------- Root ----------
Rr0 = Rm(JW['Root_M']); Proot0 = Pm(JW['Root_M'])
ref_root0 = refW('Root_M', 0)[1]
root_t = {}
for f in range(F0, F1 + 1):
    d = sub(refW('Root_M', f)[1], ref_root0)
    root_t[f] = [R_H * d[0], R_H * d[1], R_H * d[2]]

def Rroot_v3(f): return mm(Rr0, Droot[f])
def Rroot_ref(f): return refW('Root_M', f)[0]

# ---------- Chân ----------
legs = {}
for s in 'RL':
    hip0, kn0, an0 = Pm(JW['Hip_' + s]), Pm(JW['Knee_' + s]), Pm(JW['Ankle_' + s])
    Lleg = norm(sub(kn0, hip0)) + norm(sub(an0, kn0))
    hloc = mv(T(Rr0), sub(hip0, Proot0))
    Ran0 = Rm(JW['Ankle_' + s])
    Rrel_v0 = mm(T(Rr0), Ran0)
    ika = ND['CTL_IKAnkle_' + s]; Rc0 = Rm(ika); Roff = mm(T(Rc0), Ran0)
    Rg = Rm(ND['CTL_IKAnkle_%s_grp' % s]); Pg = Pm(ND['CTL_IKAnkle_%s_grp' % s])
    pole0 = Pm(ND['CTL_PoleLeg_' + s]); mid0 = sc(add(hip0, an0), .5); u0 = unit(sub(an0, hip0))
    pv = sub(pole0, mid0); a0 = dot(pv, u0); perp0 = sub(pv, sc(u0, a0)); d0 = norm(perp0); n0w = unit(perp0)
    nl0 = mv(T(Rr0), n0w)
    # ref
    rA0 = refW('Ankle_' + s, 0)
    Rrel_r0 = mm(T(Rroot_ref(0)), rA0[0])
    def knee_dir(f):
        h = refW('Hip_' + s, f)[1]; k = refW('Knee_' + s, f)[1]; a = refW('Ankle_' + s, f)[1]
        u = unit(sub(a, h)); kv = sub(k, h); kp = sub(kv, sc(u, dot(kv, u)))
        return unit(kp), norm(kp)
    n_ref0, _ = knee_dir(0); nl_ref0 = mv(T(Rroot_ref(0)), n_ref0)
    toe0 = Pm(JW['Toes_' + s]); toe_off = mv(T(Rm(JW['Ankle_' + s])), sub(toe0, an0))
    lim = max(LEG_MARGIN * Lleg, norm(sub(an0, hip0)) + 0.3)
    legs[s] = dict(toe_off=toe_off, toe_y0=toe0[1], toe0=toe0, rT0=refW('Toes_' + s, 0)[1], lim=lim, hip0=hip0, an0=an0, Lleg=Lleg, hloc=hloc, Ran0=Ran0, Rrel_v0=Rrel_v0, Roff=Roff, Rg=Rg, Pg=Pg, d0=d0, a0=a0, nl0=nl0,
                   rA0=rA0, Rrel_r0=Rrel_r0, nl_ref0=nl_ref0, knee_dir=knee_dir)

def ankle_base(s, f):
    """Cổ chân: vị trí = idle V3 + delta ref x R_H ; xoay = delta thế giới của ref đặt lên idle V3 (chân đứng yên trong ref thì đứng yên).
    Chống lún: nếu mũi bàn chân (Toes) thấp hơn độ cao idle thì nâng cổ chân đúng phần lún."""
    L = legs[s]; rA = refW('Ankle_' + s, f)
    pos = add(L['an0'], sc(sub(rA[1], L['rA0'][1]), R_H))
    Rw = mm(powrot(mm(rA[0], T(L['rA0'][0])), K_ROT), L['Ran0'])
    toe = add(pos, mv(Rw, L['toe_off']))
    if toe[1] < L['toe_y0']: pos = [pos[0], pos[1] + (L['toe_y0'] - toe[1]), pos[2]]
    return pos, Rw


# nhấc chân khi bước: chân lướt trên đất nhanh (>3 cm/frame) thì nhấc lên theo tốc độ (tối đa 8 cm) cho khỏi trượt như trượt băng
LIFT = {}
for s_ in 'LR':
    pp = {f: ankle_base(s_, f)[0] for f in range(F0, F1 + 1)}
    sp = {f: (math.hypot(pp[f + 1][0] - pp[f - 1][0], pp[f + 1][2] - pp[f - 1][2]) / 2.0 if F0 < f < F1 else 0.0) for f in range(F0, F1 + 1)}
    raw = {f: min(8.0, max(0.0, 0.9 * (sp[f] - 3.0))) for f in sp}
    sm1 = {f: (0.25 * raw[f - 1] + 0.5 * raw[f] + 0.25 * raw[f + 1]) if F0 < f < F1 else 0.0 for f in raw}
    LIFT[s_] = sm1
def ankle_target(s, f):
    pos, Rw = ankle_base(s, f)
    return [pos[0], pos[1] + LIFT[s][f], pos[2]], Rw

# crouch: hạ hông để cả hai chân với tới
crouch = {}
for f in range(F0, F1 + 1):
    base = add(Proot0, root_t[f]); need = 0.0
    for s in 'RL':
        L = legs[s]; pos, _ = ankle_target(s, f)
        hip = add(base, mv(Rroot_v3(f), L['hloc']))
        lo, hi = 0.0, 60.0
        def ok(d): return norm(sub(pos, [hip[0], hip[1] - d, hip[2]])) <= L['lim']
        if ok(0.0): continue
        for _ in range(40):
            mid = (lo + hi) / 2
            if ok(mid): hi = mid
            else: lo = mid
        need = max(need, hi)
    crouch[f] = need
# làm mượt crouch (1-2-1 x3), giữ f0/f40
for _ in range(3):
    c2 = dict(crouch)
    for f in range(F0 + 1, F1): c2[f] = .25 * crouch[f - 1] + .5 * crouch[f] + .25 * crouch[f + 1]
    crouch = c2
# bảo đảm sau làm mượt vẫn với tới (tăng nếu cần)
for f in range(F0, F1 + 1):
    base = add(Proot0, root_t[f])
    for s in 'RL':
        L = legs[s]; pos, _ = ankle_target(s, f); hip = add(base, mv(Rroot_v3(f), L['hloc']))
        while norm(sub(pos, [hip[0], hip[1] - crouch[f], hip[2]])) > L['lim'] and crouch[f] < 60: crouch[f] += 0.25

# RootX (translate theo thế giới; idle = 0)
RX = V['vals']['CTL_RootX_M']
out['CTL_RootX_M'] = {}
for f in range(F0, F1 + 1):
    out['CTL_RootX_M'][f] = [RX['tx'], RX['ty'], RX['tz'], RX['rx'], RX['ry'], RX['rz']]   # RootX giữ idle: nó chỉ kéo xương, control Root/Spine/Chest không đi theo -> mesh nhảy khỏi control

# IK cổ chân + pole
for s in 'RL':
    L = legs[s]; ika = 'CTL_IKAnkle_' + s; pl = 'CTL_PoleLeg_' + s
    out[ika] = {}; out[pl] = {}
    Rgp = Rm(ND[pl + '_grp']); Pgp = Pm(ND[pl + '_grp'])
    prev = [VAL[ika][a] for a in ('rx', 'ry', 'rz')]
    for f in range(F0, F1 + 1):
        pos, Rw = ankle_target(s, f)
        Rc = mm(Rw, T(L['Roff']))
        e = unE(mm(T(L['Rg']), Rc), prev); prev = e
        t = mv(T(L['Rg']), sub(pos, L['Pg']))
        out[ika][f] = t + e
        base = add(Proot0, root_t[f]); base[1] -= crouch[f]
        hip = add(base, mv(Rroot_v3(f), L['hloc']))
        mid = sc(add(hip, pos), .5); u = unit(sub(pos, hip))
        nr, _ = L['knee_dir'](f)
        nlr = mv(T(Rroot_ref(f)), nr)
        dn = rot_between(L['nl_ref0'], nlr)
        nl = mv(dn, L['nl0']); nw = mv(Rroot_v3(f), nl)
        nw = unit(sub(nw, sc(u, dot(nw, u))))
        pw = add(add(mid, sc(nw, L['d0'])), sc(u, L['a0']))
        out[pl][f] = mv(T(Rgp), sub(pw, Pgp)) + [VAL[pl]['rx'], VAL[pl]['ry'], VAL[pl]['rz']] if 'rx' in VAL[pl] else mv(T(Rgp), sub(pw, Pgp)) + [0, 0, 0]

# ---------- ghi ----------
# CTL_Root_M: giữ tịnh tiến idle, chỉ xoay (đã có trong out); thêm tịnh tiến cố định
for f in range(F0, F1 + 1):
    out['CTL_Root_M'][f] = [VAL['CTL_Root_M']['tx'] + root_t[f][0], VAL['CTL_Root_M']['ty'] + root_t[f][1] - crouch[f], VAL['CTL_Root_M']['tz'] + root_t[f][2]] + out['CTL_Root_M'][f]
for k in out:
    for f in out[k]: out[k][f] = [float(x) for x in out[k][f]]
json.dump({k: {str(f): v for f, v in d.items()} for k, d in out.items()}, open('ref_sw/targets1.json', 'w'))
json.dump({'crouch': crouch, 'root_t': root_t}, open('ref_sw/aux1.json', 'w'))
print('ctrl', len(out), 'crouch max', round(max(crouch.values()), 1), 'root z max', round(max(v[2] for v in root_t.values()), 1))
for f in (0, 6, 14, 16, 25, 31, 36, 40):
    print(f, 'crouch', round(crouch[f], 1), 'root', [round(x, 1) for x in root_t[f]],
          'ankleL', [round(x, 1) for x in out['CTL_IKAnkle_L'][f][:3]], 'ankleR', [round(x, 1) for x in out['CTL_IKAnkle_R'][f][:3]])
