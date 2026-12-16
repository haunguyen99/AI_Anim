"""Vải physics TỔNG QUÁT cho rig Frolvy bất kỳ (không gắn với Hero_Rig_V2): tự dò chuỗi vải, tự dựng vật cản từ lưới thân, mô phỏng + va chạm.
Chạy TRONG Frolvy:
    exec(open('<repo>/tools/cloth_batch.py').read(), globals())      # nạp tiện ích + load_sim
    exec(open('<repo>/tools/cloth_generic.py').read(), globals())
    ns = 'Windy_Rig'                      # namespace rig ('' nếu rig mở trực tiếp, không ref)
    ch = auto_chains(api, ns)             # {tên chuỗi: dict(ctl=[...], end='DEF_...', skin={mesh: {joint: đốt}})}
    rep = run_generic(api, ns, ch, loop=True)      # mô phỏng tự do + va chạm capsule, ghi key vào control vải

Quy ước Frolvy (AdvancedSkeleton): xương DEF_<Tên><i>_<L|R|M>, control CTL_<Tên><i>_<side>, đầu mút DEF_<Tên>End_<side> hoặc xương DEF kế cuối.
Chuỗi vải = họ <Tên> không thuộc tên chuẩn (Root/Hip/Knee/Spine/Chest/Arm/Finger...), >= 2 control liên tiếp.
Vật cản = capsule theo xương thân (bán kính fit từ lưới thân), không phụ thuộc tên xương.
"""
import math, re, json

_STD = re.compile(r'^(root|hip|knee|ankle|toes?|heel|ball|spine|chest|neck|head|scapula|shoulder|elbow|wrist|thumb|index|middle|ring|pinky|eye|jaw|brow|lid|weapon|pelvis|clavicle|hlp|helper|ik|fk|pole|main|cam|finger|arm|f?leg|bleg|paw|claw|glove|muzzle|foot|hand)', re.I)
_DEF = re.compile(r'^DEF_(?P<name>[A-Za-z]+(?:\d+_)?)(?P<i>\d+)_(?P<side>[LRM])$')
_END = re.compile(r'^DEF_(?P<name>[A-Za-z]+(?:\d+_)?)End_(?P<side>[LRM])$')


def _jinfo(api):
    """{tên: (cha, vị trí thế giới hiện tại)}; vị trí lấy từ world_matrix (joint_info trả NaN / vị trí bind với xương DEF)."""
    out = {}
    for j in api.joint_info():
        n, p = (j[0], j[1]) if isinstance(j, (list, tuple)) else (j['name'], j['parent'])
        try:
            m = api.world_matrix(n); pos = (m[12], m[13], m[14])
        except Exception:
            pos = (float('nan'),) * 3
        out[n] = (p, pos)
    return out


def auto_chains(api, ns, log=print):
    """Dò chuỗi vải của rig. Trả {khoá: spec} với spec dùng được cho collect_generic."""
    pre = ns + ':' if ns else ''
    names = [n for n in api.ls() if n.startswith(pre)]
    ctl = set(n[len(pre):] for n in names if n[len(pre):].startswith('CTL_') and not n.endswith(('_grp', '_follow')) and api.node_type(n) == 'Curve')
    ji = _jinfo(api)
    J = {n[len(pre):]: v for n, v in ji.items() if n.startswith(pre)}
    fams = {}; ends = {}
    for n in J:
        m = _DEF.match(n)
        if m and not _STD.match(m.group('name')):
            fams.setdefault((m.group('name'), m.group('side')), {})[int(m.group('i'))] = n
        e = _END.match(n)
        if e: ends[(e.group('name'), e.group('side'))] = n
    chains = {}
    for (nm, sd), mem in fams.items():
        idx = sorted(mem)
        cl = []
        for i in idx:
            c = 'CTL_%s%d_%s' % (nm, i, sd)
            if c in ctl: cl.append((i, c))
        # liên tiếp từ đốt nhỏ nhất có control
        run = []
        for i, c in cl:
            if run and i != run[-1][0] + 1: break
            run.append((i, c))
        if len(run) < 1: continue
        last = run[-1][0]
        end = ends.get((nm, sd)) or mem.get(last + 1)
        if end is None:                 # không có xương đầu mút: xương DEF cuối là đầu mút, control của nó không điều khiển đoạn nào
            if len(run) < 2: continue
            end = mem[last]; run = run[:-1]
        chains['%s_%s' % (nm, sd)] = dict(ctl=[c for _, c in run], end=end, first=run[0][0], name=nm, side=sd, def_=[mem[i] for i, _ in run])
    log('chuỗi vải dò được: %s' % {k: len(v['ctl']) for k, v in chains.items()})
    return chains


