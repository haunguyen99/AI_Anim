"""Học tham số vải (lò xo) từ vải đã duyệt của team (skill clothphysics mục 13).
  ~/.venvs/ai_anim/bin/python -I tools/cloth/research/cloth_fit.py collect   # mở từng file gốc ở cổng 9921 (một cửa sổ, KHÔNG save), thu chuyển động nền -> work/rpg2_hero/cloth_ref/fit_data/*.json
  ~/.venvs/ai_anim/bin/python -I tools/cloth/research/cloth_fit.py grid      # quét lưới (f0, r, zeta, gain) x 6 chuỗi x 10 clip -> /tmp/cloth_fit_cache/grid*.pkl (~5 phút, 15 nhân)
  ~/.venvs/ai_anim/bin/python -I tools/cloth/research/cloth_fit.py report    # tổng hợp, in bảng, ghi work/rpg2_hero/cloth_ref/fit_params.json
Mô hình: lò xo tự do không va chạm (tools/frolvy_cloth_sim.free_response), tần số đốt k = f0 * r**k, giảm chấn zeta chung, gain = hệ số trọng lực.
Đo: độ lệch HƯỚNG từng đốt so với nền trong khung của control đầu chuỗi ("swing", không có xoắn quanh trục đốt), tương quan gộp (đã bỏ trung bình),
dịch pha -3..+3 frame. Biên độ (amp) = bình phương tối thiểu theo từng clip. Team: FK từ xoay control trong JSON cloth_ref (khớp đầu mút DEF_*End 0,00 cm)."""
import itertools, json, math, os, pickle, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import numpy as np
REF = REPO + '/work/rpg2_hero/cloth_ref/'; FITD = REF + 'fit_data/'; CACHE = '/tmp/cloth_fit_cache/'
R = '/home/tungtq/Projects/tvc_source/3D ANIM/RPG2/Hero'
CLIPS = {  # tag -> (file gốc, loop?)
 'Book__anim_hero_book_idle_v2': (R + '/Hero_Book/Anim/anim_hero_book_idle_v2.fv', 1), 'Book__anim_hero_book_hit': (R + '/Hero_Book/Anim/anim_hero_book_hit.fv', 0),
 'Book__anim_hero_book_stun': (R + '/Hero_Book/Anim/anim_hero_book_stun.fv', 1), 'Book__anim_hero_book_dead': (R + '/Hero_Book/Anim/anim_hero_book_dead.fv', 0),
 'Book__anim_hero_book_run_V2': (R + '/Hero_Book/Anim/anim_hero_book_run_V2.fv', 1), 'Book__anim_hero_book_revive_v2': (R + '/Hero_Book/Anim/anim_hero_book_revive_v2.fv', 0),
 'Book__anim_hero_book_attack_V2': (R + '/Hero_Book/Anim/anim_hero_book_attack_V2.fv', 0), 'Hammer__Hero_Hammer_Move_anim_v2': (R + '/Hero_Hammer/Hero_Hammer_Move_anim_v2.fv', 1),
 'Hammer__Hero_Hammer_Left_Rf': (R + '/Hero_Hammer/Hero_Hammer_Left_Rf.fv', 1), 'Hammer__Hero_Hammer_Right_Rf': (R + '/Hero_Hammer/Hero_Hammer_Right_Rf.fv', 1)}
CL = list(CLIPS); LOOPS = {t for t, v in CLIPS.items() if v[1]}
CHAINS = ['ScarfA', 'ScarfB', 'SkirtBack', 'SkirtSide_R', 'SkirtSide_L', 'SkirtFront']
GROUPS = {'ScarfA': ['ScarfA'], 'ScarfB': ['ScarfB'], 'Skirt': ['SkirtBack', 'SkirtSide_R', 'SkirtSide_L', 'SkirtFront']}
TIPKEY = {'ScarfA': 'DEF_ScarfAEnd_R', 'ScarfB': 'DEF_ScarfBEnd_R', 'SkirtBack': 'DEF_SkirtBackEnd_M', 'SkirtSide_R': 'DEF_SkirtSideEnd_R', 'SkirtSide_L': 'DEF_SkirtSideEnd_L', 'SkirtFront': 'DEF_SkirtFrontEnd_M'}
GRIDS = [  # (F0, RR, ZZ, GG): lưới 1 rồi lưới 2 (mở rộng vì lưới 1 chạm biên)
 ([1.0, 1.4, 1.8, 2.2, 2.6, 3.0, 3.5, 4.0, 4.5, 5.0], [0.7, 0.8, 0.9, 1.0, 1.1, 1.25], [0.1, 0.2, 0.3, 0.45, 0.6, 0.8], [0.0, 1.0, 3.0]),
 ([0.5, 0.7, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.5, 8.0, 10.0], [0.5, 0.7, 1.0, 1.4, 2.0], [0.15, 0.3, 0.6, 1.0, 1.5], [0.0, 1.0, 3.0, 8.0])]
