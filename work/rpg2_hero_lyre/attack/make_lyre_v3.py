# Đàn Lyre (CTL_HandSp_R) cho Hero_Lyre_attack_V3 (40 frame, nhịp ref Hero_Scarf_Lyre_SoundWaves.ma): lật nghiêng f0-6, giữ gảy f6-25, về idle f36.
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

P = dict(pitch=30.0, yaw=90.0, side=10.0, shift=[10.0, -14.0, 30.0], strum=[0.0, 0.0, 0.0], strum_pitch=0.0, win=[15, 19, 23, 27], pluck=18,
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


try:
    G, WL = {}, {}
    for f in range(F0, F1 + 1):
        G[f] = read_frame(f, lambda: Mx(GRP))
        WL[f] = read_frame(f, lambda: api.world_matrix(NS + 'Wrist_L')[12:15])
    # offset idle: đàn so với tay (trục thế giới) và xoay idle
    pg0 = [G[0][i][3] for i in range(3)]
    pw0 = add(pg0, mv(rot3(G[0]), IDLE[:3]))
    off = sub(pw0, pg0)
    R0 = mul3(rot3(G[0]), rotE(*IDLE[3:]))

    # ---------- vị trí: đàn bay theo tay, hai lớp làm mượt, kéo nhẹ về tay trái ----------
    PULL = 0.22
    def kpull(f): return PULL * smooth(5, 10, f) * (1 - smooth(13, 16, f))
    def wstrum(f): return 0.0
    KEYS = {4: [0, 0, 0], 8: [2, -1.5, 5], 12: [5, -4, 10], 14: [8, -6, 15], 16: [16, -9, 32], 19: [26, -14, 48], 22: [30, -16, 55],
            24: [29, -15, 53], 26: [22, -11, 40], 29: [12, -6, 22], 32: [4, -2, 7], 35: [0, 0, 0]}
    def cr(ks, f):
        fr = sorted(ks)
        for i in range(len(fr) - 1):
            a, b = fr[i], fr[i + 1]
            if a <= f <= b:
                t = (f - a) / float(b - a); out = []
                for k in range(3):
                    p0 = ks[a][k]; p1 = ks[b][k]
                    pa = ks[fr[i - 1]][k] if i > 0 else p0
                    pb = ks[fr[i + 2]][k] if i + 2 < len(fr) else p1
                    xa = fr[i - 1] if i > 0 else a - (b - a); xb = fr[i + 2] if i + 2 < len(fr) else b + (b - a)
                    m0 = (p1 - pa) / float(b - xa) * (b - a); m1 = (pb - p0) / float(xb - a) * (b - a)
                    h00 = 2*t**3 - 3*t**2 + 1; h10 = t**3 - 2*t**2 + t; h01 = -2*t**3 + 3*t**2; h11 = t**3 - t**2
                    out.append(h00 * p0 + h10 * m0 + h01 * p1 + h11 * m1)
                return out
        return [0, 0, 0]
    def tgt(f):
        base = add([G[f][i][3] for i in range(3)], off)
        return add(add(base, sc(sub(WL[f], base), kpull(f))), cr(KEYS, f))
    W1 = W2 = 2 * math.pi * 4.6
    Z1, Z2 = 1.0, 0.85
    steps = 8
    dt = 1.0 / FPS / steps
    p1 = tgt(0); v1 = [0.0] * 3; p2 = p1[:]; v2 = [0.0] * 3
    PP = {0: p2[:]}
    for f in range(F0 + 1, F1 + 1):
        ta, tb = tgt(f - 1), tgt(f)
        for k in range(steps):
            t = add(ta, sc(sub(tb, ta), (k + 1) / float(steps)))
            a1 = [W1 * W1 * (t[i] - p1[i]) - 2 * Z1 * W1 * v1[i] for i in range(3)]
            v1 = [v1[i] + a1[i] * dt for i in range(3)]; p1 = [p1[i] + v1[i] * dt for i in range(3)]
            a2 = [W2 * W2 * (p1[i] - p2[i]) - 2 * Z2 * W2 * v2[i] for i in range(3)]
            v2 = [v2[i] + a2[i] * dt for i in range(3)]; p2 = [p2[i] + v2[i] * dt for i in range(3)]
        PP[f] = p2[:]

    # ---------- xoay: theo ref (đứng -> nghiêng về trước -> về đứng) + nghiêng nhẹ theo độ trễ ----------
    wa, za = 2 * math.pi * 3.2, 1.0
    th = [0.0] * 3; om = [0.0] * 3
    out = {}; prev = IDLE[3:]
    for f in range(F0, F1 + 1):
        w = smooth(32, 40, f)
        pt = tgt(f)
        pl = add(sc(PP[f], 1 - w), sc(pt, w))
        bob = [1.0 * math.sin(2 * math.pi * f / 40), 2.6 * math.sin(2 * math.pi * f / 20), 1.2 * math.sin(2 * math.pi * f / 40)]
        pw = add(pl, bob)
        tf = f - P['pluck']
        if tf >= 0:
            dv = sub(WL[f], pw); dn = norm(dv) or 1.0
            pw = add(pw, sc(dv, -3.0 * math.exp(-tf / 3.5) * math.sin(2 * math.pi * tf / 4.0) / dn))
        pw = add(pw, sc(P['shift'], s_of(f)))
        lag = sub(pt, pl)
        ang = min(math.radians(11), math.radians(0.28) * norm(lag))
        axv = cross([0, 1, 0], lag); nn = norm(axv)
        tv = sc(axv, ang / nn) if nn > 1e-6 else [0, 0, 0]
        if f > F0:
            for _ in range(4):
                d4 = 1.0 / FPS / 4
                acc = [wa * wa * (tv[i] - th[i]) - 2 * za * wa * om[i] for i in range(3)]
                om = [om[i] + acc[i] * d4 for i in range(3)]; th = [th[i] + om[i] * d4 for i in range(3)]
        thw = sc(th, 1 - w)
        Rlean = axis_angle(thw, norm(thw))
        s = s_of(f)
        # ref: xoay mặt đàn về phía tay trái (yaw quanh trục đứng) rồi đổ về phía trước (pitch quanh trục ngang X = hướng ngang người)
        Rref = mul3(axis_angle([0, 1, 0], math.radians(P['side'] * s)),
                    mul3(axis_angle([1, 0, 0], math.radians(P['pitch'] * s)),
                         axis_angle([0, 1, 0], math.radians(P['yaw'] * s))))
        Rw = mul3(Rlean, mul3(Rref, R0))
        Gr = rot3(G[f]); Gp = [G[f][i][3] for i in range(3)]
        lt = mv(T(Gr), sub(pw, Gp))
        e = euler_zyx(mul3(T(Gr), Rw), prev); prev = e
        out[f] = lt + e
    print('f0', [round(x, 2) for x in out[0]], '| f48', [round(x, 2) for x in out[F1]])
    if P.get('debug'):
        for f in range(F0, F1 + 1):
            print(f, round(s_of(f), 2), [round(x) for x in out[f][3:]])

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
