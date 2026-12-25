#!/usr/bin/env python3
"""Tạo hoặc sửa một ảnh bằng gpt-image-2.6 qua API của team (cùng địa chỉ + khoá đã cấu hình cho Claude Code trên máy).

  .venv/Scripts/python.exe -I tools/gpt_image.py --prompt "..." --out work/x/anh.png
  .venv/Scripts/python.exe -I tools/gpt_image.py --prompt "..." --image goc.png [--image ref.png] --out work/x/moi.png
  .venv/Scripts/python.exe -I tools/gpt_image.py --check        # máy này dùng được chưa; không vẽ, không tốn lượt, không in khoá

--size auto | 1024x1024 | 1536x1024 | 1024x1536; --quality auto | low | medium | high. Khoảng 1 phút / ảnh. Không ghi đè file đã có.
Địa chỉ + khoá: đọc mục env trong ~/.claude/settings.json, rồi tới biến môi trường. Mỗi nơi tìm hai cặp theo thứ tự:
  GPT_IMAGE_BASE_URL + GPT_IMAGE_AUTH_TOKEN   (chỉ cho ảnh; máy đăng nhập Claude bằng tài khoản thường thì đặt cặp này, Claude giữ nguyên)
  ANTHROPIC_BASE_URL + ANTHROPIC_AUTH_TOKEN   (máy chạy Claude Code bằng API của team: có sẵn, không phải cài gì)
Khoá không bao giờ được in ra hay ghi vào repo.
"""
import argparse
import base64
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid

MODEL = "gpt-image-2.6"
SETTINGS = os.path.join(os.path.expanduser("~"), ".claude", "settings.json")
PAIRS = (("GPT_IMAGE_BASE_URL", "GPT_IMAGE_AUTH_TOKEN"), ("ANTHROPIC_BASE_URL", "ANTHROPIC_AUTH_TOKEN"))


def find_config():
    """(url, key, tên cặp biến, nơi đọc) hoặc None. Địa chỉ và khoá luôn lấy cùng một nơi: khoá không bao giờ gửi tới máy chủ khác."""
    env = {}
    try:
        with open(SETTINGS, encoding="utf-8-sig") as f:   # PowerShell hay ghi kèm BOM
            env = json.load(f).get("env") or {}
    except (OSError, ValueError, AttributeError):
        pass
    for src, where in ((env, "~/.claude/settings.json"), (os.environ, "biến môi trường")):
        for u, k in PAIRS:
            url, key = src.get(u), src.get(k)
            if not (url and key):
                continue
            host = (urllib.parse.urlsplit(url).hostname or "").lower()
            if host == "anthropic.com" or host.endswith(".anthropic.com"):   # API gốc của Anthropic không có model ảnh
                continue
            return url.rstrip("/"), key, u, where
    return None


def configured():
    return find_config() is not None


def config():
    c = find_config()
    if not c:
        sys.exit("Máy này chưa nối gpt-image: thiếu địa chỉ + khoá API của team. Chạy tools/gpt_image.py --check để xem cách đặt.")
    return c[0], c[1]


HOWTO = """Cách nối (một lần cho mỗi máy, khoá xin lead, không gửi lên chat chung, không ghi vào repo):
  mở file %s, thêm vào mục "env" hai dòng (chưa có file thì tạo, nội dung {"env": {hai dòng đó}}):
    "GPT_IMAGE_BASE_URL": "<địa chỉ API của team, xem docs/vscode_pilot.md mục 7>",
    "GPT_IMAGE_AUTH_TOKEN": "<khoá lead cấp>"
  Hai dòng này chỉ dùng để vẽ ảnh, không đổi cách đăng nhập Claude. Rồi chạy lại lệnh kiểm.""" % SETTINGS


