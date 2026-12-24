"""Trang xem trực tiếp cho người order: mỗi việc một link riêng, ảnh mới tự hiện khi Agent làm (người dùng 2026-12-24).
Trang CHỈ XEM, chạy ở cổng riêng, tách khỏi Home / Studio: người có link chỉ thấy đúng việc của mình.

  python -I tools/job_live.py open <id> [--title "..."] [--kind spine|3d|rig] [--steps "Nhận việc,Tách layer,..."]   # tạo trang, in link
  python -I tools/job_live.py snap <id> <ảnh | video> --step <số từ 1 | tên bước> --text "<một câu>" [--demo]          # thêm hình (--demo = bản cần góp ý)
  python -I tools/job_live.py note <id> "<đang làm gì>" [--step <số | tên>] [--pct N]                                 # chỉ đổi dòng chữ
  python -I tools/job_live.py ai <id> [--session <mã phiên>]   # bật dopesheet: chiếu hoạt động thật của phiên làm (loại việc + hình nó soi; không lộ lệnh, lời chat)
  python -I tools/job_live.py ai-off <id>                      # về trang chỉ có mốc
  python -I tools/job_live.py url <id> · off <id> (khoá link) · on <id> · newlink <id> (đổi link, link cũ hỏng) · ls
  python -I tools/job_live.py up                             # bật máy chủ nền cho cả mạng công ty nếu chưa chạy (ai_animation.py on và jobs.py start tự gọi)
  python -I tools/job_live.py serve [--lan] [--port 8790]    # mặc định chỉ máy này xem được; --lan: cả mạng công ty
Chữ trong snap / note là để NGƯỜI ORDER đọc: không ghi chuyện nội bộ, không hứa giờ. Dữ liệu: work/store/live/<id>/ (không lên GitHub).
"""
import argparse
import json
import mimetypes
import os
import re
import secrets
import shutil
import socket
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
LIVE = os.path.join(ROOT, "work", "store", "live")
INDEX = os.path.join(ROOT, "work", "jobs", "index.json")
CONF = os.path.join(LIVE, "_server.json")
PAGE = os.path.join(ROOT, "tools", "job_live.html")
PAGE_AI = os.path.join(ROOT, "tools", "job_live_ai.html")   # bản có dopesheet hoạt động thật của Agent
sys.path.insert(0, os.path.join(ROOT, "tools"))
import job_watch  # noqa: E402
WATCH = {}
PORT = 8790
STEPS = {"spine": ["Nhận việc", "Tách layer", "Gắn xương", "Làm anim", "Giao"],
         "3d": ["Nhận việc", "Rig, skin", "Blocking", "Spline, polish", "Giao"],
         "rig": ["Nhận việc", "Kiểm lưới", "Đặt joint", "Skin, thử khớp", "Giao"]}
STATE = {"nhan": "Đã nhận việc", "ke-hoach": "Đang lên kế hoạch", "lam": "Đang làm", "demo": "Đang chờ bạn góp ý", "phan-hoi": "Đang sửa theo góp ý",
         "giao": "Đang giao", "dong": "Đã xong", "huy": "Đã dừng"}
VIDEO, IMAGE = (".mp4", ".webm"), (".png", ".jpg", ".jpeg", ".webp", ".gif")


def jload(p, default=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return default


def jsave(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = "%s.%d.tmp" % (p, os.getpid())
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)


def path_of(jid):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,80}", jid):
        sys.exit("Mã việc chỉ gồm chữ thường, số, gạch nối: %r" % jid)
    return os.path.join(LIVE, jid, "live.json")


def get(jid):
    d = jload(path_of(jid))
    if not d:
        sys.exit("Việc '%s' chưa có trang xem: job_live.py open %s" % (jid, jid))
    return d


def base_url():
    c = jload(CONF, {}) or {}
    return "http://%s:%d" % (c.get("host", "127.0.0.1"), c.get("port", PORT))


