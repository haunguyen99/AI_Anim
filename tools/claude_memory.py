"""Sao lưu / khôi phục bộ nhớ Claude Code của dự án, để đổi tài khoản / máy vẫn giữ.

Bộ nhớ Claude nằm ngoài dự án: ~/.claude/projects/<tên thư mục dự án>/memory/.
Script chép nó vào .claude/memory_store/ (nằm trong git của dự án) và chép ngược lại.

  python tools/claude_memory.py backup              # máy cũ: memory -> .claude/memory_store
  python tools/claude_memory.py backup --sessions   # thêm zip lịch sử phiên (to, ~500 MB) ra work/_claude_sessions.zip
  python tools/claude_memory.py restore             # máy / tài khoản mới: .claude/memory_store -> memory
  python tools/claude_memory.py status              # so hai bên
Kèm cấu hình MCP: .mcp.json + .claude/settings.local.json -> .claude/mcp_store (git),
khoá .env của MCP chat -> .claude/mcp_store/secrets (git bỏ qua). restore chỉ ghi file MCP còn thiếu, --force ghi đè.

  python tools/claude_memory.py prune               # dọn file đã bỏ (cũng tự chạy trong backup / restore)
Restore chỉ ghi thêm / ghi đè file cùng tên. Riêng file có tên trong .claude/memory_store/retired.txt (đã gộp / bỏ) thì bị
dọn ở cả hai bên: CHUYỂN vào work/store/_sys/retired/ (không xoá hẳn), bỏ dòng trong MEMORY.md, và ghi việc xoá vào git
trên máy (commit chỉ gồm các file đó) để lịch tự đẩy không đưa chúng lên GitHub lại.
Backup không ghi đè bản mới trong repo bằng bản cũ còn ở bộ nhớ phiên (so với lịch sử git của file).
MEMORY.md (chỉ mục) được gộp theo dòng, không ghi đè.
"""
import argparse
import re
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / ".claude" / "memory_store"
CLAUDE_HOME = Path.home() / ".claude"


def project_slug(p: Path) -> str:
    # Claude Code đặt tên thư mục: mọi ký tự không phải chữ/số thành "-" (E:\AI Animation -> E--AI-Animation)
    return re.sub(r"[^A-Za-z0-9]", "-", str(p))


def live_dir() -> Path:
    return CLAUDE_HOME / "projects" / project_slug(ROOT) / "memory"


def files(d: Path):
    return {f.relative_to(d).as_posix(): f for f in d.rglob("*") if f.is_file() and f.name != RETIRED.name} if d.exists() else {}


RETIRED = STORE / "retired.txt"
RETIRED_KEEP = ROOT / "work" / "store" / "_sys" / "retired"
MEM_PREFIX = ".claude/memory_store/"


def git(*a):
    try:
        return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, timeout=60)
    except Exception:
        return None


def retired():
    """Đường dẫn (theo gốc repo) của file đã bỏ. Chỉ nhận file trong .claude/, không nhận '..'."""
    if not RETIRED.exists():
        return []
    ls = [l.strip() for l in RETIRED.read_text(encoding="utf-8").splitlines()]
    return [l for l in ls if l.startswith(".claude/") and ".." not in l and not l.endswith(("MEMORY.md", "retired.txt"))]


def clean_index(d: Path, gone):
    """Bỏ dòng MEMORY.md trỏ tới file đã bỏ."""
    idx = d / "MEMORY.md"
    if not idx.exists():
        return
    old = idx.read_text(encoding="utf-8").splitlines()
    new = [l for l in old if not any(m in gone for m in re.findall(r"\]\(([^)]+\.md)\)", l))]
    if new != old:
        idx.write_text("\n".join(new) + "\n", encoding="utf-8", newline="\n")


