"""Sổ thẻ việc cho order nhận qua HorusChat (quy trình: docs/quy_trinh_nhan_viec_horuschat.md).

Mỗi order một thẻ trong work/jobs/index.json (+ nhật ký work/jobs/<id>.md). Trạng thái: nhan -> ke-hoach -> lam -> demo -> phan-hoi -> giao -> dong (huy).

  python -I tools/jobs.py new <id> --title "..." --from @user:host --room <phòng> --thread <event_id gốc> [--event <event_id tin order>] [--file tên] [--project <tên dự án WorkAI>] [--note "..."]
  python -I tools/jobs.py ls [--all]                  # việc đang mở (hoặc tất cả)
  python -I tools/jobs.py get <id>
  python -I tools/jobs.py find --thread <event_id>     # tìm việc theo thread / tin: in id + phiên làm
  python -I tools/jobs.py set <id> <trạng thái> [--session <id phiên>] [--note "..."]
  python -I tools/jobs.py log <id> "<ghi chú>"
  python -I tools/jobs.py progress <id> "<đang làm gì, xong gì, còn gì>" [--pct 0-100] [--eta "<dự kiến>"]   # cập nhật tiến độ (hiện ở ls, ghi vào nhật ký thẻ)
  python -I tools/jobs.py start <id> [--kind spine|3d|rig]   # (mở luôn trang xem trực tiếp) dựng brief từ mẫu + tạo phiên làm (Claude nền; Paseo nếu tools/.runner ghi "paseo"), ghi phiên + máy vào thẻ
  python -I tools/jobs.py split <id> <clip> --fv <file .fv blocking đã chốt> [--note "..."] [--dry-run]
                                                       # sau khi blocking ĐÃ CHỐT: chép file thành bản riêng + mở Agent spline / polish cho clip đó (tối đa MAX_SPLIT cùng lúc)
  python -I tools/jobs.py send <id> "<tin>"             # chuyển tin vào phiên làm của việc
  python -I tools/jobs.py logs <id> [--tail 30]          # nhật ký phiên làm của việc
  python -I tools/jobs.py access [--project <tên>]      # dự án WorkAI mà tài khoản AI đang thuộc (có --project: báo CÓ / CHƯA)
  python -I tools/jobs.py ask-add <id>                  # AI chưa thuộc dự án của order: nhắn người order / PM trong thread xin add (chỉ hỏi một lần)
  python -I tools/jobs.py say <id> --text "..." [--file <đường dẫn>] [--tag-hau] [--no-burn] [--sync]   # file video (mp4/mov/webm) tự được ghi số frame lên hình (tools/frame_burn.py) trước khi gửi; --no-burn để gửi nguyên bản   # --sync: tải video lên review SyncSketch của việc (mỗi việc một review, bản mới = phiên bản mới) và đưa link vào tin
  python -I tools/jobs.py ask-use <id> [--more "<câu chặn việc khác>"] [--again] [--final] [--dry-run]
                                                       # NGAY TIN HỎI ĐẦU: hỏi mục đích dùng, engine, dung lượng, dự án SyncSketch bằng lựa chọn sẵn, chỉ hỏi phần thẻ chưa có; --more gộp câu khác vào cùng tin.
                                                       # Anim đã chốt (thẻ "giao", hoặc --final): đã có câu trả lời thì chỉ gửi một tin xác nhận lại; --dry-run chỉ in ra
  python -I tools/jobs.py use <id> [unity|unity-linear|godot|unreal|web|video|edit|khac] [--note "..."] [--max-mb N|0] [--sync-project "<tên đúng>"]
                                                       # ghi câu trả lời; dùng nhiều nơi thì gọi nhiều lần; --max-mb 0 = không giới hạn
  python -I tools/jobs.py invite <id> [--again]           # gửi link trang xem trực tiếp cho người order vào đúng thread (mỗi việc một lần; --again khi họ hỏi lại)
  python -I tools/jobs.py live <id> open|snap|note|url|off ...      # trang xem trực tiếp cho người order (tools/job_live.py); đã mở trang thì `say --file` tự thêm hình vào đó
  python -I tools/jobs.py notify-hau <id> --text "..."   # nhắn Hậu trong chat riêng khi cần duyệt / góp ý (bắt buộc ở mỗi cổng duyệt)
  python -I tools/jobs.py chot <id> <bước> --file <video> [--file ...] [--project <dự án SyncSketch> --review <Hero_Tên>] [--dry-run]
                                                       # Hậu vừa CHỐT một bước: tải đúng video đã chốt lên SyncSketch (dự án = game, review = nhân vật; ghi vào thẻ, lần sau khỏi nhập), nhắn Hậu link
  python -I tools/jobs.py notes <id>                    # đọc ghi chú / bình luận trên SyncSketch của việc   # gửi vào ĐÚNG thread của order (tag người order; --tag-hau tag thêm Hậu)

`say` chỉ gửi được vào thread / phòng ghi trong thẻ (phiên làm việc không gửi lung tung được). Danh tính HorusChat theo tools/identity.py.
"""
import json, os, re, shutil, socket, subprocess, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import identity  # noqa: E402
JOBS = os.path.join(ROOT, "work", "jobs")
INDEX = os.path.join(JOBS, "index.json")
PY = os.path.join(ROOT, ".venv", "Scripts", "python.exe") if os.name == "nt" else sys.executable
STATUSES = ("nhan", "ke-hoach", "lam", "demo", "phan-hoi", "giao", "dong", "huy")
OPEN = ("nhan", "ke-hoach", "lam", "demo", "phan-hoi", "giao")
MAX_SPLIT = 2  # số Agent clip chạy cùng lúc của một việc; mới dự kiến 2, nâng khi đã thử nhiều cửa sổ Frolvy ổn (2026-12-22)
HAU = "@haunv:localhost"
USES = ("unity", "unity-linear", "godot", "unreal", "web", "video", "edit", "khac")
USE_NAMES = {"unity": "Unity (màu Gamma)", "unity-linear": "Unity (màu Linear)", "godot": "Godot", "unreal": "Unreal", "web": "trang web",
             "video": "video / thuyết trình / đăng bài", "edit": "file nguồn để tự sửa tiếp", "khac": "mục đích riêng bạn đã nói"}


