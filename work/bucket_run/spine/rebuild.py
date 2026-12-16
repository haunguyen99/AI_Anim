"""Dựng lại cả 3 xô từ đầu: tách layer -> rig -> rig_demo -> run. (Xoá mọi anim cũ trong file, chỉ dùng khi chưa ai sửa tay.)  ~/venvs/anim/bin/python -I rebuild.py [Blue Purple Yellow]"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PY = sys.executable; env = dict(os.environ, REBUILD="1")
for n in (sys.argv[1:] or ["Blue", "Purple", "Yellow"]):
    d = os.path.join(HERE, n)
    split = "split_yellow.py" if n == "Yellow" else "split.py"
    for step in ([PY, "-I", os.path.join(d, split)], [PY, "-I", os.path.join(d, "build_rig.py")],
                 [PY, "-I", os.path.join(ROOT, "tools", "spine", "rig_demo.py"), os.path.join(d, n + ".json"), "--seg", "10", "--amp", "16"],
                 [PY, "-I", os.path.join(HERE, "_core", "run_cycle.py"), n]):
        r = subprocess.run(step, env=env, capture_output=True, text=True, cwd=d)
        if r.returncode: print(n, "LỖI", step[2:], r.stderr[-400:]); break
    else: print(n, "xong")