def url_of(d):
    return base_url() + "/x/" + d["token"]


def step_no(d, s):
    if s is None:
        return d["step"]
    if str(s).isdigit():
        n = int(s) - 1
    else:
        n = next((i for i, t in enumerate(d["steps"]) if t.lower() == str(s).strip().lower()), -1)
    if not 0 <= n < len(d["steps"]):
        sys.exit("Bước phải là 1-%d hoặc một trong: %s" % (len(d["steps"]), ", ".join(d["steps"])))
    return n


def open_page(jid, title=None, kind="spine", steps=None):
    p = path_of(jid)
    d = jload(p)
    if not d:
        card = (jload(INDEX, {}) or {}).get(jid, {})
        d = dict(token=secrets.token_urlsafe(18), title=title or card.get("title") or jid, steps=steps or STEPS[kind], step=0,
                 note="Mình đã nhận việc, đang xem yêu cầu.", pct=None, at=time.time(), items=[], on=True)
    else:
        d["title"] = title or d["title"]
        if steps:
            d["steps"], d["step"] = steps, min(d["step"], len(steps) - 1)
    jsave(p, d)
    return d


def add_note(jid, text, step=None, pct=None):
    d = get(jid)
    d["step"], d["note"], d["at"] = step_no(d, step), text or d["note"], time.time()
    if pct is not None:
        d["pct"] = max(0, min(100, int(pct)))
    jsave(path_of(jid), d)
    return d


def add_snap(jid, src, text="", step=None, demo=False):
    d = get(jid)
    n = step_no(d, step)
    ext = os.path.splitext(src)[1].lower()
    if ext not in VIDEO + IMAGE:
        sys.exit("Chỉ nhận ảnh (png, jpg, webp, gif) hoặc video (mp4, webm): %s" % src)
    if not os.path.isfile(src):
        sys.exit("Không thấy file: %s" % src)
    name = "%04d_%s" % (len(d["items"]) + 1, secrets.token_hex(4))
    folder = os.path.dirname(path_of(jid))
    if ext in VIDEO + (".gif",):
        if os.path.getsize(src) > 60 * 2 ** 20:
            sys.exit("File quá 60 MB, nén nhẹ hơn rồi gửi lại.")
        name += ext
        shutil.copyfile(src, os.path.join(folder, name))
    else:   # thu nhỏ, bỏ thông tin kèm theo ảnh; nền trong suốt giữ nguyên
        from PIL import Image
        im = Image.open(src)
        im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
        im.thumbnail((1600, 1600), Image.LANCZOS)
        name += ".webp"
        im.save(os.path.join(folder, name), quality=88)
    d["items"].append(dict(f=name, v=ext in VIDEO, step=n, text=text, demo=bool(demo), at=time.time()))
    d["step"], d["at"] = n, time.time()
    if text:
        d["note"] = text
    jsave(path_of(jid), d)
    return d


def watch(j, d, card):
    """bộ đọc nhật ký của phiên làm; chỉ khi trang bật `ai`."""
    s = d.get("session") or card.get("session")
    if not d.get("ai") or not re.fullmatch(r"[0-9a-f-]{8,36}", s or ""):
        return None
    w = WATCH.get(j)
    if not w or w.sid != s:
        w = WATCH[j] = job_watch.Watch(s, d.get("job") or j, ROOT, os.path.join(LIVE, j))
    w.poll()
    return w


