"""WorkAI API: tạo task (issue), nhập kết quả, chuyển trạng thái."""
import html, re
from .common import ApiError, http, load_env


class WorkAI:
    def __init__(self, cfg=None):
        self.cfg = cfg or load_env()
        self.base = (self.cfg.get("WORKAI_BASE") or "https://workai-be.horusjsc.com").rstrip("/")
        self.token = self.cfg.get("WORKAI_TOKEN") or ""
        if not self.token:
            raise SystemExit("Thiếu WORKAI_TOKEN trong .env")

    def call(self, method, path, body=None, params=None):
        return http(method, self.base + path, self.token, body, params)

    def me(self):
        return self.call("GET", "/api/auth/me")["data"]["user"]

    def create_issue(self, summary, description="", hours=None):
        body = {"project_id": int(self.cfg.get("WORKAI_PROJECT_ID") or 59), "summary": summary[:250],
                "assignee_id": self.me()["id"]}
        if description:
            body["description"] = to_html(description)
        if hours:
            body["estimated_hours"] = hours
        r = self.call("POST", "/api/issues", body)
        return r.get("data", r)

    def issue(self, issue_id):
        r = self.call("GET", f"/api/issues/{issue_id}")
        return r.get("data", r)

    def set_result(self, issue_id, text):
        return self.call("PUT", f"/api/issues/{issue_id}", {"result": to_html(text)})

    def done(self, issue_id):
        """Đẩy issue sang Done (đi qua In Progress nếu cần). Trả trạng thái cuối."""
        for _ in range(4):
            t = self.call("GET", f"/api/issues/{issue_id}/transitions")
            if t.get("current_status") == "Done":
                return "Done"
            opts = {x["name"].lower(): x for x in t.get("transitions") or []}
            pick = opts.get("done") or opts.get("in progress")
            if not pick:
                raise ApiError(0, f"không có bước chuyển tới Done từ {t.get('current_status')}: {list(opts)}")
            self.call("POST", f"/api/issues/{issue_id}/transition", {"transition_id": pick["id"]})
        return self.issue(issue_id).get("status")


def to_html(text):
    """Văn bản thường -> HTML đơn giản (đoạn <p>, xuống dòng <br>)."""
    if "<p>" in text:
        return text
    paras = [p for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]
    return "".join("<p>" + html.escape(p).replace("\n", "<br>") + "</p>" for p in paras)
