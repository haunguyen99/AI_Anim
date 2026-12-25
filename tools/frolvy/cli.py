"""Đầu mối dòng lệnh đa nền tảng (Windows + Linux) để gọi Frolvy qua cổng MCP.

Cách dùng:
  python -I tools/frolvy/cli.py <cổng> <script.py|-> [--timeout 900]
  python -I tools/frolvy/cli.py <cổng> --tool get_scene_info
  python -I tools/frolvy/cli.py <cổng> --tool get_viewport_screenshot --out snap.png
  python -I tools/frolvy/cli.py [cổng] scene | keys <tên> | clear <tên> | reset <tên>
"""
import argparse
import os
import subprocess
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
ONE_SHOT = {"scene", "keys", "clear", "reset"}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0

    # Một lệnh nhanh (scene / keys / clear / reset): dùng frolvy_port.py trên cả Win và Linux
    if argv[0] in ONE_SHOT or (len(argv) >= 2 and argv[0].isdigit() and argv[1] in ONE_SHOT):
        cmd = [sys.executable, "-I", os.path.join(HERE, "frolvy_port.py"), *argv]
        return subprocess.call(cmd)

    # Gọi --tool cụ thể (get_scene_info, get_viewport_screenshot...)
    if "--tool" in argv:
        if os.name != "nt":
            # frolvy_call.py cần <cổng> <src|-> trước các cờ
            port = argv[0]
            rest = argv[1:]
            src = "-" if not rest or rest[0].startswith("-") else rest.pop(0)
            cmd = [sys.executable, "-I", os.path.join(HERE, "frolvy_call.py"), port, src, *rest]
            return subprocess.call(cmd)
        # Windows: dùng trực tiếp frolvy_port.py cho execute_code hoặc gọi MCP tool qua JSON-RPC
        ap = argparse.ArgumentParser(prog="tools/frolvy/cli.py")
        ap.add_argument("port")
        ap.add_argument("--tool", required=True)
        ap.add_argument("--out")
        ap.add_argument("--args", default="{}")
        ap.add_argument("--timeout", type=int, default=900)
        a = ap.parse_args(argv)
        import base64, json
        sys.path.insert(0, HERE)
        import frolvy_port
        if a.tool == "execute_code":
            code = sys.stdin.read()
            res = frolvy_port.call(a.port, code, timeout=a.timeout)
            return frolvy_port.show(res)
        # Gọi tool khác qua Frolvy-mcp.exe
        env = dict(os.environ, DCC_MCP_PORT=str(a.port))
        p = subprocess.Popen([frolvy_port.EXE], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env)
        def send(m): p.stdin.write((json.dumps(m) + "\n").encode("utf-8")); p.stdin.flush()
        def recv(i):
            while True:
                line = p.stdout.readline()
                if not line: raise RuntimeError("Frolvy-mcp closed")
                m = json.loads(line)
                if m.get("id") == i: return m
        try:
            send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "frolvy-cli", "version": "1"}}})
            recv(1)
            send({"jsonrpc": "2.0", "method": "notifications/initialized"})
            send({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": a.tool, "arguments": json.loads(a.args)}})
            res = recv(2).get("result") or {}
        finally:
            p.kill()
        for c in (res.get("content") if isinstance(res, dict) else []) or []:
            if c.get("type") == "image" and a.out:
                with open(a.out, "wb") as f:
                    f.write(base64.b64decode(c["data"]))
                print("ok", a.out)
            elif c.get("type") == "text":
                print(c["text"])
        return 0

    # Mặc định: chạy script Python trong Frolvy
    runner = "frolvy_port.py" if os.name == "nt" else "frolvy_call.py"
    cmd = [sys.executable, "-I", os.path.join(HERE, runner), *argv]
    return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main())