class H(BaseHTTPRequestHandler):
    server_version, sys_version = "live", ""

    def log_message(self, *a):
        pass

    def head(self, code, ctype, size, extra=()):
        self.send_response(code)
        for k, v in (("Content-Type", ctype), ("Content-Length", str(size)), ("X-Content-Type-Options", "nosniff"), ("Referrer-Policy", "no-referrer"),
                     ("X-Robots-Tag", "noindex"), ("X-Frame-Options", "DENY"),
                     ("Content-Security-Policy", "default-src 'none'; img-src 'self'; media-src 'self'; connect-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'")) + tuple(extra):
            self.send_header(k, v)
        self.end_headers()

    def body(self, code, data, ctype="text/html; charset=utf-8", extra=(("Cache-Control", "no-store"),)):
        self.head(code, ctype, len(data), extra)
        if self.command != "HEAD":
            self.wfile.write(data)

    def none(self):
        self.body(404, "<!doctype html><meta charset=utf-8><title>Không có trang</title><p style='font:18px system-ui;padding:40px'>Link này không có hoặc đã đóng. Hỏi lại trong thread của việc nhé.".encode())

    def find(self, token):
        for j in sorted(os.listdir(LIVE)) if os.path.isdir(LIVE) else []:
            d = jload(os.path.join(LIVE, j, "live.json"))
            if d and d.get("on") and secrets.compare_digest(d["token"].encode(), token.encode()):
                return j, d
        return None, None

    def do_GET(self):
        try:
            m = re.fullmatch(r"/x/([\w-]{16,64})(/data|/f/([\w.]+))?", self.path.split("?")[0])
            j, d = self.find(m.group(1)) if m else (None, None)
            if not d:
                return self.none()
            if not m.group(2):
                return self.body(200, open(PAGE_AI if d.get("ai") else PAGE, "rb").read())
            if m.group(2) == "/data":
                card = (jload(INDEX, {}) or {}).get(j, {})
                o = {k: d[k] for k in ("title", "steps", "step", "note", "pct", "at", "items")}
                o.update(state=card.get("status", d.get("status", "lam")), now=time.time())
                w = watch(j, d, card)
                if w:
                    o.update(w.view(o["now"]))
                    st = o["state"] if card else (jload(INDEX, {}) or {}).get(d.get("job"), {}).get("status", o["state"])
                    if o["live"]["k"] == "rest":
                        o["live"]["t"] = {"demo": "Đã gửi demo, chờ bạn góp ý", "giao": "Đã gửi bản giao, chờ bạn nhận", "dong": "Việc đã xong",
                                          "huy": "Việc đã dừng"}.get(st, "Đang chờ để làm bước tiếp theo")
                        o["live"]["end"] = st in ("dong", "huy")
                o["label"] = STATE.get(o["state"], "Đang làm")
                return self.body(200, json.dumps(o, ensure_ascii=False).encode(), "application/json; charset=utf-8")
            w = WATCH.get(j)
            if m.group(3) not in {i["f"] for i in d["items"]} | (w.names() if w and d.get("ai") else set()):   # chỉ file có trong danh sách của chính việc này
                return self.none()
            self.file(os.path.join(LIVE, j, m.group(3)))
        except (BrokenPipeError, ConnectionResetError):
            pass

    do_HEAD = do_GET

    def file(self, p):
        n = os.path.getsize(p)
        ctype = "image/webp" if p.endswith(".webp") else mimetypes.guess_type(p)[0] or "application/octet-stream"
        ex = [("Accept-Ranges", "bytes"), ("Cache-Control", "private, max-age=86400")]
        a, b, code = 0, n - 1, 200
        r = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        if r and (r.group(1) or r.group(2)):
            a, b = (int(r.group(1)), min(int(r.group(2) or n - 1), n - 1)) if r.group(1) else (max(n - int(r.group(2)), 0), n - 1)
            if a > b:
                return self.head(416, ctype, 0, [("Content-Range", "bytes */%d" % n)])
            code = 206
            ex.append(("Content-Range", "bytes %d-%d/%d" % (a, b, n)))
        self.head(code, ctype, b - a + 1, ex)
        if self.command == "HEAD":
            return
        with open(p, "rb") as f:
            f.seek(a)
            left = b - a + 1
            while left > 0:
                z = f.read(min(left, 1 << 18))
                if not z:
                    break
                self.wfile.write(z)
                left -= len(z)