def _dom_joints(api, meshname):
    md = api.mesh_data(meshname)
    dom = []
    for v in md['vertices']:
        w = api.vertex_weights(v)
        dom.append(max(w, key=lambda t: t[1])[0].split(':')[-1] if w else '')
    return md, dom


def map_skin(api, ns, chains, meshes, log=print):
    """Gán đỉnh vải -> (chuỗi, đốt) theo xương skin ngay trên vị trí DEF của đốt (khớp theo tên hoặc theo toạ độ < 0.5 cm)."""
    pre = ns + ':' if ns else ''
    ji = _jinfo(api); J = {n[len(pre):]: v[1] for n, v in ji.items() if n.startswith(pre)}
    jmap = {}     # xương skin -> (chuỗi, đốt)
    for key, c in chains.items():
        for k, dj in enumerate(c['def_']):
            jmap[dj] = (key, k)
            pd = J.get(dj)
            if pd is None: continue
            for jn, pj in J.items():
                if jn in jmap or jn.startswith(('CTL_', 'DEF_')): continue
                if math.dist(pj, pd) < 0.3: jmap[jn] = (key, k)
    skin = {key: {} for key in chains}
    topo = {}
    for m in meshes:
        md, dom = _dom_joints(api, pre + m)
        topo[m] = (md, dom)
        for i, jn in enumerate(dom):
            if jn in jmap:
                key, k = jmap[jn]; skin[key].setdefault(m, {})[jn] = k
    for key in chains: chains[key]['skin'] = skin[key]
    log('đỉnh vải theo mesh: %s' % {key: {m: sum(1 for d in topo[m][1] if d in v) for m in v} for key, v in skin.items()})
    return topo


# ------------------------------------------------------------ vật cản capsule
class CapsuleField:
    """Hợp các capsule: query(p) -> (khoảng cách có dấu: <0 trong, pháp tuyến ngoài) của capsule gần nhất (sâu nhất)."""
    def __init__(self, caps): self.caps = caps      # [(A, B, r)]
    def query(self, p, near=0):
        best = None
        for A, B, r in self.caps:
            ab = vsub(B, A); L2 = vdot(ab, ab)
            t = 0.0 if L2 < 1e-9 else max(0.0, min(1.0, vdot(vsub(p, A), ab) / L2))
            c = vadd(A, vmul(ab, t)); d = vsub(p, c); dl = vlen(d)
            sd = dl - r
            if best is None or sd < best[0]:
                nrm = vmul(d, 1.0 / dl) if dl > 1e-6 else (0.0, 1.0, 0.0)
                best = (sd, nrm)
        return best


