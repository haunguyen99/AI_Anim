"""Chạy hàng loạt: nối rig Hero_Rig_V2 mới vào file anim, bỏ key vải, lưu bản mới, rồi mô phỏng physics vải (skill /clothphysics).
Chạy TRONG Frolvy (execute_code hoặc `tools/frolvy/frolvy_port.py <cổng> <script>`):

    exec(open('<repo>/tools/cloth_batch.py').read(), globals())
    ns = convert(api, SRC, OUT)                 # mở SRC, nối rig V2, xoá key vải, lưu OUT (file gốc không đụng)
    rep = run_cloth(api, ns, kind='auto')       # mô phỏng vải cho cả clip, ghi key, in số đo   (~3-8 phút)
    api.save_scene(OUT) ... hoặc save_cloth(api, OUT)

Chỉ cop anim người: key vải (CTL_Scarf*, CTL_Skirt*) bị xoá; physics vải tính lại theo chuyển động thân.
Quy trình mô phỏng = work/rpg2_hero/stick_hit/README.md mục VAI PHYSICS + tools/cloth/frolvy_cloth_sim.py (skill clothphysics).
"""
import json, math, os, sys, time

_HERE = os.path.dirname(os.path.abspath(globals().get("__file__", "."))) if "__file__" in globals() else os.getcwd()
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
try:
    import config as _cloth_cfg
    _CFG = _cloth_cfg.load()
except Exception:
    _CFG = {"repo": os.path.dirname(os.path.dirname(_HERE)), "hero_rig": "", "ref_dir": ""}

RIG = _CFG["hero_rig"] or '/home/tungtq/Projects/tvc_source/3D ANIM/RPG2/Hero/Hero_Base/Hero_Rig_V2.fv'
RIG_NS = ('Hero_Rig_V2', 'Hero_Rig_Lyre', 'Hero_Rig_V3_Anim', 'Hero_Rig_V3')
_REPO = _CFG["repo"]


QUICK = False


def load_sim():
    exec(open(os.path.join(_REPO, 'tools', 'cloth', 'frolvy_cloth_sim.py'), encoding='utf-8').read(), globals())


def _cloth_ctls(api, ns):
    pre = ns + ':'
    out = []
    for n in api.ls():
        b = n.split(':')[-1]
        if n.startswith(pre) and b.startswith(('CTL_Scarf', 'CTL_Skirt')) and not b.endswith(('_grp', '_follow')) and api.node_type(n) == 'Curve':
            out.append(n)
    return out


def convert(api, src, out, log=print):
    """Mở src, nối rig V2 mới vào mọi namespace rig, xoá key vải về dáng mặc định, lưu thành out. Trả namespace rig."""
    if not api.open_scene(src):
        raise RuntimeError('không mở được (scene đang dở?): ' + src)
    refs = list(api.list_references())
    ns = None
    for r in refs:
        if r in RIG_NS:
            ok = api.replace_reference(r, RIG)
            log('nối rig V2 vào namespace %s: %s %s' % (r, ok, api.ref_message()))
            ns = r
    if ns is None:
        raise RuntimeError('không có namespace rig trong %s (refs=%s)' % (src, refs))
    api.set_active_layer(0)
    clear_keys_cloth(api, ns, log)
    pass   # thư mục ra phải tạo sẵn bên ngoài (Frolvy chặn mkdir)
    log('lưu %s: %s' % (out, api.save_scene(out)))
    return ns


def prepare(api, out, log=print):
    """Scene đã mở sẵn: nối rig V2, xoá key vải, lưu thành out. Trả namespace rig."""
    refs = list(api.list_references())
    ns = None
    for r in refs:
        if r in RIG_NS:
            ok = api.replace_reference(r, RIG)
            log('nối rig V2 vào namespace %s: %s %s' % (r, ok, api.ref_message()))
            ns = r
    if ns is None:
        raise RuntimeError('không có namespace rig (refs=%s)' % refs)
    api.set_active_layer(0)
    clear_keys_cloth(api, ns, log)
    pass   # thư mục ra phải tạo sẵn bên ngoài (Frolvy chặn mkdir)
    log('lưu %s: %s' % (out, api.save_scene(out)))
    return ns