SH = list(range(-3, 4)); FPS = 30.0

def _S():
    import frolvy_cloth_sim as S; return S
S = _S()

# ---------------------------------------------------------------- 1. thu thập (trong Frolvy)
def collect():
    PY = os.path.expanduser('~/.venvs/ai_anim/bin/python'); port = '9921'
    os.makedirs(FITD, exist_ok=True)
    for tag, (f, _) in CLIPS.items():
        if os.path.exists(FITD + tag + '.json'): continue
        a, b = json.load(open(REF + tag + '.json'))['range']
        subprocess.call([HERE + '/cloth_launch.sh', 'kill', port], stderr=subprocess.DEVNULL); time.sleep(2)
        r = subprocess.run([HERE + '/cloth_launch.sh', port, f], capture_output=True, text=True); print(tag, r.stdout.strip(), flush=True)
        code = "import traceback\nexec(open(%r).read(), globals())\ntry: print('RES', lite(api, %r, %d, %d, %r))\nexcept Exception: print('LOI', traceback.format_exc())\n" % (HERE + '/cloth_fit_collect.py', tag, a, b, FITD + tag + '.json')
        open('/tmp/cloth_fit_run.py', 'w').write(code)
        for _ in range(20):
            if subprocess.run('ss -ltn | grep -c 127.0.0.1:' + port, shell=True, capture_output=True, text=True).stdout.strip() == '1': break
            time.sleep(2)
        p = subprocess.run([PY, '-I', HERE + '/frolvy_port.py', port, '/tmp/cloth_fit_run.py', '--timeout', '600'], capture_output=True, text=True)
        print(p.stdout[-300:], flush=True)
    subprocess.call([HERE + '/cloth_launch.sh', 'kill', port], stderr=subprocess.DEVNULL)

# ---------------------------------------------------------------- 2. mô hình + đo
def rx(a): c, s = math.cos(a), math.sin(a); return ((1, 0, 0), (0, c, -s), (0, s, c))
def ry(a): c, s = math.cos(a), math.sin(a); return ((c, 0, s), (0, 1, 0), (-s, 0, c))
def rz(a): c, s = math.cos(a), math.sin(a); return ((c, -s, 0), (s, c, 0), (0, 0, 1))
def euler_to_R(e):
    a, b, c = [math.radians(x) for x in e]
    return S.mmul(rz(c), S.mmul(ry(b), rx(a)))

def load(tag):
    cd = json.load(open(FITD + tag + '.json')); ref = json.load(open(REF + tag + '.json'))
    chains = {}
    for cn, d in cd['chains'].items():
        n = len(d['ctl'])
        pos = [[tuple(p) for p in fr] for fr in d['pos']]
        W = [[tuple(tuple(r) for r in m) for m in fr] for fr in d['W']]; Wg = [[tuple(tuple(r) for r in m) for m in fr] for fr in d['Wg']]
        dd = dict(ctl=d['ctl'], end=d['end'], pos=pos, W=W, Wg=Wg)
        dd['G'] = [None] + [S.mmul(S.mT(W[0][k-1]), Wg[0][k]) for k in range(1, n)]
        chains[cn] = dd
    T = len(cd['frames'])
    data = dict(frames=cd['frames'], chains=chains, core_sets={}, cloth_keys={}, meshes={}, legj=[{}]*T, xframes=[{}]*T, extra={}, legprof=None)
    team = {c: [tuple(v[3:6]) for v in ref['ctl'][c]] for d in chains.values() for c in d['ctl']}   # ctl = [tx ty tz rx ry rz]
    tips = {cn: ref['tips'][TIPKEY[cn]] for cn in chains}
    return data, team, tips

def fk(d, rots):
    """xoay control (độ) -> vị trí thế giới các điểm treo (ngược của to_rotations)."""
    n = len(d['ctl']); out = []
    for t in range(len(d['pos'])):
        kin = d['pos'][t]; L = [S.vlen(S.vsub(kin[k+1], kin[k])) for k in range(n)]
        p = [kin[0]]; Wp = None
        for k in range(n):
            Rk = euler_to_R(rots[d['ctl'][k]][t])
            Wk = S.mmul(d['Wg'][t][0], Rk) if k == 0 else S.mmul(S.mmul(Wp, d['G'][k]), Rk)
            Wp = Wk
            nd = S.mv(Wk, S.mv(S.mT(d['W'][t][k]), S.vnorm(S.vsub(kin[k+1], kin[k]))))
            p.append(S.vadd(p[k], S.vmul(nd, L[k])))
        out.append(p)
    return out

