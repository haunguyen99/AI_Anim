#!/usr/bin/python3
"""App nhỏ (cửa sổ GTK, Linux) bật / tắt Quản lý (lễ tân + bộ canh HorusChat) và từng Agent (phiên làm của mỗi việc).

  /usr/bin/python3 tools/ai_animation_app.py             # mở cửa sổ (python của hệ thống, vì cần GTK)
  /usr/bin/python3 tools/ai_animation_app.py --install   # thêm vào menu ứng dụng + màn hình desktop

App chỉ là nút bấm: mọi việc do tools/ai_animation.py làm (json | on | off | agent-on | agent-off).
"""
import json, os, shutil, subprocess, sys, threading

import gi
gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, Gio, GLib, Gtk, Pango  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PY = os.path.join(ROOT, ".venv", "bin", "python")
TOOL = os.path.join(ROOT, "tools", "ai_animation.py")
ICON = os.path.join(ROOT, "tools", "ai_animation_app.svg")
EVERY = 8  # giây giữa hai lần xem trạng thái

LOOK = {  # trạng thái -> (chữ cho Quản lý, chữ cho Agent, công tắc bật?, màu)
    "chạy": ("Đang trực HorusChat", "Đang làm", True, "ok"),
    "rảnh": ("Đã ngừng trực, bật lại để trực tiếp", "Đang chờ phản hồi", True, "idle"),
    "kẹt": ("Chờ anh cho phép, bấm Mở", "Chờ anh cho phép, bấm Mở", True, "warn"),
    "ngắt": ("Bị ngắt giữa chừng, bật lại", "Bị ngắt giữa chừng, bật lại", False, "bad"),
    "thiếu canh": ("Không nhận được tin, bật lại", "", False, "bad"),
    "dừng": ("Đang tắt", "Đang tắt", False, "off"),
    "không rõ": ("Không đọc được trạng thái", "Không đọc được trạng thái", False, "bad"),
}
CSS = b"""
.card { background: @theme_base_color; border: 1px solid alpha(@theme_fg_color, .14); border-radius: 8px; padding: 12px 14px; }
.name { font-weight: 600; }
.section { font-weight: 600; opacity: .75; }
.small { font-size: 90%; }
.ok { color: #2e9e5b; } .idle { color: #3f7fc4; } .warn { color: #c77b12; } .bad { color: #cf4436; } .off { opacity: .6; }
"""


def tool(*args, timeout=240):
    """Chạy tools/ai_animation.py; trả (ổn?, chữ in ra)."""
    try:
        p = subprocess.run([PY, "-I", TOOL, *args], capture_output=True, text=True, cwd=ROOT, timeout=timeout)
        return p.returncode == 0, (p.stdout if p.returncode == 0 else p.stderr or p.stdout).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, str(e)


def label(text, *classes, wrap=False):
    w = Gtk.Label(label=text, xalign=0)
    if wrap:
        w.set_line_wrap(True)
        w.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
        w.set_max_width_chars(44)
    for c in classes:
        w.get_style_context().add_class(c)
    return w