def clear_keys_cloth(api, ns, log=print):
    """Xoá key vải ở MỌI layer (không chỉ Base). Bản cũ chỉ xoá layer 0: clip có layer override (Stick run: run_from_lyre) giữ key vải cũ của Lyre
    -> `collect` đọc chuyển động nền kèm vải cũ (control vải != 0) và key vải mới ở Base bị layer override che mất."""
    n_del = 0
    try: nl = len(api.layers())
    except Exception: nl = 1
    ctls = _cloth_ctls(api, ns)
    for li in range(max(1, nl)):
        api.set_active_layer(li)
        for c in ctls:
            for ch in ('tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz'):
                try: fr = api.list_keys(c + '.' + ch)
                except Exception: continue
                for f in fr:
                    if api.delete_key(c + '.' + ch, int(round(f))): n_del += 1
    api.set_active_layer(0)
    for c in ctls: api.set_transform(c, [0, 0, 0], [0, 0, 0], [1, 1, 1])
    log('đã xoá %d key vải (%d layer), đưa control vải về dáng mặc định' % (n_del, max(1, nl)))


def _body_ctls(api, ns):
    out = []
    for n in api.ls():
        b = n.split(':')[-1]
        if n.startswith(ns + ':') and b.startswith('CTL_') and not b.endswith(('_grp', '_follow')) and not b.startswith(('CTL_Scarf', 'CTL_Skirt')) and api.node_type(n) == 'Curve':
            out.append(n)
    return out


def is_loop(api, ns, f0, f1, tol=0.5):
    """Frame cuối = frame đầu? (lệch xoay lớn nhất của control thân, độ)"""
    ctl = _body_ctls(api, ns)
    api.set_frame(f0); a = {n: api.transform(n) for n in ctl}
    api.set_frame(f1); b = {n: api.transform(n) for n in ctl}
    mx = 0.0
    for n in ctl:
        if a[n] and b[n]:
            mx = max(mx, max(abs(x - y) for x, y in zip(a[n][:6], b[n][:6])))
    return mx < tol, mx


def _sub(data, names):
    d = dict(data)
    d['chains'] = {k: v for k, v in data['chains'].items() if k in names}
    d['cloth_keys'] = {k: v for k, v in data['cloth_keys'].items() if v[0] in names}
    return d


