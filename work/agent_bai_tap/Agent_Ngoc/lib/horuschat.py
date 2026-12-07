"""Horus Chat Developer API (Matrix homeserver phía sau): đọc sự kiện mới, gửi tin."""
import time, uuid
from urllib.parse import quote
from .common import ApiError, http, load_env


def q(s):
    return quote(s, safe="")


class HorusChat:
    def __init__(self, cfg=None):
        cfg = cfg or load_env()
        self.url = (cfg.get("HORUSCHAT_BASE_URL") or "https://chat.horusjsc.com").rstrip("/")
        self.key = cfg.get("HORUSCHAT_API_KEY") or ""
        if not self.key:
            raise SystemExit("Thiếu HORUSCHAT_API_KEY trong .env")

    def call(self, method, path, body=None, params=None, idempotent=False, timeout=60):
        hdr = {"Idempotency-Key": uuid.uuid4().hex} if idempotent else None
        return http(method, self.url + path, self.key, body, params, timeout, hdr)

    def me(self):
        return self.call("GET", "/v1/developer/me")

    def now_cursor(self):
        return self.call("GET", "/v1/developer/events", params={"after": "now", "wait": 0, "limit": 1}).get("next_cursor")

    def events(self, cursor, wait=0):
        """Sự kiện mới sau mốc `cursor`. Trả (danh sách, mốc mới). Mốc hết hạn thì đặt lại từ bây giờ."""
        try:
            r = self.call("GET", "/v1/developer/events", timeout=wait + 30, params={
                "after": cursor, "wait": wait, "limit": 200, "addressed_only": False, "include_own": True})
        except ApiError as e:
            if e.status == 410:
                return [], self.now_cursor()
            raise
        return r.get("events") or [], r.get("next_cursor") or cursor

    def send(self, room, text, thread=None):
        body = {"body": text, "msgtype": "m.text", "format": "markdown"}
        if thread:
            body["thread_root_event_id"] = thread
        return self.call("POST", f"/v1/developer/rooms/{q(room)}/messages", body=body, idempotent=True)

    def history(self, room, limit=20):
        return self.call("GET", f"/v1/developer/rooms/{q(room)}/history", params={"limit": limit})


def message_of(ev):
    """Rút gọn một sự kiện thành tin nhắn; None nếu không phải tin chữ."""
    m = ev.get("message") or {}
    if not m.get("body"):
        return None
    s = ev.get("sender") or {}
    return {"event_id": ev.get("event_id"), "room_id": ev.get("room_id"), "sender": s.get("user_id"),
            "name": s.get("display_name") or s.get("user_id"), "text": m["body"],
            "thread": m.get("thread_root_event_id"), "ts": ev.get("origin_ts")}