def dirs(d, P):
    """độ lệch hướng từng đốt so với nền, trong khung cha của control đầu: (T, n, 3)."""
    n = len(d['ctl']); T = len(P); out = np.zeros((T, n, 3))
    for t in range(T):
        Wt = S.mT(d['Wg'][t][0])
        for k in range(n):
            a = S.vnorm(S.vsub(P[t][k+1], P[t][k])); b = S.vnorm(S.vsub(d['pos'][t][k+1], d['pos'][t][k]))
            out[t, k] = S.mv(Wt, S.vsub(a, b))
    return out

def sub1(data, cn): d = dict(data); d['chains'] = {cn: data['chains'][cn]}; return d

def sim(data, cn, f0, r, z, gain, loop, amp=None):
    n = len(data['chains'][cn]['ctl'])
    prm = {cn: dict(freq=tuple(f0*(r**k) for k in range(n)), zeta=tuple([z]*n), gain=gain, maxang=150, maxang_col=150, margin=0.3, collide='all')}
    return S.free_response(sub1(data, cn), prm, loop, cycles=3, amp=({cn: amp} if amp else None))[cn]

def score(ut, us, loop):
    out = []; T = ut.shape[0]
    for s in SH:
        if loop: a = ut[:T-1]; b = np.roll(us[:T-1], -s, axis=0)
        elif s >= 0: a = ut[:T-s]; b = us[s:]
        else: a = ut[-s:]; b = us[:T+s]
        a = a - a.mean(0); b = b - b.mean(0)
        na = (a*a).sum(); nb = (b*b).sum(); ab = (a*b).sum()
        out.append((float(ab/math.sqrt(na*nb+1e-18)), float(ab/(nb+1e-18))))
    return out

def _work(args):
    gi, tag, cn = args
    F0, RR, ZZ, GG = GRIDS[gi]
    data, team, tips = load(tag); d = data['chains'][cn]; loop = tag in LOOPS
    ut = dirs(d, fk(d, team)); res = {}
    for f0, r, z, g in itertools.product(F0, RR, ZZ, GG):
        try: res[(f0, r, z, g)] = score(ut, dirs(d, sim(data, cn, f0, r, z, g, loop)), loop)
        except Exception: res[(f0, r, z, g)] = None
    return (tag, cn), res

def grid(gi_list=(0, 1)):
    from multiprocessing import Pool
    os.makedirs(CACHE, exist_ok=True)
    for gi in gi_list:
        t = time.time()
        with Pool(min(15, os.cpu_count())) as p: out = dict(p.map(_work, [(gi, c, n) for c in CL for n in CHAINS], chunksize=1))
        pickle.dump(out, open(CACHE + 'grid%d.pkl' % (gi+1), 'wb')); print('lưới', gi+1, 'xong %.0fs' % (time.time()-t), flush=True)

# ---------------------------------------------------------------- 3. báo cáo
def euler_cont(rots): return S.euler_continuous(rots)

def eval_params(prm, amps=None, shift_free=False):
    """prm = {nhóm: (f0, r, z, gain)}; trả {(tag, chain): dict(corr, amp, corr_eul[3], rms_eul[3], tip_rms, tip_kin)} với amp = bình phương tối thiểu theo clip."""
    out = {}
    for tag in CL:
        data, team, tips = load(tag); loop = tag in LOOPS
        for gn, cns in GROUPS.items():
            for cn in cns:
                d = data['chains'][cn]; n = len(d['ctl'])
                P = sim(data, cn, *prm[gn], loop)
                ut = dirs(d, fk(d, team)); sc = score(ut, dirs(d, P), loop)
                corr, amp = sc[3]
                amp = max(0.0, amp) if amps is None else amps.get(cn, 1.0)
                Pa = sim(data, cn, *prm[gn], loop, amp=amp) if abs(amp-1) > 1e-6 and amp > 0 else P
                rots = S.to_rotations(dict(data, chains={cn: d}), {cn: Pa}) if amp > 0 else None
                ce = []; re = []
                if rots is not None:
                    tr = euler_cont({c: team[c] for c in d['ctl']}); sr = euler_cont(rots)
                    for ch in range(3):
                        cs = []; rs = []
                        for c in d['ctl']:
                            a = np.array([x[ch] for x in tr[c]]); b = np.array([x[ch] for x in sr[c]])
                            if loop: a = a[:-1]; b = b[:-1]
                            a = a - a.mean(); b = b - b.mean()
                            cs.append(float((a*b).sum()/math.sqrt((a*a).sum()*(b*b).sum()+1e-12))); rs.append(float(np.sqrt(((a-b)**2).mean())))
                        ce.append(float(np.mean(cs))); re.append(float(np.mean(rs)))
                tip_t = np.array(tips[cn]); tip_s = np.array([p[-1] for p in Pa]); tip_k = np.array([p[-1] for p in d['pos']])
                dev_t = tip_t - tip_k; dev_s = tip_s - tip_k; dev_t = dev_t - dev_t.mean(0); dev_s = dev_s - dev_s.mean(0)   # chỉ phần ĐỘNG (bỏ dáng nghỉ lệch cố định)
                out[(tag, cn)] = dict(corr=corr, amp=amp, corr_eul=ce, rms_eul=re, tip_rms=float(np.sqrt(((dev_t-dev_s)**2).sum(1).mean())), tip_zero=float(np.sqrt((dev_t**2).sum(1).mean())),
                                      best_shift_corr=max(x[0] for x in sc), best_shift=SH[int(np.argmax([x[0] for x in sc]))])
    return out