class Window(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="AI Animation", default_width=460, default_height=420)
        self.busy = {}      # khoá ("" = Quản lý, hoặc tên agent) -> chữ đang làm
        self.data = None
        self.loading = False
        self.shown = None
        if os.path.exists(ICON):
            self.set_icon_from_file(ICON)
        css = Gtk.CssProvider()
        css.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, margin=16)
        scroll = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        scroll.add(self.body)
        self.add(scroll)
        self.body.add(label("Đang xem trạng thái…", "off"))
        self.show_all()
        self.refresh()
        GLib.timeout_add_seconds(EVERY, self.refresh)

    # ---- trạng thái
    def refresh(self):
        if not self.loading:
            self.loading = True
            threading.Thread(target=self._load, daemon=True).start()
        return True

    def _load(self):
        ok, text = tool("json", timeout=60)
        try:
            data = json.loads(text) if ok else {"error": text}
        except ValueError:
            data = {"error": text}
        GLib.idle_add(self._loaded, data)

    def _loaded(self, data):
        self.loading = False
        self.data = data
        self.draw()

    # ---- vẽ
    def draw(self):
        now = json.dumps([self.data, self.busy], sort_keys=True)
        if now == self.shown or self.data is None:  # không đổi thì không vẽ lại (giữ con trỏ, cuộn)
            return
        self.shown = now
        for w in self.body.get_children():
            self.body.remove(w)
        d = self.data
        if d.get("error"):
            self.body.add(label("Không đọc được trạng thái", "name", "bad"))
            self.body.add(label(d["error"][-300:], "small", wrap=True))
            self.body.show_all()
            return
        self.body.add(label("Quản lý", "section"))
        other = d["duty"] and d["duty"] != d["host"]
        note = f"Máy trực đang là {d['duty']}" if other else ("Thiếu khoá " + ", ".join(d["missing"]) if d["missing"] else "")
        self.body.add(self.card("", "Lễ tân HorusChat", d["manager"], 0, note, d["manager_id"]))

        head = Gtk.Box(spacing=8, margin_top=12)
        head.pack_start(label("Agent", "section"), True, True, 0)
        live = [a["name"] for a in d["agents"] if LOOK.get(a["state"], LOOK["không rõ"])[2]]
        if len(live) > 1:
            b = Gtk.Button(label="Tắt hết Agent")
            b.connect("clicked", lambda *_: self.stop_all(live))
            head.pack_end(b, False, False, 0)
        self.body.add(head)
        if not d["agents"]:
            self.body.add(label("Chưa có việc nào. Khi có order trên HorusChat, Quản lý sẽ mở Agent ở đây.", "off", wrap=True))
        for a in d["agents"]:
            bits = [f"{a['pct']}%" if a.get("pct") is not None else "", a.get("progress") or "",
                    f"{a['queue']} tin đang chờ" if a["queue"] else ""]
            self.body.add(self.card(a["name"], a["title"], a["state"], 1, " · ".join(x for x in bits if x), a["id"]))
        self.body.show_all()

    def card(self, key, title, state, col, note, sid):
        look = LOOK.get(state, LOOK["không rõ"])
        on = look[2] and not (key == "" and state == "rảnh")
        row = Gtk.Box(spacing=12)
        row.get_style_context().add_class("card")
        texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        texts.add(label(title, "name", wrap=True))
        texts.add(label(self.busy.get(key) or look[col], "small", "idle" if key in self.busy else look[3], wrap=True))
        if note:
            n = label(note, "small", "off", wrap=True)
            n.set_lines(3)
            n.set_ellipsize(Pango.EllipsizeMode.END)
            n.set_tooltip_text(note)
            texts.add(n)
        row.pack_start(texts, True, True, 0)
        sw = Gtk.Switch(active=on, valign=Gtk.Align.CENTER, sensitive=key not in self.busy)
        sw.get_accessible().set_name("Bật / tắt " + title)
        sw.connect("state-set", self.toggled, key, title)
        row.pack_end(sw, False, False, 0)
        if sid and state in ("chạy", "rảnh", "kẹt"):
            b = Gtk.Button(label="Mở", valign=Gtk.Align.CENTER, tooltip_text="Mở cửa sổ để gõ trực tiếp với phiên này")
            b.connect("clicked", lambda *_: self.attach(sid))
            row.pack_end(b, False, False, 0)
        return row

    # ---- bấm
    def toggled(self, sw, on, key, title):
        if key:
            self.do(key, "Đang bật…" if on else "Đang tắt…", "agent-on" if on else "agent-off", key)
        elif not on:
            self.do("", "Đang tắt…", "off")
        else:
            args = ["on"]
            duty = self.data.get("duty")
            if duty and duty != self.data["host"]:
                if not self.ask(f"Chuyển quyền trực từ {duty} sang máy này?",
                                "Chỉ chuyển khi lễ tân ở máy kia đã tắt. Hai máy cùng trực sẽ trả lời trùng và mở trùng việc.", "Chuyển sang máy này"):
                    self.shown = None
                    GLib.idle_add(self.draw)
                    return True
                args.append("--take")
            self.do("", "Đang bật, khoảng 15 giây…", *args)
        return True  # công tắc chỉ đổi theo trạng thái thật

    def do(self, key, text, *args):
        self.busy[key] = text
        GLib.idle_add(self.draw)

        def work():
            ok, out = tool(*args)
            _, js = tool("json", timeout=60)
            GLib.idle_add(done, ok, out, js)

        def done(ok, out, js):
            self.busy.pop(key, None)
            self.shown = None
            try:
                self.data = json.loads(js)
            except ValueError:
                pass
            self.draw()
            if not ok:
                self.ask("Chưa làm được", out[-400:], None)
        threading.Thread(target=work, daemon=True).start()

    def stop_all(self, names):
        if self.ask(f"Tắt {len(names)} Agent?", "Việc đang làm dở sẽ dừng. Bật lại thì Agent làm tiếp từ chỗ đó.", "Tắt hết"):
            for n in names:
                if n not in self.busy:
                    self.do(n, "Đang tắt…", "agent-off", n)

    def ask(self, title, text, yes):
        m = Gtk.MessageDialog(transient_for=self, modal=True, text=title, secondary_text=text,
                              message_type=Gtk.MessageType.QUESTION if yes else Gtk.MessageType.WARNING)
        m.add_button("Huỷ" if yes else "Đóng", Gtk.ResponseType.CANCEL)
        if yes:
            m.add_button(yes, Gtk.ResponseType.OK)
        r = m.run()
        m.destroy()
        return r == Gtk.ResponseType.OK

    def attach(self, sid):
        claude = shutil.which("claude") or os.path.expanduser("~/.local/bin/claude")
        term = shutil.which("gnome-terminal")
        cmd = [term, "--working-directory=" + ROOT, "--"] if term else ["x-terminal-emulator", "-e"]
        try:
            subprocess.Popen(cmd + [claude, "attach", sid], cwd=ROOT, start_new_session=True)
        except OSError as e:
            self.ask("Không mở được terminal", str(e), None)


def install():
    text = ("[Desktop Entry]\nType=Application\nName=AI Animation\nComment=Bật / tắt Quản lý và Agent\n"
            f'Exec=/usr/bin/python3 "{os.path.abspath(__file__)}"\nIcon={ICON}\nTerminal=false\nCategories=Graphics;\n'
            "StartupWMClass=ai_animation_app.py\n")
    desk = subprocess.run(["xdg-user-dir", "DESKTOP"], capture_output=True, text=True).stdout.strip() or os.path.expanduser("~/Desktop")
    for d in (os.path.expanduser("~/.local/share/applications"), desk):
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, "ai-animation-control.desktop")
        with open(p, "w", encoding="utf8") as f:
            f.write(text)
        os.chmod(p, 0o755)
        subprocess.run(["gio", "set", p, "metadata::trusted", "true"], capture_output=True)
        print("Đã thêm:", p)


if __name__ == "__main__":
    if "--install" in sys.argv:
        install()
    else:
        app = Gtk.Application(application_id="com.horus.AIAnimationControl", flags=Gio.ApplicationFlags.FLAGS_NONE)
        app.connect("activate", lambda a: (a.get_active_window() or Window(a)).present())
        app.run(None)
