# Thêm "nhịp gảy" cho đàn trên đường bay hiện có: cộng một đường lệch (cong liền mạch, không bước) qua các mốc.
# Chạy: python3 -I tools/frolvy_port.py <cổng> work/rpg2_hero_lyre/attack/lyre_strum_offsets.py   (timeline đang dừng)
# Chỉ key trên CTL_HandSp_R (tx,ty,tz). Không đụng xoay, không đụng mesh. Mốc (frame: dịch chuyển thế giới cm).
import math, time
NS = 'Hero_Rig_V3:'; CTL = NS + 'CTL_HandSp_R'; GRP = NS + 'CTL_HandSp_R_grp'; CH = ('tx', 'ty', 'tz')
# Lần chạy trước (đã ghi vào file) - script tự trừ ra để không cộng hai lần; lần đầu thì để OLD = {}
OLD = {12: [0, 0, 0], 14: [8, -6, 15], 15: [10, -7, 19], 19: [20, -11, 36], 22: [28, -15, 50],
       25: [30, -16, 55], 27: [29, -15, 53], 28: [27, -14, 50], 31: [14, -7, 25], 34: [0, 0, 0]}
KEYS = {8: [0, 0, 0], 11: [2, -1.5, 5], 13: [5, -4, 10], 14: [8, -6, 15], 15: [10, -7, 19], 19: [20, -11, 36],
        22: [28, -15, 50], 25: [30, -16, 55], 27: [29, -15, 53], 28: [27, -14, 50], 31: [20, -10, 38],
        35: [10, -5, 19], 39: [3, -1.5, 6], 42: [0, 0, 0]}
A, B = min(min(KEYS), min(OLD) if OLD else 999), max(max(KEYS), max(OLD) if OLD else -1)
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


def cr(ks, f):  # Catmull-Rom qua các mốc (tiếp tuyến theo mốc kề), liền mạch bậc 1
    fr = sorted(ks)
    for i in range(len(fr) - 1):
        a, b = fr[i], fr[i + 1]
        if a <= f <= b:
            t = (f - a) / float(b - a)
            out = []
            for k in range(3):
                p0 = ks[a][k]; p1 = ks[b][k]
                pa = ks[fr[i - 1]][k] if i > 0 else p0
                pb = ks[fr[i + 2]][k] if i + 2 < len(fr) else p1
                m0 = (p1 - pa) / float(b - (fr[i - 1] if i > 0 else a - (b - a))) * (b - a)
                m1 = (pb - p0) / float((fr[i + 2] if i + 2 < len(fr) else b + (b - a)) - a) * (b - a)
                h00 = 2*t**3 - 3*t**2 + 1; h10 = t**3 - 2*t**2 + t; h01 = -2*t**3 + 3*t**2; h11 = t**3 - t**2
                out.append(h00 * p0 + h10 * m0 + h01 * p1 + h11 * m1)
            return out
    return [0, 0, 0]


try:
    G = {f: rd(f, lambda: api.world_matrix(GRP)) for f in range(A, B + 1)}
    Pw = {f: rd(f, lambda: api.world_matrix(CTL)[12:15]) for f in range(A, B + 1)}
    new = {}
    for f in range(A, B + 1):
        o = cr(KEYS, f)
        ob = cr(OLD, f) if OLD else [0, 0, 0]
        d = [Pw[f][i] - ob[i] + o[i] - G[f][i + 12] for i in range(3)]
        Gr = [[G[f][c * 4 + r] for c in range(3)] for r in range(3)]
        new[f] = [sum(Gr[r][i] * d[r] for r in range(3)) for i in range(3)]
    api.select([CTL])
    for f in range(A, B + 1):
        sf(f)
        if float(f) not in api.list_keys(CTL + '.tx'):
            api.set_key()
    for rnd in range(8):
        bad = 0
        for f, v in new.items():
            sf(f); cur = [api.get_attr(CTL + '.' + c) for c in CH]
            if api.current_frame() != f or max(abs(a - b) for a, b in zip(cur, v)) > 0.02:
                bad += 1; sf(f)
                for c, x in zip(CH, v):
                    if api.current_frame() == f:
                        api.set_attr(CTL + '.' + c, x)
        if not bad:
            break
    print('ghi xong, vòng', rnd)
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