def energy():
    """swing của team (độ RMS mỗi đốt) và năng lượng chuyển động của điểm treo (gia tốc cm/s2, tốc độ góc độ/s)."""
    rows = {}
    for tag in CL:
        data, team, tips = load(tag); loop = tag in LOOPS
        for cn in CHAINS:
            d = data['chains'][cn]; T = len(d['pos']); m = T-1 if loop else T
            ut = dirs(d, fk(d, team))[:m]; swing = np.degrees(np.sqrt(((ut-ut.mean(0))**2).sum(2).mean(0)))
            p0 = np.array([d['pos'][t][0] for t in range(T)]); Wg = [np.array(d['Wg'][t][0]) for t in range(T)]
            nx = (lambda t, s: (t+s) % (T-1)) if loop else (lambda t, s: min(max(t+s, 0), T-1))
            acc = np.array([Wg[t].T @ ((p0[nx(t, 1)]-2*p0[t]+p0[nx(t, -1)])*FPS**2) for t in range(m)])
            w = []
            for t in range(m):
                Rr = Wg[t].T @ Wg[nx(t, 1)]; w.append(np.degrees(np.array([Rr[2, 1]-Rr[1, 2], Rr[0, 2]-Rr[2, 0], Rr[1, 0]-Rr[0, 1]])/2*FPS))
            rows[(tag, cn)] = dict(swing=swing.tolist(), accel=float(np.sqrt((acc**2).sum(1).mean())), angvel=float(np.sqrt((np.array(w)**2).sum(1).mean())))
    return rows

