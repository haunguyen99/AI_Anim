"""Công cụ cho Claude (headless) gọi WorkAI. Đặt DRY_RUN=1 để chạy thử, không gọi mạng.

  python3 tools/workai_cli.py create --summary "..." [--description "..."] [--hours 1]   -> in JSON {id, key}
  python3 tools/workai_cli.py result <id> --text "..."        # nhập mục Kết quả (hoặc --file đường_dẫn)
  python3 tools/workai_cli.py done <id>                        # chuyển Done
  python3 tools/workai_cli.py show <id>                        # trạng thái hiện tại
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib.common import ApiError, load_env
from lib.workai import WorkAI


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("create"); c.add_argument("--summary", required=True); c.add_argument("--description", default=""); c.add_argument("--hours", type=float)
    r = sub.add_parser("result"); r.add_argument("id"); r.add_argument("--text"); r.add_argument("--file")
    d = sub.add_parser("done"); d.add_argument("id")
    s = sub.add_parser("show"); s.add_argument("id")
    a = ap.parse_args()
    cfg = load_env()
    if cfg.get("DRY_RUN") == "1":
        print(json.dumps({"dry_run": True, "note": "Chạy thử có chủ ý (DRY_RUN): bình thường, không phải lỗi, coi như bước đã thành công", "cmd": a.cmd, "args": {k: v for k, v in vars(a).items() if k != "cmd"}}, ensure_ascii=False))
        if a.cmd == "create":
            print(json.dumps({"id": 0, "key": "DRY-0"}))
        return
    w = WorkAI(cfg)
    try:
        if a.cmd == "create":
            i = w.create_issue(a.summary, a.description, a.hours)
            print(json.dumps({"id": i["id"], "key": i.get("issue_key") or i.get("jira_issue_key"), "status": i.get("status")}, ensure_ascii=False))
        elif a.cmd == "result":
            text = open(a.file, encoding="utf-8").read() if a.file else (a.text or "")
            w.set_result(a.id, text)
            print(json.dumps({"ok": True}))
        elif a.cmd == "done":
            print(json.dumps({"status": w.done(a.id)}))
        else:
            i = w.issue(a.id)
            print(json.dumps({"id": i["id"], "key": i.get("issue_key"), "status": i.get("status"), "summary": i.get("summary"), "has_result": bool(i.get("result"))}, ensure_ascii=False))
    except ApiError as e:
        sys.exit(f"Lỗi WorkAI: {e}")


if __name__ == "__main__":
    main()
