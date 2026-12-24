"""Bật / tắt AI Animation (nhân viên AI trên HorusChat) trên MÁY TRỰC, chạy bằng Claude, không cần Paseo (Hậu chốt 2026-12-22).

Luật: lễ tân chỉ chạy ở MỘT máy (máy trực, ghi ở work/jobs/may_truc.json, đi theo git). Làm anim thì nhiều máy cùng được,
mỗi máy một clip / nhân vật khác nhau.

  python -I tools/ai_animation.py status           # máy trực là máy nào, thiếu khoá gì, bộ canh + lễ tân đang chạy không
  python -I tools/ai_animation.py on [--take]      # bật bộ canh tin + lễ tân. Máy khác đang giữ quyền trực: từ chối; --take = chuyển
                                                   # sang máy này (chỉ dùng khi người dùng xác nhận máy cũ đã tắt)
  python -I tools/ai_animation.py off              # tắt lễ tân + bộ canh, nhả quyền trực
  python -I tools/ai_animation.py json             # trạng thái cho app (Quản lý + từng Agent)
  python -I tools/ai_animation.py agent-on|agent-off <tên>   # bật / tắt phiên làm của một việc

App bấm nút: tools/ai_animation_app.py. Nói chuyện trực tiếp với lễ tân: nút Mở trong app, hoặc `claude_cmd.py attach le-tan-horuschat`.
"""
import json, os, signal, socket, subprocess, sys, time

os.environ["AI_PROFILE"] = "ai"  # luôn là tài khoản AI Animation, trước khi nạp identity
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import claude_cmd as C  # noqa: E402
import identity  # noqa: E402
from workai_daemon import pid_alive  # noqa: E402

HOST = socket.gethostname()
DUTY = os.path.join(ROOT, "work", "jobs", "may_truc.json")
WATCH = os.path.join(ROOT, "work", "store", "_sys", "watch")
LOCK = identity.state_path(os.path.join(WATCH, "horuschat_daemon.lock"))
NAME = "le-tan-horuschat"
BRIEF = os.path.join(ROOT, "tools", "subsession", "briefs", "horuschat_intake.md")
KEYS = {"HorusChat": (os.path.join(ROOT, "tools", "horuschat_mcp", ".env.ai"), "HORUSCHAT_API_KEY"),
        "WorkAI": (os.path.join(ROOT, "tools", "workai", ".env.ai"), "WORKAI_TOKEN")}


