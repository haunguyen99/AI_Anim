# Dựng blocking Skill hero Lyre trong Frolvy: exec(open(path).read()) trong execute_code.
# Trục thế giới: +x = trái nhân vật, +y = lên, +z = phía trước. Đơn vị cm.
import json, math

NS = 'Hero_Rig_V3:'
CH = ('tx', 'ty', 'tz', 'rx', 'ry', 'rz')
BACKUP = json.load(open('/tmp/skill_state_backup.json'))  # giá trị mọi control mọi frame (trước khi dựng lại)
VAL = {int(f): v for f, v in BACKUP['vals'].items()}
ALLCTL = [x for x in api.ls() if x.split(':')[-1].startswith('CTL_') and not x.endswith(('_grp', '_follow', '_global'))]
SEC = ('CTL_Skirt', 'CTL_Scarf')  # thứ cấp, giữ bản bake cũ
CTL = [c for c in ALLCTL if not c.split(':')[-1].startswith(SEC)]
ARM = ('CTL_Shoulder_', 'CTL_Elbow_', 'CTL_Wrist_')


def P(n):
    return api.world_matrix(NS + n)[12:15]


def jac_move(ctl, joint, target, iters=3):
    """Dời control IK ctl (tx,ty,tz) để joint tới target (thế giới), bằng Jacobian số."""
    for _ in range(iters):
        cur = P(joint)
        err = [target[i] - cur[i] for i in range(3)]
        if math.sqrt(sum(e * e for e in err)) < 0.05:
            break
        base = [api.get_attr(NS + ctl + '.' + a) for a in ('tx', 'ty', 'tz')]
        J = []
        for k, a in enumerate(('tx', 'ty', 'tz')):
            api.set_attr(NS + ctl + '.' + a, base[k] + 1.0)
            p = P(joint)
            J.append([p[i] - cur[i] for i in range(3)])
            api.set_attr(NS + ctl + '.' + a, base[k])
        # J[k] = d(world)/d(ctl_k); giải sum_k d_k J[k] = err (Cramer)
        A = [[J[k][i] for k in range(3)] for i in range(3)]

        def det(m):
            return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0]) + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
        D = det(A)
        if abs(D) < 1e-9:
            break
        d = []
        for k in range(3):
            M = [row[:] for row in A]
            for i in range(3):
                M[i][k] = err[i]
            d.append(det(M) / D)
        for k, a in enumerate(('tx', 'ty', 'tz')):
            api.set_attr(NS + ctl + '.' + a, base[k] + d[k])


def set_body(src_frame, over=None):
    """Đặt mọi control (trừ thứ cấp) về giá trị bản backup ở src_frame; over = {'CTL_x.ty': v}."""
    v = VAL[src_frame]
    for c in CTL:
        n = c.split(':')[-1]
        for a in CH:
            api.set_attr(c + '.' + a, v[n + '.' + a])
    for k, x in (over or {}).items():
        api.set_attr(NS + k, x)


def _solve(A, b):
    """Giải A x = b (Gauss, ma trận nhỏ)."""
    n = len(b)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[p] = M[p], M[i]
        d = M[i][i] or 1e-12
        for j in range(i, n + 1):
            M[i][j] /= d
        for r in range(n):
            if r != i:
                f = M[r][i]
                for j in range(i, n + 1):
                    M[r][j] -= f * M[i][j]
    return [M[i][n] for i in range(n)]


