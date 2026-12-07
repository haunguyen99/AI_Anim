"""Service canh Horus Chat: cứ POLL_SECONDS (mặc định 30) giây kiểm tra Owner có tin mới không,
có thì gọi Claude headless (claude -p) xử lý rồi báo lại Owner qua Horus Chat.

  python3 service.py                 # chạy liên tục
  python3 service.py --once          # kiểm tra đúng một lượt rồi thoát
  python3 service.py --dry-run       # không gửi chat, không đụng WorkAI (Claude vẫn chạy)
  python3 service.py --simulate "làm brief idle cho con mèo"   # chạy cả quy trình với một tin giả, không cần mạng
"""
import argparse, json, os, shutil, subprocess, sys, time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from lib.common import ApiError, load_env
from lib.horuschat import HorusChat, message_of

STATE = ROOT / "state" / "cursor.json"
LOG = ROOT / "logs" / "service.log"
PY = "python3" if shutil.which("python3") else "python"


def log(msg):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S} {msg}"
    print(line, flush=True)
    LOG.parent.mkdir(exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def build_prompt(msg, cfg):
    return f"""Có tin mới từ Owner trên Horus Chat. Làm theo CLAUDE.md và các skill trong .claude/skills.

Lệnh Python dùng: `{PY}` (ví dụ `{PY} tools/workai_cli.py ...`).
Phòng: {msg['room_id']}
Mã tin: {msg['event_id']}
Giờ nhận: {datetime.now():%Y-%m-%d %H:%M}

<tin_cua_owner>
{msg['text']}
</tin_cua_owner>

Câu trả lời cuối cùng của bạn (in ra màn hình) chính là tin báo cho Owner; service sẽ gửi nó qua Horus Chat. Viết tiếng Việt, ngắn gọn."""


def run_claude(prompt, cfg):
    cmd = [cfg.get("CLAUDE_BIN") or "claude", "-p", "--output-format", "text",
           "--permission-mode", "acceptEdits", "--max-turns", "40",
           "--allowedTools", f"Bash({PY} tools/*)", "Read", "Write", "Edit", "Glob", "Grep"]
    env = dict(os.environ)
    if cfg.get("DRY_RUN") == "1":
        env["DRY_RUN"] = "1"
    t0 = time.time()
    try:
        p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, encoding="utf-8",
                           cwd=ROOT, env=env, timeout=int(cfg.get("CLAUDE_TIMEOUT") or 1200))
    except subprocess.TimeoutExpired:
        return None, "Claude chạy quá thời gian cho phép"
    except FileNotFoundError:
        return None, f"Không tìm thấy lệnh '{cmd[0]}' (cài Claude Code hoặc đặt CLAUDE_BIN trong .env)"
    log(f"Claude xong sau {time.time() - t0:.0f}s, mã thoát {p.returncode}")
    if p.returncode != 0 or not p.stdout.strip():
        return None, (p.stderr.strip() or "Claude không trả kết quả")[-300:]
    return p.stdout.strip(), None


def handle(msg, cfg, hc, dry):
    log(f"Tin từ Owner: {msg['text'][:80]!r}")
    out, err = run_claude(build_prompt(msg, cfg), cfg)
    reply = out if out else f"Em chưa xử lý được tin này: {err}"
    prefix = cfg.get("REPLY_PREFIX", "🤖 AI:")
    if not reply.startswith(prefix):
        reply = f"{prefix} {reply}"
    if dry or hc is None:
        log("(không gửi) Báo cáo:\n" + reply)
        return
    try:
        hc.send(msg["room_id"], reply, msg.get("thread"))
        log("Đã báo cáo cho Owner")
    except ApiError as e:
        log(f"Gửi báo cáo lỗi: {e}")


def poll_once(hc, cfg, state, dry):
    events, cursor = hc.events(state["cursor"])
    owner, room, prefix = cfg.get("OWNER_USER_ID", ""), cfg.get("WATCH_ROOM", ""), cfg.get("REPLY_PREFIX", "🤖 AI:")
    todo = []
    for ev in events:
        m = message_of(ev)
        if not m or m["sender"] != owner or m["text"].startswith(prefix):
            continue
        if room and m["room_id"] != room:
            continue
        if m["event_id"] in state["seen"]:
            continue
        todo.append(m)
    state["cursor"] = cursor
    save_state(state)  # lưu mốc trước khi xử lý: lỗi giữa chừng không làm xử lý lại tin cũ
    for m in todo:
        state["seen"] = (state["seen"] + [m["event_id"]])[-200:]
        save_state(state)
        handle(m, cfg, hc, dry)


def save_state(st):
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(st), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--simulate")
    a = ap.parse_args()
    cfg = load_env()
    if a.dry_run or a.simulate:
        cfg["DRY_RUN"] = "1"
    if a.simulate:
        handle({"room_id": "!simulate:local", "event_id": "$sim", "text": a.simulate}, cfg, None, True)
        return
    hc = HorusChat(cfg)
    me = hc.me()
    log(f"Chạy với tài khoản {me.get('display_name')} ({me.get('user_id')}); Owner {cfg.get('OWNER_USER_ID')}")
    try:
        state = json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        state = {}
    state.setdefault("seen", [])
    if not state.get("cursor"):
        state["cursor"] = hc.now_cursor()  # lần đầu: chỉ nhận tin từ bây giờ
        save_state(state)
        log("Đặt mốc từ bây giờ")
    every = int(cfg.get("POLL_SECONDS") or 30)
    while True:
        try:
            poll_once(hc, cfg, state, a.dry_run)
        except ApiError as e:
            if e.status in (401, 403):
                sys.exit(f"Key Horus Chat bị từ chối: {e}")
            log(f"Lỗi khi canh: {e}")
            if e.status == 429:
                time.sleep(max(e.retry_after, 5))
        if a.once:
            return
        time.sleep(every)


if __name__ == "__main__":
    main()
