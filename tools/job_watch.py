"""Đọc nhật ký phiên Claude đang làm một việc -> chuỗi hoạt động dễ hiểu cho trang xem trực tiếp (tools/job_live.py).
Chỉ trả: loại việc, câu mô tả có sẵn trong bảng, thời điểm, hình phiên đã mở xem. KHÔNG bao giờ trả lệnh, đường dẫn, lời trò chuyện hay suy nghĩ.
Hình chỉ lấy khi file nằm trong thư mục của chính việc đó (work/_inbox/<id>, thư mục tạm của phiên).
"""
import base64
import glob
import hashlib
import io
import json
import os
import re
import threading
from datetime import datetime

HOME = os.path.expanduser("~/.claude")
IMG = (".png", ".jpg", ".jpeg", ".webp")
# (loại, câu cho người xem, mẫu tìm trong lệnh); xét từ trên xuống
RULES = [
    ("wait", "Đang chờ", r"\bsleep \d{3}"),
    ("draw", "Vẽ bù phần bị che", r"gen\.py\b|bg\.py\b|run_gen|gpt[_-]image|codex_img"),
    ("build", "Dựng thử chuyển động và xem từng khung", r"render\.py|idle_cfg|idle_engine|active_engine|spine_live_cmd|playblast|ffmpeg"),
    ("build", "Gắn xương và lưới", r"rig_cfg|rig_kit|mesh_check|rig_demo|bind_skin|frolvy"),
    ("cut", "Tách và ghép các lớp", r"/tach/|seg\.py|order_check|part_check|part_table|partkit|export_psd|/lop\b|parts\.json|base\.py"),
    ("cut", "Chỉnh hình", r"from PIL|import cv2|Image\.open"),
]
AFTER = {"draw": "Soi lại hình vừa vẽ", "build": "Soi từng khung chuyển động", "cut": "Soi mép và hình từng lớp"}


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def classify(name, i):
    if name in ("Bash", "PowerShell"):
        c = str(i.get("command", ""))
        for k, t, rx in RULES:
            if re.search(rx, c):
                return k, t
        return "read", "Đọc ghi chú và công cụ"
    if name in ("Agent", "Task"):
        d = str(i.get("subagent_type", ""))
        return ("review", "Director đang chấm") if "director" in d else ("build", "Chia việc cho trợ lý")
    if name in ("Edit", "Write", "NotebookEdit"):
        return "build", "Viết các bước dựng"
    if "frolvy" in name or "spine" in name:
        return "build", "Chỉnh trong phần mềm dựng"
    return "read", "Đọc ghi chú và công cụ"


