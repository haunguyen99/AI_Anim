"""Một lệnh cho một file anim: mở cửa sổ Frolvy riêng -> nối rig V2 mới, bỏ key vải, lưu bản mới -> mô phỏng physics vải -> lưu -> đóng cửa sổ.
File gốc KHÔNG bị đụng. Kết quả: <OUT> (.fv) + <OUT>.cloth.json (số đo).

    ~/.venvs/ai_anim/bin/python -I tools/cloth/cloth_job.py <cổng> "<SRC .fv>" "<OUT .fv>" [--kind loop|oneshot|auto] [--floor 20]
              [--over '{"ScarfA":{"maxang":4}}'] [--radius '{"char_main_t2_hood":5}'] [--keep-open] [--preset soft|medium] [--only-prepare] [--redo]
--redo: OUT đã có -> mở OUT (chỉ chạy lại phần vải, không nối rig lại).   Cổng: chỉ dùng cổng được giao.
"""
import json, os, subprocess, sys, re, time
HERE = os.path.dirname(os.path.abspath(__file__))
PY = os.path.expanduser('~/.venvs/ai_anim/bin/python')


def main(a):
    pos = [x for x in a if not x.startswith('--')]
    port, src, out = pos[0], pos[1], pos[2]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    kind = opt('--kind', 'auto'); floor = opt('--floor')
    if floor is None and re.search(r'death|dead|revive|down', os.path.basename(src), re.I) and kind != 'loop': floor = '20'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    redo = '--redo' in a and os.path.exists(out)
    if os.path.exists(out) and not redo and os.path.abspath(out).startswith(os.path.join(os.path.dirname(HERE), 'work', 'rpg2_hero', 'cloth_')): os.remove(out)   # save_scene không ghi đè; chỉ xoá bản do mình tạo
    openf = out if redo else src
    if port == '9877': print('KHÔNG dùng cổng 9877 (cửa sổ của bố)'); return 2
    subprocess.call([os.path.join(HERE, 'cloth_launch.sh'), 'kill', port], stderr=subprocess.DEVNULL)
    import time; time.sleep(2)
    r = subprocess.run([os.path.join(HERE, 'cloth_launch.sh'), port, openf], capture_output=True, text=True)
    print(r.stdout.strip())
    if 'sẵn sàng' not in r.stdout: print(r.stdout, r.stderr); return 2
    if subprocess.run('ss -ltn | grep -q "127.0.0.1:%s "' % port, shell=True).returncode: print('cổng %s không nghe, dừng' % port); return 2
    open('/tmp/cloth_ping.py', 'w').write('print("PING")')
    for _ in range(60):      # file nặng: chờ scene nạp xong (script chạy được) rồi mới làm
        rp = subprocess.run([PY, '-I', os.path.join(HERE, 'frolvy_port.py'), port, '/tmp/cloth_ping.py', '--timeout', '30'], capture_output=True, text=True)
        if 'PING' in rp.stdout: break
        time.sleep(3)
    code = f'''
import json, traceback
exec(open({HERE + '/cloth_batch.py'!r}).read(), globals())
OUT = {out!r}
try:
    {'ns = [r for r in api.list_references() if r in RIG_NS][0]' if redo else 'ns = prepare(api, OUT)'}
    {'rep = dict(prepared=True)' if '--only-prepare' in a else f"rep = run_cloth(api, ns, kind={kind!r}, floor={(float(floor) if floor else None)!r}, over={json.loads(opt('--over','null'))!r}, radius={json.loads(opt('--radius','null'))!r}, quick={'--quick' in a}, preset={opt('--preset')!r})"}
    rep['ns'] = ns
    print('save', api.save_scene(OUT))
    print('REPORT=' + json.dumps(rep, ensure_ascii=False, default=str))
except Exception:
    print('LOI', traceback.format_exc())
'''
    tmp = '/tmp/cloth_job_%s.py' % port
    open(tmp, 'w').write(code)
    r = subprocess.run([PY, '-I', os.path.join(HERE, 'frolvy_port.py'), port, tmp, '--timeout', '3000'], capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if l.strip()]
    for l in lines:
        if l.startswith('REPORT='): open(out + '.cloth.json', 'w').write(json.dumps(json.loads(l[7:]), ensure_ascii=False, indent=1))
    keep = [l for l in lines if l.startswith(('clip', 'nối rig', 'đã xoá', 'lưu', 'save', 'LOI', 'XONG', 'xuyên', 'ScarfA', 'ScarfB', 'Skirt', 'chưa hội tụ', 'khăn', 'CTL_', 'control vải', 'measure_real', 'bộ ', 'resolve')) or 'Traceback' in l or 'Error' in l]
    print('\n'.join(keep[-30:]) or '\n'.join(lines[-20:]))
    if '--keep-open' not in a:
        subprocess.call([os.path.join(HERE, 'cloth_launch.sh'), 'kill', port], stderr=subprocess.DEVNULL)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
