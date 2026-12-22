"""Sổ thẻ việc cho order nhận qua HorusChat (quy trình: docs/quy_trinh_nhan_viec_horuschat.md).

Mỗi order một thẻ trong work/jobs/index.json (+ nhật ký work/jobs/<id>.md). Trạng thái: nhan -> ke-hoach -> lam -> demo -> phan-hoi -> giao -> dong (huy).

  python -I tools/jobs.py new <id> --title "..." --from @user:host --room <phòng> --thread <event_id gốc> [--event <event_id tin order>] [--file tên] [--project <tên dự án WorkAI>] [--note "..."]
  python -I tools/jobs.py ls [--all]                  # việc đang mở (hoặc tất cả)
  python -I tools/jobs.py get <id>
  python -I tools/jobs.py find --thread <event_id>     # tìm việc theo thread / tin: in id + phiên làm
  python -I tools/jobs.py set <id> <trạng thái> [--session <id phiên>] [--note "..."]
  python -I tools/jobs.py log <id> "<ghi chú>"
  python -I tools/jobs.py progress <id> "<đang làm gì, xong gì, còn gì>" [--pct 0-100] [--eta "<dự kiến>"]   # cập nhật tiến độ (hiện ở ls, ghi vào nhật ký thẻ)
  python -I tools/jobs.py start <id>                   # dựng brief từ mẫu + tạo phiên làm (Claude nền; Paseo nếu tools/.runner ghi "paseo"), ghi phiên + máy vào thẻ
  python -I tools/jobs.py send <id> "<tin>"             # chuyển tin vào phiên làm của việc
  python -I tools/jobs.py logs <id> [--tail 30]          # nhật ký phiên làm của việc
  python -I tools/jobs.py access [--project <tên>]      # dự án WorkAI mà tài khoản AI đang thuộc (có --project: báo CÓ / CHƯA)
  python -I tools/jobs.py ask-add <id>                  # AI chưa thuộc dự án của order: nhắn người order / PM trong thread xin add (chỉ hỏi một lần)
  python -I tools/jobs.py say <id> --text "..." [--file <đường dẫn>] [--tag-hau] [--no-burn] [--sync]   # file video (mp4/mov/webm) tự được ghi số frame lên hình (tools/frame_burn.py) trước khi gửi; --no-burn để gửi nguyên bản   # --sync: tải video lên review SyncSketch của việc (mỗi việc một review, bản mới = phiên bản mới) và đưa link vào tin
  python -I tools/jobs.py notify-hau <id> --text "..."   # nhắn Hậu trong chat riêng khi cần duyệt / góp ý (bắt buộc ở mỗi cổng duyệt)
  python -I tools/jobs.py notes <id>                    # đọc ghi chú / bình luận trên SyncSketch của việc   # gửi vào ĐÚNG thread của order (tag người order; --tag-hau tag thêm Hậu)

`say` chỉ gửi được vào thread / phòng ghi trong thẻ (phiên làm việc không gửi lung tung được). Danh tính HorusChat theo tools/identity.py.
"""
import json, os, socket, subprocess, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import identity  # noqa: E402
JOBS = os.path.join(ROOT, "work", "jobs")
INDEX = os.path.join(JOBS, "index.json")
PY = os.path.join(ROOT, ".venv", "Scripts", "python.exe") if os.name == "nt" else sys.executable
STATUSES = ("nhan", "ke-hoach", "lam", "demo", "phan-hoi", "giao", "dong", "huy")
OPEN = ("nhan", "ke-hoach", "lam", "demo", "phan-hoi", "giao")
HAU = "@haunv:localhost"
HAU_DM = "!ix3d4pF50OCLntvV:localhost"  # chat riêng Hậu - AI


def runner():
    """Cách chạy phiên làm trên máy này: biến AI_RUNNER > file tools/.runner > claude."""
    v = os.environ.get("AI_RUNNER", "").strip()
    if not v:
        try:
            v = open(os.path.join(ROOT, "tools", ".runner"), encoding="utf8").read().strip()
        except OSError:
            pass
    v = (v or "claude").lower()
    if v not in ("claude", "paseo"):
        sys.exit(f"Cách chạy phiên không hợp lệ: {v} (claude | paseo)")
    return v