def fit_capsules(api, ns, data, body_mesh, chains, pct=0.85, min_r=2.0, log=print):
    """Capsule cho mỗi xương thân (DEF_ khác họ vải): bán kính = percentile khoảng cách của đỉnh thân gán cho xương gần nhất ở f0."""
    pre = ns + ':' if ns else ''
    ji = _jinfo(api); J = {n[len(pre):]: v for n, v in ji.items() if n.startswith(pre)}
    cloth_def = set(d for c in chains.values() for d in c['def_']) | set(c['end'] for c in chains.values())
    bones = []
    for n, (p, pos) in J.items():
        if not n.startswith('DEF_') or n in cloth_def or _END.match(n): continue
        b = n[4:]
        if re.match(r'^(Thumb|Index|Middle|Ring|Pinky|Eye|Jaw)', b): continue
        pp = p.split(':')[-1] if p else ''
        if pp and pp in J and pp.startswith('DEF_') and pp not in cloth_def: bones.append((pp, n))
    names = sorted(set(a for a, _ in bones) | set(b for _, b in bones))
    P0 = data['meshes'][body_mesh][0]
    segs0 = [(J[a][1], J[b][1]) for a, b in bones]
    dists = [[] for _ in bones]
    for i in data['core']:
        p = P0[i]; best = (1e18, -1)
        for k, (A, B) in enumerate(segs0):
            ab = vsub(B, A); L2 = vdot(ab, ab)
            t = 0.0 if L2 < 1e-9 else max(0.0, min(1.0, vdot(vsub(p, A), ab) / L2))
            d = vlen(vsub(p, vadd(A, vmul(ab, t))))
            if d < best[0]: best = (d, k)
        dists[best[1]].append(best[0])
    rad = []
    for lst in dists:
        lst.sort(); rad.append(max(min_r, lst[min(len(lst) - 1, int(len(lst) * pct))]) if lst else min_r)
    data['bones'] = bones; data['bone_r'] = rad
    log('capsule thân: %d xương, bán kính %.1f–%.1f cm' % (len(bones), min(rad), max(rad)))


def collect_generic(api, ns, chains, frames, body_mesh=None, log=print):
    """Giống collect() nhưng không phụ thuộc tên xương / mesh của Hero_Rig_V2. Trả data dùng được cho simulate / free_response / collide_after."""
    for j in api.jiggles(): api.set_jiggle(j, enabled=False)
    globals()['NS'] = (ns + ':') if ns else ''
    frames = list(frames)
    pre = globals()['NS']
    data = dict(frames=frames, chains={}, meshes={}, body={}, extra={}, core_sets={}, legprof=[], xframes=[{} for _ in frames], legj=[{} for _ in frames])
    objs = [n[len(pre):] for n in api.ls() if n.startswith(pre) and api.node_type(n) == 'Object']
    if body_mesh is None:
        best = (-1, None)
        for m in objs:
            nv = len(api.mesh_data(pre + m)['vertices'])
            if nv > best[0]: best = (nv, m)
        body_mesh = best[1]
    topo = map_skin(api, ns, chains, objs, log)
    cloth_keys = {}
    for key, c in chains.items():
        for m, mp in c['skin'].items():
            md, dom = topo[m]
            for i, jn in enumerate(dom):
                if jn in mp: cloth_keys[(m, i)] = (key, mp[jn])
    meshes_needed = set(m for (m, _) in cloth_keys) | {body_mesh}
    mdb, domb = topo[body_mesh]
    cloth_joint = set(jn for c in chains.values() for mp in c['skin'].values() for jn in mp)
    data['core'] = [i for i in range(len(mdb['vertices'])) if domb[i] not in cloth_joint]
    data['core_sets'] = {'all': data['core']}
    data['face_sizes'] = mdb['face_sizes']; data['face_corners'] = mdb['face_corners']
    data['cloth_keys'] = cloth_keys; data['dom'] = domb; data['body_mesh'] = body_mesh
    used = set(v[0] for v in cloth_keys.values())
    chains = {k: v for k, v in chains.items() if k in used}
    for cn, c in chains.items(): data['chains'][cn] = dict(ctl=c['ctl'], end=c['end'], pos=[], W=[], Wg=[])
    for f in frames:
        api.set_frame(f)
        for cn, c in chains.items():
            pos = []; W = []; Wg = []
            for n in c['ctl']:
                w, p = W_of(api, n); W.append(w); pos.append(p)
                Wg.append(W_of(api, n + '_grp')[0])
            pos.append(W_of(api, c['end'])[1])
            d = data['chains'][cn]; d['pos'].append(pos); d['W'].append(W); d['Wg'].append(Wg)
        for m in meshes_needed:
            data['meshes'].setdefault(m, []).append(_flat(api.mesh_data(pre + m, posed=True)['positions']))
    for cn, d in data['chains'].items():
        d['G'] = [None] + [mmul(mT(d['W'][0][k - 1]), d['Wg'][0][k]) for k in range(1, len(d['ctl']))]
    add_weights(api, data, chains, log)
    fit_capsules(api, ns, data, body_mesh, chains, log=log)
    # vị trí xương thân mỗi frame cho capsule
    ji0 = {b for ab in data['bones'] for b in ab}
    data['caps'] = []
    for f in frames:
        api.set_frame(f)
        pos = {b: W_of(api, b)[1] for b in ji0}
        data['caps'].append([(pos[a], pos[b], r) for (a, b), r in zip(data['bones'], data['bone_r'])])
    log('collect_generic: %d frame, %d đỉnh vải, %d đỉnh thân, %d chuỗi' % (len(frames), len(cloth_keys), len(data['core']), len(data['chains'])))
    return data


