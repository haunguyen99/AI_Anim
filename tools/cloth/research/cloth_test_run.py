"""Chạy thử skill clothphysics theo lô, tránh lag máy: (1) COPY: nối rig V2 + bỏ key vải, lưu vào thư mục test, TẮT Frolvy ngay;
(2) VAI: mô phỏng vải theo lô 5 file một lúc, xong lô mới sang lô kế, mỗi file xong thì tắt Frolvy.
    ~/.venvs/ai_anim/bin/python -I tools/cloth/research/cloth_test_run.py copy [--par 3]
    ~/.venvs/ai_anim/bin/python -I tools/cloth/research/cloth_test_run.py cloth [--batch 5] [--only <chuỗi trong tên>]
Thư mục test: work/rpg2_hero/cloth_test/<Hero>/ ; log: work/rpg2_hero/cloth_test/_log/ ; tiến độ: _progress.txt
"""
import os, subprocess, sys, time, json, glob
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PY = os.path.expanduser('~/.venvs/ai_anim/bin/python')
R = '/home/tungtq/Projects/tvc_source/3D ANIM/RPG2/Hero'
OUT = REPO + '/work/rpg2_hero/cloth_test'
LIST = {
 'Hammer': [R + '/Hero_Hammer/' + n for n in ['Hero_Hammer_Idle.fv', 'Hero_Hammer_Idle_anim_v2.fv', 'Hero_Hammer_Hit.fv', 'Hero_Hammer_Stun.fv', 'Hero_Hammer_Move_anim_v2.fv',
            'Hero_Hammer_Death.fv', 'Hero_Hammer_Death_userkeys.fv', 'anim_hero_hammer_revive.fv', 'Hero_Hammer_StormGod.fv', 'anim_hero_hammer_big.fv',
            'anim_hero_hammer_judgment .fv', 'anim_hero_hammer_throw_v2.fv', 'Hero_Hammer_Left_Rf.fv', 'Hero_Hammer_Right_Rf.fv']],
 'Lyre': [R + '/Hero_Lyre/' + n for n in ['Hero_Lyre_Idle.fv', 'Hero_Lyre_HIt.fv', 'Hero_Lyre_Run.fv', 'Hero_Lyre_Stun.fv', 'Hero_Lyre_Revive.fv', 'Hero_Lyre_Death.fv']],
 'Stick': [R + '/Hero_Stick/Anim/' + n for n in ['anim_hero_stick_idle.fv', 'anim_hero_stick_hit.fv', 'anim_hero_stick_run.fv', 'anim_hero_stick_stun.fv', 'anim_hero_stick_death.fv',
            'anim_hero_stick_revive.fv', 'anim_hero_stick_smash_v1.fv', 'anim_hero_stick_spin_v1.fv', 'anim_hero_stick_spinning_sweep_left_v1.fv', 'anim_hero_stick_spinning_sweep_right.fv']],
 'Book': [R + '/Hero_Book/Anim/' + n for n in ['anim_hero_book_idle_v2.fv', 'anim_hero_book_run_V2.fv', 'anim_hero_book_run.fv', 'anim_hero_book_hit.fv', 'anim_hero_book_dead.fv', 'anim_hero_book_stun.fv',
            'anim_hero_book_attack_V2.fv', 'anim_hero_book_revive.fv', 'anim_hero_book_revive_v2.fv', 'anim_hero_book_skillfv_V2.fv', 'anim_hero_book_ultimate_v5.fv']],
}
JOBS = [(h, s, '%s/%s/%s' % (OUT, h, os.path.basename(s).replace(' ', ''))) for h, l in LIST.items() for s in l]


def log(msg):
    os.makedirs(OUT + '/_log', exist_ok=True)
    line = time.strftime('%H:%M:%S ') + msg
    print(line, flush=True)
    open(OUT + '/_progress.txt', 'a').write(line + '\n')


def job(args):
    port, (h, src, out), extra = args
    name = os.path.basename(out)
    t = time.time()
    r = subprocess.run([PY, '-I', HERE + '/cloth_job.py', str(port), src, out] + extra, capture_output=True, text=True)
    open('%s/_log/%s.%s.log' % (OUT, name, 'copy' if '--only-prepare' in extra else 'cloth'), 'w').write(r.stdout + r.stderr)
    ok = 'LOI' not in r.stdout and 'Traceback' not in r.stdout and os.path.exists(out)
    msg = [l for l in r.stdout.splitlines() if l.startswith(('LOI', 'XONG'))]
    log('%s %s %s %.0fs %s' % ('OK ' if ok else 'LỖI', h, name, time.time() - t, (msg[-1][:300] if msg else (r.stdout.strip().splitlines() or [''])[-1][:200])))
    return ok


def main():
    a = sys.argv[1:]
    phase = a[0]; opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
    ons = [x for x in opt('--only', '').split(',') if x]
    jobs = [j for j in JOBS if not ons or any(x in j[2] for x in ons)]
    if phase == 'copy':
        par = opt('--par', 3)
        log('COPY %d file, %d cửa sổ một lúc, tắt Frolvy ngay khi lưu xong' % (len(jobs), par))
        with ThreadPoolExecutor(par) as ex:
            res = list(ex.map(job, [(9901 + i % par, j, ['--only-prepare']) for i, j in enumerate(jobs)]))
        log('COPY xong: %d OK, %d lỗi' % (sum(res), len(res) - sum(res)))
    else:
        B = opt('--batch', 5)
        jobs = [j for j in jobs if os.path.exists(j[2])]
        log('VẢI %d file, lô %d' % (len(jobs), B))
        for b in range(0, len(jobs), B):
            lot = jobs[b:b + B]
            log('--- lô %d: %s' % (b // B + 1, ', '.join(os.path.basename(j[2]) for j in lot)))
            with ThreadPoolExecutor(B) as ex:
                list(ex.map(job, [(9911 + i, j, ['--redo']) for i, j in enumerate(lot)]))
        log('VẢI xong tất cả')


main()
