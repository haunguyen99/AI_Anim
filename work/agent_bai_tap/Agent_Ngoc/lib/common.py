"""Đọc cấu hình (.env + biến môi trường) và gọi HTTP bằng thư viện chuẩn."""
import json, os, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_env():
    cfg = {}
    f = ROOT / ".env"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                cfg[k.strip()] = v.strip().strip('"').strip("'")
    for k, v in os.environ.items():
        if k.startswith(("HORUSCHAT_", "WORKAI_", "OWNER_", "WATCH_", "REPLY_", "POLL_", "CLAUDE_", "DRY_RUN")):
            cfg[k] = v
    return cfg


class ApiError(RuntimeError):
    def __init__(self, status, msg, retry_after=0):
        super().__init__(f"HTTP {status}: {msg}")
        self.status, self.retry_after = status, retry_after


def http(method, url, token, body=None, params=None, timeout=60, extra_headers=None):
    if params:
        from urllib.parse import urlencode
        pairs = [(k, str(v).lower() if isinstance(v, bool) else str(v)) for k, v in params.items() if v not in (None, "")]
        url += "?" + urlencode(pairs)
    data = None if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Bearer " + token)
    req.add_header("Accept", "application/json")
    req.add_header("User-Agent", "AnimBriefAgent/1.0")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    for k, v in (extra_headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        txt = e.read().decode("utf-8", "replace")
        try:
            j = json.loads(txt)
            txt = j.get("error") or j.get("message") or txt
        except ValueError:
            pass
        raise ApiError(e.code, str(txt)[:300], float(e.headers.get("Retry-After") or 0)) from None
    except (urllib.error.URLError, OSError) as e:
        raise ApiError(0, f"không kết nối được {url.split('?')[0]}: {e}") from None
    return json.loads(raw) if raw else {}
