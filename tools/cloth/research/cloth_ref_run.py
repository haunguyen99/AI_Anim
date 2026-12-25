"""Thu dữ liệu vải của các file anim đã duyệt / đã xuất FBX trong thư mục Hero (chỉ ĐỌC, không lưu), ghi /tmp/cloth_ref/*.json rồi chép về work/rpg2_hero/cloth_ref/.
    ~/.venvs/ai_anim/bin/python -I tools/cloth/research/cloth_ref_run.py [--par 2] [--src orig|test]   (orig = file gốc trong Hero; test = bản đã làm trong work/rpg2_hero/cloth_test)
Cửa sổ Frolvy mở ở màn phải, đóng ngay khi xong."""
import os, subprocess, sys, time, shutil
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PY = os.path.expanduser('~/.venvs/ai_anim/bin/python')
sys.argv_ = sys.argv
R = '/home/tungtq/Projects/tvc_source/3D ANIM/RPG2/Hero'
def lists():
    d = {}
    src = open(HERE + '/cloth_test_run.py').read()
    ns = {'__file__': HERE + '/cloth_test_run.py'}
    exec(src.split('JOBS =')[0], ns)
    return ns['LIST']
LIST = lists()
mode = sys.argv[sys.argv.index('--src') + 1] if '--src' in sys.argv else 'orig'
par = int(sys.argv[sys.argv.index('--par') + 1]) if '--par' in sys.argv else 2
jobs = []
for h, l in LIST.items():
    for s in l:
        name = os.path.basename(s).replace(' ', '')
        f = s if mode == 'orig' else '%s/work/rpg2_hero/cloth_test/%s/%s' % (REPO, h, name)
        if os.path.exists(f): jobs.append((h, f, '%s__%s%s' % (h, name[:-3], '' if mode == 'orig' else '__sim')))
os.makedirs('/tmp/cloth_ref', exist_ok=True); os.makedirs(REPO + '/work/rpg2_hero/cloth_ref', exist_ok=True)

def one(a):
    i, (h, f, tag) = a
    port = 9931 + i % par
    out = '/tmp/cloth_ref/%s.json' % tag
    if os.path.exists(REPO + '/work/rpg2_hero/cloth_ref/%s.json' % tag): return tag, 'có sẵn'
    code = "exec(open(%r).read(), globals())\nimport traceback\ntry:\n    print('RES', dump(api, %r, %r))\nexcept Exception:\n    print('LOI', traceback.format_exc())\n" % (HERE + '/cloth_ref_dump.py', tag, out)
    open('/tmp/cloth_ref_%d.py' % port, 'w').write(code)
    subprocess.call([HERE + '/cloth_launch.sh', 'kill', str(port)], stderr=subprocess.DEVNULL); time.sleep(2)
    r = subprocess.run([HERE + '/cloth_launch.sh', str(port), f], capture_output=True, text=True)
    msg = 'không mở được'
    if 'sẵn sàng' in r.stdout:
        for _ in range(40):
            p = subprocess.run([PY, '-I', HERE + '/frolvy_port.py', str(port), '/tmp/cloth_ping.py', '--timeout', '30'], capture_output=True, text=True)
            if 'PING' in p.stdout: break
            time.sleep(3)
        p = subprocess.run([PY, '-I', HERE + '/frolvy_port.py', str(port), '/tmp/cloth_ref_%d.py' % port, '--timeout', '800'], capture_output=True, text=True)
        msg = ([l for l in p.stdout.splitlines() if l.startswith(('RES', 'LOI'))] or [p.stdout[-200:] + p.stderr[-200:]])[-1][:250]
        if os.path.exists(out): shutil.copy(out, REPO + '/work/rpg2_hero/cloth_ref/%s.json' % tag)
    subprocess.call([HERE + '/cloth_launch.sh', 'kill', str(port)], stderr=subprocess.DEVNULL)
    print(tag, msg, flush=True)
    return tag, msg

open('/tmp/cloth_ping.py', 'w').write('print("PING")')
with ThreadPoolExecutor(par) as ex: list(ex.map(one, enumerate(jobs)))
print('XONG', len(jobs))