class Watch:
    """một phiên + các agent phụ của nó; poll() đọc phần mới của nhật ký."""

    def __init__(self, session, jid, root, out):
        self.sid, self.out = session, out
        self.roots = [os.path.join(root, "work", "_inbox", jid) + os.sep, os.path.join(HOME, "jobs", session[:8]) + os.sep]
        self.files, self.acts, self.open, self.last = {}, [], {}, {}
        self.kind = {}
        self.lock, self.busy, self.ready = threading.Lock(), False, False

    def main_file(self):
        f = [p for p in glob.glob(os.path.join(HOME, "projects", "*", glob.escape(self.sid) + "*.jsonl"))]
        return max(f, key=os.path.getmtime) if f else None

    def poll(self):
        """không chặn người xem: đọc ở luồng riêng, mỗi lúc một luồng."""
        with self.lock:
            if self.busy:
                return
            self.busy = True
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        try:
            m = self.main_file()
            if m:
                self._read(m, "ai")
                for s in sorted(glob.glob(os.path.join(m[:-6], "subagents", "*.jsonl"))):
                    try:
                        meta = json.load(open(s[:-6] + ".meta.json", encoding="utf-8"))
                    except (OSError, ValueError):
                        meta = {}
                    self._read(s, "director" if "director" in json.dumps(meta) else "helper")
                self.ready = True
        finally:
            self.busy = False

    def _read(self, path, who):
        pos = self.files.get(path, 0)
        if os.path.getsize(path) <= pos:
            return
        with open(path, "rb") as f:
            f.seek(pos)
            for ln in f:
                if not ln.endswith(b"\n"):
                    break   # dòng đang ghi dở, lần sau đọc lại
                pos += len(ln)
                if b'"timestamp"' not in ln or (b'"tool_use"' not in ln and b'"tool_result"' not in ln and b'"assistant"' not in ln):
                    continue
                try:
                    self._row(json.loads(ln), who)
                except (ValueError, KeyError, TypeError, AttributeError):
                    pass
        self.files[path] = pos

    def _row(self, r, who):
        if r.get("type") not in ("assistant", "user"):
            return
        t, msg = ts(r["timestamp"]), r["message"]
        body = msg.get("content")
        self.last[who] = (t, r["type"] == "assistant" and msg.get("stop_reason") == "end_turn")
        for c in body if isinstance(body, list) else []:
            if c.get("type") == "tool_use":
                n, i = c["name"], c.get("input") or {}
                p = str(i.get("file_path", ""))
                look = n == "Read" and p.lower().endswith(IMG)
                mine = look and any(os.path.realpath(p).startswith(q) for q in self.roots)
                if look:
                    k, text = "look", AFTER.get(self.kind.get(who), "Soi kỹ hình")
                else:
                    k, text = classify(n, i)
                    if k in AFTER:
                        self.kind[who] = k
                if who == "director":
                    k, text = "review", "Director soi hình" if look else "Director đang chấm"
                a = dict(a=t, b=None, k=k, t=text, f=None, w=who)
                with self.lock:
                    self.acts.append(a)
                    self.open[c["id"]] = (a, mine)
            elif c.get("type") == "tool_result":
                a, mine = self.open.pop(c.get("tool_use_id"), (None, False))
                if a is None:
                    continue
                if mine:
                    for z in c.get("content") if isinstance(c.get("content"), list) else []:
                        if z.get("type") == "image" and (z.get("source") or {}).get("data"):
                            a["f"] = self._save(z["source"]["data"])
                a["b"] = max(t, a["a"])

    def _save(self, data):
        from PIL import Image
        name = "a_%s.webp" % hashlib.sha1(data.encode()).hexdigest()[:16]
        p = os.path.join(self.out, name)
        if not os.path.exists(p):
            im = Image.open(io.BytesIO(base64.b64decode(data)))
            im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
            im.thumbnail((1200, 1200), Image.LANCZOS)
            im.save(p + ".tmp", "WEBP", quality=82)
            os.replace(p + ".tmp", p)
        return name

    def view(self, now):
        """{acts, live}; khoảng trống giữa hai thao tác = đang nghĩ. Agent chính dừng mà Director / trợ lý còn chạy thì vẫn là đang làm."""
        with self.lock:
            acts = sorted((dict(a) for a in self.acts), key=lambda z: z["a"])
            opened = sorted((a for a, _ in self.open.values()), key=lambda z: z["a"])
        idle = {"ai": ("think", "Nghĩ cách làm"), "director": ("review", "Director đang chấm"), "helper": ("build", "Trợ lý đang làm")}
        out, end = [], {}
        for a in acts:
            w = a["w"]
            e = end.get(w)
            if e is not None and 3 < a["a"] - e < 300:
                out.append(dict(a=e, b=a["a"], k=idle[w][0], t=idle[w][1], f=None))
            out.append(a)
            end[w] = max(e or 0, a["b"] or a["a"])
        lives = [dict(k=a["k"], t=a["t"], a=a["a"]) for a in opened if a["k"] != "wait" and now - a["a"] < 1800]
        for w, (t, done) in self.last.items():
            if not done and now - t < 600 and not any(a["w"] == w for a in opened):
                lives.append(dict(k=idle[w][0], t=idle[w][1], a=t))
                if end.get(w) and now - end[w] > 3:
                    out.append(dict(a=max(end[w], t), b=None, k=idle[w][0], t=idle[w][1], f=None))
        # việc thật ưu tiên hơn "nghĩ"; cùng loại thì lấy cái mới nhất
        live = max(lives, key=lambda z: (z["k"] != "think", z["a"])) if lives else dict(
            k="rest", t="Chờ bước tiếp theo", a=max([v[0] for v in self.last.values()] or [now]))
        for a in out:
            a.pop("w", None)
            if a["b"] is None and live["k"] == "rest":
                a["b"] = a["a"] + 5
        return dict(acts=sorted(out, key=lambda z: z["a"]), live=live)

    def names(self):
        with self.lock:
            return {a["f"] for a in self.acts if a["f"]}