def kind_of(c):
    t = f"{c['title']} {c.get('file') or ''}".lower()
    return c.get("kind") or ("spine" if re.search(r"spine|2d|psd|tách|layer|lớp", t) else "rig" if re.search(r"\brig\b|skin|joint", t) else "3d")


def ask_text(c, final, more=""):
    """Tin hỏi đầu việc (chỉ phần thẻ chưa có), hoặc tin xác nhận lại khi anim đã chốt mà người order đã trả lời từ đầu. Rỗng = không còn gì để hỏi."""
    spine = kind_of(c) == "spine"
    if final and c.get("use"):
        names = ", ".join(USE_NAMES[u] if spine or u != "unity" else "Unity" for u in c["use"])
        mb = f", tối đa {c['max_mb']:g} MB" if c.get("max_mb") else ""
        return f"Bản cuối đã chốt rồi. Mình xuất file theo thông tin bạn cho từ đầu: {names}{mb}. Đúng thì bạn khỏi trả lời, cần đổi hay thêm nơi dùng thì nhắn mình ngay nhé."
    q = []
    if not c.get("use"):
        q.append("Dùng vào việc gì: a) đưa vào game, b) video / thuyết trình / đăng bài (ghi nền trong hay nền màu, cỡ bao nhiêu), c) trang web, d) tự sửa tiếp trong " + ("Spine / Photoshop" if spine else "Maya / Blender"))
        if spine:
            q.append("Nếu vào game, engine nào: a) Unity màu Gamma, b) Unity màu Linear, c) Unity, không rõ màu, d) Godot (ghi bản mấy, thường hay .NET), e) Unreal, f) khác. "
                     "Màu của Unity xem ở Edit > Project Settings > Player > Other Settings > Color Space. Ghi thêm: đặt ở màn hình UI hay trong cảnh game")
        else:
            q.append("Nếu vào game, engine nào: a) Unity, b) Unreal, c) Godot, d) khác. Ghi thêm phiên bản nếu biết")
    if c.get("max_mb") is None:
        q.append("Giới hạn dung lượng: a) không giới hạn, b) dưới 1 MB, c) dưới 5 MB, d) số khác")
    if not c.get("sync_project"):
        q.append("Dự án trên SyncSketch để mình đưa video duyệt lên: a) tên là ..., b) chưa có, c) không biết")
    if more:
        q.append(more)
    if not q:
        return ""
    head = "Bản cuối đã chốt rồi. Trước khi xuất file, cho mình hỏi mấy câu" if final else "Cho mình hỏi mấy câu để làm đúng loại file bạn cần"
    return (head + ' (trả lời kiểu "1a, 2c" là được, không rõ thì ghi không rõ):\n\n' + "\n".join(f"{i}. {x.rstrip('.')}{'' if x.endswith('?') else '.'}" for i, x in enumerate(q, 1)))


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
        m = re.search(r"Đã tạo phiên .* id ([0-9a-f]{7,8})", txt)
        if rc == 0 and m:
            c["session"], c["runner"], c["machine"] = m.group(1), run, socket.gethostname()
            save(d)
            log(jid, f"Mở phiên {run} {m.group(1)} trên máy {c['machine']}")
            # trang xem trực tiếp (Hậu 2026-12-24): mọi order đều có; lỗi ở đây không chặn việc
            kind = opt(a, "--kind") or kind_of(c)
            c["kind"] = kind   # ask-use hỏi theo loại việc
            save(d)
            jl = [PY, "-I", os.path.join(ROOT, "tools", "job_live.py")]
            for x in (["up"], ["open", jid, "--title", c["title"], "--kind", kind], ["ai", jid]):
                lp = subprocess.run(jl + x, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
                if lp.returncode:
                    print("Trang xem trực tiếp chưa mở được:", (lp.stderr or lp.stdout).strip()[:200])
                    break
            else:
                print(f"Đã mở trang xem trực tiếp. Gửi link cho người order: jobs.py invite {jid}")
        else:
            sys.exit(1)
    elif cmd == "split":
        dry = "--dry-run" in a
        a = [x for x in a if x != "--dry-run"]
        fv, note = opt(a, "--fv"), opt(a, "--note", "(không có)")
        if len(a) != 2 or not fv:
            sys.exit('split <id> <clip> --fv <file .fv đã chốt blocking> [--note "..."] [--dry-run]')
        jid, clip = a[0], re.sub(r"[^a-z0-9-]+", "-", a[1].lower()).strip("-")
        c = need(d, jid)
        if runner() != "claude" or (c.get("runner") or "paseo") != "claude":
            sys.exit("Chia Agent theo clip chỉ dùng khi việc chạy bằng Claude nền.")
        own_session(c, jid)
        src = os.path.abspath(os.path.join(ROOT, fv))
        box = os.path.join(ROOT, "work", "_inbox", jid) + os.sep
        if not clip or not os.path.isfile(src) or not src.startswith(box):
            sys.exit(f"File blocking phải là bản làm việc trong work/_inbox/{jid}/ (không dùng file gốc): {fv}")
        name = f"{jid}-{clip}"
        import claude_cmd as C
        reg, ag = C.load(), C.agents()
        if ag is None:
            sys.exit("Không đọc được danh sách phiên Claude, thử lại sau.")
        busy = [n for n in c.get("clips", {}) if C.status(reg.get(f"{jid}-{n}", {"cid": "-" * 8}), ag) in ("chạy", "kẹt")]
        if clip in c.get("clips", {}):
            sys.exit(f"Clip '{clip}' đã có Agent: nhắn thêm bằng claude_cmd.py send {name} \"...\"")
        if len(busy) >= MAX_SPLIT:
            sys.exit(f"Đang có {len(busy)} Agent clip chạy ({', '.join(busy)}), tối đa {MAX_SPLIT}: chờ một clip xong.")
        root, ext = os.path.splitext(src)  # cùng thư mục với file gốc: rig tham chiếu theo đường dẫn không bị đứt
        dst, out_dir = f"{root}__{clip}{ext}", os.path.join(box, "clips", clip)
        if os.path.exists(dst):
            sys.exit(f"Đã có file {dst}: không ghi đè.")
        rel = lambda p: os.path.relpath(p, ROOT).replace("\\", "/")
        body = open(os.path.join(ROOT, "tools", "subsession", "briefs", "clip_template.md"), encoding="utf8").read()
        for k, v in (("{ID}", jid), ("{TITLE}", c["title"]), ("{CLIP}", clip), ("{FV}", rel(dst)), ("{OUT}", rel(out_dir)), ("{NOTE}", note)):
            body = body.replace(k, v)
        if dry:
            print(body)
            return
        os.makedirs(out_dir, exist_ok=True)
        shutil.copy2(src, dst)
        bp = os.path.join(out_dir, "brief.md")
        open(bp, "w", encoding="utf8").write(body)
        rc, txt = session_cmd("claude", ["run", name, "@" + bp])
        print(txt)
        if rc:
            os.remove(dst)
            sys.exit(rc)
        d = load()  # đọc lại: Agent khác có thể vừa ghi sổ
        d[jid].setdefault("clips", {})[clip] = {"file": rel(dst), "luc": time.strftime("%Y-%m-%d %H:%M")}
        save(d)
        log(jid, f"Mở Agent clip {clip}: {rel(dst)}")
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
        if fp and "--no-doc" not in a:   # gói đưa vào game phải kèm hướng dẫn cài và mở được trong Unity (Hậu 2026-12-24)
            import setup_doc
            miss = setup_doc.check(fp)
            if miss:
                sys.exit("CHƯA GỬI. " + miss)
            if setup_doc.is_game(fp) and not c.get("use"):
                sys.exit(f"CHƯA GỬI. Chưa biết người order dùng vào việc gì: jobs.py ask-use {jid}, có câu trả lời thì jobs.py use {jid} <loại>, rồi xuất đúng loại đó.")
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
        eng = ""
        if fp and "--no-runtime" not in a:   # kèm bộ cài Spine cho engine, mỗi việc một lần (Hậu 2026-12-24)
            import setup_doc
            eng = setup_doc.engine_of(fp)
        if eng and c.get("runtime_sent") != eng:
            try:
                done = True
                for k, what in setup_doc.kits(eng):
                    rp = subprocess.run([PY, "-I", os.path.join(ROOT, "tools", "horuschat_cli.py"), "sendfile", "--room", c["room"], "--thread", c["thread"], "--file", k,
                                         "--text", what + ", dùng ở mục 1 của HUONG_DAN_SETUP.pdf. Project đã có Spine 4.2 thì bỏ qua file này."],
                                        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
                    print((rp.stdout or rp.stderr).strip()[:300])
                    done = done and rp.returncode == 0
                if done:
                    c["runtime_sent"] = eng
                    dd = load()
                    dd[jid]["runtime_sent"] = eng
                    save(dd)
                    log(jid, "Đã gửi bộ cài Spine cho " + eng)
            except OSError as e:
                print("Chưa gửi được bộ cài Spine:", e)
        if fp and fp.lower().endswith((".mp4", ".webm", ".png", ".jpg", ".jpeg", ".webp", ".gif")) and os.path.isfile(os.path.join(ROOT, "work", "store", "live", jid, "live.json")):   # trang xem trực tiếp: demo tự hiện
            lp = subprocess.run([PY, "-I", os.path.join(ROOT, "tools", "job_live.py"), "snap", jid, fp, "--demo"],
                                capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
            if lp.returncode:
                print("Chưa thêm được vào trang xem trực tiếp:", (lp.stderr or lp.stdout).strip()[:200])
    elif cmd == "ask-use":
        dry, again, fin = "--dry-run" in a, "--again" in a, "--final" in a
        a = [x for x in a if x not in ("--dry-run", "--again", "--final")]
        more = (opt(a, "--more") or "").strip()
        if len(a) != 1:
            sys.exit('ask-use <id> [--more "..."] [--again] [--final] [--dry-run]')
        jid = a[0]
        c = need(d, jid)
        final = fin or c["status"] == "giao"
        key = "use_confirmed" if final and c.get("use") else "use_asked"
        text = ask_text(c, final, more)
        if not text:
            sys.exit(f"Thẻ đã đủ thông tin, không cần hỏi: {c['use']}, dung lượng {c['max_mb'] or 'không giới hạn'}, SyncSketch {c['sync_project']}.")
        if dry:
            print(text)
            return
        if c.get(key) and not again:
            sys.exit(f"Đã {'xác nhận lại' if key == 'use_confirmed' else 'hỏi'} lúc {c[key]}. Gửi lại: thêm --again")
        rc = subprocess.run([PY, "-I", os.path.abspath(__file__), "say", jid, "--text", text], cwd=ROOT).returncode
        if rc == 0:
            d = load()
            d[jid][key] = time.strftime("%Y-%m-%d %H:%M")
            save(d)
        sys.exit(rc)
    elif cmd == "use":
        note, mb, sp = opt(a, "--note"), opt(a, "--max-mb"), opt(a, "--sync-project")
        if not a or len(a) > 2 or (len(a) == 2 and a[1] not in USES) or (len(a) == 1 and mb is None and not sp) or (
                mb is not None and not re.fullmatch(r"\d+(\.\d+)?", mb)):
            sys.exit("use <id> [" + "|".join(USES) + '] [--note "..."] [--max-mb N, 0 = không giới hạn] [--sync-project "<tên>"]')
        c = need(d, a[0])
        said = []
        if len(a) == 2:
            u = c.setdefault("use", {})
            u[a[1]] = note or u.get(a[1], "")
            said.append(f"dùng cho {a[1]}")
        if mb is not None:
            c["max_mb"] = float(mb)
            said.append(f"tối đa {mb} MB" if float(mb) else "không giới hạn dung lượng")
        if sp:
            c["sync_project"] = sp
            said.append(f"dự án SyncSketch {sp}")
        save(d)
        log(a[0], "Mục đích dùng: " + ", ".join(said) + (f" ({note})" if note else ""))
        out({"id": a[0], "use": c.get("use"), "max_mb": c.get("max_mb"), "sync_project": c.get("sync_project")})
    elif cmd == "invite":
        jid = a[0]
        c = need(d, jid)
        if c.get("live_sent") and "--again" not in a:
            sys.exit(f"Đã gửi link cho người order lúc {c['live_sent']}. Người order hỏi lại: jobs.py invite {jid} --again")
        jl = [PY, "-I", os.path.join(ROOT, "tools", "job_live.py")]
        if subprocess.run(jl + ["up"], capture_output=True, cwd=ROOT).returncode:
            sys.exit("Trang xem trực tiếp đang tắt và không bật được: báo Hậu, đừng gửi link.")
        lp = subprocess.run(jl + ["url", jid], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
        if lp.returncode:
            sys.exit((lp.stderr or lp.stdout).strip())
        url = json.loads(lp.stdout)["url"]
        text = (f"Bạn xem mình làm trực tiếp ở đây: {url} . Trang tự cập nhật, bấm \"Tua lại từ đầu\" để xem cả quá trình. "
                "Hình trên trang là bản đang làm dở, chưa cần góp ý; tới demo mình sẽ nhắn bạn trong thread. Link mở được khi ở mạng công ty.")
        rc = subprocess.run([PY, "-I", os.path.abspath(__file__), "say", jid, "--text", text], cwd=ROOT).returncode
        if rc == 0:
            d = load()
            d[jid]["live_sent"] = time.strftime("%Y-%m-%d %H:%M")
            save(d)
        sys.exit(rc)
    elif cmd == "live":
        if len(a) < 2:
            sys.exit("live <id> open | snap <file> | note \"...\" | url | off | on | newlink")
        need(d, a[0])
        sys.exit(subprocess.run([PY, "-I", os.path.join(ROOT, "tools", "job_live.py"), a[1], a[0]] + a[2:], cwd=ROOT).returncode)
    elif cmd == "chot":
        # Hậu 2026-12-23: chốt bước nào thì đưa video bước đó lên SyncSketch, đúng dự án (game) và review (nhân vật).
        dry = "--dry-run" in a
        a = [x for x in a if x != "--dry-run"]
        proj, review, files = opt(a, "--project"), opt(a, "--review"), []
        while "--file" in a:
            files.append(opt(a, "--file"))
        if len(a) != 2 or not files or not re.fullmatch(r"[\w-]+", a[1]):
            sys.exit("chot <id> <bước: blocking | spline | polish | vai | ...> --file <video đã chốt> [--file ...] [--project <dự án SyncSketch> --review <Hero_Tên>] [--dry-run]")
        jid, step = a
        c = need(d, jid)
        proj, review = proj or c.get("sync_project"), review or c.get("sync_review_name")
        if not proj or not review:
            sys.exit("Chưa biết dự án / review SyncSketch của việc này: thêm --project <tên đúng dự án = tên game> --review <Hero_Tên>. "
                     "Xem ss_chrome.py reviews <dự án>; không chắc thì hỏi Hậu, không đoán.")
        box = os.path.join(ROOT, "work", "_inbox", jid, "syncsketch")
        plan = []
        for f in files:
            src = os.path.abspath(os.path.join(ROOT, f or ""))
            root, ext = os.path.splitext(os.path.basename(src))
            if not os.path.isfile(src) or ext.lower() not in (".mp4", ".mov", ".webm"):
                sys.exit(f"Không phải file video: {f}")
            if not root.startswith(review):  # quy ước team: Hero_<Tên>_<Clip>...
                short = review.split("_", 1)[-1]
                root = review + (root[len(short):] if root.startswith(short) else "_" + root)
            if step.lower() not in root.lower():
                root += "_" + step
            dst = os.path.join(box, root + ext)
            if dst in [p[1] for p in plan]:
                sys.exit(f"Hai video trùng tên: {os.path.basename(dst)}")
            if os.path.exists(dst) and open(dst, "rb").read() != open(src, "rb").read():
                sys.exit(f"Đã có {os.path.basename(dst)} với nội dung khác: đặt tên có số bản mới.")
            plan.append((src, dst))
        names = ", ".join(os.path.basename(p[1]) for p in plan)
        if dry:
            print(f"Sẽ tải lên {proj} / {review}: {names}")
            return
        os.makedirs(box, exist_ok=True)
        for src, dst in plan:
            shutil.copy2(src, dst)
        up = subprocess.run([PY, "-I", os.path.join(ROOT, "tools", "syncsketch", "ss_chrome.py"), "upload", str(proj), review] + [p[1] for p in plan],
                            capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
        if up.returncode == 0:
            info = json.loads(up.stdout.strip().splitlines()[-1])
            d = load()  # đọc lại: Agent khác có thể vừa ghi sổ
            d[jid].update(sync_project=proj, sync_review_name=review, sync_url=info["url"])
            save(d)
            text = f"Đã chốt {step}, đã đưa {len(plan)} video lên SyncSketch, dự án {info['du_an']}, review {review}: {info['url']} ({names})"
        else:
            why = (up.stderr or up.stdout).strip()[-300:]
            print("Tải lên SyncSketch lỗi:", why)
            text = (f"Đã chốt {step} nhưng CHƯA đưa được video lên SyncSketch ({why}). Video để ở {box} (máy {socket.gethostname()}): {names}. "
                    f"Cần đưa vào dự án {proj}, review {review}.")
        log(jid, text)
        p = subprocess.run([PY, "-I", os.path.abspath(__file__), "notify-hau", jid, "--text", text],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT)
        print((p.stdout or "").strip() or (p.stderr or "").strip())
        if up.returncode or p.returncode:
            sys.exit(1)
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
