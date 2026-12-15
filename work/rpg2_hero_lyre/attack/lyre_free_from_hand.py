# Tắt parent của đàn với tay trong đoạn f1-f35 (đàn đứng yên theo thế giới, không lắc theo tay khi key), gắn lại ở f36.
# Giữ nguyên chuyển động hiện tại của đàn (tính lại key của CTL_HandSp_R theo không gian mới). Dừng play trước khi chạy.
import math, time
NS = 'Hero_Rig_V3:'; GRP = NS + 'CTL_HandSp_R_grp'; CTL = NS + 'CTL_HandSp_R'
CH = ('tx', 'ty', 'tz', 'rx', 'ry', 'rz')
F0, F1 = 0, 40
REL, ATT = 1, 36
api.set_playback_speed(0.1)


def sf(f):
    for _ in range(80):
        api.set_frame(f)
        if api.current_frame() == f:
            return
        time.sleep(0.02)
    raise RuntimeError('frame keeps moving')


def rd(f, fn):
    for _ in range(80):
        api.set_frame(f)
        if api.current_frame() == f:
            v = fn()
            if api.current_frame() == f:
                return v
        time.sleep(0.02)
    raise RuntimeError('frame')


def M(n):
    w = api.world_matrix(n)
    return [[w[c * 4 + r] for c in range(4)] for r in range(4)]


def mul3(a, b): return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def T(a): return [[a[j][i] for j in range(3)] for i in range(3)]
def mv(a, v): return [sum(a[i][k] * v[k] for k in range(3)) for i in range(3)]
def rot3(m): return [[m[i][j] for j in range(3)] for i in range(3)]
def euler_zyx(R, prev):
    ry = -math.asin(max(-1, min(1, R[2][0]))); rx = math.atan2(R[2][1], R[2][2]); rz = math.atan2(R[1][0], R[0][0])
    cands = [(math.degrees(rx), math.degrees(ry), math.degrees(rz)), (math.degrees(rx) + 180, 180 - math.degrees(ry), math.degrees(rz) + 180)]
    best = None
    for c in cands:
        v = [a + 360 * round((p - a) / 360.0) for a, p in zip(c, prev)]
        d = sum(abs(a - p) for a, p in zip(v, prev))
        if best is None or d < best[0]:
            best = (d, v)
    return best[1]


try:
    # 1. tư thế thế giới hiện tại của đàn (giữ nguyên) + giá trị key hiện tại
    Wd = {f: rd(f, lambda: M(CTL)) for f in range(F0, F1 + 1)}
    old = {f: rd(f, lambda: [api.get_attr(CTL + '.' + c) for c in CH]) for f in range(F0, F1 + 1)}
    # 2. tắt / bật parent
    print('release', api.release_constraint([GRP], REL), 'attach', api.attach_constraint([GRP], ATT))
    G = {f: rd(f, lambda: M(GRP)) for f in range(F0, F1 + 1)}
    stat = max(math.dist([G[f][i][3] for i in range(3)], [G[REL + 1][i][3] for i in range(3)]) for f in range(REL + 1, ATT))
    print('grp lệch lớn nhất trong f%d-%d: %.2f cm (0 = đứng yên)' % (REL + 1, ATT - 1, stat))
    # 3. key mới của đàn trong không gian mới
    new = {}
    for f in range(F0, F1 + 1):
        Gm = G[f]; Wm = Wd[f]
        Gr = rot3(Gm); Wr = rot3(Wm)
        d = [Wm[i][3] - Gm[i][3] for i in range(3)]
        lt = mv(T(Gr), d)
        e = euler_zyx(mul3(T(Gr), Wr), old[f][3:])
        new[f] = lt + e
    api.select([CTL])
    for f in range(F0, F1 + 1):
        for _ in range(80):
            sf(f)
            if float(f) not in api.list_keys(CTL + '.tx'):
                api.set_key()
            if api.current_frame() == f:
                break
    t0 = time.time()
    for rnd in range(10):
        bad = []
        for f in range(F0, F1 + 1):
            ok = False
            for _ in range(60):
                sf(f); cur = [api.get_attr(CTL + '.' + c) for c in CH]
                if api.current_frame() != f:
                    continue
                if max(abs(a - b) for a, b in zip(cur, new[f])) <= 0.02:
                    ok = True; break
                for c, v in zip(CH, new[f]):
                    if api.current_frame() == f:
                        api.set_attr(CTL + '.' + c, v)
            if not ok:
                bad.append(f)
        print('vòng', rnd, 'chưa đúng:', bad, round(time.time() - t0))
        if not bad or time.time() - t0 > 80:
            break
    # 4. kiểm: tư thế thế giới của đàn không đổi
    err = 0
    for f in range(F0, F1 + 1):
        m = rd(f, lambda: M(CTL))
        err = max(err, math.dist([m[i][3] for i in range(3)], [Wd[f][i][3] for i in range(3)]))
    print('lệch vị trí đàn lớn nhất so với trước: %.2f cm' % err)
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
