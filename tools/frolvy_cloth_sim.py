"""Physics vải / váy / khăn trong Frolvy theo chuyển động nhân vật, có chống xuyên MESH (tự viết, không dùng jiggle có sẵn).
Chạy TRONG Frolvy (execute_code):
    exec(open('<repo>/tools/frolvy_cloth_sim.py').read())
    data = collect(api, CHAINS_HAMMER, range(0, 58))      # lấy chuyển động nền (control vải = 0)  ~ 1 phút
    res = simulate(data, PARAMS)                          # lò xo bám + chống xuyên mesh           ~ 1 phút
    write_keys(api, data, res)                            # key rx ry rz mỗi frame lên control vải

Mô hình: mỗi tấm / đốt = một đoạn xoay quanh điểm treo; các điểm treo là hạt, độ dài đoạn giữ nguyên.
Lực: lò xo kéo về vị trí "bám cứng theo thân" (có cộng độ lệch của đoạn cha), giảm chấn, trọng lực (chỉ phần chênh so với dáng nghỉ F0).
Đỉnh mesh của vải gắn cứng vào đoạn của nó (joint skin chủ yếu); mỗi frame đẩy ra khỏi thân nếu sâu hơn dáng nghỉ + lề.
Xoay thế giới của đoạn = cung ngắn nhất từ hướng nền sang hướng mô phỏng; local = Gᵀ·Wcha'ᵀ·W' (Euler Rz·Ry·Rx).
"""
import math