def session_cmd(run, args):
    p = subprocess.run([PY, "-I", os.path.join(ROOT, "tools", run + "_cmd.py")] + args,
                       capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
    return p.returncode, ((p.stdout or "") + (p.stderr or "")).strip()


def own_session(c, jid):
    """(cách chạy, khoá phiên) của việc; dừng nếu phiên nằm ở máy khác."""
    if not c.get("session"):
        sys.exit(f"Việc '{jid}' chưa có phiên làm: jobs.py start {jid}")
    if c.get("machine") != socket.gethostname():
        sys.exit(f"Phiên của việc '{jid}' nằm ở máy {c.get('machine') or 'cũ (không ghi tên)'}, không phải máy này.")
    run = c.get("runner") or "paseo"
    return run, (jid if run == "claude" else c["session"])


def load():
    try:
        return json.load(open(INDEX, encoding="utf8"))
    except (OSError, ValueError):
        return {}


def save(d):
    os.makedirs(JOBS, exist_ok=True)
    tmp = INDEX + ".tmp"
    json.dump(d, open(tmp, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    os.replace(tmp, INDEX)


def opt(a, name, default=None):
    if name in a:
        i = a.index(name)
        v = a[i + 1] if i + 1 < len(a) else default
        del a[i:i + 2]
        return v
    return default


def log(jid, text):
    os.makedirs(JOBS, exist_ok=True)
    with open(os.path.join(JOBS, jid + ".md"), "a", encoding="utf8") as f:
        f.write(f"- {time.strftime('%Y-%m-%d %H:%M')} {text}\n")


def need(d, jid):
    if jid not in d:
        sys.exit(f"Không có việc '{jid}'. Dùng: jobs.py ls --all")
    return d[jid]


def out(o):
    print(json.dumps(o, ensure_ascii=False))


def wa_projects():
    """Dự án WorkAI mà tài khoản đang dùng (theo tools/identity.py) thấy được: [{id, name}]."""
    p = subprocess.run([PY, "-I", os.path.join(ROOT, "tools", "workai", "workai.py"), "get", "api/projects?per_page=100"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
    txt = p.stdout or ""
    try:
        o = json.loads(txt[txt.index("{"):])
    except (ValueError, json.JSONDecodeError):
        return None
    rows = o.get("data") or []
    return [{"id": r.get("id"), "name": r.get("name") or r.get("title")} for r in rows if isinstance(r, dict)]


def has_project(rows, name):
    n = (name or "").strip().lower()
    return bool(n) and any(n in (r.get("name") or "").lower() or n == str(r.get("id")) for r in rows or [])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    cmd, a = a[0], a[1:]
    d = load()
    if cmd == "new":
        if not a:
            sys.exit("new <id> ...")
        jid = a.pop(0)
        if jid in d:
            sys.exit(f"Việc '{jid}' đã có (không tạo trùng): trạng thái {d[jid]['status']}, phiên {d[jid].get('session')}")
        card = {"id": jid, "title": opt(a, "--title", jid), "from": opt(a, "--from"), "room": opt(a, "--room"),
                "thread": opt(a, "--thread"), "event": opt(a, "--event"), "file": opt(a, "--file"),
                "project": opt(a, "--project"), "status": "nhan", "session": None,
                "created": time.strftime("%Y-%m-%d %H:%M"), "workai_issue": None, "workai_asked": None}
        if not (card["from"] and card["room"] and card["thread"]):
            sys.exit("Cần --from --room --thread")
        d[jid] = card
        save(d)
        log(jid, f"Nhận việc từ {card['from']}: {card['title']}" + (f" ({opt(a, '--note')})" if "--note" in a else ""))
        out(card)
    elif cmd == "ls":
        for jid, c in d.items():
            if "--all" in a or c["status"] in OPEN:
                out({k: c.get(k) for k in ("id", "status", "title", "from", "session", "machine", "progress", "pct", "eta", "progress_at")})
    elif cmd == "get":
        out(need(d, a[0]))
    elif cmd == "find":
        t = opt(a, "--thread")
        for jid, c in d.items():
            if t and t in (c.get("thread"), c.get("event")) and c["status"] in OPEN + ("dong",):
                out({"id": jid, "status": c["status"], "session": c.get("session"), "from": c["from"]})
                return
        print("(không có việc khớp)")
    elif cmd == "set":
        jid, st = a[0], a[1]
        a = a[2:]
        c = need(d, jid)
        if st not in STATUSES:
            sys.exit(f"Trạng thái hợp lệ: {STATUSES}")
        c["status"] = st
        s = opt(a, "--session")
        if s:
            c["session"] = s
        save(d)
        log(jid, f"Trạng thái -> {st}" + (f": {opt(a, '--note')}" if "--note" in a else ""))
        out(c)
    elif cmd == "progress":
        jid = a.pop(0)
        c = need(d, jid)
        pct, eta = opt(a, "--pct"), opt(a, "--eta")
        text = " ".join(a).strip()
        if not text:
            sys.exit("progress <id> \"<nội dung>\" [--pct N] [--eta ...]")
        c["progress"], c["progress_at"] = text, time.strftime("%Y-%m-%d %H:%M")
        if pct is not None:
            c["pct"] = int(pct)
        if eta:
            c["eta"] = eta
        save(d)
        log(jid, "Tiến độ" + (f" {c['pct']}%" if pct is not None else "") + f": {text}" + (f" (dự kiến {eta})" if eta else ""))
        out({"id": jid, "progress": text, "pct": c.get("pct"), "eta": c.get("eta")})
    elif cmd == "log":
        need(d, a[0])
        log(a[0], " ".join(a[1:]))
    elif cmd == "start":
        jid = a[0]
        c = need(d, jid)
        if c.get("session") and c["status"] in OPEN and "--force" not in a:
            sys.exit(f"Việc '{jid}' đã có phiên {c['session']} ở máy {c.get('machine') or 'cũ (không ghi tên)'}. "
                     f"Mở lại ở máy này: jobs.py start {jid} --force (chỉ khi phiên cũ đã dừng).")
        tpl = open(os.path.join(ROOT, "tools", "subsession", "briefs", "job_template.md"), encoding="utf8").read()
        body = tpl
        for k, v in (("{ID}", jid), ("{TITLE}", c["title"]), ("{FROM}", c["from"] or ""), ("{ROOM}", c["room"] or ""),
                     ("{THREAD}", c["thread"] or ""), ("{EVENT}", c.get("event") or ""), ("{FILE}", c.get("file") or "(không có)")):
            body = body.replace(k, v)
        os.makedirs(JOBS, exist_ok=True)
        bp = os.path.join(JOBS, jid + ".brief.md")
        open(bp, "w", encoding="utf8").write(body)
        run = runner()
        rc, txt = session_cmd(run, ["run", jid, "@" + bp])
        print(txt)
        import re
        m = re.search(r"Đã tạo phiên .* id ([0-9a-f]{7,8})", txt)
        if rc == 0 and m:
            c["session"], c["runner"], c["machine"] = m.group(1), run, socket.gethostname()
            save(d)
            log(jid, f"Mở phiên {run} {m.group(1)} trên máy {c['machine']}")
        else:
            sys.exit(1)
    elif cmd in ("send", "logs"):
        if not a or (cmd == "send" and len(a) < 2):
            sys.exit('send <id> "<tin>"  |  logs <id> [--tail N]')
        jid = a.pop(0)
        run, key = own_session(need(d, jid), jid)
        rc, txt = session_cmd(run, [cmd, key] + ([" ".join(a)] if cmd == "send" else a))
        print(txt)
        if rc:
            sys.exit(rc)
        if cmd == "send":
            log(jid, "Chuyển vào phiên làm: " + " ".join(a)[:120])
    elif cmd == "access":
        proj = opt(a, "--project")
        rows = wa_projects()
        if rows is None:
            sys.exit("Không đọc được danh sách dự án WorkAI (kiểm token / danh tính).")
        if proj:
            print("CÓ" if has_project(rows, proj) else "CHƯA", "-", proj)
        out({"danh_tinh": identity.NAME, "so_du_an": len(rows), "du_an": rows[:30]})
    elif cmd == "ask-add":
        jid = a[0]
        c = need(d, jid)
        rows = wa_projects()
        if rows is None:
            sys.exit("Không đọc được danh sách dự án WorkAI.")
        proj = c.get("project")
        if proj and has_project(rows, proj):
            print("Đã có quyền trong dự án", proj)
            return
        if c.get("workai_asked"):
            print("Đã xin add lúc", c["workai_asked"], "- không hỏi lại")
            return
        where = f"dự án {proj}" if proj else "dự án của việc này"
        text = (f"Mình chưa thuộc {where} trên WorkAI nên chưa cập nhật tiến độ được. "
                f"Bạn hoặc PM của dự án add giúp tài khoản AI Animation (animationa@horusvn.com) vào dự án nhé, "
                f"và cho mình biết tên dự án nếu mình chưa ghi đúng.")
        args = [PY, "-I", os.path.join(ROOT, "tools", "horuschat_cli.py"), "say", "--room", c["room"], "--thread", c["thread"],
                "--mention", c["from"], "--text", text, "--why", f"việc {jid}: xin add vào dự án WorkAI"]
        p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
        print((p.stdout or "").strip() or (p.stderr or "").strip())
        if p.returncode == 0:
            c["workai_asked"] = time.strftime("%Y-%m-%d %H:%M")
            save(d)
            log(jid, "Đã xin PM add AI Animation vào dự án WorkAI")
        else:
            sys.exit(p.returncode)
    elif cmd == "notes":
        c = need(d, a[0])
        if not c.get("sync_item"):
            sys.exit("Việc này chưa tải lên SyncSketch (chưa có item).")
        p = subprocess.run([PY, "-I", os.path.join(ROOT, "tools", "syncsketch", "ss.py"), "notes", str(c["sync_item"])],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
        print((p.stdout or "").strip() or (p.stderr or "").strip() or "(chưa có ghi chú)")
    elif cmd == "say":
        jid = a.pop(0)
        c = need(d, jid)
        text, fp = opt(a, "--text", ""), opt(a, "--file")
        tag_hau = "--tag-hau" in a
        if fp and os.path.splitext(fp)[1].lower() in (".mp4", ".mov", ".webm", ".mkv", ".avi") and "--no-burn" not in a:
            send_dir = os.path.join(ROOT, "work", "_inbox", jid, "send")
            os.makedirs(send_dir, exist_ok=True)
            burned = os.path.join(send_dir, os.path.splitext(os.path.basename(fp))[0] + "_frames.mp4")
            bp = subprocess.run([PY, "-I", os.path.join(ROOT, "tools", "frame_burn.py"), fp, burned],
                                capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
            if bp.returncode == 0 and os.path.isfile(burned):
                try:
                    nfr = json.loads(bp.stdout.strip().splitlines()[-1])
                    note = f"Video có số frame ở góc trái trên (F 1 / {nfr['frames']}, {nfr['fps']:g} fps): bạn ghi frame số mấy cần chỉnh để mình sửa đúng chỗ."
                except (ValueError, KeyError, IndexError):
                    note = "Video có số frame ở góc trái trên: bạn ghi frame số mấy cần chỉnh để mình sửa đúng chỗ."
                text = (text + chr(10) if text else "") + note
                fp = burned
            else:
                print("Không ghi được số frame (gửi bản gốc):", (bp.stderr or bp.stdout).strip()[:200])
        if "--sync" in a:
            if not fp:
                sys.exit("--sync cần --file <video>")
            ss = [PY, "-I", os.path.join(ROOT, "tools", "syncsketch", "ss.py"), "upload", jid, fp, "--name", os.path.basename(fp)]
            if c.get("sync_item"):
                ss += ["--parent", str(c["sync_item"])]
            sp = subprocess.run(ss, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
            if sp.returncode != 0:
                print("Tải lên SyncSketch lỗi (vẫn gửi file vào chat):", (sp.stderr or sp.stdout).strip()[:300])
            else:
                try:
                    info = json.loads(sp.stdout.strip().splitlines()[-1])
                    c["sync_review"], c["sync_url"] = info.get("review_id"), info.get("review_url")
                    if info.get("item_id"):
                        c["sync_item"] = info["item_id"]
                    save(d)
                    text = (text + chr(10) if text else "") + f"Xem và ghi chú trên SyncSketch: {info.get('review_url')}"
                    log(jid, f"Tải lên SyncSketch review {info.get('review_id')} item {info.get('item_id')}")
                except (ValueError, IndexError):
                    print("Không đọc được kết quả SyncSketch:", sp.stdout.strip()[:200])
        mentions = [m for m in (c.get("from"), HAU if tag_hau else None) if m]
        base = [PY, "-I", os.path.join(ROOT, "tools", "horuschat_cli.py")]
        if fp:
            args = base + ["sendfile", "--room", c["room"], "--thread", c["thread"], "--file", fp, "--mention", ",".join(mentions)]
            if text:
                args += ["--text", text]
        else:
            if not text:
                sys.exit("Cần --text hoặc --file")
            args = base + ["say", "--room", c["room"], "--thread", c["thread"], "--mention", ",".join(mentions),
                           "--text", text, "--why", f"việc {jid}"]
        p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
        print((p.stdout or "").strip() or (p.stderr or "").strip())
        if p.returncode == 0:
            log(jid, "Đã gửi vào thread" + (f" (file {os.path.basename(fp)})" if fp else "") + ": " + (text[:120] if text else ""))
        else:
            sys.exit(p.returncode)
    elif cmd == "notify-hau":
        # Nhắn Hậu trong chat riêng (Hậu dặn 2026-11-18): mỗi lần cần Hậu duyệt / góp ý. Chỉ gửi được cho Hậu.
        jid = a.pop(0)
        need(d, jid)
        text = opt(a, "--text", "")
        if not text:
            sys.exit("Cần --text")
        args = [PY, "-I", os.path.join(ROOT, "tools", "horuschat_cli.py"), "say", "--room", HAU_DM,
                "--mention", HAU, "--text", f"[{jid}] " + text, "--why", f"việc {jid}: cần Hậu duyệt / góp ý"]
        p = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
        print((p.stdout or "").strip() or (p.stderr or "").strip())
        if p.returncode == 0:
            log(jid, "Đã nhắn Hậu: " + text[:120])
        else:
            sys.exit(p.returncode)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