_make_field_orig = None
def _install_caps():
    """Cho make_field() hiểu khoá 'caps' (capsule thân)."""
    g = globals(); global _make_field_orig
    if _make_field_orig is None: _make_field_orig = g['make_field']
    mf = _make_field_orig
    def make_field(data, key, t, Pa=None, Ja=None, Xa=None, Ea=None):
        if key == 'caps': return CapsuleField(data['caps'][t])
        return mf(data, key, t, Pa, Ja, Xa, Ea)
    g['make_field'] = make_field


def default_params(chains, data=None):
    """Bộ tham số mặc định theo hình dạng chuỗi (khi chưa có số học từ team): chuỗi dài / nhiều đốt = mềm, trễ nhiều hơn; chuỗi ngắn = chắc hơn.
    Thay bằng bảng học từ file team khi có (skill clothphysics mục 13)."""
    P = {}
    for cn, d in (data['chains'] if data else chains).items():
        n = len(d['ctl'])
        base = 2.4 if n >= 3 else 3.0
        P[cn] = dict(freq=tuple(round(base + 0.3 * k, 2) for k in range(n)), zeta=tuple(round(max(0.2, 0.34 - 0.03 * k), 2) for k in range(n)),
                     gain=1.0, maxang=150, maxang_col=150, margin=1.0, settle=0)
    return P


def run_generic(api, ns, chains, loop=True, f0=None, f1=None, params=None, amp=None, write=True, obstacles=None, obstacle_r=4.0, log=print):
    """obstacles = [tên mesh] (mũ, khăn khác, vũ khí...) làm vật cản thêm dạng đám cầu bán kính obstacle_r cm."""
    load_sim()
    _install_caps()
    f0, f1 = (int(x) for x in api.frame_range()) if f0 is None else (f0, f1)
    api.set_active_layer(0)
    # xoá key vải cũ (mọi layer) rồi lấy chuyển động nền
    for c in chains.values():
        for n in c['ctl']:
            full = (ns + ':' if ns else '') + n
            for ch in ('tx', 'ty', 'tz', 'rx', 'ry', 'rz'):
                try:
                    for f in api.list_keys(full + '.' + ch): api.delete_key(full + '.' + ch, int(round(f)))
                except Exception: pass
            api.set_transform(full, [0, 0, 0], [0, 0, 0], [1, 1, 1])
    data = collect_generic(api, ns, chains, range(f0, f1 + 1), log=log)
    P = params or default_params(chains, data)
    free = free_response(data, P, loop, amp=amp)
    names = list(obstacles or [])
    if names: collect_obstacles(api, data, names, radius={n: obstacle_r for n in names}, log=log)
    col = {cn: ('caps',) + tuple('x:' + n for n in names) for cn in data['chains']}
    res, rep = collide_after(data, free, P, loop, collide=col, log=log)
    summary(data, res, log)
    if write: write_keys(api, data, res, loop=loop, smooth=1, log=log, **({} if loop else dict(final_blend=0, end_zero=False)))
    return dict(chains={k: len(v['ctl']) for k, v in data['chains'].items()}, collide=rep)