def report():
    short = lambda t: t.replace('Book__anim_hero_book_', 'B.').replace('Hammer__Hero_Hammer_', 'H.')
    g = {}
    for i in (1, 2):
        for k, v in pickle.load(open(CACHE + 'grid%d.pkl' % i, 'rb')).items(): g.setdefault(k, {}).update(v)
    best = {}
    for gn, cns in GROUPS.items():
        keys = set.intersection(*[set(g[(CL[0], cn)]) for cn in cns])
        sc = {k: np.mean([g[(c, cn)][k][3][0] for c in CL for cn in cns if g[(c, cn)][k]]) for k in keys}
        top = sorted(sc.items(), key=lambda kv: -kv[1])[:5]
        orc = float(np.mean([max(g[(c, cn)][k][3][0] for k in g[(c, cn)] if g[(c, cn)][k]) for c in CL for cn in cns]))
        best[gn] = dict(params=top[0][0], mean_corr=float(top[0][1]), top5=[(k, float(v)) for k, v in top], oracle_per_clip=orc)
        print(gn, 'best f0,r,z,gain =', top[0][0], 'mean corr %.3f' % top[0][1], 'oracle per-clip %.3f' % orc)
        print('   top5:', [(k, round(v, 3)) for k, v in top])
    prm = {gn: best[gn]['params'] for gn in GROUPS}
    ev = eval_params(prm)
    # bộ cũ để so (PARAMS_LOOP: khăn A 3.4-4.6/0.8-0.65; khăn B 3.2-4.0/0.6-0.5; váy 3.6-4.0/0.7-0.65 ~ f0 3.4, r 1.08, z .7) và preset soft (khăn A 1.5, r 1.12, z .22)
    old = {'PARAMS_LOOP': {'ScarfA': (3.4, 1.098, 0.72, 1.0), 'ScarfB': (3.2, 1.12, 0.55, 1.0), 'Skirt': (3.6, 1.11, 0.68, 1.0)}, 'soft': {'ScarfA': (1.5, 1.17, 0.22, 1.0), 'ScarfB': (1.6, 1.17, 0.22, 1.0), 'Skirt': (2.0, 1.2, 0.28, 1.0)}}
    cmp = {}
    for nm, pr in old.items():
        e = eval_params(pr)
        cmp[nm] = {gn: float(np.mean([e[(c, cn)]['corr'] for c in CL for cn in cns])) for gn, cns in GROUPS.items()}
    print('so với bộ cũ (tương quan trung bình, shift 0, amp bình phương tối thiểu):', cmp)
    en = energy()
    table = {}
    for gn, cns in GROUPS.items():
        for tag in CL:
            es = [ev[(tag, cn)] for cn in cns]
            table[(gn, tag)] = dict(corr=float(np.mean([e['corr'] for e in es])), amp=float(np.mean([e['amp'] for e in es])), best_shift_corr=float(np.mean([e['best_shift_corr'] for e in es])),
                                    corr_eul=[float(np.mean([e['corr_eul'][i] for e in es if e['corr_eul']])) for i in range(3)], rms_eul=[float(np.mean([e['rms_eul'][i] for e in es if e['rms_eul']])) for i in range(3)],
                                    tip_rms=float(np.mean([e['tip_rms'] for e in es])), tip_zero=float(np.mean([e['tip_zero'] for e in es])))
            print('%-7s %-14s corr %.2f (best shift %.2f) amp %.2f | Euler corr rx %.2f ry %.2f rz %.2f rms %.1f/%.1f/%.1f deg | tip RMS %.1f cm (không vải: %.1f; chỉ phần động, đã bỏ dáng nghỉ)' % (gn, short(tag), table[(gn, tag)]['corr'], table[(gn, tag)]['best_shift_corr'], table[(gn, tag)]['amp'], *table[(gn, tag)]['corr_eul'], *table[(gn, tag)]['rms_eul'], table[(gn, tag)]['tip_rms'], table[(gn, tag)]['tip_zero']))
    # quy luật biên độ: swing trung bình (độ, các đốt) = a + b * (gia tốc điểm treo / 1000 cm/s2)
    law = {}
    for gn, cns in GROUPS.items():
        xs = []; ys = []; ws = []
        for tag in CL:
            for cn in cns:
                e = en[(tag, cn)]; xs.append(e['accel']/1000.0); ys.append(float(np.mean(e['swing']))); ws.append(e['angvel']/100.0)
        xs = np.array(xs); ys = np.array(ys); A = np.stack([np.ones_like(xs), xs], 1); co = np.linalg.lstsq(A, ys, rcond=None)[0]
        pred = A @ co; r2 = 1 - ((ys-pred)**2).sum()/((ys-ys.mean())**2).sum()
        law[gn] = dict(floor_deg=float(co[0]), deg_per_1000cms2=float(co[1]), r2=float(r2), corr_swing_accel=float(np.corrcoef(xs, ys)[0, 1]), corr_swing_angvel=float(np.corrcoef(ws, ys)[0, 1]))
        print(gn, 'swing(độ) = %.1f + %.1f * accel/1000 ; R2 %.2f ; tương quan với gia tốc %.2f, với tốc độ góc %.2f' % (co[0], co[1], r2, law[gn]['corr_swing_accel'], law[gn]['corr_swing_angvel']))
    out = dict(model='lò xo tự do, tần số đốt k = f0*r^k, ζ chung, gain trọng lực; đo bằng độ lệch hướng đốt (swing)', clips=CL,
               groups={gn: dict(f0=best[gn]['params'][0], r=best[gn]['params'][1], zeta=best[gn]['params'][2], gain=best[gn]['params'][3],
                                freq_per_segment=[round(best[gn]['params'][0]*best[gn]['params'][1]**k, 2) for k in range(4 if gn == 'ScarfA' else 3 if gn == 'ScarfB' else 2)],
                                mean_corr=best[gn]['mean_corr'], oracle_per_clip=best[gn]['oracle_per_clip'], top5=best[gn]['top5']) for gn in GROUPS},
               fit_per_clip={'%s|%s' % k: v for k, v in table.items()}, old_params_corr=cmp, amplitude_law=law,
               energy={'%s|%s' % k: v for k, v in en.items()})
    json.dump(out, open(REF + 'fit_params.json', 'w'), ensure_ascii=False, indent=1)
    print('ghi', REF + 'fit_params.json')

if __name__ == '__main__':
    {'collect': collect, 'grid': grid, 'report': report}[sys.argv[1] if len(sys.argv) > 1 else 'report']()