def prune() -> int:
    """Dọn file đã bỏ ở repo + bộ nhớ phiên. Trả số file đã chuyển đi."""
    paths = retired()
    if not paths:
        return 0
    n, live = 0, live_dir()
    stamp = time.strftime("%Y%m%d_%H%M%S")
    for p in paths:
        places = [("repo", ROOT / p)]
        if p.startswith(MEM_PREFIX):
            places.append(("memory", live / p[len(MEM_PREFIX):]))
        for side, f in places:
            if f.is_file():
                to = RETIRED_KEEP / stamp / side / p
                to.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(f), str(to))
                n += 1
    gone = {p[len(MEM_PREFIX):] for p in paths if p.startswith(MEM_PREFIX)}
    for d in (STORE, live):
        clean_index(d, gone)
    r = git("ls-files", "-z", "--", *paths)
    tracked = [x for x in (r.stdout.decode("utf-8", "replace").split("\0") if r and r.returncode == 0 else []) if x]
    if tracked and not (ROOT / ".git" / "MERGE_HEAD").exists():
        git("commit", "-q", "-o", "-m", f"knowledge: bỏ {len(tracked)} file đã gộp (retired.txt)\n\nCo-Authored-By: Claude Code <noreply@anthropic.com>", "--", *tracked)
    if n:
        print(f"Đã dọn {n} file kiến thức cũ đã gộp / bỏ -> {RETIRED_KEEP / stamp} (lấy lại được)")
    return n


def is_old_version(rel: str, data: bytes) -> bool:
    """Nội dung này trùng một bản CŨ của file trong git (bộ nhớ phiên chưa cập nhật)?"""
    norm = lambda b: b.replace(b"\r\n", b"\n")
    r = git("log", "--format=%H", "--", MEM_PREFIX + rel)
    for c in (r.stdout.decode().split() if r and r.returncode == 0 else []):
        b = git("show", f"{c}:{MEM_PREFIX}{rel}")
        if b and b.returncode == 0 and norm(b.stdout) == norm(data):
            return True
    return False


def merge_index(src: Path, dst: Path) -> bool:
    """Gộp MEMORY.md: giữ mọi dòng của đích, thêm dòng mới của nguồn (theo file được trỏ tới).
    Tránh việc máy ít memory ghi đè làm mất chỉ mục của cả team."""
    def key(line):
        m = re.search(r"\]\(([^)]+)\)", line)
        return m.group(1) if m else line.strip()
    old = dst.read_text(encoding="utf-8").splitlines() if dst.exists() else []
    seen = {key(l) for l in old if l.strip()}
    add = [l for l in src.read_text(encoding="utf-8").splitlines() if l.strip() and key(l) not in seen]
    if not add and dst.exists():
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text("\n".join([l for l in old if l.strip()] + add) + "\n", encoding="utf-8", newline="\n")
    return True


def copy_all(src: Path, dst: Path) -> int:
    n = 0
    for rel, f in files(src).items():
        t = dst / rel
        if rel == "MEMORY.md":
            n += merge_index(f, t)
            continue
        if t.exists() and t.read_bytes() == f.read_bytes():
            continue
        if dst == STORE and t.exists() and is_old_version(rel, f.read_bytes()):
            shutil.copy2(t, f)          # bộ nhớ phiên còn bản cũ: cập nhật nó, không đè bản mới
            continue
        t.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, t)
        n += 1
    return n


MCP_STORE = ROOT / ".claude" / "mcp_store"
# cấu hình MCP + quyền của dự án (không có khoá) -> commit vào git
MCP_FILES = [".mcp.json", ".claude/settings.local.json"]
# khoá của MCP chat -> mcp_store/secrets (git bỏ qua, chỉ đi theo khi chép thư mục)
MCP_SECRETS = ["tools/horuschat_mcp/.env", "tools/rocketchat_mcp/.env"]


def mcp_pairs():
    for rel in MCP_FILES:
        yield ROOT / rel, MCP_STORE / rel
    for rel in MCP_SECRETS:
        yield ROOT / rel, MCP_STORE / "secrets" / rel