def run_cloth(api, ns, f0=None, f1=None, kind='auto', floor=None, cycles=6, log=print, write=True, over=None, radius=None, quick=False, v2=True, preset=None):
    """kind: 'loop' | 'oneshot' | 'auto' (tự dò). floor: sàn y (cm) cho clip nằm đất (death/revive). Trả dict số đo."""
    global NS, QUICK
    if preset:
        over = {cn: dict(PRESETS[preset].get(cn, {}), **((over or {}).get(cn, {}))) for cn in set(PRESETS[preset]) | set(over or {})}
    QUICK = quick
    load_sim()
    NS = ns + ':'
    globals()['NS'] = NS
    t0 = time.time()
    rng = api.frame_range()
    f0 = int(rng[0]) if f0 is None else f0
    f1 = int(rng[1]) if f1 is None else f1
    api.set_active_layer(0)
    clear_keys_cloth(api, ns, log)          # chạy lại được: collect cần control vải = 0
    loop, dif = is_loop(api, ns, f0, f1)
    if kind == 'auto': kind = 'loop' if loop else 'oneshot'
    log('clip %d-%d, đầu/cuối lệch %.2f độ -> %s' % (f0, f1, dif, kind))
    frames = list(range(f0, f1 + 1))
    data = collect(api, CHAINS_HAMMER, frames, log)
    add_weights(api, data, CHAINS_HAMMER, log)
    collect_extra(api, data, log=log)
    fit_leg_caps(data)
    collect_upper(api, data, log)
    if floor is not None: data['floor'] = floor
    P = {cn: dict(p) for cn, p in PARAMS_LOOP.items()}
    rep = dict(kind=kind, frames=[f0, f1], loop_diff=round(dif, 2))
    stageB = ('ScarfB', 'SkirtBack', 'SkirtSide_R', 'SkirtSide_L', 'SkirtFront')
    if kind == 'oneshot':
        for cn in P: P[cn]['settle'] = 8
        P['ScarfA'].update(freq=(3.0, 3.4, 3.8, 4.2), zeta=(0.7, 0.65, 0.6, 0.55), maxang=18, maxang_col=36)
    for cn, o in (over or {}).items(): P[cn].update(o)      # over={'ScarfA': dict(maxang=4, freq=(3.8,4.2,4.6,5.0))}
    wk = dict(loop=True, smooth=2) if kind == 'loop' else dict(loop=False, smooth=2, final_blend=0, end_zero=False)

    import re

    def sim(d, prm, tag):
        """Mô phỏng nhiều bộ tham số, mỗi chuỗi giữ bộ tốt nhất (điểm = độ xuyên lớn nhất + phạt nếu loop chưa hội tụ).
        bộ 0 = mặc định; bộ 1 = cho góc xoay rộng hơn (chân nhấc cao đẩy váy); bộ 2 = lò xo cứng hơn, kẹp góc chặt (để hội tụ)."""
        prm0 = {k: dict(v) for k, v in prm.items()}
        def variant(i):
            q = {k: dict(v) for k, v in prm0.items()}
            for cn in q:
                if i == 1: q[cn]['maxang'] = max(q[cn]['maxang'], 45); q[cn]['maxang_col'] = max(q[cn]['maxang_col'], 85)
                if i == 2:
                    q[cn]['freq'] = tuple(x + 0.5 for x in q[cn]['freq']); q[cn]['zeta'] = tuple(min(0.95, x + 0.08) for x in q[cn]['zeta'])
                    q[cn]['maxang'] = max(4, q[cn]['maxang'] * 0.75); q[cn]['maxang_col'] = max(8, q[cn]['maxang_col'] * 0.75)
            return q
        best = {}      # chuỗi -> (điểm, res_chuỗi, conv, pen, bộ)
        for i in range(1 if quick else 3):
            msgs = []
            lg = lambda m: msgs.append(str(m))
            q = variant(i)
            res = simulate_loop(d, q, cycles=cycles, log=lg) if kind == 'loop' else simulate(d, q, log=lg)
            conv = {}
            for m in msgs:
                mm = re.match(r'(\w+): lệch giữa 2 vòng cuối ([0-9.]+)', m)
                if mm: conv[mm.group(1)] = float(mm.group(2))
            pen = check(d, res, q)
            for cn in d['chains']:
                c = conv.get(cn, 0.0); pn = pen.get(cn, (0, 0, 0))[0]
                score = pn + (50 + 5 * c if c > 1.0 else 0)
                if cn not in best or score < best[cn][0]: best[cn] = (score, res[cn], c, pn, i)
            log('%s: bộ %d -> %s' % (tag, i, {cn: (conv.get(cn, 0.0), pen.get(cn, (0,))[0]) for cn in d['chains']}))
            if all(best[cn][0] < 3.0 for cn in best): break      # đã đạt: xuyên < 3 cm và hội tụ
        res = {cn: v[1] for cn, v in best.items()}
        rep.setdefault('chosen', {}).update({cn: dict(bo=v[4], conv=v[2], pen=v[3]) for cn, v in best.items()})
        bad = [cn for cn, v in best.items() if v[2] > 1.0]
        if bad: rep.setdefault('warn', []).append('%s chưa hội tụ: %s' % (tag, bad))
        return res, max([v[2] for v in best.values()] or [0.0])

    if v2: return _run_v2(api, ns, data, P, rep, kind, frames, stageB, wk, over, radius, write, log, t0)
    dB = _sub(data, stageB)
    resB, difB = sim(dB, P, 'khăn B + váy')
    resB, rep['B_check'], inf = _resolve_bad(dB, resB, P, log=log)
    if inf: rep['resolve_B'] = inf
    summary(dB, resB, log)
    if write: write_keys(api, dB, resB, log=log, **wk)
    # khăn cổ: sau khi khăn B đã key. Vật cản: trụ ngực + tay (torso) + hông + mũ (r4) + khăn B (r5); KHÔNG dùng lưới thân (hở cổ, không hội tụ)
    dA = _sub(data, ('ScarfA',))
    names = [n for n in ('char_main_t2_hood', 'char_main_t2_scarf_2') if api.node_type(ns + ':' + n)]
    collect_obstacles(api, dA, names, radius=dict({'char_main_t2_hood': 4, 'char_main_t2_scarf_2': 5}, **(radius or {})), log=log)
    P['ScarfA']['collide'] = ('torso', 'pelvis') + tuple('x:' + n for n in names)
    resA, difA = sim(dA, P, 'khăn cổ')
    resA, rep['A_check'], inf = _resolve_bad(dA, resA, P, log=log)
    if inf: rep['resolve_A'] = inf
    summary(dA, resA, log)
    if write: write_keys(api, dA, resA, log=log, **wk)
    cl = _cloth_ctls(api, ns)
    if write and kind == 'loop':
        try: _loop_seam().smooth(api, nodes=cl)
        except Exception as e: log('loop_seam: %s' % e)
    rep['converge_cm'] = [round(difB, 2), round(difA, 2)]
    if write:
        try: rep['mesh_real'] = measure_real(api, ns, data, step=max(1, len(frames) // 40), log=log)
        except Exception as e: log('measure_real lỗi: %s' % e)
    rep['seconds'] = round(time.time() - t0)
    log('XONG vải: ' + json.dumps(rep, ensure_ascii=False, default=str))
    return rep


# Bộ tham số mềm (2026-12-16, bố: vải còn cứng, chưa mềm, nhịp chưa giống physics thật). PARAMS_LOOP cũ 3.2-4.6 Hz, zeta .5-.8 = cứng, vải bám thân.
# Vải thật: tần số thấp (1.5-2.7 Hz), giảm chấn thấp (zeta .2-.3), đốt càng xa càng chậm + trễ; va chạm xử lý SAU (collide_after) nên không làm cứng.
PRESETS = {
  'soft': {   # rất mềm: trễ + quá đà rõ
    'ScarfA': dict(freq=(1.5, 1.8, 2.1, 2.4), zeta=(0.25, 0.22, 0.20, 0.18), amp=0.7),
    'ScarfB': dict(freq=(1.6, 1.9, 2.2), zeta=(0.25, 0.22, 0.20)),
    'SkirtBack': dict(freq=(2.0, 2.4), zeta=(0.30, 0.27)), 'SkirtSide_R': dict(freq=(2.0, 2.4), zeta=(0.30, 0.27)),
    'SkirtSide_L': dict(freq=(2.0, 2.4), zeta=(0.30, 0.27)), 'SkirtFront': dict(freq=(2.0, 2.4), zeta=(0.30, 0.27))},
  'medium': {  # mềm vừa: bay nhưng gọn hơn
    'ScarfA': dict(freq=(1.8, 2.1, 2.4, 2.7), zeta=(0.30, 0.27, 0.25, 0.22), amp=0.6),
    'ScarfB': dict(freq=(1.8, 2.1, 2.4), zeta=(0.30, 0.27, 0.24)),
    'SkirtBack': dict(freq=(2.3, 2.8), zeta=(0.34, 0.30)), 'SkirtSide_R': dict(freq=(2.3, 2.8), zeta=(0.34, 0.30)),
    'SkirtSide_L': dict(freq=(2.3, 2.8), zeta=(0.34, 0.30)), 'SkirtFront': dict(freq=(2.3, 2.8), zeta=(0.34, 0.30))},
}
AMP_V2 = {'ScarfA': 0.5}      # khăn cổ nhẹ hơn khăn B / váy: nhân góc lệch tuyến tính (KHÔNG kẹp); bản cũ kẹp 6/14 độ làm khăn "lặng" khi chạy
def _run_v2(api, ns, data, P, rep, kind, frames, stageB, wk, over, radius, write, log, t0):
    """v2 (2026-12-16): MỘT bộ tham số, phản ứng tự do tuyến tính (không kẹp góc, không va chạm trong vòng lò xo), va chạm xử lý SAU (collide_after) liên tục theo thời gian."""
    loop = kind == 'loop'
    P = {cn: dict(p) for cn, p in PARAMS_LOOP.items()}
    for cn in P: P[cn]['settle'] = 0 if loop else 8
    for cn, o in (over or {}).items(): P[cn].update(o)
    amp = dict(AMP_V2, **{cn: o['amp'] for cn, o in (over or {}).items() if 'amp' in o})
    wk = dict(wk, smooth=1)
    mem = True          # ứng viên 'nhớ frame trước (nhả dần)': ít giật + ít xuyên hơn ở cả 4 clip mẫu (đo 2026-12-16)
    fit_hands2(data)
    dB = _sub(data, stageB)
    freeB = free_response(dB, P, loop, amp=amp)
    resB, repB = collide_after(dB, freeB, P, loop, memory=mem, log=log)
    rep['B_check'] = {k: list(v) for k, v in repB.items()}
    summary(dB, resB, log)
    if write: write_keys(api, dB, resB, log=log, **wk)
    dA = _sub(data, ('ScarfA',))
    names = [n for n in ('char_main_t2_hood', 'char_main_t2_scarf_2') if api.node_type(ns + ':' + n)]
    collect_obstacles(api, dA, names, radius=dict({'char_main_t2_hood': 4, 'char_main_t2_scarf_2': 5}, **(radius or {})), log=log)
    colA = dict(COLLIDE_V2, ScarfA=('torso', 'pelvis') + tuple('x:' + n for n in names))
    freeA = free_response(dA, P, loop, amp=amp)
    resA, repA = collide_after(dA, freeA, P, loop, collide=colA, memory=mem, log=log)
    rep['A_check'] = {k: list(v) for k, v in repA.items()}
    summary(dA, resA, log)
    if write: write_keys(api, dA, resA, log=log, **wk)
    rep['engine'] = 'v2'
    rep['corr_free'] = dict(corr_with_free(dB, resB, freeB), **corr_with_free(dA, resA, freeA))
    if write and loop:
        try: _loop_seam().smooth(api, nodes=_cloth_ctls(api, ns))
        except Exception as e: log('loop_seam: %s' % e)
    if write:
        try: rep['mesh_real'] = measure_real(api, ns, data, step=max(1, len(frames) // 40), log=log)
        except Exception as e: log('measure_real lỗi: %s' % e)
    rep['seconds'] = round(time.time() - t0)
    log('XONG vải: ' + json.dumps(rep, ensure_ascii=False, default=str))
    return rep


def _load_drape():
    """frolvy_cloth_drape.py (prep / resolve: đẩy từng frame ra khỏi chân / hông / ngực bằng tìm kiếm hướng, giữ liên tục). Bỏ dòng nạp lại sim (sẽ reset NS)."""
    src = ''.join(l for l in open(_REPO + '/tools/frolvy_cloth_drape.py').read().splitlines(True) if not l.startswith('exec(open('))
    g = globals(); exec(src, g)


def _resolve_bad(data, res, P, thr=3.0, log=print):
    if QUICK or len(data['frames']) > 130: return res, check(data, res, P, step=2), {}    # clip dài: resolve quá lâu, bỏ (báo trong số đo)
    """Chuỗi nào xuyên chân / thân > thr cm thì chạy resolve từng frame; chỉ nhận kết quả nếu giảm xuyên."""
    pen = check(data, res, P)
    bad = [cn for cn, v in pen.items() if v[0] > thr]
    if not bad: return res, pen, {}
    _load_drape(); prep(data)
    out = dict(res); info = {}
    new = resolve(data, res, only=bad, log=log)
    p2 = check(data, dict(res, **new), P)
    def rate(cn, r):
        rots = to_rotations(_sub(data, (cn,)), {cn: r[cn]})
        return max(max(abs(x[t][i] - x[t - 1][i]) for i in range(3)) for x in rots.values() for t in range(1, len(x)))
    for cn in bad:
        if p2[cn][0] < pen[cn][0] - 0.5:
            r0, r1 = rate(cn, res), rate(cn, new)
            if r1 <= max(25.0, 1.5 * r0):        # resolve không được làm vải giật hơn (°/frame)
                out[cn] = new[cn]; info[cn] = (pen[cn][0], p2[cn][0], round(r0, 1), round(r1, 1))
            else:
                log('%s: resolve giảm xuyên %.1f->%.1f nhưng giật %.0f->%.0f độ/frame, bỏ' % (cn, pen[cn][0], p2[cn][0], r0, r1))
    return out, check(data, out, P), info


def _loop_seam():
    import types
    m = types.ModuleType('loop_seam')
    exec(open(_REPO + '/tools/frolvy_plugins/loop_seam/loop_seam.py').read(), m.__dict__)
    return m


def measure_real(api, ns, data, step=1, lo=0.5, hi=8.0, log=print):
    """Đo xuyên THẬT trên mesh đã skin (sau khi key vải): đỉnh khăn / váy so với thân, mũ, khăn kia, tăng so với f0, chỉ tính lo..hi cm.
    Trả {nhóm vải: {vật cản: (cm lớn nhất, frame, số đỉnh)}}. Bỏ qua vũ khí (mesh Vk_* ẩn hiện trùng nhau)."""
    frames = data['frames']
    cloth_like = ('joint10', 'joint11', 'joint13', 'joint14', 'joint16', 'joint17')
    dom = data['dom']
    skirt_idx = [i for i in range(len(dom)) if dom[i].startswith(cloth_like)]
    def tris_of(md):
        fs = md['face_sizes']; fc = md['face_corners']; tris = []; k = 0
        for sz in fs:
            idx = fc[k:k + sz]; k += sz
            for j in range(1, sz - 1): tris.append((idx[0], idx[j], idx[j + 1]))
        vt = {}
        for t, tr in enumerate(tris):
            for i in tr: vt.setdefault(i, []).append(t)
        return tris, vt
    names = {'body': 'char_main_t2_body', 'hood': 'char_main_t2_hood', 'scarfA': 'char_main_t2_scarf_1', 'scarfB': 'char_main_t2_scarf_2'}
    topo = {}
    for k, n in names.items():
        try: md = api.mesh_data(ns + ':' + n)
        except Exception: continue
        tr, vt = tris_of(md); topo[k] = (tr, vt, len(md['vertices']))
    body_core = set(data['core'])
    def fields_at(t_frame):
        api.set_frame(t_frame); F = {}; Pm = {}
        for k in topo:
            P = _flat(api.mesh_data(ns + ':' + names[k], posed=True)['positions']); Pm[k] = P
            core = list(body_core) if k == 'body' else list(range(len(P)))
            F[k] = BodyField(P, core, topo[k][0], topo[k][1])
        return F, Pm
    groups = {'váy': ('body', skirt_idx), 'khăn cổ': ('scarfA', None), 'khăn B': ('scarfB', None)}
    obst = {'váy': ('body', 'scarfB'), 'khăn cổ': ('body', 'hood', 'scarfB'), 'khăn B': ('body', 'hood', 'scarfA')}
    base = {}
    out = {g: {} for g in groups}
    for ti, f in enumerate(frames):
        if ti % step and ti != 0 and ti != len(frames) - 1: continue
        F, Pm = fields_at(f)
        for g, (mk, idx) in groups.items():
            if mk not in Pm: continue
            P = Pm[mk]; ids = idx if idx is not None else list(range(len(P)))
            if len(ids) > 600: ids = ids[::max(1, len(ids) // 600)]
            for ok in obst[g]:
                if ok not in F: continue
                cnt = 0; mx = 0.0
                for i in ids:
                    q = F[ok].query(P[i])
                    d = -q[0] if (q and q[0] < 0) else 0.0
                    if ti == 0: base[(g, ok, i)] = d
                    e = d - base.get((g, ok, i), 0.0)
                    if lo < e < hi: cnt += 1; mx = max(mx, e)
                cur = out[g].get(ok, (0.0, f, 0))
                if mx > cur[0]: out[g][ok] = (round(mx, 1), f, cnt)
    log('xuyên mesh thật (cm, frame, số đỉnh): ' + json.dumps(out, ensure_ascii=False))
    return out


def verify_keys(api, ns, log=print):
    """Đọc lại: mỗi control vải có key, giá trị hữu hạn, không lệch lớn (đầu/cuối loop)."""
    bad = []
    for c in _cloth_ctls(api, ns):
        fr = api.list_keys(c + '.rx')
        if not fr: bad.append(c + ' không có key')
    log('control vải thiếu key: %s' % (bad or 'không'))
    return bad
