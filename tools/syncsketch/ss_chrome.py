"""SyncSketch qua một cửa sổ Chrome RIÊNG của AI Animation (dùng khi tài khoản không có API key).

Hồ sơ Chrome riêng ở ~/.local/share/ai-animation/chrome (ngoài repo): không đụng Chrome hằng ngày của người dùng. Người dùng tự
đăng nhập SyncSketch trong cửa sổ này một lần; công cụ không đọc mật khẩu / cookie. Chỉ làm việc với tab syncsketch.com.

  python -I tools/syncsketch/ss_chrome.py open [url]     # mở cửa sổ (hoặc báo đang mở)
  python -I tools/syncsketch/ss_chrome.py state          # địa chỉ, tiêu đề, chữ và nút đang thấy trên trang SyncSketch
  python -I tools/syncsketch/ss_chrome.py reviews <dự án>  # review đang có trong dự án (tên hoặc số id của dự án)
  python -I tools/syncsketch/ss_chrome.py upload <dự án> <review> <video> [<video> ...]
                                                         # tải video vào review (tự tạo review nếu chưa có), kiểm đã lên đủ, in link
  python -I tools/syncsketch/ss_chrome.py create-project <tên> [--workspace "Horus Animation"]
                                                         # tạo MỘT dự án (chỉ khi Hậu bảo tạo); trùng tên, khác workspace hay ô tạo hỏi thêm gì lạ thì dừng
  python -I tools/syncsketch/ss_chrome.py close          # đóng cửa sổ riêng này
"""
import base64, contextlib, json, os, socket, struct, subprocess, sys, time, urllib.parse, urllib.request

PORT = 9377
PROFILE = os.path.expanduser("~/.local/share/ai-animation/chrome")
START = "https://syncsketch.com/pro/"