def solve_arm(side, pos, rot=None, rw=8.0, reg=0.05, iters=8, start=None, wreg=None):
    """IK số cho tay FK: Shoulder/Elbow/Wrist (rx,ry,rz) sao cho khớp Wrist tới pos (thế giới),
    hướng cổ tay (9 số đầu của world_matrix) tới rot nếu có. reg kéo nhẹ về giá trị ban đầu."""
    wreg = reg if wreg is None else wreg
    names = ['CTL_%s_%s.%s' % (j, side, a) for j in ('Shoulder', 'Elbow', 'Wrist') for a in ('rx', 'ry', 'rz')]
    if start is not None:  # bắt đầu từ nghiệm frame trước để các góc liên tục (không lật Euler)
        for n, v in zip(names, start):
            api.set_attr(NS + n, v)
    x0 = [api.get_attr(NS + n) for n in names]
    x = x0[:]
    # khuỷu chỉ gập quanh ry (bản lề): rx, rz giữ chặt
    regw = [reg, reg, reg, 8 * reg * 4, reg, 8 * reg * 4, wreg, wreg, wreg]
    joint = 'Wrist_' + side

    cache = {n: v for n, v in zip(names, x0)}

    def resid(x):
        for n, v in zip(names, x):
            if cache[n] != v:
                api.set_attr(NS + n, v)
                cache[n] = v
        m = api.world_matrix(NS + joint)
        r = [m[12 + i] - pos[i] for i in range(3)]
        if rot is not None:
            r += [rw * (m[ROTIDX[i]] - rot[i]) for i in range(9)]
        r += [regw[i] * (x[i] - x0[i]) for i in range(len(x))]
        return r

    lam = 1.0
    r = resid(x)
    cost = sum(v * v for v in r)
    for _ in range(iters):
        J = []
        for k in range(len(x)):
            xp = x[:]
            xp[k] += 0.5
            rp = resid(xp)
            J.append([(rp[i] - r[i]) / 0.5 for i in range(len(r))])
        n = len(x)
        JTJ = [[sum(J[a][i] * J[b][i] for i in range(len(r))) for b in range(n)] for a in range(n)]
        JTr = [sum(J[a][i] * r[i] for i in range(len(r))) for a in range(n)]
        improved = False
        for _try in range(4):
            A = [[JTJ[a][b] + (lam if a == b else 0.0) for b in range(n)] for a in range(n)]
            dx = _solve(A, [-v for v in JTr])
            xn = [x[i] + dx[i] for i in range(n)]
            rn = resid(xn)
            cn = sum(v * v for v in rn)
            if cn < cost:
                x, r, cost, lam, improved = xn, rn, cn, lam * 0.3, True
                break
            lam *= 4
        if not improved or cost < 1e-3:
            break
    # góc liên tục với nghiệm trước (cộng/trừ 360)
    if start is not None:
        x = [x[i] + 360.0 * round((start[i] - x[i]) / 360.0) for i in range(len(x))]
    resid(x)
    for n, v in zip(names, x):
        api.set_attr(NS + n, v)
    m = api.world_matrix(NS + joint)
    return math.sqrt(sum((m[12 + i] - pos[i]) ** 2 for i in range(3)))


def arm_vals(side):
    return [api.get_attr(NS + 'CTL_%s_%s.%s' % (j, side, a)) for j in ('Shoulder', 'Elbow', 'Wrist') for a in ('rx', 'ry', 'rz')]


def elbow_angle(side):
    a, b, c = P('Shoulder_' + side), P('Elbow_' + side), P('Wrist_' + side)
    u = [a[i] - b[i] for i in range(3)]
    v = [c[i] - b[i] for i in range(3)]
    d = sum(u[i] * v[i] for i in range(3)) / (math.dist(a, b) * math.dist(c, b))
    return math.degrees(math.acos(max(-1.0, min(1.0, d))))


ROTIDX = [0, 1, 2, 4, 5, 6, 8, 9, 10]  # world_matrix = 4 cột x 4 số (cột 4 = vị trí); 3 cột đầu = trục x, y, z


def wrot(side):
    m = api.world_matrix(NS + 'Wrist_' + side)
    return [m[i] for i in ROTIDX]


def arms_to(rw, lw, rrot=None, lrot=None, startR=None, startL=None):
    """Đưa cổ tay phải/trái tới điểm thế giới (IK số trên FK, không đụng switch IK).
    startR/startL: giá trị 9 góc của frame trước để các góc liên tục."""
    api.select(CTL)
    api.set_key()
    api.select([])
    out = {}
    if rw is not None:
        out['R'] = solve_arm('R', rw, rrot, rw=8.0, start=startR)
    if lw is not None:
        out['L'] = solve_arm('L', lw, lrot, rw=3.0, start=startL, wreg=0.4 if lrot is None else None)
    return out


def stepped_here(f):
    for c in CTL:
        for a in CH:
            if f in api.list_keys(c + '.' + a):
                api.set_key_interp(c + '.' + a, f, 'stepped')
