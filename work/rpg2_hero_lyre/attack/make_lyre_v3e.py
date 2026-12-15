# Đàn Lyre (CTL_HandSp_R) cho Hero_Lyre_attack_V3 theo nhịp weapon_CTL của Hero_Scarf_Lyre_SoundWaves.ma: f0-4 vào tư thế gảy, giữ f4-25 (nằm dọc cẳng tay phải), về idle f25-35. Không lò xo, không trôi.
# Chạy trong Frolvy (cổng MCP) bằng: python3 -I tools/frolvy_port.py <cổng> work/rpg2_hero_lyre/attack/make_lyre_ref.py
# Tham số (độ) đọc từ /tmp/lyre_work/params.json nếu có (để thử nhanh), không có thì dùng mặc định bên dưới.
# CHỈ key trên control CTL_HandSp_R. Mesh đàn không key. Timeline phải ĐANG DỪNG (nếu play chạy script tự ghi lại).
import math, time, json, os

NS = 'Hero_Rig_V3:'
CTL = NS + 'CTL_HandSp_R'
GRP = NS + 'CTL_HandSp_R_grp'
CH = ('tx', 'ty', 'tz', 'rx', 'ry', 'rz')
F0, F1 = 0, 40
FPS = 30.0
IDLE = [-32.24159240722656, -40.11790466308594, 11.439847946166992, 171.02613830566406, 17.68509864807129, -11.465888023376465]

P = dict(pitch=30.0, yaw=90.0, side=10.0, out=[0.0, 0.0, -22.0], hold=[-14.0, 4.0, 8.0], rise_y=8.0, arc=[-10.0, 20.0, 10.0], shift=[0.0, 0.0, 0.0], strum=[0.0, 0.0, 0.0], strum_pitch=0.0, win=[15, 19, 23, 27], pluck=18,
         s={})
_pf = '/nonexistent'
if os.path.exists(_pf):
    _d = json.load(open(_pf))
    P.update({k: v for k, v in _d.items() if k != 's'})
    if 's' in _d:
        P['s'] = {int(k): v for k, v in _d['s'].items()}


def s_of(f):
    return smooth(0, 6, f) * (1 - smooth(25, 36, f))


def s_of_old(f):
    ks = sorted(P['s'])
    if f <= ks[0]:
        return P['s'][ks[0]]
    for a, b in zip(ks, ks[1:]):
        if a <= f <= b:
            t = (f - a) / float(b - a)
            return P['s'][a] + (P['s'][b] - P['s'][a]) * t
    return P['s'][ks[-1]]