class Tab:
    """Nói chuyện với một tab qua DevTools (websocket tối giản, không cần thư viện)."""

    def __init__(self, url):
        u = urllib.parse.urlparse(url)
        self.s = socket.create_connection((u.hostname, u.port), timeout=60)
        self.f, self.n = self.s.makefile("rb"), 0
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall((f"GET {u.path} HTTP/1.1\r\nHost: {u.netloc}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                        f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        if b"101" not in self.f.readline():
            sys.exit("Chrome từ chối kết nối điều khiển.")
        while self.f.readline().strip():
            pass

    def _send(self, data, op=1):
        n, mask = len(data), os.urandom(4)
        head = bytes([0x80 | op]) + (bytes([0x80 | n]) if n < 126 else
                                     b"\xfe" + struct.pack(">H", n) if n < 65536 else b"\xff" + struct.pack(">Q", n))
        self.s.sendall(head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def _recv(self):
        buf = b""
        while True:
            b0, b1 = self.f.read(2)
            n = b1 & 127
            if n > 125:
                n = struct.unpack(">H" if n == 126 else ">Q", self.f.read(2 if n == 126 else 8))[0]
            data, op = self.f.read(n), b0 & 15
            if op == 8:
                sys.exit("Tab đã đóng giữa chừng.")
            if op == 9:
                self._send(data, 10)
            elif op in (0, 1, 2):
                buf += data
                if b0 & 0x80:
                    return json.loads(buf)

    def call(self, method, **params):
        self.n += 1
        self._send(json.dumps({"id": self.n, "method": method, "params": params}).encode())
        while True:
            m = self._recv()
            if m.get("id") == self.n:
                if "error" in m:
                    sys.exit(f"Chrome báo lỗi {method}: {m['error'].get('message')}")
                return m["result"]

    def js(self, code):
        r = self.call("Runtime.evaluate", expression=code, returnByValue=True, awaitPromise=True)
        if "exceptionDetails" in r:
            sys.exit("Trang báo lỗi: " + str(r["exceptionDetails"].get("text")))
        return r["result"].get("value")


def tabs():
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/list", timeout=5) as r:
            return [t for t in json.load(r) if t.get("type") == "page"]
    except OSError:
        return None


def is_ss(url):
    h = urllib.parse.urlparse(url).hostname or ""
    return h == "syncsketch.com" or h.endswith(".syncsketch.com")


def tab():
    ts = tabs()
    if ts is None:
        sys.exit("Cửa sổ Chrome của AI Animation chưa mở: ss_chrome.py open")
    for t in ts:
        if is_ss(t["url"]):
            return Tab(t["webSocketDebuggerUrl"])
    sys.exit("Cửa sổ đang mở nhưng không có tab SyncSketch (có thể đang ở trang đăng nhập khác).")


def ensure_open(url=START):
    if tabs() is None:
        os.makedirs(PROFILE, mode=0o700, exist_ok=True)
        args = ["google-chrome", f"--user-data-dir={PROFILE}", f"--remote-debugging-port={PORT}",
                "--remote-debugging-address=127.0.0.1", "--no-first-run", "--no-default-browser-check",
                "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding", "--new-window", url]
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
        import claude_cmd
        subprocess.Popen(claude_cmd.detached("chrome") + args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
        for _ in range(40):
            time.sleep(0.5)
            if tabs():
                break
        else:
            sys.exit("Chrome không mở được sau 20 giây.")


def leaf(text):
    return ("[...document.querySelectorAll('*')].filter(e => e.offsetParent && !e.children.length && e.textContent.trim() === %s).pop()"
            % json.dumps(text))


def click(t, el):
    """Bấm chuột thật vào phần tử (biểu thức JS), như người dùng bấm."""
    b = t.js("(() => { const e = " + el + "; if (!e) return null; e.scrollIntoView({block: 'center'}); const r = e.getBoundingClientRect();"
             " return [r.x + r.width / 2, r.y + r.height / 2]; })()")
    if not b:
        return False
    for k in ("mouseMoved", "mousePressed", "mouseReleased"):
        move = k == "mouseMoved"
        t.call("Input.dispatchMouseEvent", type=k, x=b[0], y=b[1], button="none" if move else "left", clickCount=0 if move else 1)
    return True


def wait(t, code, sec, what):
    end = time.time() + sec
    while time.time() < end:
        v = t.js(code)
        if v:
            return v
        if t.js("location.pathname.startsWith('/login')"):
            sys.exit("SyncSketch đã đăng xuất: nhờ Hậu đăng nhập lại trong cửa sổ Chrome của AI Animation.")
        time.sleep(1)
    sys.exit(f"Chờ {sec} giây không thấy: {what}")


ROWS = """[...document.querySelectorAll('.infinite-list-item')].map(r => ({name: r.innerText.trim().split('\\n')[0].trim(),
  items: +((r.innerText.match(/(\\d+)\\s*items?\\b/) || [0, 0])[1]), url: (r.querySelector('a[href*="/sketch/"]') || {}).href}))"""
READY = "[...document.querySelectorAll('button')].some(e => e.offsetParent && e.innerText.trim() === 'Add Review')"


def goto_project(t, project):
    """Mở trang review của dự án; trả về (id, tên). Tên phải khớp đúng một dự án."""
    if not str(project).isdigit():
        t.call("Page.navigate", url=START)
        time.sleep(2)
        wait(t, READY + " || /All Projects/.test(document.body.innerText)", 40, "trang SyncSketch")
        if not t.js("/All Projects/.test(document.body.innerText)"):
            click(t, "document.querySelector('span.cursor-pointer.hover\\\\:text-brand-seaweed')")
            wait(t, "/All Projects/.test(document.body.innerText)", 30, "danh sách dự án")
        time.sleep(2)
        while not t.js("!!(" + leaf(project) + ")") and click(t, leaf("Load More")):
            time.sleep(3)
        if not click(t, leaf(project)):
            sys.exit(f"Không thấy dự án SyncSketch tên đúng '{project}': hỏi Hậu tên dự án.")
        pid = wait(t, "(location.pathname.match(/project\\/(\\d+)/) || [])[1]", 30, "trang dự án " + project)
    else:
        pid = str(project)
        t.call("Page.navigate", url=f"https://syncsketch.com/pro/project/{pid}/reviews")
        time.sleep(2)
    wait(t, f"location.pathname.includes('/project/{pid}') && " + READY, 40, "nút Add Review")
    time.sleep(4)
    name = t.js("document.title").rsplit(" - ", 1)[0]
    if not str(project).isdigit() and name != project:
        sys.exit(f"Mở nhầm dự án '{name}', cần '{project}': dừng, chưa tải gì.")
    return pid, name


def create_project(t, name, workspace):
    """Tạo một dự án trong đúng workspace. Không đụng quyền, thành viên, dự án khác."""
    vis = "e => e.offsetParent !== null"
    t.call("Page.navigate", url=START)
    time.sleep(3)
    wait(t, READY + " || /All Projects/.test(document.body.innerText)", 40, "trang SyncSketch")
    if not t.js("/All Projects/.test(document.body.innerText)"):
        click(t, "document.querySelector('span.cursor-pointer.hover\\\\:text-brand-seaweed')")
        wait(t, "/All Projects/.test(document.body.innerText)", 30, "danh sách dự án")
    time.sleep(3)
    for _ in range(30):                     # mở hết danh sách rồi mới kiểm trùng
        if not click(t, leaf("Load More")):
            break
        time.sleep(3)
    norm = lambda x: "".join(x.lower().split())
    same = [x for x in t.js("document.body.innerText").split("\n") if norm(x) == norm(name)]
    if same:
        sys.exit(f"Đã có dự án tên '{same[0].strip()}': không tạo trùng.")
    if not click(t, leaf("New Project")):
        sys.exit("Không thấy nút New Project (tài khoản không có quyền tạo?): báo Hậu.")
    wait(t, "!!document.querySelector('[data-testid=project-name]')", 15, "ô tên dự án")
    form = t.js("(() => { const d = document.querySelector('[data-testid=project-name]').closest('[role=dialog], .modal, [class*=modal], [class*=dialog]');"
                " return {text: d.innerText.split('\\n').map(x => x.trim()).filter(Boolean), values: [...d.querySelectorAll('input')].filter(" + vis + ").map(e => e.value)}; })()")
    extra = set(form["text"]) - {"Create Project", "Workspace", "Project Name", "Description", "Cancel"}
    if extra or workspace not in form["values"]:
        click(t, leaf("Cancel"))
        sys.exit(f"Ô tạo dự án khác lúc viết công cụ (thêm: {sorted(extra)}, workspace: {form['values']}): dừng, chưa tạo gì, báo Hậu.")
    t.js("document.querySelector('[data-testid=project-name]').focus()")
    t.call("Input.insertText", text=name)
    if t.js("document.querySelector('[data-testid=project-name]').value") != name:
        click(t, leaf("Cancel"))
        sys.exit("Không gõ được tên dự án: dừng, chưa tạo gì.")
    click(t, "[...document.querySelectorAll('button')].filter(e => e.offsetParent && e.innerText.trim() === 'Create Project').pop()")
    wait(t, "!document.querySelector('[data-testid=project-name]')", 30, "ô tạo dự án đóng lại (xem trang đang báo gì trước khi chạy lại)")
    time.sleep(3)
    pid, pname = goto_project(t, name)
    return {"du_an": pname, "du_an_id": pid, "workspace": workspace}


def upload(t, project, review, files):
    names = [os.path.basename(f) for f in files]
    pid, pname = goto_project(t, project)
    row = lambda: [x for x in t.js(ROWS) if x["name"] == review]
    found = row()
    if len(found) > 1:
        sys.exit(f"Dự án {pname} có {len(found)} review cùng tên {review}: hỏi Hậu dùng cái nào.")
    if not found:
        click(t, "[...document.querySelectorAll('button')].find(e => e.offsetParent && e.innerText.trim() === 'Add Review')")
        wait(t, "!!document.querySelector('[data-testid=review-name]')", 15, "ô tên review")
        t.js("document.querySelector('[data-testid=review-name]').focus()")
        t.call("Input.insertText", text=review)
        click(t, "[...document.querySelectorAll('button')].find(e => e.offsetParent && e.innerText.trim() === 'Create')")
        for _ in range(20):
            time.sleep(1)
            found = row()
            if found:
                break
        else:
            sys.exit(f"Không tạo được review {review}.")
    url, before = found[0]["url"], found[0]["items"]
    if before:  # chống tải trùng: xem tên file đã có trong review
        t.call("Page.navigate", url=url)
        time.sleep(3)
        have = wait(t, "/\\.(mp4|mov|webm)/.test(document.body.innerText) && document.body.innerText.replace(/\\n/g, '')", 40, "danh sách file trong review")
        dup = [n for n in names if n in have]
        if dup:
            sys.exit(f"Review {review} đã có {', '.join(dup)}: không tải trùng. Link: {url}")
        goto_project(t, pid)
    t.call("Page.enable")
    t.call("Page.setInterceptFileChooserDialog", enabled=True)
    click(t, "[...document.querySelectorAll('.infinite-list-item')].find(r => (r.querySelector('a[href*=\"/sketch/\"]') || {}).href === "
          + json.dumps(url) + ").querySelector('.uploadButton')")
    wait(t, "!!document.querySelector('input[type=file]')", 15, "ô nhận file")
    root = t.call("DOM.getDocument")["root"]["nodeId"]
    node = t.call("DOM.querySelector", nodeId=root, selector="input[type=file]")["nodeId"]
    t.call("DOM.setFileInputFiles", nodeId=node, files=files)
    end = time.time() + 60 + sum(os.path.getsize(f) for f in files) / 2e5
    while time.time() < end and row()[0]["items"] < before + len(files):
        time.sleep(2)
    time.sleep(8)
    t.call("Page.navigate", url=url)
    time.sleep(3)
    ok = "(() => { const x = document.body.innerText.replace(/\\n/g, ''); return " + json.dumps(names) + ".every(n => x.includes(n)); })()"
    wait(t, ok, 60, "đủ tên video trong review (kiểm tay: " + url + ")")
    return {"du_an": pname, "du_an_id": pid, "review": review, "url": url, "files": names}


@contextlib.contextmanager
def one_at_a_time():
    """Nhiều Agent dùng chung một cửa sổ: xếp hàng."""
    import fcntl
    with open(os.path.join(PROFILE, ".ai_lock"), "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    cmd = a[0] if a else ""
    if cmd == "open":
        url = a[1] if len(a) > 1 else START
        if not is_ss(url):
            sys.exit("Chỉ mở trang syncsketch.com.")
        ensure_open(url)
        print("Cửa sổ Chrome của AI Animation đang mở.")
    elif cmd == "state":
        print(json.dumps(tab().js("""(() => { const vis = e => e.offsetParent !== null;
          return {url: location.origin + location.pathname + location.hash.split('?')[0], title: document.title,
            buttons: [...document.querySelectorAll('button,a,[role=button]')].filter(vis).map(e => (e.innerText || e.title || e.getAttribute('aria-label') || '').trim()).filter(Boolean).slice(0, 80),
            files: document.querySelectorAll('input[type=file]').length, password: !!document.querySelector('input[type=password]'),
            text: document.body.innerText.slice(0, 2500)}; })()"""), ensure_ascii=False, indent=1))
    elif cmd == "reviews" and len(a) == 2:
        ensure_open()
        with one_at_a_time():
            t = tab()
            pid, name = goto_project(t, a[1])
            print(json.dumps({"du_an": name, "du_an_id": pid, "reviews": t.js(ROWS)}, ensure_ascii=False, indent=1))
    elif cmd == "create-project" and len(a) in (2, 4) and a[1].strip() and (len(a) == 2 or a[2] == "--workspace"):
        ensure_open()
        with one_at_a_time():
            print(json.dumps(create_project(tab(), a[1].strip(), a[3] if len(a) == 4 else "Horus Animation"), ensure_ascii=False))
    elif cmd == "upload" and len(a) >= 4:
        files = [os.path.abspath(f) for f in a[3:]]
        for f in files:
            if not os.path.isfile(f) or os.path.splitext(f)[1].lower() not in (".mp4", ".mov", ".webm"):
                sys.exit(f"Không phải file video: {f}")
        ensure_open()
        with one_at_a_time():
            print(json.dumps(upload(tab(), a[1], a[2], files), ensure_ascii=False))
    elif cmd == "close":
        ts = tabs()
        if ts:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/version", timeout=5) as r:
                Tab(json.load(r)["webSocketDebuggerUrl"]).call("Browser.close")
        print("Đã đóng.")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
