"""Phiên con chạy bằng Claude Code nền (`claude --bg`), cùng cách gọi với tools/paseo_cmd.py nhưng không cần Paseo (2026-12-22).

  python -I tools/claude_cmd.py run <tên-ngắn-không-dấu> @<file brief>     # tạo phiên, in id
  python -I tools/claude_cmd.py run <tên-ngắn-không-dấu> "<brief ngắn>"
  python -I tools/claude_cmd.py ls [lọc]                      # phiên đã tạo + trạng thái (chạy / rảnh / chờ trả lời / ngủ / kẹt / dừng) + số tin đang chờ
  python -I tools/claude_cmd.py logs <tên|id> [--tail 30]
  python -I tools/claude_cmd.py send <tên|id> "<tin>"         # phiên rảnh, chờ trả lời, ngủ: chuyển ngay; đang chạy: vào hộp thư, phiên tự đọc bằng `inbox`
  python -I tools/claude_cmd.py inbox <tên>                   # (phiên con gọi) lấy tin đang chờ
  python -I tools/claude_cmd.py flush                         # chuyển tin còn chờ vào các phiên đã rảnh (lễ tân gọi mỗi vòng)
  python -I tools/claude_cmd.py stop <tên|id>                 # tắt: tin mới nằm chờ trong hộp thư, không tự đánh thức phiên
  python -I tools/claude_cmd.py resume <tên|id>               # bật lại phiên đã tắt / bị ngắt, làm tiếp từ chỗ dở
  python -I tools/claude_cmd.py attach <tên|id>               # mở phiên trong terminal này để gõ trực tiếp

Trạng thái: "kẹt" = có hộp thoại (duyệt quyền...) đang mở, chỉ người dùng bấm được, tin giữ trong hộp thư. "chờ trả lời" = đã xong lượt, câu cuối
là câu hỏi. "ngủ" = tiến trình đã tắt, hội thoại còn. Với `send` / `flush` / nơi gọi status(), hai loại sau đều là "rảnh" (2026-12-24).
Người dùng nói chuyện trực tiếp với một phiên: gõ `claude_cmd.py attach <tên>` trong terminal, hoặc nút Mở trong app AI Animation (Ctrl+Z để thoát ra, phiên vẫn chạy).
Brief + sổ phiên: work/_subsessions/claude/ (riêng từng máy, không lên git). Chế độ quyền: auto (đổi bằng biến CLAUDE_MODE).
Phiên nền không nạp MCP (hộp thoại duyệt MCP làm kẹt phiên): Frolvy gọi qua tools/frolvy/frolvy_call.py / tools/frolvy/frolvy_port.py.
"""
import contextlib, json, os, re, shutil, subprocess, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from paseo_cmd import RULES  # noqa: E402  (cùng một bộ luật phiên con)

CLAUDE = shutil.which("claude") or os.path.expanduser("~/.local/bin/claude")
DIR = os.path.join(ROOT, "work", "_subsessions", "claude")
REG = os.path.join(DIR, "registry.json")
LOCK = os.path.join(DIR, "registry.lock")
MODE = os.environ.get("CLAUDE_MODE", "auto")
FLAGS = ["--strict-mcp-config", "--permission-mode", MODE, "--settings", '{"worktree":{"bgIsolation":"none"}}']
MAIL = """- Tin mới cho phiên này (phản hồi của người order, góp ý của Hậu) nằm trong hộp thư. Sau mỗi bước, và ngay trước khi kết thúc lượt, chạy `.venv/Scripts/python.exe -I tools/claude_cmd.py inbox {name}` rồi xử lý tin nhận được.
"""


def detached(name):
    """Linux: chạy trong nhóm tiến trình riêng của systemd. Không có nó, app đã mở phiên hiện tại (T3 Code...) đóng phiên là tắt luôn
    mọi thứ bật từ đó, kể cả lễ tân (gặp 2026-12-22)."""
    if os.name == "nt" or not shutil.which("systemd-run"):
        return []
    return ["systemd-run", "--user", "--scope", "--quiet", "--collect", "--slice=app-ai_animation.slice",
            f"--unit=ai-animation-{name}-{int(time.time() * 1000)}"]


def call(args, timeout=120):
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE_CODE_") and k != "CLAUDECODE"}
    p = subprocess.run((detached("claude") if "--bg" in args else []) + [CLAUDE] + args, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       cwd=ROOT, stdin=subprocess.DEVNULL, timeout=timeout, env=env)
    return p.returncode, p.stdout or "", p.stderr or ""


