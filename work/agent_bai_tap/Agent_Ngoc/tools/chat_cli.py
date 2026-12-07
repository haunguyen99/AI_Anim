"""Công cụ cho Claude (headless) đọc / gửi Horus Chat. Đặt DRY_RUN=1 để không gửi thật.

  python3 tools/chat_cli.py history <room_id> [--limit 15]     # đọc ngữ cảnh trước tin đang xử lý
  python3 tools/chat_cli.py send <room_id> --text "..." [--thread <event_id>]   # gửi thêm (báo cáo cuối do service gửi)
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib.common import ApiError, load_env
from lib.horuschat import HorusChat, message_of


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    h = sub.add_parser("history"); h.add_argument("room"); h.add_argument("--limit", type=int, default=15)
    s = sub.add_parser("send"); s.add_argument("room"); s.add_argument("--text", required=True); s.add_argument("--thread")
    a = ap.parse_args()
    cfg = load_env()
    try:
        if a.cmd == "send":
            text = a.text
            prefix = cfg.get("REPLY_PREFIX", "🤖 AI:")
            if not text.startswith(prefix):
                text = f"{prefix} {text}"
            if cfg.get("DRY_RUN") == "1":
                print(json.dumps({"dry_run": True, "send": text[:200]}, ensure_ascii=False)); return
            print(json.dumps(HorusChat(cfg).send(a.room, text, a.thread), ensure_ascii=False)[:200])
        else:
            r = HorusChat(cfg).history(a.room, a.limit)
            for ev in (r.get("events") or r.get("messages") or []):
                m = message_of(ev)
                if m:
                    print(json.dumps({"from": m["name"], "text": m["text"][:500]}, ensure_ascii=False))
    except ApiError as e:
        sys.exit(f"Lỗi Horus Chat: {e}")


if __name__ == "__main__":
    main()