# ---------------------------------------------------------------- toán nhỏ
def vsub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def vadd(a, b): return (a[0]+b[0], a[1]+b[1], a[2]+b[2])
def vmul(a, s): return (a[0]*s, a[1]*s, a[2]*s)
def vdot(a, b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def vcross(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def vlen(a): return math.sqrt(vdot(a, a))
def vnorm(a):
    l = vlen(a)
    return (a[0]/l, a[1]/l, a[2]/l) if l > 1e-9 else (0.0, -1.0, 0.0)
def vlerp(a, b, t): return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t)

I3 = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
def mmul(A, B): return tuple(tuple(sum(A[i][k]*B[k][j] for k in range(3)) for j in range(3)) for i in range(3))
def mT(A): return tuple(tuple(A[j][i] for j in range(3)) for i in range(3))
def mv(A, v): return (A[0][0]*v[0]+A[0][1]*v[1]+A[0][2]*v[2], A[1][0]*v[0]+A[1][1]*v[1]+A[1][2]*v[2], A[2][0]*v[0]+A[2][1]*v[1]+A[2][2]*v[2])

def rot_arc(a, b):
    """Xoay ngắn nhất đưa vector đơn vị a thành b."""
    c = max(-1.0, min(1.0, vdot(a, b)))
    if c > 0.999999: return I3
    if c < -0.999999:
        ax = vcross(a, (1, 0, 0)); ax = vcross(a, (0, 1, 0)) if vlen(ax) < 1e-3 else ax
        return rot_axis(vnorm(ax), math.pi)
    v = vcross(a, b); k = 1.0/(1.0+c)
    vx = ((0, -v[2], v[1]), (v[2], 0, -v[0]), (-v[1], v[0], 0))
    vx2 = mmul(vx, vx)
    return tuple(tuple(I3[i][j]+vx[i][j]+vx2[i][j]*k for j in range(3)) for i in range(3))

def rot_axis(ax, ang):
    c, s = math.cos(ang), math.sin(ang); x, y, z = ax; t = 1-c
    return ((t*x*x+c, t*x*y-s*z, t*x*z+s*y), (t*x*y+s*z, t*y*y+c, t*y*z-s*x), (t*x*z-s*y, t*y*z+s*x, t*z*z+c))

def rot_vec(w):
    a = vlen(w)
    return I3 if a < 1e-9 else rot_axis((w[0]/a, w[1]/a, w[2]/a), a)

def euler_zyx(R):
    """R = Rz·Ry·Rx  ->  (rx, ry, rz) độ."""
    ry = math.asin(max(-1.0, min(1.0, -R[2][0])))
    if abs(R[2][0]) < 0.99999:
        rx = math.atan2(R[2][1], R[2][2]); rz = math.atan2(R[1][0], R[0][0])
    else:
        rx = math.atan2(-R[1][2], R[1][1]); rz = 0.0
    return math.degrees(rx), math.degrees(ry), math.degrees(rz)

NS = ''   # tiền tố namespace của rig, vd 'Hero_Rig_V2:' (đặt trước khi collect)
def _strip(n): return n.split(':')[-1]

def W_of(api, n):
    m = api.world_matrix(NS + n)
    return tuple(tuple(m[c*4+r] for c in range(3)) for r in range(3)), (m[12], m[13], m[14])

LEG_JOINTS = ('Hip_L', 'Knee_L', 'Ankle_L', 'Hip_R', 'Knee_R', 'Ankle_R')
LEG_BONES = (('thigh_L', 'Hip_L', 'Knee_L'), ('shin_L', 'Knee_L', 'Ankle_L'), ('thigh_R', 'Hip_R', 'Knee_R'), ('shin_R', 'Knee_R', 'Ankle_R'))

# ---------------------------------------------------------------- cấu hình Hammer StormGod
BODY = 'char_main_t2_body'
SCARF = 'char_main_t2_scarf_2'
SCARF_A = 'char_main_t2_scarf_1'   # khăn quanh cổ (joint1_R..joint4_R)
CHAINS_HAMMER = {
    'ScarfB': dict(ctl=['CTL_ScarfB1_R', 'CTL_ScarfB2_R', 'CTL_ScarfB3_R'], end='DEF_ScarfBEnd_R',
                   skin={SCARF: {'joint6_R': 0, 'joint7_R': 1, 'joint8_R': 2}}),
    'ScarfA': dict(ctl=['CTL_ScarfA1_R', 'CTL_ScarfA2_R', 'CTL_ScarfA3_R', 'CTL_ScarfA4_R'], end='DEF_ScarfAEnd_R',
                   skin={SCARF_A: {'joint1_R': 0, 'joint2_R': 1, 'joint3_R': 2, 'joint4_R': 3}}),
    'SkirtBack': dict(ctl=['CTL_SkirtBack1_M', 'CTL_SkirtBack2_M'], end='DEF_SkirtBackEnd_M',
                      skin={BODY: {'joint16': 0, 'joint17': 1}}),
    'SkirtSide_R': dict(ctl=['CTL_SkirtSide1_R', 'CTL_SkirtSide2_R'], end='DEF_SkirtSideEnd_R',
                        skin={BODY: {'joint10_R': 0, 'joint11_R': 1}}),
    'SkirtSide_L': dict(ctl=['CTL_SkirtSide1_L', 'CTL_SkirtSide2_L'], end='DEF_SkirtSideEnd_L',
                        skin={BODY: {'joint10_L': 0, 'joint11_L': 1}}),
    'SkirtFront': dict(ctl=['CTL_SkirtFront1_M', 'CTL_SkirtFront2_M'], end='DEF_SkirtFrontEnd_M',
                       skin={BODY: {'joint13': 0, 'joint14': 1}}),
}
# freq Hz, zeta, mỗi đoạn; gain = hệ số lực quán tính (1 = vật lý thật); maxang = góc lệch tối đa so với nền (độ)
PARAMS = {
    'ScarfB':      dict(collide='all', contact='hard', freq=(1.8, 2.2, 2.6), zeta=(0.30, 0.25, 0.22), gain=1.0, maxang=70, margin=0.3),
    'SkirtBack':   dict(collide='legs', freq=(3.2, 3.6), zeta=(0.5, 0.45), gain=1.0, maxang=40, margin=0.3),
    'SkirtSide_R': dict(collide='legs', freq=(3.2, 3.6), zeta=(0.5, 0.45), gain=1.0, maxang=40, margin=0.3),
    'SkirtSide_L': dict(collide='legs', freq=(3.2, 3.6), zeta=(0.5, 0.45), gain=1.0, maxang=40, margin=0.3),
    'SkirtFront':  dict(collide='legs', freq=(3.2, 3.6), zeta=(0.5, 0.45), gain=1.0, maxang=40, margin=0.3),
}

# Bản mềm cho clip LOOP (Hammer Hit 9879, 2026-12-07); tên riêng để không bị khối PARAMS_SOFT ở cuối file (Stun) đè
def _soft(**k): return dict(dict(gain=1.0, maxang=30, maxang_col=55, margin=1.0, settle=0), **k)
PARAMS_LOOP = {
    'ScarfB':      _soft(collide='all', contact='hard', freq=(3.2, 3.6, 4.0), zeta=(0.60, 0.55, 0.50)),
    # khăn cổ: va chạm với trụ ngực + tay (collect_upper), KHÔNG dùng mesh thân (hở cổ, báo xuyên ảo, không hội tụ)
    'ScarfA':      _soft(collide=('torso', 'pelvis', 'x:char_main_t2_hood', 'x:char_main_t2_scarf_2', 'x:char_main_t2_body'), contact='hard',
                         freq=(3.4, 3.8, 4.2, 4.6), zeta=(0.80, 0.75, 0.70, 0.65), maxang=6, maxang_col=14),   # cần collect_upper + collect_obstacles (radius hood 4, scarf_2 5, body 3)
    'SkirtBack':   _soft(collide=('legs', 'pelvis'), freq=(3.6, 4.0), zeta=(0.70, 0.65)),
    'SkirtSide_R': _soft(collide=('legs', 'pelvis'), freq=(3.6, 4.0), zeta=(0.70, 0.65)),
    'SkirtSide_L': _soft(collide=('legs', 'pelvis'), freq=(3.6, 4.0), zeta=(0.70, 0.65)),
    'SkirtFront':  _soft(collide=('legs', 'pelvis'), freq=(3.6, 4.0), zeta=(0.70, 0.65)),
}

# ---------------------------------------------------------------- thu thập chuyển động nền
def _flat(P): return [(P[3*i], P[3*i+1], P[3*i+2]) for i in range(len(P)//3)]

def collect(api, chains, frames, log=print):
    for j in api.jiggles(): api.set_jiggle(j, enabled=False)
    frames = list(frames)
    data = dict(frames=frames, chains={}, body={}, meshes={})
    # 1) phân loại đỉnh
    cloth_keys = {}   # (mesh, vertex idx) -> (chain, seg)
    skin_all = set()
    for cn, c in chains.items():
        for mesh, mp in c['skin'].items():
            for jn in mp: skin_all.add(jn)
    topo = {}
    for mesh in set(m for c in chains.values() for m in c['skin']):
        md = api.mesh_data(NS + mesh)
        dom = {}
        for i, v in enumerate(md['vertices']):
            w = api.vertex_weights(v)
            dom[i] = _strip(max(w, key=lambda t: t[1])[0]) if w else ''
        topo[mesh] = (md, dom)
    for cn, c in chains.items():
        for mesh, mp in c['skin'].items():
            md, dom = topo[mesh]
            for i, jn in dom.items():
                if jn in mp: cloth_keys[(mesh, i)] = (cn, mp[jn])
    mdb, domb = topo[BODY] if BODY in topo else (api.mesh_data(NS + BODY), None)
    if domb is None:
        domb = {i: (_strip(max(api.vertex_weights(v), key=lambda t: t[1])[0]) if api.vertex_weights(v) else '') for i, v in enumerate(mdb['vertices'])}
    # đỉnh nằm trong cụm joint vải khác (không thuộc chuỗi đang làm) vẫn tính là vải: bỏ khỏi thân
    cloth_like = ('joint10', 'joint11', 'joint13', 'joint14', 'joint16', 'joint17')
    core = [i for i in range(len(mdb['vertices'])) if not domb[i].startswith(cloth_like)]
    data['core'] = core
    legs_pre = ('Hip_', 'Knee_', 'Ankle_', 'Toes_')
    data['core_sets'] = {'all': core, 'legs': [i for i in core if domb[i].startswith(legs_pre)], 'upper': [i for i in core if not domb[i].startswith(legs_pre)]}
    data['face_sizes'] = mdb['face_sizes']; data['face_corners'] = mdb['face_corners']
    data['cloth_keys'] = cloth_keys
    data['dom'] = domb
    data['legj'] = []
    # 2) mỗi frame
    for cn, c in chains.items():
        data['chains'][cn] = dict(ctl=c['ctl'], end=c['end'], pos=[], W=[], Wg=[])
    for f in frames:
        api.set_frame(f)
        for cn, c in chains.items():
            pos = []; W = []; Wg = []
            for n in c['ctl']:
                w, p = W_of(api, n); W.append(w); pos.append(p)
                Wg.append(W_of(api, n + '_grp')[0])
            pos.append(W_of(api, c['end'])[1])
            d = data['chains'][cn]; d['pos'].append(pos); d['W'].append(W); d['Wg'].append(Wg)
        data['legj'].append({n: W_of(api, 'DEF_' + n)[1] for n in LEG_JOINTS})
        for mesh in topo:
            data['meshes'].setdefault(mesh, []).append(_flat(api.mesh_data(NS + mesh, posed=True)['positions']))
    # G cố định (con trong grp của cha) đo ở frame đầu
    for cn, d in data['chains'].items():
        d['G'] = [None] + [mmul(mT(d['W'][0][k-1]), d['Wg'][0][k]) for k in range(1, len(d['ctl']))]
    log('collect xong: %d frame, %d đỉnh vải, %d đỉnh thân' % (len(frames), len(cloth_keys), len(core)))
    return data


def add_weights(api, data, chains, log=print):
    """Trọng số skin thật của đỉnh vải theo từng đoạn: {(mesh, i): {seg: w}} (phần còn lại bám thân)."""
    vids = {}
    cw = {}
    for (mesh, i), (cn, k) in data['cloth_keys'].items():
        if mesh not in vids: vids[mesh] = api.mesh_data(NS + mesh)['vertices']
        mp = chains[cn]['skin'][mesh]
        w = {}
        for jn, wt in api.vertex_weights(vids[mesh][i]):
            jn = _strip(jn)
            if jn in mp: w[mp[jn]] = w.get(mp[jn], 0.0) + wt
        cw[(mesh, i)] = w
    data['cloth_w'] = cw
    log('trọng số skin của %d đỉnh vải' % len(cw))

def blend_pos(w, v0, Qs, p, kp):
    v = v0
    for kk, wk in w.items():
        moved = vadd(p[kk], mv(Qs[kk], vsub(v0, kp[kk])))
        v = vadd(v, vmul(vsub(moved, v0), wk))
    return v

# ---------------------------------------------------------------- truy vấn thân (khoảng cách có dấu tới mesh)
def _closest_on_tri(p, a, b, c):
    ab = vsub(b, a); ac = vsub(c, a); ap = vsub(p, a)
    d1 = vdot(ab, ap); d2 = vdot(ac, ap)
    if d1 <= 0 and d2 <= 0: return a
    bp = vsub(p, b); d3 = vdot(ab, bp); d4 = vdot(ac, bp)
    if d3 >= 0 and d4 <= d3: return b
    vc = d1*d4-d3*d2
    if vc <= 0 and d1 >= 0 and d3 <= 0:
        v = d1/(d1-d3); return vadd(a, vmul(ab, v))
    cp = vsub(p, c); d5 = vdot(ab, cp); d6 = vdot(ac, cp)
    if d6 >= 0 and d5 <= d6: return c
    vb = d5*d2-d1*d6
    if vb <= 0 and d2 >= 0 and d6 <= 0:
        w = d2/(d2-d6); return vadd(a, vmul(ac, w))
    va = d3*d6-d5*d4
    if va <= 0 and (d4-d3) >= 0 and (d5-d6) >= 0:
        w = (d4-d3)/((d4-d3)+(d5-d6)); return vadd(b, vmul(vsub(c, b), w))
    den = 1.0/(va+vb+vc); v = vb*den; w = vc*den
    return vadd(a, vadd(vmul(ab, v), vmul(ac, w)))

class BodyField:
    """Mesh thân của một frame: lưới ô để tìm đỉnh gần, rồi mặt quanh đỉnh đó."""
    CELL = 6.0
    def __init__(self, P, core, tris, vt):
        self.P = P; self.tris = tris; self.vt = vt
        self.grid = {}
        c = self.CELL
        for i in core:
            if i not in vt: continue
            p = P[i]
            self.grid.setdefault((int(p[0]//c), int(p[1]//c), int(p[2]//c)), []).append(i)
    def query(self, p, near=6):
        """(khoảng cách có dấu: >0 ngoài, <0 trong; pháp tuyến ngoài) hoặc None nếu quá xa."""
        c = self.CELL; P = self.P
        ix, iy, iz = int(p[0]//c), int(p[1]//c), int(p[2]//c)
        cand = []
        for r in (1, 2, 3):
            cand = []
            for dx in range(-r, r+1):
                for dy in range(-r, r+1):
                    for dz in range(-r, r+1):
                        cand += self.grid.get((ix+dx, iy+dy, iz+dz), ())
            if len(cand) >= 4: break
        if not cand: return None
        cand = sorted(cand, key=lambda i: (p[0]-P[i][0])**2+(p[1]-P[i][1])**2+(p[2]-P[i][2])**2)[:near]
        ts = set()
        for i in cand: ts.update(self.vt[i])
        best = 1e18; res = None
        for t in ts:
            a, b, cc = self.tris[t]; A, B, C = P[a], P[b], P[cc]
            q = _closest_on_tri(p, A, B, C)
            d = vsub(p, q); dd = vdot(d, d)
            if dd < best:
                n = vnorm(vcross(vsub(B, A), vsub(C, A))); best = dd
                s = 1.0 if vdot(d, n) >= 0 else -1.0
                res = (s*math.sqrt(dd), n)
        return res

def _tris(data, key='all'):
    core = set(data['core_sets'][key]); tris = []; k = 0
    for s in data['face_sizes']:
        idx = data['face_corners'][k:k+s]; k += s
        if all(i in core for i in idx):
            for j in range(1, s-1): tris.append((idx[0], idx[j], idx[j+1]))
    vt = {}
    for t, tr in enumerate(tris):
        for i in tr: vt.setdefault(i, []).append(t)
    return tris, vt


# ---------------------------------------------------------------- chân = hình nón cụt (tin cậy hơn mesh hở đầu)
def fit_leg_caps(data, bins=5, pct=0.85):
    """Bán kính theo chiều dài từng xương đùi/cẳng chân, đo từ đỉnh chân ở frame đầu."""
    P = data['meshes'][BODY][0]; J = data['legj'][0]; dom = data['dom']
    prof = {}
    for bone, a, b in LEG_BONES:
        side = a[-2:]
        A, B = J[a], J[b]; ab = vsub(B, A); L2 = vdot(ab, ab)
        rs = [[] for _ in range(bins)]
        # v2: gán đỉnh cho đúng xương theo joint skin chủ yếu (đùi = Hip_*, cẳng = Knee_*/Ankle_*/Toes_*). Bản cũ lấy mọi đỉnh chân có hình chiếu
        # nằm trong đoạn xương: khi f0 của clip là pose chạy / gập gối (Stick run) cẳng chân lọt vào ô của đùi -> bán kính 40 cm, vải bị đẩy tới 120 độ.
        own = ('Hip_',) if bone.startswith('thigh') else ('Knee_', 'Ankle_', 'Toes_')
        for i in data['core_sets']['legs']:
            if not dom[i].endswith(side) or not dom[i].startswith(own): continue
            p = P[i]; t = vdot(vsub(p, A), ab)/L2
            if t < -0.05 or t > 1.05: continue
            c = vadd(A, vmul(ab, max(0.0, min(1.0, t))))
            rs[min(bins-1, max(0, int(t*bins)))].append(vlen(vsub(p, c)))
        r = []
        for lst in rs:
            lst.sort(); r.append(min(22.0, lst[min(len(lst)-1, int(len(lst)*pct))]) if lst else None)
        # lấp ô trống
        for k in range(bins):
            if r[k] is None:
                near = [x for x in r if x is not None]; r[k] = near[0] if near else 10.0
        prof[bone] = r
    data['legprof'] = prof
    return prof

class LegCaps:
    def __init__(self, J, prof, scale=1.0):
        self.caps = []
        for bone, a, b in LEG_BONES:
            self.caps.append((J[a], J[b], prof[bone], scale))
    def query(self, p, near=0):
        best = None
        for (A, B, r, sc) in self.caps:
            ab = vsub(B, A); L2 = vdot(ab, ab)
            t = max(0.0, min(1.0, vdot(vsub(p, A), ab)/L2))
            c = vadd(A, vmul(ab, t))
            n = len(r); x = t*n - 0.5
            k0 = max(0, min(n-1, int(math.floor(x)))); k1 = min(n-1, k0+1); f = max(0.0, min(1.0, x-k0))
            rad = (r[k0]*(1-f)+r[k1]*f)*sc
            d = vsub(p, c); dl = vlen(d)
            sd = dl-rad
            if best is None or sd < best[0]:
                best = (sd, vmul(d, 1.0/dl) if dl > 1e-9 else (1.0, 0.0, 0.0))
        return best


# ---------------------------------------------------------------- hông (elip) + bàn tay (cầu): vật cản trơn thay cho mesh giáp mỏng
def collect_extra(api, data, frames=None, pct=0.92, log=print):
    """Lấy khung Root + cổ tay mỗi frame (không phụ thuộc control vải) và fit elip hông, cầu bàn tay từ mesh frame đầu."""
    frames = frames or data['frames']
    xf = []
    for f in frames:
        api.set_frame(f)
        R, p = W_of(api, 'DEF_Root_M')
        xf.append(dict(root=(R, p), wristL=W_of(api, 'DEF_Wrist_L')[1], wristR=W_of(api, 'DEF_Wrist_R')[1]))
    data['xframes'] = xf
    P = data['meshes'][BODY][0]; dom = data['dom']
    R0, p0 = xf[0]['root']
    loc = [mv(mT(R0), vsub(P[i], p0)) for i in data['core_sets']['all'] if dom[i] == 'Root_M']
    ctr = []; rad = []
    for a in range(3):
        v = sorted(q[a] for q in loc); lo = v[int(len(v)*(1-pct)/2)]; hi = v[min(len(v)-1, int(len(v)*(1-(1-pct)/2)))]
        ctr.append((lo+hi)/2); rad.append(max(4.0, (hi-lo)/2))
    data['pelvis'] = dict(c=tuple(ctr), r=tuple(rad))
    hands = {}
    for side in ('L', 'R'):
        w = xf[0]['wrist'+side]
        ds = sorted(vlen(vsub(P[i], w)) for i in data['core_sets']['all'] if dom[i].endswith('_'+side) and dom[i].startswith(('Wrist', 'Middle', 'Thumb')))
        hands[side] = ds[int(len(ds)*pct)] if ds else 8.0
    data['hands'] = hands
    log('hông elip c=%s r=%s, bàn tay r=%s' % (tuple(round(x, 1) for x in ctr), tuple(round(x, 1) for x in rad), {k: round(v, 1) for k, v in hands.items()}))

class PrimField:
    def __init__(self, data, X):
        self.R, self.pos = X['root']; self.c = data['pelvis']['c']; self.r = data['pelvis']['r']
        self.hands = [(X['wristL'], data['hands']['L']), (X['wristR'], data['hands']['R'])]
        h2 = data.get('hands2')
        if h2 and 'jt' in X:     # v2: tâm bàn tay nằm ~10 cm trước cổ tay theo hướng cẳng tay, bán kính ~11-13 (cầu cổ tay r=18 che cả cẳng tay -> đẩy ảo)
            self.hands = []
            for side in ('L', 'R'):
                wr = X['wrist'+side]; el = X['jt']['Elbow_'+side]; off, r = h2[side]
                self.hands.append((vadd(wr, vmul(vnorm(vsub(wr, el)), off)), r))
    def query(self, p, near=0):
        q = mv(mT(self.R), vsub(p, self.pos))
        u = tuple((q[i]-self.c[i])/self.r[i] for i in range(3)); k = vlen(u)
        g = tuple(u[i]/self.r[i] for i in range(3)); gl = vlen(g)
        if k < 1e-6 or gl < 1e-9: best = (-min(self.r), (0.0, 1.0, 0.0))
        else: best = ((k-1.0)*k/gl, mv(self.R, vmul(g, 1.0/gl)))
        for (w, r) in self.hands:
            d = vsub(p, w); dl = vlen(d); sd = dl-r
            if sd < best[0]: best = (sd, vmul(d, 1.0/dl) if dl > 1e-9 else (1.0, 0.0, 0.0))
        return best

# ---------------------------------------------------------------- thân trên (trụ elip ngực) + tay (nón cụt) cho khăn sau lưng / cổ
ARM_BONES = (('uarm_L', 'Shoulder_L', 'Elbow_L'), ('farm_L', 'Elbow_L', 'Wrist_L'), ('uarm_R', 'Shoulder_R', 'Elbow_R'), ('farm_R', 'Elbow_R', 'Wrist_R'))
CHEST_DOM = ('Chest_M', 'Spine1_M', 'Scapula_R', 'Scapula_L')

def fit_hands2(data):
    P = data['meshes'][BODY][0]; dom = data['dom']
    h2 = {}
    for side in ('L', 'R'):      # bàn tay v2: tâm = cổ tay + off * hướng cẳng tay, r = percentile 85 khoảng cách tới tâm
        X0 = data['xframes'][0]; w = X0['wrist'+side]; e = X0['jt']['Elbow_'+side]; u = vnorm(vsub(w, e))
        V = [P[i] for i in data['core_sets']['all'] if dom[i].endswith('_'+side) and dom[i].startswith(('Wrist', 'Middle', 'Thumb'))]
        if not V: h2[side] = (8.0, 9.0); continue
        c = tuple(sum(v[k] for v in V)/len(V) for k in range(3)); off = max(0.0, vdot(vsub(c, w), u))
        c2 = vadd(w, vmul(u, off)); ds = sorted(vlen(vsub(v, c2)) for v in V)
        h2[side] = (off, max(7.0, ds[int(len(ds)*0.85)]))
    data['hands2'] = h2
    return h2

def collect_upper(api, data, log=print):
    """Khung ngực + khớp tay mỗi frame (thêm vào data['xframes']) rồi fit trụ elip ngực và nón cụt tay từ mesh frame đầu.
    Gọi sau collect_extra."""
    for t, f in enumerate(data['frames']):
        api.set_frame(f)
        X = data['xframes'][t]
        X['chest'] = W_of(api, 'DEF_Chest_M')
        X['jt'] = {n: W_of(api, 'DEF_' + n)[1] for n in ('Shoulder_L', 'Elbow_L', 'Wrist_L', 'Shoulder_R', 'Elbow_R', 'Wrist_R')}
    P = data['meshes'][BODY][0]; dom = data['dom']
    R0, p0 = data['xframes'][0]['chest']
    loc = [mv(mT(R0), vsub(P[i], p0)) for i in data['core_sets']['all'] if dom[i] in CHEST_DOM]
    def rng(a, pct=0.92):
        v = sorted(q[a] for q in loc); lo = v[int(len(v)*(1-pct)/2)]; hi = v[min(len(v)-1, int(len(v)*(1-(1-pct)/2)))]
        return (lo+hi)/2, max(4.0, (hi-lo)/2)
    (cx, rx), (cy, hy), (cz, rz) = rng(0), rng(1), rng(2)
    data['chest'] = dict(c=(cx, cy, cz), r=(rx, rz), h=hy)
    J = data['xframes'][0]['jt']; prof = {}
    for bone, a, b in ARM_BONES:
        side = a[-2:]; A, B = J[a], J[b]; ab = vsub(B, A); L2 = vdot(ab, ab)
        rs = [[] for _ in range(4)]
        for i in data['core_sets']['all']:
            if not dom[i].endswith(side) or not dom[i].startswith(('Shoulder', 'Elbow', 'Wrist')): continue
            q = P[i]; t = vdot(vsub(q, A), ab)/L2
            if t < -0.05 or t > 1.05: continue
            c = vadd(A, vmul(ab, max(0.0, min(1.0, t))))
            rs[min(3, max(0, int(t*4)))].append(vlen(vsub(q, c)))
        r = []
        for lst in rs:
            lst.sort(); r.append(lst[min(len(lst)-1, int(len(lst)*0.85))] if lst else None)
        near = [x for x in r if x is not None]
        prof[bone] = [x if x is not None else (near[0] if near else 6.0) for x in r]
    data['armprof'] = prof
    fit_hands2(data)
    log('ngực: c=%s rx,rz=%s h=%.1f; tay: %s' % (tuple(round(x, 1) for x in data['chest']['c']), tuple(round(x, 1) for x in data['chest']['r']), hy,
                                                   {k: [round(x, 1) for x in v] for k, v in prof.items()}))

class TorsoField:
    """Trụ elip ngực (trục Y của khung ngực, hai đầu cắt phẳng) + nón cụt hai tay."""
    def __init__(self, data, X):
        self.R, self.pos = X['chest']; ch = data['chest']
        self.c = ch['c']; self.rx, self.rz = ch['r']; self.h = ch['h']
        J = X['jt']; self.caps = [(J[a], J[b], data['armprof'][bone]) for bone, a, b in ARM_BONES]
    def query(self, p, near=0):
        q = mv(mT(self.R), vsub(p, self.pos)); x = q[0]-self.c[0]; y = q[1]-self.c[1]; z = q[2]-self.c[2]
        u0, u2 = x/self.rx, z/self.rz; k = math.sqrt(u0*u0+u2*u2)
        g0, g2 = x/(self.rx*self.rx), z/(self.rz*self.rz); gl = math.sqrt(g0*g0+g2*g2)
        if k < 1e-6 or gl < 1e-9: sdr = -min(self.rx, self.rz); nr = (0.0, 0.0)
        else: sdr = (k-1.0)*k/gl; nr = (g0/gl, g2/gl)
        sdy = abs(y)-self.h; ny = 1.0 if y >= 0 else -1.0
        if sdr <= 0 and sdy <= 0:                 # trong trụ: gần mặt nào đẩy ra mặt đó
            best = (sdr, mv(self.R, (nr[0], 0.0, nr[1]))) if sdr >= sdy else (sdy, mv(self.R, (0.0, ny, 0.0)))
        else:
            a, b = max(0.0, sdr), max(0.0, sdy); sd = math.sqrt(a*a+b*b)
            n = (nr[0]*a, ny*b, nr[1]*a); nl = vlen(n)
            best = (sd, mv(self.R, vmul(n, 1.0/nl)) if nl > 1e-9 else (0.0, 1.0, 0.0))
        for (A, B, r) in self.caps:
            ab = vsub(B, A); L2 = vdot(ab, ab)
            t = max(0.0, min(1.0, vdot(vsub(p, A), ab)/L2)); c = vadd(A, vmul(ab, t))
            n_ = len(r); xx = t*n_ - 0.5; k0 = max(0, min(n_-1, int(math.floor(xx)))); k1 = min(n_-1, k0+1); f = max(0.0, min(1.0, xx-k0))
            rad = r[k0]*(1-f)+r[k1]*f
            d = vsub(p, c); dl = vlen(d); sd = dl-rad
            if sd < best[0]: best = (sd, vmul(d, 1.0/dl) if dl > 1e-9 else (1.0, 0.0, 0.0))
        return best

def _all_keys(data): return list(data['core_sets'])+['pelvis']+(['torso'] if 'chest' in data else [])+['x:'+n for n in data.get('extra', {})]

def collect_obstacles(api, data, names, frames=None, radius=None, log=print):
    """Mesh thật làm vật cản (mũ, búa, khăn khác...): vị trí đã skin mỗi frame + lưới mặt. Dùng khoá 'x:<tên mesh>' trong collide.
    radius={tên: r_cm}: mesh mỏng/hở (khăn, mũ) → đám cầu tại đỉnh (không dùng dấu pháp tuyến). Mesh của chính chuỗi khác (vd khăn B) phải đã được key xong trước khi gọi (lấy tư thế thật). Va chạm nên dùng max_depth ≈ 8 (mesh hở → dấu đổi, báo xuyên ảo)."""
    frames = frames or data['frames']
    ex = data.setdefault('extra', {})
    for n in names:
        md = api.mesh_data(NS + n)
        fs = md['face_sizes']; fc = md['face_corners']; tris = []; k = 0
        for sz in fs:
            idx = fc[k:k+sz]; k += sz
            for j in range(1, sz-1): tris.append((idx[0], idx[j], idx[j+1]))
        vt = {}
        for t, tr in enumerate(tris):
            for i in tr: vt.setdefault(i, []).append(t)
        pos = []
        for f in frames:
            api.set_frame(f); pos.append(_flat(api.mesh_data(NS + n, posed=True)['positions']))
        ex[n] = dict(pos=pos, tris=tris, vt=vt, idx=list(range(len(pos[0]))), r=(radius or {}).get(n))
    log('vật cản mesh thật: %s' % ', '.join(names))

class CloudField:
    """Mesh mỏng (khăn khác, mũ) = đám cầu bán kính r đặt tại các đỉnh: không phụ thuộc dấu pháp tuyến nên không có xuyên ảo."""
    CELL = 8.0
    def __init__(self, P, r):
        self.P = P; self.r = r; self.grid = {}
        c = self.CELL
        for i, p in enumerate(P): self.grid.setdefault((int(p[0]//c), int(p[1]//c), int(p[2]//c)), []).append(i)
    def query(self, p, near=0):
        c = self.CELL; ix, iy, iz = int(p[0]//c), int(p[1]//c), int(p[2]//c); P = self.P
        best = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for i in self.grid.get((ix+dx, iy+dy, iz+dz), ()):
                        q = P[i]; d = (p[0]-q[0], p[1]-q[1], p[2]-q[2]); dl = math.sqrt(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]); sd = dl-self.r
                        if best is None or sd < best[0]: best = (sd, (d[0]/dl, d[1]/dl, d[2]/dl) if dl > 1e-9 else (1.0, 0.0, 0.0))
        return best

class MultiField:
    """Nhiều vật cản: lấy cái đang bị đâm sâu nhất."""
    def __init__(self, fields): self.fields = fields
    def query(self, p, near=0):
        best = None
        for f in self.fields:
            q = f.query(p)
            if q is not None and (best is None or q[0] < best[0]): best = q
        return best

def pick(flds, spec):
    keys = [spec] if isinstance(spec, str) else list(spec)
    return flds[keys[0]] if len(keys) == 1 else MultiField([flds[k] for k in keys])

def make_field(data, key, t, Pa=None, Ja=None, Xa=None, Ea=None):
    if key.startswith('x:'):
        e = data['extra'][key[2:]]
        P = Ea[key[2:]] if Ea else e['pos'][t]
        return CloudField(P, e['r']) if e.get('r') else BodyField(P, e['idx'], e['tris'], e['vt'])
    if key == 'pelvis':
        return PrimField(data, Xa if Xa is not None else data['xframes'][t])
    if key == 'torso':
        return TorsoField(data, Xa if Xa is not None else data['xframes'][t])
    if key == 'legs':
        return LegCaps(Ja if Ja is not None else data['legj'][t], data['legprof'], data.get('leg_scale', 1.0))
    return BodyField(Pa if Pa is not None else data['meshes'][BODY][t], data['core_sets'][key], *data['_tv'][key])

# ---------------------------------------------------------------- mô phỏng
def simulate(data, params, substeps=6, fps=30.0, kc=40.0, contact_damp=0.8, hard_depth=3.0, cap_push=3.0, cap_hard=1.0, max_depth=25.0, min_lever=6.0, collide=True, log=print):
    """Lò xo bám + va chạm kiểu phạt (lực đẩy ra tỉ lệ độ xuyên, có giảm chấn) + đẩy cứng khi xuyên sâu hơn hard_depth."""
    frames = data['frames']; T = len(frames)
    data['_tv'] = {key: _tris(data, key) for key in data['core_sets']}
    if 'legprof' not in data: fit_leg_caps(data)
    g = (0.0, -980.0, 0.0)
    plate = {}
    for (mesh, i), (cn, k) in data['cloth_keys'].items():
        for kk, w_ in data['cloth_w'][(mesh, i)].items():
            if w_ >= 0.25: plate.setdefault((cn, kk), []).append((mesh, i))
    allow = {}
    if collide:
        f0 = {key: make_field(data, key, 0) for key in _all_keys(data)}
        for (mesh, i), (cn, k) in data['cloth_keys'].items():
            q = pick(f0, params[cn].get('collide', 'all')).query(data['meshes'][mesh][0][i])
            allow[(mesh, i)] = max(0.0, -q[0]) if q else 0.0
    dt = 1.0/(fps*substeps)
    st = {}
    for cn, d in data['chains'].items():
        prm = params[cn]; n = len(d['ctl']); kin = d['pos']
        st[cn] = dict(n=n, L=[vlen(vsub(kin[0][j+1], kin[0][j])) for j in range(n)], K=[0.0]*n, C=[0.0]*n,
                      p=[kin[0][j] for j in range(n+1)], vel=[(0.0, 0.0, 0.0)]*(n+1),
                      Rb0=d['Wg'][0][0], maxang=math.radians(prm['maxang']), maxang_col=math.radians(prm.get('maxang_col', prm['maxang']*2)), out=[list(kin[0])])

    def contact_rows(cn, k, S, kp, fld, t, a, prm):
        p = S['p']
        n_ = S['n']
        Qs = [rot_arc(vnorm(vsub(kp[j+1], kp[j])), vnorm(vsub(p[j+1], p[j]))) for j in range(n_)]
        rows = []; deep = 0.0
        for (mesh, i) in plate.get((cn, k), ()):
            v0 = vlerp(data['meshes'][mesh][t-1][i], data['meshes'][mesh][t][i], a)
            vq = blend_pos(data['cloth_w'][(mesh, i)], v0, Qs, p, kp)
            q = fld.query(vq)
            if q is None: continue
            depth = -q[0]
            if depth > max_depth: continue
            over = depth - allow[(mesh, i)] - prm['margin']
            r_ = vsub(vq, p[k])
            if over > 0.0 and vlen(r_) >= min_lever:
                rows.append((r_, vmul(q[1], over))); deep = max(deep, over)
        return rows, deep

    def solve_omega(rows):
        A = [[0.0]*3 for _ in range(3)]; b = [0.0]*3
        for (r, dl) in rows:
            rxm = ((0, -r[2], r[1]), (r[2], 0, -r[0]), (-r[1], r[0], 0))
            for a_ in range(3):
                for b_ in range(3):
                    A[a_][b_] += sum(rxm[m_][a_]*rxm[m_][b_] for m_ in range(3))
                b[a_] += -sum(rxm[m_][a_]*dl[m_] for m_ in range(3))
        for a_ in range(3): A[a_][a_] += 1e-3*(1+A[a_][a_])
        return _solve3(A, b)

    for t in range(1, T):
        for s_ in range(substeps):
            a = (s_+1)/substeps
            for cn in st:
                prm = params[cn]; sf = prm.get('settle', 10)
                tt = t - 1 + a
                w = max(0.0, min(1.0, (tt-(T-1-sf))/sf)) if sf else 0.0
                for k in range(st[cn]['n']):
                    z = prm['zeta'][k] + (1.3-prm['zeta'][k])*w; fq = prm['freq'][k]*(1+0.7*w)
                    st[cn]['K'][k] = (2*math.pi*fq)**2; st[cn]['C'][k] = 2*z*2*math.pi*fq
            if collide:
                Pa = [vlerp(u, w_, a) for u, w_ in zip(data['meshes'][BODY][t-1], data['meshes'][BODY][t])]
                Ja = {n_: vlerp(data['legj'][t-1][n_], data['legj'][t][n_], a) for n_ in LEG_JOINTS}
                xa, xb = data['xframes'][t-1], data['xframes'][t]
                Xa = {}
                for k_, vb in xb.items():
                    va = xa[k_]
                    if k_ in ('root', 'chest'): Xa[k_] = (vb[0] if a >= 0.5 else va[0], vlerp(va[1], vb[1], a))
                    elif k_ == 'jt': Xa[k_] = {n_: vlerp(va[n_], vb[n_], a) for n_ in vb}
                    else: Xa[k_] = vlerp(va, vb, a)
                Ea = {n_: [vlerp(u, w_, a) for u, w_ in zip(e_['pos'][t-1], e_['pos'][t])] for n_, e_ in data.get('extra', {}).items()}
                flds = {key: make_field(data, key, t, Pa, Ja, Xa, Ea) for key in _all_keys(data)}
            for cn, d in data['chains'].items():
                S = st[cn]; n = S['n']; L = S['L']; p = S['p']; vel = S['vel']; kin = d['pos']; prm = params[cn]
                kp = [vlerp(kin[t-1][j], kin[t][j], a) for j in range(n+1)]
                dk = [vnorm(vsub(kp[j+1], kp[j])) for j in range(n)]
                gcomp = vsub(g, mv(mmul(d['Wg'][t][0], mT(S['Rb0'])), g))
                p[0] = kp[0]
                # lực tiếp xúc từ vị trí hiện tại
                Fc = [(0.0, 0.0, 0.0)]*(n+1); touching = [False]*(n+1); hard = [None]*(n+1)
                if collide and prm.get('contact', 'soft') == 'soft':
                    fld = pick(flds, prm.get('collide', 'all'))
                    for k in range(n):
                        rows, deep = contact_rows(cn, k, S, kp, fld, t, a, prm)
                        if not rows: continue
                        w = solve_omega(rows)
                        tip = vsub(p[k+1], p[k]); dsp = vcross(w, tip)
                        Fc[k+1] = vmul(dsp, kc*S['K'][k]); touching[k+1] = True
                        if deep > hard_depth:
                            wl = vlen(w); wm = cap_push/L[k]
                            if wl > wm: w = vmul(w, wm/wl)
                            hard[k+1] = vcross(w, tip)
                for j in range(1, n+1):
                    k = j-1
                    Dl = I3 if j == 1 else rot_arc(dk[j-2], vnorm(vsub(p[j-1], p[j-2])))
                    Tj = vadd(p[j-1], vmul(mv(Dl, dk[k]), L[k]))
                    F = vadd(vmul(vsub(Tj, p[j]), S['K'][k]), vmul(vel[j], -S['C'][k]))
                    F = vadd(vadd(F, vmul(gcomp, prm['gain'])), Fc[j])
                    pold = p[j]
                    vj = vel[j]
                    if touching[j]: vj = vmul(vj, contact_damp)
                    v1 = vadd(vj, vmul(F, dt))
                    q = vadd(pold, vmul(v1, dt))
                    if hard[j] is not None: q = vadd(q, hard[j])
                    dirk = vnorm(vsub(q, p[j-1])); base = mv(Dl, dk[k])
                    ang = math.acos(max(-1.0, min(1.0, vdot(dirk, base))))
                    lim = S['maxang_col'] if (touching[j] or hard[j] is not None or k in S.get('hot', ())) else S['maxang']
                    if ang > lim:
                        cr = vcross(base, dirk)
                        ax = vnorm(cr) if vlen(cr) > 1e-9 else (0.0, 0.0, 1.0)
                        dirk = mv(rot_axis(ax, lim), base)
                    fl = data.get('floor')    # sàn y (cm): đốt không xuyên xuống dưới (quay đoạn lên, giữ nguyên độ dài)
                    if fl is not None:
                        ymin_ = (fl-p[j-1][1])/L[k]
                        if dirk[1] < ymin_:
                            ymin_ = max(-1.0, min(1.0, ymin_)); h_ = math.sqrt(max(1e-12, dirk[0]**2+dirk[2]**2)); s_ = math.sqrt(max(0.0, 1-ymin_*ymin_))/h_
                            dirk = (dirk[0]*s_, ymin_, dirk[2]*s_)
                    p[j] = vadd(p[j-1], vmul(dirk, L[k]))
                    vel[j] = vmul(vsub(p[j], pold), 1.0/dt)
            # chế độ cứng (khăn): xoay đoạn ra khỏi thân bằng bình phương tối thiểu, mỗi bước nhỏ
            if collide:
                for cn, d in data['chains'].items():
                    prm = params[cn]
                    if prm.get('contact', 'soft') != 'hard': continue
                    S = st[cn]; n = S['n']; L = S['L']; p = S['p']; kin = d['pos']
                    kp = [vlerp(kin[t-1][j], kin[t][j], a) for j in range(n+1)]
                    fld = pick(flds, prm.get('collide', 'all'))
                    S['hot'] = set()   # đoạn vừa bị đẩy ra khỏi vật cản: nới giới hạn góc ở bước sau (không thì kẹp góc kéo ngược vào vật cản)
                    for it in range(2):
                        moved = False
                        for k in range(n):
                            rows, deep = contact_rows(cn, k, S, kp, fld, t, a, prm)
                            if not rows: continue
                            rows = [(r, vmul(dl, min(1.0, cap_hard/max(1e-6, vlen(dl))))) for (r, dl) in rows]
                            w = solve_omega(rows); wl = vlen(w); wm = cap_hard/L[k]
                            if wl > wm: w = vmul(w, wm/wl)
                            Rw = rot_vec(w); S['hot'].add(k)
                            for j in range(k+1, n+1):
                                p[j] = vadd(p[k], mv(Rw, vsub(p[j], p[k])))
                            moved = True
                        if not moved: break
        for cn in data['chains']:
            st[cn]['out'].append(list(st[cn]['p']))
    return {cn: S['out'] for cn, S in st.items()}

def _solve3(A, b):
    # Cramer
    def det(M): return (M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1]) - M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0]) + M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0]))
    D = det(A)
    if abs(D) < 1e-12: return (0.0, 0.0, 0.0)
    r = []
    for c in range(3):
        M = [row[:] for row in A]
        for i in range(3): M[i][c] = b[i]
        r.append(det(M)/D)
    return tuple(r)

# ---------------------------------------------------------------- đổi sang xoay control
def to_rotations(data, res):
    """{control: [(rx,ry,rz) mỗi frame]} độ."""
    out = {}
    T = len(data['frames'])
    for cn, d in data['chains'].items():
        n = len(d['ctl']); states = res[cn]
        rots = [[] for _ in range(n)]
        for t in range(T):
            p = states[t]; kin = d['pos'][t]
            Wp = None
            for k in range(n):
                Q = rot_arc(vnorm(vsub(kin[k+1], kin[k])), vnorm(vsub(p[k+1], p[k])))
                Wk = mmul(Q, d['W'][t][k])
                if k == 0: R = mmul(mT(d['Wg'][t][0]), Wk)
                else: R = mmul(mmul(mT(d['G'][k]), mT(Wp)), Wk)
                Wp = Wk
                rots[k].append(euler_zyx(R))
        for k in range(n): out[d['ctl'][k]] = rots[k]
    return out

def euler_continuous(rots):
    """Mỗi frame chọn trong hai bộ Euler tương đương ((rx,ry,rz) hoặc (rx+180, 180-ry, rz+180)) + bội 360 bộ gần frame trước nhất.
    Góc xoay đốt vải tới 100-150 độ đi qua điểm kỳ dị (ry=±90) làm rx / rz nhảy 100-170 độ/frame dù chuyển động thật mượt (Stick run: 168 độ/F, góc 432)."""
    out = {}
    def near(v, ref): return v + 360.0*round((ref - v)/360.0)
    for c, r in rots.items():
        seq = [tuple(r[0])]
        for t in range(1, len(r)):
            a = r[t]; b = (a[0]+180.0, 180.0-a[1], a[2]+180.0); p = seq[-1]
            best = None
            for cand in (a, b):
                q = tuple(near(cand[i], p[i]) for i in range(3)); d = sum(abs(q[i]-p[i]) for i in range(3))
                if best is None or d < best[0]: best = (d, q)
            seq.append(best[1])
        out[c] = seq
    return out

def smooth_rots(rots, w=(0.25, 0.5, 0.25), passes=1, loop=False):
    """Làm mượt 3-tap. loop=True: frame cuối = frame đầu, làm mượt vòng quanh (không có đầu/cuối)."""
    out = {}
    for c, r in rots.items():
        v = [list(x) for x in r]
        for i in range(3):   # bỏ nhảy ±360
            for t in range(1, len(v)):
                while v[t][i]-v[t-1][i] > 180: v[t][i] -= 360
                while v[t][i]-v[t-1][i] < -180: v[t][i] += 360
        for _ in range(passes):
            nv = [x[:] for x in v]
            if loop:
                m = len(v)-1                      # chu kỳ = m frame (frame m = frame 0)
                for t in range(m):
                    for i in range(3): nv[t][i] = w[0]*v[(t-1) % m][i]+w[1]*v[t][i]+w[2]*v[(t+1) % m][i]
                nv[m] = nv[0][:]
            else:
                for t in range(1, len(v)-1):
                    for i in range(3): nv[t][i] = w[0]*v[t-1][i]+w[1]*v[t][i]+w[2]*v[t+1][i]
            v = nv
        out[c] = [tuple(x) for x in v]
    return out

def write_keys(api, data, res, final_blend=3, smooth=1, loop=False, log=print, end_zero=True):
    """loop=True: frame cuối = frame đầu (khép vòng), không kéo cuối clip về 0."""
    rots = to_rotations(data, res)
    cont = euler_continuous(rots)
    for c in rots:       # loop: chỉ nhận bản liên tục khi frame cuối vẫn trùng frame đầu (không thì mối nối nhảy 360)
        if not loop or max(abs(cont[c][-1][i]-cont[c][0][i]) for i in range(3)) < 1.0: rots[c] = cont[c]
    if smooth: rots = smooth_rots(rots, passes=smooth, loop=loop)
    T = len(data['frames'])
    if loop:
        for c, r in rots.items(): r[T-1] = r[0]
    else:
        for c, r in rots.items():          # 2–3 frame cuối trượt hẳn về 0 (dáng nghỉ idle)
            for i in range(final_blend):
                t = T-1-i; w = (final_blend-i)/(final_blend+1.0)
                r[t] = tuple(x*(1-w) for x in r[t])
            if end_zero: r[T-1] = (0.0, 0.0, 0.0)
    ctls = list(rots)
    frames = data['frames']
    for ci, f in enumerate(frames):
        api.set_frame(f)
        for c in ctls:
            rx, ry, rz = rots[c][ci]
            api.set_attr(NS+c+'.rx', rx); api.set_attr(NS+c+'.ry', ry); api.set_attr(NS+c+'.rz', rz)
        api.select([NS+c for c in ctls])
        api.set_key()
    api.select([])
    log('đã key %d control × %d frame' % (len(ctls), len(frames)))
    return rots



# ---------------------------------------------------------------- clip loop (frame cuối = frame đầu)
def tile_data(data, cycles):
    """Lặp chuyển động nền `cycles` lần (chu kỳ = frames[:-1], frame cuối trùng frame đầu nên bỏ)."""
    m = len(data['frames'])-1
    out = dict(data)
    out['frames'] = list(range(m*cycles))
    def rep(lst): return [lst[t % m] for t in range(m*cycles)]
    out['chains'] = {cn: dict(d, pos=rep(d['pos']), W=rep(d['W']), Wg=rep(d['Wg'])) for cn, d in data['chains'].items()}
    out['legj'] = rep(data['legj'])
    out['meshes'] = {k: rep(v) for k, v in data['meshes'].items()}
    out['xframes'] = rep(data['xframes'])
    out['extra'] = {n: dict(e, pos=rep(e['pos'])) for n, e in data.get('extra', {}).items()}
    return out

def simulate_loop(data, params, cycles=5, log=print, **kw):
    """Mô phỏng nhiều vòng liên tiếp, lấy vòng cuối (trạng thái ổn định) → vải khép vòng, không bắt đầu từ đứng yên.
    Trả res cho `data` gốc (frame cuối = frame đầu). Tự đặt settle=0 (không tăng giảm chấn cuối clip)."""
    params = {cn: dict(p, settle=0) for cn, p in params.items()}
    m = len(data['frames'])-1
    td = tile_data(data, cycles)
    res = simulate(td, params, log=log, **kw)
    out = {}
    for cn, states in res.items():
        last = states[m*(cycles-1):m*cycles]
        out[cn] = last + [last[0]]
        # độ hội tụ: lệch giữa hai vòng cuối (cm, đầu chuỗi)
        prev = states[m*(cycles-2):m*(cycles-1)]
        dif = max(math.dist(a[-1], b[-1]) for a, b in zip(prev, last))
        log('%s: lệch giữa 2 vòng cuối %.2f cm' % (cn, dif))
    return out

# ---------------------------------------------------------------- đo kết quả
def check(data, res, params=None, step=1):
    """Độ xuyên (cm, so với dáng nghỉ) của đỉnh vải gắn cứng theo kết quả mô phỏng. Trả {chain: (max, frame, số đỉnh >0.5 ở frame xấu nhất)}
    và tốc độ góc lớn nhất của từng control."""
    params = params or PARAMS
    data['_tv'] = {key: _tris(data, key) for key in data['core_sets']}
    if 'legprof' not in data: fit_leg_caps(data)
    f0 = {key: make_field(data, key, 0) for key in _all_keys(data)}
    allow = {}
    for (mesh, i), (cn, k) in data['cloth_keys'].items():
        q = pick(f0, params[cn].get('collide', 'all')).query(data['meshes'][mesh][0][i]); allow[(mesh, i)] = max(0.0, -q[0]) if q else 0.0
    plate = {}
    for (mesh, i), (cn, k) in data['cloth_keys'].items(): plate.setdefault((cn, k), []).append((mesh, i))
    worst = {}
    for t in range(0, len(data['frames']), step):
        flds = {key: make_field(data, key, t) for key in _all_keys(data)}
        for cn, d in data['chains'].items():
            fld = pick(flds, params[cn].get('collide', 'all'))
            p = res[cn][t]; kin = d['pos'][t]; cnt = 0; mx = 0.0
            Qs = [rot_arc(vnorm(vsub(kin[j+1], kin[j])), vnorm(vsub(p[j+1], p[j]))) for j in range(len(d['ctl']))]
            for (mesh, i), (c2, k) in data['cloth_keys'].items():
                if c2 != cn: continue
                v0 = data['meshes'][mesh][t][i]
                vq = blend_pos(data['cloth_w'][(mesh, i)], v0, Qs, p, kin)
                q = fld.query(vq)
                if q is None or -q[0] > 25: continue
                e = -q[0] - allow[(mesh, i)]
                if e > 0.5: cnt += 1
                mx = max(mx, e)
            w = worst.get(cn, (-1, 0, 0))
            if mx > w[0]: worst[cn] = (round(mx, 1), data['frames'][t], cnt)
    return worst

def summary(data, res, log=print):
    rots = to_rotations(data, res)
    for c, r in rots.items():
        mx = [round(max(abs(x[i]) for x in r), 1) for i in range(3)]
        rate = round(max(max(abs(r[t][i]-r[t-1][i]) for i in range(3)) for t in range(1, len(r))), 1)
        log('%s max %s maxΔ/F %s' % (c, mx, rate))


# ---------------------------------------------------------------- Hammer ref rig (namespace) + bản mềm v2 (2026-12-07, Stun)
# Rig Hero_Rig_V2 được ref vào scene (tên node có tiền tố 'Hero_Rig_V2:'): bọc api để tool dùng tên không tiền tố.
class NSApi:
    def __init__(self, a, ns='Hero_Rig_V2:'): self._a = a; self._ns = ns
    def __getattr__(self, k): return getattr(self._a, k)
    def world_matrix(self, n): return self._a.world_matrix(self._ns + n)
    def mesh_data(self, m, posed=False): return self._a.mesh_data(self._ns + m, posed)
    def set_attr(self, p, v): return self._a.set_attr(self._ns + p, v)
    def select(self, l): return self._a.select([self._ns + x for x in l])
    def vertex_weights(self, v):
        n0 = len(self._ns)
        return [(n[n0:] if n.startswith(self._ns) else n, w) for n, w in self._a.vertex_weights(v)]

CHAINS_HAMMER['ScarfA'] = dict(ctl=['CTL_ScarfA1_R', 'CTL_ScarfA2_R', 'CTL_ScarfA3_R', 'CTL_ScarfA4_R'], end='DEF_ScarfAEnd_R',
                               skin={'char_main_t2_scarf_1': {'joint1_R': 0, 'joint2_R': 1, 'joint3_R': 2, 'joint4_R': 3}})
PARAMS_SOFT = {
    'ScarfB': dict(collide=('all', 'pelvis'), contact='hard', freq=(3.2, 3.6, 4.0), zeta=(0.6, 0.55, 0.5), gain=1.0, maxang=30, maxang_col=55, margin=0.3),
    'ScarfA': dict(collide=('all', 'pelvis'), contact='hard', freq=(3.0, 3.4, 3.8, 4.2), zeta=(0.6, 0.55, 0.5, 0.5), gain=1.0, maxang=30, maxang_col=55, margin=0.3),
    'SkirtBack': dict(collide=('legs', 'pelvis'), freq=(3.6, 4.0), zeta=(0.7, 0.65), gain=1.0, maxang=30, maxang_col=55, margin=0.3),
    'SkirtSide_R': dict(collide=('legs', 'pelvis'), freq=(3.6, 4.0), zeta=(0.7, 0.65), gain=1.0, maxang=30, maxang_col=40, margin=0.3),
    'SkirtSide_L': dict(collide=('legs', 'pelvis'), freq=(3.6, 4.0), zeta=(0.7, 0.65), gain=1.0, maxang=30, maxang_col=30, margin=2.0),  # chân trái xuyên sẵn 6.7 cm: không cho tấm lật bên
    'SkirtFront': dict(collide=('legs', 'pelvis'), freq=(3.6, 4.0), zeta=(0.7, 0.65), gain=1.0, maxang=30, maxang_col=55, margin=0.3),
}
# Quy trình (Stun, 67 frame, ~1 phút): napi = NSApi(api); data = collect(napi, CHAINS_HAMMER, range(0, 67)); add_weights(napi, data, CHAINS_HAMMER);
# collect_extra(napi, data); res = simulate(data, PARAMS_SOFT, cap_hard=2.5); khăn smooth_rots passes=3, váy passes=2; key bằng napi.set_attr + api.set_key.
# Lưu ý: control vải phải = 0 lúc collect, trừ ScarfA1_R có dáng nghỉ ≠ 0 ở Idle (15.6, -16.2, 2.8): f66 phải về giá trị f0, không ép về 0.


# =====================================================================================================================
# v2 (2026-12-16, "Bài học lần 2"): MỘT bộ tham số, lò xo tự do không kẹp, va chạm xử lý SAU bằng đẩy liên tục.
# Đo bản cũ: va chạm đặt TRONG vòng lò xo + kẹp góc + 3 bộ tham số làm vải lệch hẳn phản ứng tự do (tương quan -0,1..0,6 ở clip chạy,
# góc đốt tới 109 độ), vải quẫy cả ở clip nhẹ. Cách mới: free_response (tuyến tính, tỉ lệ gia tốc thân) -> collide_after (đẩy ra, mượt theo thời gian).
# =====================================================================================================================
COLLIDE_V2 = {   # vật cản thay lưới thân hở (không đổi dấu): chỉ hình đơn giản
    'ScarfB': ('torso', 'pelvis', 'legs'), 'SkirtBack': ('legs', 'pelvis'), 'SkirtSide_R': ('legs', 'pelvis'),
    'SkirtSide_L': ('legs', 'pelvis'), 'SkirtFront': ('legs', 'pelvis'), 'ScarfA': ('torso', 'pelvis'),
}
FLOOR_V2 = 0.5   # cm: đỉnh vải không xuống dưới sàn


def free_response(data, params, loop, cycles=3, amp=None, log=lambda m: None):
    """Phản ứng tự do (không va chạm, không kẹp góc): một bộ lò xo cho mỗi loại vải. amp={chuỗi: hệ số} nhân góc lệch (tuyến tính, KHÔNG kẹp)."""
    prm = {cn: dict(p, maxang=150, maxang_col=150, settle=(0 if loop else p.get('settle', 8)), contact='soft') for cn, p in params.items() if cn in data['chains']}
    res = simulate_loop(data, prm, cycles=cycles, collide=False, log=log) if loop else simulate(data, prm, collide=False, log=log)
    if amp:
        for cn, a in amp.items():
            if cn not in res or abs(a - 1.0) < 1e-6: continue
            d = data['chains'][cn]; n = len(d['ctl'])
            for t in range(len(res[cn])):
                p = res[cn][t]; kin = d['pos'][t]; q = [p[0]]
                for j in range(n):
                    kd = vnorm(vsub(kin[j+1], kin[j])); sd = vnorm(vsub(p[j+1], p[j]))
                    c = max(-1.0, min(1.0, vdot(kd, sd))); ang = math.acos(c)
                    nd = sd if ang < 1e-6 else vnorm(vadd(vmul(kd, math.sin((1-a)*ang)/math.sin(ang)), vmul(sd, math.sin(a*ang)/math.sin(ang)))) if ang < math.pi-1e-3 else sd
                    q.append(vadd(q[j], vmul(nd, vlen(vsub(p[j+1], p[j])))))
                res[cn][t] = q
    return res


def _w_of(R):
    """vector xoay (trục * góc) của ma trận xoay."""
    c = max(-1.0, min(1.0, (R[0][0]+R[1][1]+R[2][2]-1)/2)); ang = math.acos(c)
    if ang < 1e-8: return (0.0, 0.0, 0.0)
    if ang > math.pi-1e-4:
        ax = (math.sqrt(max(0.0, (R[0][0]+1)/2)), math.sqrt(max(0.0, (R[1][1]+1)/2)), math.sqrt(max(0.0, (R[2][2]+1)/2)))
        return vmul(vnorm(ax), ang)
    s = 2*math.sin(ang)
    return vmul((R[2][1]-R[1][2], R[0][2]-R[2][0], R[1][0]-R[0][1]), ang/s)


def collide_after(data, res, params, loop, collide=None, margin=None, iters=16, cap_deg=7.0, relax=0.85, smooth=2, floor=None, tol=0.4, memory=True, release=0.7, nsamp=110, log=print):
    """Đẩy vải ra khỏi vật cản SAU khi đã có phản ứng tự do. Mỗi frame: xuất phát từ pose tự do, xoay từng đốt (từ trên xuống) theo bình phương tối thiểu
    tới khi các đỉnh mẫu ra khỏi vật cản (độ sâu <= độ sâu ở f0 + margin); rồi làm mượt phần hiệu chỉnh theo thời gian (vòng kín nếu loop) và đẩy lại phần dư.
    Trả (res mới, báo cáo {chuỗi: (frame xấu nhất, cm còn xuyên, số lần chạm)})."""
    collide = collide or COLLIDE_V2
    frames = data['frames']; T = len(frames)
    data['_tv'] = {key: _tris(data, key) for key in data['core_sets']}
    if 'legprof' not in data: fit_leg_caps(data)
    keys = set()
    for cn in data['chains']:
        spec = collide[cn]; keys.update([spec] if isinstance(spec, str) else spec)
    f0 = {k: make_field(data, k, 0) for k in keys}
    plate = {}; allow = {}
    for (mesh, i), (cn, k) in data['cloth_keys'].items():
        if cn not in data['chains']: continue
        q = pick(f0, collide[cn]).query(data['meshes'][mesh][0][i]); allow[(mesh, i)] = max(0.0, -q[0]) if q else 0.0
        for kk, w_ in data['cloth_w'][(mesh, i)].items():
            if w_ >= 0.25: plate.setdefault((cn, kk), []).append((mesh, i))
    for key in list(plate):    # chọn đỉnh mẫu: xa điểm treo, rải đều
        lst = plate[key]; lst.sort(key=lambda mi: mi[1]); st_ = max(1, len(lst)//nsamp); plate[key] = lst[::st_]
    fl = floor if floor is not None else FLOOR_V2
    mg = {cn: (margin if margin is not None else params.get(cn, {}).get('margin', 1.0)) for cn in data['chains']}   # cm xuyên chấp nhận (1,0 = như bản cũ, mắt không thấy)

    def rows_of(cn, k, p, kin, t, fld, a):
        n = len(data['chains'][cn]['ctl'])
        Qs = [rot_arc(vnorm(vsub(kin[j+1], kin[j])), vnorm(vsub(p[j+1], p[j]))) for j in range(n)]
        rows = []; deep = 0.0
        for (mesh, i) in plate.get((cn, k), ()):
            v0 = data['meshes'][mesh][t][i]
            vq = blend_pos(data['cloth_w'][(mesh, i)], v0, Qs, p, kin)
            r_ = vsub(vq, p[k])
            if vlen(r_) < 5.0: continue
            q = fld.query(vq); push = None; over = 0.0
            if q is not None and -q[0] < 30:
                over = -q[0] - allow[(mesh, i)] - mg[cn]
                if over > 0: push = vmul(q[1], over)
            if vq[1] < fl and v0[1] >= fl - 1e-6:        # sàn
                ov2 = fl - vq[1]
                if push is None: push = (0.0, ov2, 0.0); over = ov2
                else: push = vadd(push, (0.0, ov2, 0.0)); over = max(over, ov2)
            if push is not None: rows.append((r_, push)); deep = max(deep, over)
        return rows, deep

    def worst(cn, p, kin, t, fld):
        d = 0.0
        for k in range(len(data['chains'][cn]['ctl'])):
            rows, dp = rows_of(cn, k, p, kin, t, fld, 0)
            d = max(d, dp)
        return d

    def cost_of(cn, p, kin, t, fld):
        n = len(kin)-1; c = 0.0; mx = 0.0
        for k in range(n):
            rows, dp = rows_of(cn, k, p, kin, t, fld, 0)
            c += sum(vlen(dl)**2 for (_, dl) in rows); mx = max(mx, dp)
        return c, mx

    def push_pose(cn, p, t, fld, nit):
        """Từ pose p, xoay từng đốt (trên xuống) để đẩy đỉnh mẫu ra; giữ pose tốt nhất (ít xuyên nhất) nếu lặp không hội tụ (nêm giữa hông và đùi)."""
        kin = data['chains'][cn]['pos'][t]; n = len(kin)-1; p = list(p); hit = 0
        best = cost_of(cn, p, kin, t, fld) + (list(p),)
        if best[1] <= tol: return p, 0
        for it in range(nit):
            moved = False
            for k in range(n):
                rows, deep = rows_of(cn, k, p, kin, t, fld, 0)
                if deep <= tol: continue
                w = solve_omega(rows); wl = vlen(w); cap = math.radians(cap_deg)
                if wl > cap: w = vmul(w, cap/wl)
                w = vmul(w, relax)
                Rw = rot_vec(w)
                for j in range(k+1, n+1): p[j] = vadd(p[k], mv(Rw, vsub(p[j], p[k])))
                moved = True; hit += 1
            if not moved: break
            c, mx = cost_of(cn, p, kin, t, fld)
            if c < best[0] - 1e-9: best = (c, mx, list(p))
            if mx <= tol: break
        return best[2], hit

    def solve_omega(rows):
        A = [[0.0]*3 for _ in range(3)]; b = [0.0]*3
        for (r, dl) in rows:
            rxm = ((0, -r[2], r[1]), (r[2], 0, -r[0]), (-r[1], r[0], 0))
            for a_ in range(3):
                for b_ in range(3): A[a_][b_] += sum(rxm[m_][a_]*rxm[m_][b_] for m_ in range(3))
                b[a_] += -sum(rxm[m_][a_]*dl[m_] for m_ in range(3))
        for a_ in range(3): A[a_][a_] += 1e-3*(1+A[a_][a_])
        return _solve3(A, b)

    out = {}; rep = {}
    Tm = T-1 if loop else T      # loop: frame cuối = frame đầu
    for cn, d in data['chains'].items():
        n = len(d['ctl']); L = [vlen(vsub(d['pos'][0][j+1], d['pos'][0][j])) for j in range(n)]
        free = [res[cn][t] for t in range(T)]; cur = []; hits = 0
        keysc = collide[cn]; keysl = [keysc] if isinstance(keysc, str) else list(keysc)
        flds = [{k: make_field(data, k, t) for k in keysl} for t in range(T)]
        def dirs_of(p): return [vnorm(vsub(p[j+1], p[j])) for j in range(n)]
        def from_dirs(p0, ds):
            q = [p0]
            for j in range(n): q.append(vadd(q[j], vmul(ds[j], L[j])))
            return q
        def pose_dev(a, b): return sum(math.degrees(math.acos(max(-1.0, min(1.0, vdot(x, y))))) for x, y in zip(dirs_of(a), dirs_of(b)))
        # Giải theo thời gian, có nhớ: ứng viên A = pose tự do frame t, B = giữ phần hiệu chỉnh của frame trước (cùng xoay thế giới so với pose tự do).
        # Chọn ứng viên ít xuyên + ít nhảy so với frame trước nhất (không có thì váy lật qua lại giữa "trên đùi" và "trước đùi" -> giật 40-50 độ/frame).
        sol = [None]*Tm
        for ps in range(2 if loop else 1):
            for t in range(Tm):
                prev = sol[t-1] if (t > 0 or (ps == 1 and sol[Tm-1] is not None)) else None
                tp = (t-1) % Tm
                fl_t = pick(flds[t], keysc)
                cand = []
                pa, ha = push_pose(cn, free[t], t, fl_t, iters); cand.append(pa); hits += ha
                if prev is not None and memory:
                    fd0 = dirs_of(free[tp]); pd = dirs_of(prev); fd1 = dirs_of(free[t])
                    sd = [mv(rot_vec(vmul(_w_of(rot_arc(fd0[j], pd[j])), release)), fd1[j]) for j in range(n)]   # giữ hiệu chỉnh trước nhưng nhả dần (x release), không dính mãi
                    pb, hb = push_pose(cn, from_dirs(free[t][0], sd), t, fl_t, iters); cand.append(pb); hits += hb
                best = None
                for q in cand:
                    c_, mx_ = cost_of(cn, q, d['pos'][t], t, fl_t)
                    sc = 2.0*max(0.0, mx_-tol) + (0.05*pose_dev(q, prev) if prev is not None else 0.0)
                    if best is None or sc < best[0]: best = (sc, q)
                sol[t] = best[1]
        cur = sol[:]
        if loop: cur.append(cur[0])
        # hiệu chỉnh = xoay thế giới của từng đốt so với pose tự do; làm mượt theo thời gian (vòng kín nếu loop), rồi đẩy lại phần dư
        for sp in range(smooth):
            corr = []
            for t in range(Tm):
                row = []
                for j in range(n):
                    fd = vnorm(vsub(free[t][j+1], free[t][j])); cd = vnorm(vsub(cur[t][j+1], cur[t][j])); row.append(_w_of(rot_arc(fd, cd)))
                corr.append(row)
            if release < 1.0 and sp == 0:     # nhả từ từ: hiệu chỉnh tăng tức thì (để không xuyên) nhưng giảm dần (vải rơi xuống, không bật về pose tự do trong 1 frame)
                for _ in range(2 if loop else 1):
                    prevc = corr[Tm-1] if loop else None
                    for t in range(Tm):
                        if prevc is not None:
                            for j in range(n):
                                dec = vmul(prevc[j], release)
                                if vlen(dec) > vlen(corr[t][j]): corr[t][j] = dec
                        prevc = corr[t]
            new = []
            for t in range(Tm):
                ia, ib = ((t-1) % Tm, (t+1) % Tm) if loop else (max(0, t-1), min(Tm-1, t+1))
                p = [free[t][0]]
                for j in range(n):
                    a_, c_, b_ = corr[ia][j], corr[t][j], corr[ib][j]
                    sm = tuple(0.25*a_[i]+0.5*c_[i]+0.25*b_[i] for i in range(3))
                    fd = vnorm(vsub(free[t][j+1], free[t][j])); nd = mv(rot_vec(sm), fd)
                    p.append(vadd(p[j], vmul(nd, L[j])))
                new.append(p)
            cur = []
            for t in range(Tm):
                p, h = push_pose(cn, new[t], t, pick(flds[t], keysc), 6); cur.append(p); hits += h
            if loop: cur.append(cur[0])
        wmax = (0.0, 0)
        for t in range(Tm):
            w_ = worst(cn, cur[t], d['pos'][t], t, pick(flds[t], keysc))
            if w_ > wmax[0]: wmax = (w_, frames[t])
        out[cn] = cur; rep[cn] = (round(wmax[0], 1), wmax[1], hits)
        log('%s: va chạm sau xong, còn xuyên %.1f cm (frame %s), %d lần đẩy' % (cn, wmax[0], wmax[1], hits))
    return out, rep


def corr_with_free(data, res, free):
    """Tương quan 0..1 giữa vị trí đầu vải sau va chạm và phản ứng tự do (đo mức giữ quan hệ với chuyển động thân)."""
    o = {}
    for cn in res:
        d = data['chains'][cn]; a = []; b = []
        for t in range(len(data['frames'])):
            for i in range(3):
                a.append(res[cn][t][-1][i]-d['pos'][t][-1][i]); b.append(free[cn][t][-1][i]-d['pos'][t][-1][i])
        ma = sum(a)/len(a); mb = sum(b)/len(b); sa = math.sqrt(sum((x-ma)**2 for x in a)); sb = math.sqrt(sum((x-mb)**2 for x in b))
        o[cn] = round(sum((x-ma)*(y-mb) for x, y in zip(a, b))/(sa*sb), 2) if sa > 1e-9 and sb > 1e-9 else 1.0
    return o