@contextlib.contextmanager
def registry():
    """Đọc sổ, khoá để hai lệnh cùng lúc không đè nhau, ghi lại khi xong."""
    os.makedirs(DIR, exist_ok=True)
    t0 = time.time()
    while True:
        try:
            os.close(os.open(LOCK, os.O_CREAT | os.O_EXCL))
            break
        except FileExistsError:
            try:
                if time.time() - os.path.getmtime(LOCK) > 180:  # lệnh trước chết giữa chừng
                    os.remove(LOCK)
                    continue
            except OSError:
                continue
            if time.time() - t0 > 200:
                sys.exit("Sổ phiên đang bị khoá, thử lại sau.")
            time.sleep(0.2)
    try:
        r = load()
        yield r
        tmp = REG + ".tmp"
        with open(tmp, "w", encoding="utf8") as f:
            json.dump(r, f, ensure_ascii=False, indent=1)
        os.replace(tmp, REG)
    finally:
        with contextlib.suppress(OSError):
            os.remove(LOCK)


def load():
    try:
        with open(REG, encoding="utf8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def agents():
    """{sessionId: thông tin} của mọi phiên claude trên máy; None nếu không đọc được."""
    _, o, _ = call(["agents", "--json", "--all"])
    try:
        return {a["sessionId"]: a for a in json.loads(o)}
    except (ValueError, KeyError, TypeError):
        return None


def entry(v, ag):
    return next((x for k, x in (ag or {}).items() if k.startswith(v["cid"][:8])), None)


def status(v, ag):
    """chạy / rảnh (xong lượt, kể cả đang chờ trả lời hoặc đã ngủ) / kẹt (hộp thoại duyệt quyền đang mở) / dừng"""
    if ag is None:
        return "không rõ"
    a = entry(v, ag)
    if a is None or v.get("stopped"):
        return "dừng"
    st = a.get("state") or a.get("status")
    if st == "blocked":
        # Claude ghi "blocked" cho cả ba trường hợp (đo trên 2.1.358): hộp thoại đang mở = status "waiting" + waitingFor;
        # xong lượt bằng một câu hỏi = status "idle"; đã bị cho ngủ = không có pid. Không chắc thì coi là kẹt.
        return "rảnh" if a.get("status") == "idle" or not (a.get("pid") or a.get("status")) else "kẹt"
    if st in ("idle", "done", "exited", "stopped", "failed", "completed"):
        return "rảnh"
    return "chạy"


def label(v, ag):
    """Như status() nhưng nói rõ hơn cho người đọc (chỉ dùng để in ra ở `ls`)."""
    s, a = status(v, ag), entry(v, ag) or {}
    if s == "rảnh" and not a.get("pid"):
        return "ngủ"
    if s == "rảnh" and a.get("state") == "blocked":
        return "chờ trả lời"
    return s


def find(r, key):
    if key in r:
        return key
    m = [n for n, v in r.items() if len(key) >= 7 and v["cid"].startswith(key)]
    if len(m) != 1:
        sys.exit(f"Không thấy phiên '{key}' trên máy này. Xem: claude_cmd.py ls")
    return m[0]


def bg_id(o, e):
    m = re.search(r"backgrounded\W+([0-9a-f]{8})", re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", o + e))
    if not m:
        return None
    return next((k for k in agents() or {} if k.startswith(m.group(1))), m.group(1))


def deliver(n, v, msgs):
    """Chuyển tin vào phiên đang rảnh / đã dừng. Claude có thể mở bản sao id mới: theo bản sao, dừng bản cũ."""
    old = v["cid"]
    rc, o, e = call(["--resume", old, "--bg", "\n\n".join(msgs), "--name", n] + FLAGS)
    new = bg_id(o, e)
    if not new:
        return False, (o + e).strip()[:400]
    if new[:8] != old[:8]:
        v["cid"] = new
        call(["stop", old[:8]])
    v.pop("stopped", None)
    return True, new[:8]


def cmd_run(a):
    if len(a) < 2:
        sys.exit('run <tên> @file | "brief"')
    name = re.sub(r"[^a-z0-9-]+", "-", a[0].lower()).strip("-") or "viec"
    if a[1].startswith("@"):
        with open(a[1][1:], encoding="utf-8") as f:
            body = f.read()
    else:
        body = a[1]
    with registry() as r:
        if name in r:
            ag = agents()
            if ag is None:
                sys.exit("Không đọc được danh sách phiên Claude nên chưa tạo (tránh mở trùng).")
            if status(r[name], ag) != "dừng":
                sys.exit(f"Phiên '{name}' đã có (id {r[name]['cid'][:8]}): dùng `send`, hoặc `stop` trước khi tạo lại.")
        path = os.path.join(DIR, name + ".md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(body.rstrip() + RULES + MAIL.format(name=name))
        rel = os.path.relpath(path, ROOT).replace("\\", "/")
        prompt = (f"Bạn là phiên con {name}, làm việc ở {ROOT}. Đọc file {rel} rồi làm đúng theo đó, "
                  "kể cả mục LUẬT PHIÊN CON ở cuối. Bắt đầu ngay.")
        rc, o, e = call(["--bg", "--name", name, prompt] + FLAGS)
        cid = bg_id(o, e)
        if not cid:
            sys.exit("Claude không mở được phiên nền: " + (o + e).strip()[:600])
        r[name] = {"cid": cid, "started": time.strftime("%Y-%m-%d %H:%M"), "queue": []}
    print(f"Đã tạo phiên '{name}' id {cid[:8]} (brief: {rel})")


def cmd_ls(a):
    f = (a[0] if a else "").lower()
    r, ag = load(), agents()
    for n, v in r.items():
        if f in n:
            print(f"{v['cid'][:8]}  {label(v, ag):11} {n}  (tạo {v['started']}, tin chờ: {len(v.get('queue', []))})")


def cmd_logs(a):
    tail = 30
    if "--tail" in a:
        i = a.index("--tail")
        tail = int(a[i + 1])
        del a[i:i + 2]
    r = load()
    _, o, e = call(["logs", r[find(r, a[0])]["cid"][:8]])
    txt = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", o + e)
    print("\n".join([x.rstrip() for x in txt.splitlines() if x.strip()][-tail:]))


def cmd_send(a):
    if len(a) < 2:
        sys.exit('send <tên|id> "<tin>"')
    with registry() as r:
        n = find(r, a[0])
        v = r[n]
        v.setdefault("queue", []).append(" ".join(a[1:]))
        s = status(v, agents())
        if v.get("stopped"):
            print(f"Phiên '{n}' đang tắt (người dùng tắt): tin giữ trong hộp thư tới khi phiên được bật lại.")
        elif s in ("rảnh", "dừng"):
            ok, info = deliver(n, v, v["queue"])
            if ok:
                v["queue"] = []
                print(f"Đã chuyển vào phiên '{n}' (id {info}).")
            else:
                print(f"Chưa chuyển được, tin giữ trong hộp thư: {info}")
        elif s == "kẹt":
            print(f"Phiên '{n}' đang kẹt chờ duyệt quyền: tin giữ trong hộp thư. Cần người dùng mở `claude attach {n}`.")
        else:
            print(f"Phiên '{n}' đang chạy: tin đã vào hộp thư, phiên đọc sau bước hiện tại.")


def cmd_inbox(a):
    with registry() as r:
        v = r[find(r, a[0])]
        q, v["queue"] = v.get("queue", []), []
    print("\n\n".join(q) if q else "(không có tin mới)")


def cmd_flush(a):
    if not any(v.get("queue") for v in load().values()):
        return
    with registry() as r:
        ag = agents()
        for n, v in r.items():
            if v.get("stopped"):
                continue
            if v.get("queue") and status(v, ag) in ("rảnh", "dừng"):
                ok, info = deliver(n, v, v["queue"])
                if ok:
                    v["queue"] = []
                print(f"{n}: " + ("đã chuyển tin chờ" if ok else "chưa chuyển được: " + info))
            elif v.get("queue") and status(v, ag) == "kẹt":
                print(f"{n}: kẹt chờ duyệt quyền, cần người dùng mở `claude attach {n}`")


def cmd_stop(a):
    with registry() as r:
        n = find(r, a[0])
        call(["stop", r[n]["cid"][:8]])
        r[n]["stopped"] = True
    print(f"Đã dừng '{n}' (hội thoại vẫn giữ).")


def cmd_resume(a):
    with registry() as r:
        n = find(r, a[0])
        v = r[n]
        ag = agents()
        if ag is None:
            sys.exit("Không đọc được danh sách phiên Claude, thử lại sau.")
        if status(v, ag) in ("chạy", "kẹt"):
            print(f"Phiên '{n}' đang chạy sẵn.")
            return
        ok, info = deliver(n, v, ["Phiên vừa được người dùng bật lại. Xem lại việc đang dở và làm tiếp từ chỗ đó."] + v.get("queue", []))
        if not ok:
            sys.exit(f"Chưa bật lại được '{n}': {info}")
        v["queue"] = []
    print(f"Đã bật lại '{n}' (id {info}).")


def cmd_attach(a):
    r = load()
    os.execv(CLAUDE, [CLAUDE, "attach", r[find(r, a[0])]["cid"][:8]])


CMDS = {"resume": cmd_resume, "attach": cmd_attach, "run": cmd_run, "ls": cmd_ls, "logs": cmd_logs, "send": cmd_send, "inbox": cmd_inbox, "flush": cmd_flush, "stop": cmd_stop}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2 or sys.argv[1] not in CMDS:
        sys.exit(__doc__)
    if sys.argv[1] in ("logs", "inbox", "stop", "resume", "attach") and len(sys.argv) < 3:
        sys.exit("Thiếu tên phiên.")
    CMDS[sys.argv[1]](sys.argv[2:])