def up():
    """máy chủ nền; đã chạy thì thôi. Trả True nếu trang đang mở được."""
    c = jload(CONF, {}) or {}
    port = c.get("port", PORT)

    def alive():
        try:
            socket.create_connection(("127.0.0.1", port), timeout=.5).close()
            return True
        except OSError:
            return False
    if alive():
        return True
    import subprocess
    import claude_cmd
    os.makedirs(LIVE, exist_ok=True)
    kw = {"creationflags": 0x08000000} if os.name == "nt" else {"start_new_session": True}
    with open(os.path.join(LIVE, "_server.log"), "ab") as lg:
        subprocess.Popen(claude_cmd.detached("live") + [sys.executable, "-I", os.path.abspath(__file__), "serve", "--lan", "--port", str(port)],
                         cwd=ROOT, stdin=subprocess.DEVNULL, stdout=lg, stderr=lg, **kw)
    for _ in range(20):
        time.sleep(.25)
        if alive():
            return True
    return False


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.0.2.1", 9))   # không gửi gì, chỉ hỏi máy sẽ ra mạng bằng địa chỉ nào
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["open", "snap", "note", "url", "off", "on", "newlink", "ai", "ai-off", "ls", "serve", "up"])
    ap.add_argument("id", nargs="?")
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--title")
    ap.add_argument("--session")
    ap.add_argument("--job", help="mã việc thật khi trang là bản xem thử")
    ap.add_argument("--kind", choices=list(STEPS), default="spine")
    ap.add_argument("--steps")
    ap.add_argument("--step")
    ap.add_argument("--text", default="")
    ap.add_argument("--pct", type=int)
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--lan", action="store_true")
    ap.add_argument("--port", type=int, default=PORT)
    a = ap.parse_args()
    if a.cmd == "serve":
        host = lan_ip() if a.lan else "127.0.0.1"
        s = ThreadingHTTPServer(("0.0.0.0" if a.lan else "127.0.0.1", a.port), H)
        jsave(CONF, dict(host=host, port=a.port, lan=a.lan, pid=os.getpid()))
        print("Trang xem trực tiếp: http://%s:%d (%s)" % (host, a.port, "cả mạng công ty" if a.lan else "chỉ máy này"), flush=True)
        return s.serve_forever()
    if a.cmd == "up":
        ok = up()
        print("Trang xem trực tiếp: %s" % (base_url() if ok else "KHÔNG bật được, xem work/store/live/_server.log"))
        return sys.exit(0 if ok else 1)
    if a.cmd == "ls":
        for j in sorted(os.listdir(LIVE)) if os.path.isdir(LIVE) else []:
            d = jload(os.path.join(LIVE, j, "live.json"))
            if d:
                print("%s | %s | %d hình | %s" % (j, d["steps"][d["step"]], len(d["items"]), "mở" if d["on"] else "khoá"))
        return
    if not a.id:
        ap.error("thiếu mã việc")
    if a.cmd == "open":
        d = open_page(a.id, a.title, a.kind, [s.strip() for s in a.steps.split(",") if s.strip()] if a.steps else None)
    elif a.cmd == "snap":
        if not a.arg:
            ap.error("thiếu file ảnh / video")
        d = add_snap(a.id, a.arg, a.text, a.step, a.demo)
    elif a.cmd == "note":
        d = add_note(a.id, a.arg or a.text, a.step, a.pct)
    else:
        d = get(a.id)
        if a.cmd in ("off", "on"):
            d["on"] = a.cmd == "on"
        if a.cmd in ("ai", "ai-off"):
            d["ai"] = a.cmd == "ai"
            for k in ("session", "job"):
                if getattr(a, k):
                    d[k] = getattr(a, k)
        if a.cmd == "newlink":
            d["token"] = secrets.token_urlsafe(18)
        jsave(path_of(a.id), d)
    print(json.dumps(dict(id=a.id, url=url_of(d), buoc=d["steps"][d["step"]], hinh=len(d["items"]), mo=d["on"]), ensure_ascii=False))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