def mcp_backup():
    (MCP_STORE / "secrets").mkdir(parents=True, exist_ok=True)
    (MCP_STORE / ".gitignore").write_text("secrets/\n", encoding="utf-8")
    n = 0
    for live, store in mcp_pairs():
        if live.exists():
            store.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(live, store)
            n += 1
        else:
            print("  không thấy:", live.relative_to(ROOT))
    print(f"MCP: đã lưu {n} file -> {MCP_STORE}")


def mcp_restore(force: bool):
    for live, store in mcp_pairs():
        rel = live.relative_to(ROOT)
        if not store.exists():
            print("  chưa có bản lưu:", rel)
        elif live.exists() and live.read_bytes() != store.read_bytes() and not force:
            print("  giữ bản đang có (khác bản lưu, thêm --force để ghi đè):", rel)
        elif not live.exists() or force:
            live.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(store, live)
            print("  đã khôi phục:", rel)
    print("MCP: nhớ cài uv + Frolvy (C:/Program Files/Frolvy) trên máy mới; ComfyUI exe nằm sẵn trong ComfyUIMCP/")


def status():
    a, b = files(live_dir()), files(STORE)
    print(f"memory : {live_dir()}  ({len(a)} file)")
    print(f"store  : {STORE}  ({len(b)} file)")
    only_a = sorted(set(a) - set(b))
    only_b = sorted(set(b) - set(a))
    diff = sorted(k for k in set(a) & set(b) if a[k].read_bytes() != b[k].read_bytes())
    for k in only_a:
        print("  chỉ ở memory:", k)
    for k in only_b:
        print("  chỉ ở store :", k)
    for k in diff:
        print("  khác nhau   :", k)
    if not (only_a or only_b or diff):
        print("  hai bên khớp")
    for live, store in mcp_pairs():
        st = "thiếu bản lưu" if not store.exists() else ("khớp" if live.exists() and live.read_bytes() == store.read_bytes() else "khác")
        print(f"  MCP {live.relative_to(ROOT)}: {st}")


def backup(with_sessions: bool):
    src = live_dir()
    if not src.exists():
        sys.exit(f"Không thấy bộ nhớ ở {src}")
    prune()
    n = copy_all(src, STORE)
    print(f"Đã chép {n} file thay đổi -> {STORE} (tổng {len(files(STORE))})")
    mcp_backup()
    if with_sessions:
        out = ROOT / "work" / "_claude_sessions.zip"
        proj = src.parent
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for f in proj.rglob("*"):
                if f.is_file() and "memory" not in f.relative_to(proj).parts[:1]:
                    z.write(f, f.relative_to(proj).as_posix())
        print(f"Lịch sử phiên -> {out} ({out.stat().st_size // 2**20} MB)")


def restore(force=False, if_empty=False):
    if not STORE.exists():
        sys.exit(f"Chưa có bản sao lưu ở {STORE}")
    dst = live_dir()
    idx = dst / "MEMORY.md"
    if if_empty and idx.exists() and idx.stat().st_size > 0:
        print(f"Bộ nhớ phiên đã có ({len(files(dst))} file ở {dst}): bỏ qua, không đè.")
        return
    prune()
    n = copy_all(STORE, dst)
    print(f"Đã khôi phục {n} file -> {dst} (tổng {len(files(dst))})")
    mcp_restore(force)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["backup", "restore", "status", "prune"])
    ap.add_argument("--sessions", action="store_true")
    ap.add_argument("--force", action="store_true", help="restore: ghi đè cả file MCP đang có")
    ap.add_argument("--if-empty", action="store_true", help="restore: chỉ khôi phục khi bộ nhớ phiên đang trống (dùng trong setup.ps1)")
    a = ap.parse_args()
    {"backup": lambda: backup(a.sessions), "restore": lambda: restore(a.force, a.if_empty), "status": status, "prune": prune}[a.cmd]()