# ---------- toán 3x3 ----------
def mul3(a, b): return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def T(a): return [[a[j][i] for j in range(3)] for i in range(3)]
def mv(a, v): return [sum(a[i][k] * v[k] for k in range(3)) for i in range(3)]
def add(a, b): return [x + y for x, y in zip(a, b)]
def sub(a, b): return [x - y for x, y in zip(a, b)]
def sc(a, s): return [x * s for x in a]
def norm(a): return math.sqrt(sum(x * x for x in a))
def dot3(a, b): return sum(x * y for x, y in zip(a, b))
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def rot3(m): return [[m[i][j] for j in range(3)] for i in range(3)]
def smooth(a, b, x):
    x = max(0.0, min(1.0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)
def axis_angle(ax, ang):
    n = norm(ax)
    if n < 1e-9 or abs(ang) < 1e-9:
        return [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    x, y, z = [v / n for v in ax]
    c, s, t = math.cos(ang), math.sin(ang), 1 - math.cos(ang)
    return [[t*x*x+c, t*x*y-s*z, t*x*z+s*y], [t*x*y+s*z, t*y*y+c, t*y*z-s*x], [t*x*z-s*y, t*y*z+s*x, t*z*z+c]]
def rotE(ax, ay, az):  # Maya XYZ: R = Rz Ry Rx
    a, b, c = [math.radians(x) for x in (ax, ay, az)]
    Rx = [[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]
    Ry = [[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]
    Rz = [[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]
    return mul3(Rz, mul3(Ry, Rx))
def euler_zyx(R, prev):
    ry = -math.asin(max(-1, min(1, R[2][0])))
    rx = math.atan2(R[2][1], R[2][2])
    rz = math.atan2(R[1][0], R[0][0])
    cands = [(math.degrees(rx), math.degrees(ry), math.degrees(rz)),
             (math.degrees(rx) + 180, 180 - math.degrees(ry), math.degrees(rz) + 180)]
    best = None
    for c in cands:
        v = [a + 360 * round((p - a) / 360.0) for a, p in zip(c, prev)]
        d = sum(abs(a - p) for a, p in zip(v, prev))
        if best is None or d < best[0]:
            best = (d, v)
    return best[1]


# ---------- đặt frame an toàn khi timeline đang play ----------
api.set_playback_speed(0.1)


def sf(f):
    for _ in range(80):
        api.set_frame(f)
        if api.current_frame() == f:
            return
        time.sleep(0.05)
    raise RuntimeError('khung hình cứ chạy: dừng play rồi chạy lại')


def read_frame(f, fn):
    for _ in range(80):
        sf(f)
        v = fn()
        if api.current_frame() == f:
            return v
    raise RuntimeError('không đọc ổn định được frame %d' % f)


def Mx(n):
    w = api.world_matrix(n)
    return [[w[c * 4 + r] for c in range(4)] for r in range(4)]


def aa_from_R(R):
    tr = R[0][0] + R[1][1] + R[2][2]
    ang = math.acos(max(-1.0, min(1.0, (tr - 1) / 2.0)))
    ax = [R[2][1] - R[1][2], R[0][2] - R[2][0], R[1][0] - R[0][1]]
    n = norm(ax)
    if n < 1e-9:
        return [1.0, 0.0, 0.0], 0.0
    return sc(ax, 1.0 / n), ang


try:
    G, E, W, WL = {}, {}, {}, {}
    for f in range(F0, F1 + 1):
        G[f] = read_frame(f, lambda: Mx(GRP))
        E[f] = read_frame(f, lambda: api.world_matrix(NS + 'Elbow_R')[12:15])
        W[f] = read_frame(f, lambda: api.world_matrix(NS + 'Wrist_R')[12:15])
        WL[f] = read_frame(f, lambda: api.world_matrix(NS + 'Wrist_L')[12:15])
    def smooth_track(T_):
        Q = {f: list(T_[f]) for f in T_}
        for _ in range(3):
            N = {f: list(Q[f]) for f in Q}
            for f in range(F0, F1 + 1):
                acc = [0.0, 0.0, 0.0]
                for k, wk in zip(range(-2, 3), (1, 4, 6, 4, 1)):
                    g = min(F1, max(F0, f + k))
                    for i in range(3): acc[i] += wk * Q[g][i]
                a = min(1.0, max(0.0, (f - 2) / 3.0), max(0.0, (30 - f) / 3.0))       # chỉ làm mượt đoạn f2-30, hai đầu giữ nguyên
                for i in range(3): N[f][i] = Q[f][i] * (1 - a) + acc[i] / 16.0 * a
            Q = N
        return Q
    E, W, WL = smooth_track(E), smooth_track(W), smooth_track(WL)
    d0 = read_frame(0, lambda: api.mesh_data(NS + 'Vk_t2_Lyre_lv1')['positions'])
    cen0 = [(min(a) + max(a)) / 2.0 for a in (d0[0::3], d0[1::3], d0[2::3])]
    pg0 = [G[0][i][3] for i in range(3)]
    ctl0 = add(pg0, mv(rot3(G[0]), IDLE[:3]))
    R0 = mul3(rot3(G[0]), rotE(*IDLE[3:]))
    voff = mv(T(R0), sub(cen0, ctl0))            # tâm đàn trong khung đàn
    off = sub(ctl0, pg0)                           # idle: đàn đi theo tay

    # ---------- nhịp theo file Maya (weapon_CTL): 0->4 vào tư thế, giữ 4-25, 25-35 về idle ----------
    def sw(f): return smooth(0, 4, f) * (1 - smooth(25, 35, f))
    out = {}; prev = IDLE[3:]
    for f in range(F0, F1 + 1):
        s = sw(f)
        # tư thế giữ: đàn nằm dọc cẳng tay phải (khuỷu -> cổ tay), cánh về phía khuỷu, mặt dây quay về phía tay trái, đứng cạnh (nhìn từ trên thấy thanh mỏng)
        Y = sub(E[f], W[f]); Y = sc(Y, 1.0 / norm(Y))
        Z = [-Y[2], 0.0, Y[0]]; Z = sc(Z, 1.0 / (norm(Z) or 1.0))
        if dot3(Z, sub(WL[f], W[f])) < 0: Z = sc(Z, -1.0)
        X = cross(Y, Z)
        Rh = [[X[0], Y[0], Z[0]], [X[1], Y[1], Z[1]], [X[2], Y[2], Z[2]]]
        cen_h = add(sc(add(E[f], W[f]), 0.5), mv(Rh, P['out']))
        ctl_hold = sub(cen_h, mv(Rh, voff))
        ctl_idle = add([G[f][i][3] for i in range(3)], off)
        pw = add(sc(ctl_idle, 1 - s), sc(ctl_hold, s))
        pw = add(pw, sc(P['arc'], 4.0 * s * (1 - s)))
        ax, an = aa_from_R(mul3(Rh, T(R0)))
        Rw = mul3(axis_angle(ax, an * s), R0)
        Gr = rot3(G[f]); Gp = [G[f][i][3] for i in range(3)]
        lt = mv(T(Gr), sub(pw, Gp))
        e = euler_zyx(mul3(T(Gr), Rw), prev); prev = e
        out[f] = lt + e
    print('f0', [round(x, 2) for x in out[0]], '| f40', [round(x, 2) for x in out[F1]])

    # ---------- ghi key, chỉ trên control đàn; tự kiểm lại từng frame ----------
    api.select([CTL])
    for f in range(F0, F1 + 1):
        for _ in range(80):
            sf(f)
            api.set_key()
            if api.current_frame() == f:
                break
    t0 = time.time()
    for rnd in range(10):
        bad = []
        for f in range(F0, F1 + 1):
            ok = False
            for _ in range(60):
                sf(f)
                cur = [api.get_attr(CTL + '.' + c) for c in CH]
                if api.current_frame() != f:
                    continue
                if max(abs(a - b) for a, b in zip(cur, out[f])) <= 0.02:
                    ok = True; break
                for c, v in zip(CH, out[f]):
                    if api.current_frame() != f:
                        break
                    api.set_attr(CTL + '.' + c, v)
            if not ok:
                bad.append(f)
        print('vòng', rnd, 'frame chưa đúng:', bad, round(time.time() - t0))
        if not bad or time.time() - t0 > 80:
            break
    api.simplify_keys([CTL], F0, F1, 0.15, 0.5, 0.001, 0.01)
    print('số key:', {c: len(api.list_keys(CTL + '.' + c)) for c in CH})
finally:
    api.set_playback_speed(1.0)
    api.set_frame(0)