def duty():
    try:
        with open(DUTY, encoding="utf8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def set_duty(host):
    with open(DUTY, "w", encoding="utf8") as f:
        json.dump({"may": host, "luc": time.strftime("%Y-%m-%d %H:%M")}, f, ensure_ascii=False, indent=1)


def missing():
    """Tên dịch vụ còn thiếu khoá (không in khoá)."""
    miss = []
    for name, (path, key) in KEYS.items():
        ok = False
        try:
            with open(path, encoding="utf8") as f:
                ok = any(x.strip().startswith(key + "=") and x.split("=", 1)[1].strip().strip("\"'") for x in f)
        except OSError:
            pass
        if not ok:
            miss.append(name)
    return miss


def daemon_pid():
    try:
        with open(LOCK) as f:
            pid = int(f.read().strip())
    except (OSError, ValueError):
        return None
    if not pid_alive(pid):
        return None
    if os.path.isdir("/proc"):  # sau khi khởi động lại máy, số pid cũ có thể là chương trình khác
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                if b"horuschat_daemon" not in f.read():
                    return None
        except OSError:
            return None
    return pid


def session_status():
    v = C.load().get(NAME)
    return C.status(v, C.agents()) if v else "chưa có"


def in_app():
    """Những phần còn dính vào app đang mở phiên (app đóng phiên là tắt theo)."""
    ag = C.agents() or {}
    v = C.load().get(NAME) or {}
    a = next((x for k, x in ag.items() if v and k.startswith(v["cid"][:8])), {})
    bad = []
    for name, pid in (("bộ canh", daemon_pid()), ("lễ tân", a.get("pid"))):
        try:
            with open(f"/proc/{pid}/cgroup") as f:
                if "ai_animation" not in f.read():
                    bad.append(name)
        except OSError:
            pass
    return bad


def cmd_status():
    d = duty()
    print("Máy này  :", HOST)
    print("Máy trực :", (d.get("may") or "(chưa có)") + (f" từ {d['luc']}" if d.get("may") else ""))
    print("Khoá     :", "đủ" if not missing() else "thiếu " + ", ".join(missing()))
    print("Bộ canh  :", "đang chạy" if daemon_pid() else "tắt")
    print("Lễ tân   :", session_status())
    print("Trang xem:", "đang mở" if live_up(True) else "tắt (job_live.py up)")
    if os.path.isdir("/proc") and in_app():
        print("CẢNH BÁO : còn dính vào app đang mở phiên, app đóng là tắt theo:", ", ".join(in_app()))


def cmd_json():
    reg, ag = C.load(), C.agents()

    def state(v):
        s = C.status(v, ag)
        if s == "rảnh" and next((x for k, x in ag.items() if k.startswith(v["cid"][:8])), {}).get("state") == "failed":
            return "ngắt"
        return s
    try:
        with open(os.path.join(ROOT, "work", "jobs", "index.json"), encoding="utf8") as f:
            jobs = json.load(f)
    except (OSError, ValueError):
        jobs = {}
    m = reg.get(NAME)
    ms = state(m) if m else "dừng"
    if ms in ("chạy", "rảnh", "kẹt") and not daemon_pid():
        ms = "thiếu canh"
    rows = []
    for n, v in reg.items():
        j = jobs.get(n)
        if not j:  # Agent làm riêng một clip của việc (jobs.py split): tên + trạng thái theo việc mẹ
            up, clip = next(((c, k) for i, c in jobs.items() for k in c.get("clips", {}) if n == f"{i}-{k}"), ({}, ""))
            j = {"title": f"{clip} · {up['title']}", "status": up["status"]} if up else {}
        s = state(v)
        if n == NAME or (j.get("status") in ("dong", "huy") and s != "chạy"):  # việc đã đóng thì ẩn
            continue
        rows.append({"name": n, "id": v["cid"][:8], "title": j.get("title") or n, "state": s, "queue": len(v.get("queue", [])),
                     "progress": j.get("progress"), "pct": j.get("pct")})
    print(json.dumps({"host": HOST, "duty": duty().get("may"), "missing": missing(), "manager": ms,
                      "manager_id": m["cid"][:8] if m else None, "agents": rows}, ensure_ascii=False))


def live_up(only_check=False):
    """Trang xem trực tiếp (tools/job_live.py): lỗi gì cũng không chặn việc bật lễ tân."""
    try:
        import job_live
        if only_check:
            c = job_live.jload(job_live.CONF, {}) or {}
            socket.create_connection(("127.0.0.1", c.get("port", job_live.PORT)), timeout=.5).close()
            return True
        return job_live.up()
    except (OSError, SystemExit, ImportError):
        return False


def cmd_on(take):
    d = duty()
    if d.get("may") and d["may"] != HOST and not take:
        sys.exit(f"Máy trực đang là '{d['may']}' (từ {d.get('luc')}). Tắt ở máy đó trước (`off`), hoặc `on --take` khi chắc chắn nó đã tắt.")
    if missing():
        sys.exit("Chưa bật được, thiếu khoá của tài khoản AI Animation: " + ", ".join(missing()))
    set_duty(HOST)
    if not daemon_pid():
        kw = {"creationflags": 0x08000000} if os.name == "nt" else {"start_new_session": True}
        subprocess.Popen(C.detached("canh") + [sys.executable, "-I", os.path.join(ROOT, "tools", "horuschat_daemon.py"), "--profile", "ai"], cwd=ROOT,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **kw)
        time.sleep(5)
        if not daemon_pid():
            sys.exit("Bộ canh HorusChat không chạy được (thường do key bị từ chối): xem work/store/_sys/watch/horuschat_daemon_ai.log")
    if not live_up():
        print("CẢNH BÁO : trang xem trực tiếp cho người order không bật được (work/store/live/_server.log).")
    s = session_status()
    if s == "chạy":
        print("Lễ tân đang chạy sẵn.")
    elif s == "rảnh":
        C.cmd_send([NAME, "Phiên vừa được bật lại. Tiếp tục vai lễ tân: jobs.py ls, rồi vòng lặp như brief. Không trả lời lại tin cũ đã xử lý."])
    elif s in ("chưa có", "dừng"):
        C.cmd_run([NAME, "@" + BRIEF])
    else:
        sys.exit(f"Lễ tân đang ở trạng thái '{s}': mở nút Mở trong app (hoặc claude_cmd.py attach {NAME}) để xem.")
    cmd_status()


def cmd_off():
    if session_status() not in ("chưa có", "dừng"):
        C.cmd_stop([NAME])
    pid = daemon_pid()
    if pid:
        os.kill(pid, signal.SIGTERM)
    if duty().get("may") == HOST:
        set_duty(None)
    print("Đã tắt AI Animation trên máy này.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if a == ["status"]:
        cmd_status()
    elif a in (["on"], ["on", "--take"]):
        cmd_on("--take" in a)
    elif a == ["json"]:
        cmd_json()
    elif len(a) == 2 and a[0] == "agent-on":
        C.cmd_resume([a[1]])
    elif len(a) == 2 and a[0] == "agent-off":
        C.cmd_stop([a[1]])
    elif a == ["off"]:
        cmd_off()
    else:
        sys.exit(__doc__)