def check(timeout=15):
    """(ok, câu báo). Chỉ hỏi danh sách model, không vẽ ảnh."""
    c = find_config()
    if not c:
        bad = ""
        try:
            with open(SETTINGS, encoding="utf-8-sig") as f:
                json.load(f)
        except ValueError:
            bad = "File settings.json đang hỏng (sai dấu phẩy / ngoặc), không đọc được: sửa trước.\n"
        except OSError:
            pass
        return False, "Chưa nối gpt-image: máy này không có địa chỉ + khoá API của team.\n" + bad + HOWTO
    url, key, pair, where = c
    src = "cấu hình %s ở %s" % (pair.rsplit("_BASE", 1)[0], where)
    req = urllib.request.Request(url + "/v1/models", headers={"Authorization": "Bearer " + key})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            ids = [m.get("id") for m in json.load(r).get("data") or []]
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            return False, "Khoá bị từ chối (%s): xin lead khoá mới." % src
        return False, "API của team trả lỗi HTTP %d khi hỏi danh sách model (%s): thử lại sau, hoặc báo lead." % (e.code, src)
    except (OSError, ValueError):
        return False, ("Không nối được tới API của team (%s). Đang ở ngoài công ty mà địa chỉ là mạng LAN thì đổi sang địa chỉ public "
                       "(docs/vscode_pilot.md mục 7)." % src)
    if MODEL not in ids:
        return False, "Nối được API (%s) nhưng khoá này chưa có model %s: nhờ lead cấp quyền." % (src, MODEL)
    return True, "gpt-image dùng được (%s, có model %s)." % (src, MODEL)


def multipart(fields, images):
    b = uuid.uuid4().hex
    out = []
    for k, v in fields.items():
        out.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    for i, path in enumerate(images):
        mime = mimetypes.guess_type(path)[0] or "image/png"
        ext = os.path.splitext(path)[1] or ".png"
        with open(path, "rb") as f:
            data = f.read()
        out.append(
            f'--{b}\r\nContent-Disposition: form-data; name="image[]"; filename="image{i}{ext}"\r\n'
            f"Content-Type: {mime}\r\n\r\n".encode() + data + b"\r\n")
    out.append(f"--{b}--\r\n".encode())
    return b"".join(out), f"multipart/form-data; boundary={b}"


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--check", action="store_true")
    p.add_argument("--prompt")
    p.add_argument("--out")
    p.add_argument("--image", action="append", default=[])
    p.add_argument("--size", default="auto")
    p.add_argument("--quality", default="auto", choices=["auto", "low", "medium", "high"])
    a = p.parse_args()

    if a.check:
        ok, msg = check()
        print(msg)
        sys.exit(0 if ok else 1)
    if not a.prompt or not a.out:
        p.error("cần --prompt và --out")
    if os.path.exists(a.out):
        sys.exit(f"Không ghi đè file đã có: {a.out}")
    url, key = config()
    fields = {"model": MODEL, "prompt": a.prompt, "size": a.size, "quality": a.quality}
    if a.image:
        path = "/v1/images/edits"
        body, ctype = multipart(fields, a.image)
    else:
        path = "/v1/images/generations"
        body, ctype = json.dumps(fields).encode(), "application/json"
    req = urllib.request.Request(url + path, data=body, headers={
        "Authorization": f"Bearer {key}", "Content-Type": ctype})
    try:
        with urllib.request.urlopen(req, timeout=580) as r:
            res = json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: " + e.read().decode(errors="replace")[:1000].replace(key, "***"))
    except OSError as e:
        sys.exit(f"Không nối được: {e}")

    data = res.get("data") or []
    if not data or not data[0].get("b64_json"):
        sys.exit("API không trả ảnh nào")
    img = base64.b64decode(data[0]["b64_json"])
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "xb") as f:
        f.write(img)
    print(f"Saved {os.path.abspath(a.out)} ({len(img)} bytes, size {res.get('size')}, "
          f"quality {res.get('quality')}, format {res.get('output_format')})")


if __name__ == "__main__":
    main()
