"""Kiểm kho kiến thức có sạch không (chỉ đọc, không sửa gì). Chạy sau khi ghi / sửa skill, bộ nhớ, MAP.

  .venv/Scripts/python.exe -I tools/knowledge_check.py            in lỗi + cảnh báo, thoát 1 nếu có lỗi
  .venv/Scripts/python.exe -I tools/knowledge_check.py --sizes    thêm bảng file dài nhất

Lỗi: mục lục MEMORY.md trỏ file không có / trùng dòng / file mồ côi; [[link]] hỏng; `file.md#mục` không có mục đó;
đường dẫn tools/, docs/, .claude/ không tồn tại; SKILL.md thiếu name / description;
tên dự án / nhân vật trong sổ work/clips.json lọt vào kiến thức (người dùng 2026-12-22: chỉ giữ kiến thức).
Cảnh báo: file quá dài (SKILL 25 KB, CORE 8 KB, MEMORY.md 20 KB, memory 6 KB, MAP 50 KB).
File trong work/ không kiểm (dữ liệu theo máy, không có trong git)."""
import argparse, collections, json, pathlib, re, sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

R = pathlib.Path(__file__).resolve().parents[1]
MEM = R / ".claude" / "memory_store"
DET = R / ".claude/skills/animation/knowledge/details"
# sinh ra lúc chạy, riêng từng máy, hoặc chỉ là ví dụ
LOCAL = {"tools/x.py", "docs/SPINE_MAP.md", ".claude/settings.local.json", "tools/subsession/registry.json", ".claude/scheduled_tasks.lock"}
PATH = re.compile(r"(?<![\w/.~-])((?:tools|docs|legacy|\.claude)/[\w./-]+\.(?:py|json|js|mjs|md|sh|ps1|bat|html))(?![\w/])")
ANCHOR = re.compile(r"\b([a-z_]+)\.md#([\w-]+)")


def read(p):
    return p.read_text(encoding="utf-8", errors="replace")


def anchors(text):
    """Mục '## ten — mô tả' → 'ten' (và cả dạng nối gạch của toàn tiêu đề)."""
    out = set()
    for h in re.findall(r"^#{2,4} +(.+?)\s*$", text, re.M):
        h = h.replace("`", "")
        out.add(h.split(" ")[0].lower())
        out.add(re.sub(r"\s+", "-", re.sub(r"[^\w\s-]", "", h.lower())).strip("-"))
    return out


def banned():
    """Tên dự án + nhân vật lấy từ sổ clip; bỏ từ quá ngắn / quá chung."""
    n = set()
    # sổ đã xoá trắng 2026-12-22: dò theo cả bản sao cũ chỉ có trên máy này
    for f in [R / "work/clips.json", *(R / "work/store/_sys").glob("clips_backup_*.json")]:
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        n |= set(d.get("characters", {}))
        for p in d.get("projects", []):
            n |= {p.get("id", ""), p.get("name", ""), *p.get("characters", [])}
    n = {x for x in n if len(x) >= 4 and x.lower() not in {"test", "ball", "worker"}}
    n |= {x.replace("_", " ") for x in n}
    return re.compile(r"(?<![\w])(" + "|".join(sorted(map(re.escape, n), key=len, reverse=True)) + r")(?![A-Za-z])", re.I) if n else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sizes", action="store_true")
    a = ap.parse_args()
    err, warn = [], []
    rel = lambda p: p.relative_to(R).as_posix()

    mem = {p.name: read(p) for p in MEM.glob("*.md") if p.name != "MEMORY.md"}
    idx = re.findall(r"\]\(([^)]+\.md)\)", read(MEM / "MEMORY.md"))
    err += [f"MEMORY.md: trùng dòng {k}" for k, v in collections.Counter(idx).items() if v > 1]
    err += [f"MEMORY.md: trỏ file không có {k}" for k in sorted(set(idx) - set(mem))]
    err += [f"memory mồ côi (thiếu trong MEMORY.md): {k}" for k in sorted(set(mem) - set(idx))]
    names = {n[:-3] for n in mem} | {m for t in mem.values() for m in re.findall(r"^name:\s*(\S+)", t, re.M)}
    for n, t in mem.items():
        err += [f"{n}: [[{l}]] không có" for l in sorted(set(re.findall(r"\[\[([^\]]+)\]\]", t)) - names)]

    det = {p.stem: anchors(read(p)) for p in DET.glob("*.md")}
    files = [R / "CLAUDE.md", R / "MAP.md", R / "README.md", *(R / "docs").glob("*.md"), *(R / ".claude").rglob("*.md")]
    ban = banned()
    for f in files:
        t = read(f)
        if ban and "vfx" not in rel(f).lower():     # VFX: art lead quản lý riêng
            hit = sorted({m.group(1) for m in ban.finditer(t)})
            err += [f"{rel(f)}: có tên dự án / nhân vật: {', '.join(hit)}"] if hit else []
        if any(k in t[:900].lower() for k in ("lỗi thời", "kế hoạch cũ")):      # tài liệu giữ để tham khảo
            continue
        for p in sorted(set(PATH.findall(t))):
            if p not in LOCAL and not (R / p).exists() and not list(f.parents[0].glob(p)):
                # luật / skill VFX ghi đường dẫn theo gốc repo Unity, không kiểm được từ đây
                (warn if "vfx-" in rel(f) else err).append(f"{rel(f)}: không có {p}")
        for s, an in sorted(set(ANCHOR.findall(t))):
            if s in det and an.lower() not in det[s]:
                err.append(f"{rel(f)}: không có mục {s}.md#{an}")
        if f.name == "SKILL.md":
            head = t.split("---", 2)[1] if t.startswith("---") else ""
            if not (re.search(r"^name:\s*\S", head, re.M) and re.search(r"^description:\s*\S", head, re.M)):
                err.append(f"{rel(f)}: thiếu name / description")
        n = f.stat().st_size
        cap = {"SKILL.md": 25, "CORE.md": 8, "MEMORY.md": 20, "MAP.md": 50}.get(f.name, 6 if f.parent == MEM else 0)
        if cap and n > cap * 1024:
            warn.append(f"{rel(f)}: dài {n / 1024:.1f} KB (nên ≤ {cap} KB)")

    for k, v in (("LỖI", err), ("CẢNH BÁO", warn)):
        print(f"{k}: {len(v)}")
        for x in v:
            print("  " + x)
    if a.sizes:
        for p in sorted(files, key=lambda p: -p.stat().st_size)[:20]:
            print(f"{p.stat().st_size / 1024:7.1f} KB  {rel(p)}")
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
