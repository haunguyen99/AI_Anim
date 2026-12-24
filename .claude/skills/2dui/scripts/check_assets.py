#!/usr/bin/env python3
"""Kiểm PNG trước khi giao dev, và dựng sheet để soi bằng mắt. Chỉ đọc, chỉ cần Pillow.

  python3 check_assets.py <thư mục> [--profile art-profile.md] [--sheet out.png] [--draft]

Thông số lấy từ khối ```json trong art-profile.md; không có thì dùng mặc định bên dưới.
--draft: ảnh đang làm dở, bỏ qua luật tên, cỡ khung và cạnh chia hết.
Mã thoát: 0 = không có LỖI, 1 = có LỖI, 2 = không chạy được.
Script không phát hiện được mảng bị thủng hay sai hình: luôn mở sheet ra xem.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageColor, ImageDraw

DEFAULT = {"size_multiple": 4, "name_pattern": "", "backgrounds": ["#FFFFFF", "#1C1A21", "#808080"], "sizes": {}}


def load_profile(path):
    cfg = dict(DEFAULT)
    if path:
        m = re.search(r"```json\s*\n(.*?)```", path.read_text(encoding="utf-8"), re.S)
        if not m:
            raise ValueError(f"{path} không có khối json")
        cfg.update(json.loads(m.group(1)))
    cfg["name_re"] = re.compile(cfg["name_pattern"]) if cfg["name_pattern"] else None
    cfg["colors"] = [ImageColor.getrgb(c) for c in cfg["backgrounds"]]
    return cfg


def count(mask):
    return mask.histogram()[255]


def fringe(im):
    """Tỉ lệ điểm ở viền bán trong suốt còn ám xanh lá hoặc hồng của nền gen."""
    r, g, b, a = im.split()
    edge = a.point(lambda v: 255 if 24 < v < 232 else 0)
    total = count(edge)
    if total < 40:
        return 0, 0

    def share(diff):
        return count(ImageChops.multiply(diff.point(lambda v: 255 if v > 60 else 0), edge)) / total

    return (share(ImageChops.subtract(g, ImageChops.lighter(r, b))),
            share(ImageChops.subtract(ImageChops.darker(r, b), g)))


def check(path, cfg, draft):
    errors, notes = [], []
    with Image.open(path) as src:
        im = src.convert("RGBA")
    w, h = im.size
    alpha = im.getchannel("A")
    box = alpha.point(lambda v: 255 if v > 8 else 0).getbbox()
    if box is None:
        return im, ["ảnh trống"], notes
    if alpha.getextrema()[0] > 250:
        notes.append("không có vùng trong suốt (đúng nếu là ảnh nền)")
    elif box[0] == 0 or box[1] == 0 or box[2] == w or box[3] == h:
        notes.append("vật thể chạm mép ảnh, xem có bị cắt không")
    if not draft:
        n = cfg["size_multiple"]
        if n > 1 and (w % n or h % n):
            errors.append(f"cạnh {w}×{h} không chia hết cho {n}")
        if cfg["name_re"] and not cfg["name_re"].search(path.stem):
            errors.append(f"tên không khớp mẫu {cfg['name_pattern']}")
        for prefix, size in cfg["sizes"].items():
            if path.stem.startswith(prefix) and list(size) != [w, h]:
                errors.append(f"khung {w}×{h}, hồ sơ yêu cầu {size[0]}×{size[1]} cho {prefix}*")
    green, pink = fringe(im)
    if green > 0.25:
        notes.append(f"{green:.0%} viền ám xanh lá, soi lại (bỏ qua nếu vật màu xanh)")
    if pink > 0.25:
        notes.append(f"{pink:.0%} viền ám hồng, soi lại (bỏ qua nếu vật màu hồng, tím)")
    return im, errors, notes


def sheet(items, colors, out):
    cell, label, per_row = 150, 18, 3
    block = cell * len(colors)
    s = Image.new("RGB", (block * per_row, (cell + label) * -(-len(items) // per_row)), (240, 240, 240))
    d = ImageDraw.Draw(s)
    for n, (path, im) in enumerate(items):
        x0, y0 = n % per_row * block, n // per_row * (cell + label)
        t = im.copy()
        t.thumbnail((cell - 10, cell - 10), Image.LANCZOS)
        for k, color in enumerate(colors):
            c = Image.new("RGBA", (cell, cell), (*color[:3], 255))
            c.alpha_composite(t, ((cell - t.width) // 2, (cell - t.height) // 2))
            s.paste(c.convert("RGB"), (x0 + k * cell, y0))
        text = f"{path.stem} {im.width}x{im.height}".encode("ascii", "replace").decode()
        d.text((x0 + 4, y0 + cell + 3), text, fill=(20, 20, 20))
    s.save(out)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--profile", type=Path)
    p.add_argument("--sheet", type=Path)
    p.add_argument("--draft", action="store_true")
    a = p.parse_args()
    try:
        cfg = load_profile(a.profile)
    except (OSError, ValueError, re.error) as e:
        print("Hồ sơ art lỗi:", e)
        return 2
    files = sorted(a.folder.glob("*.png"))
    if not files:
        print("Không có file PNG trong", a.folder)
        return 2
    items, seen, bad = [], {}, 0
    for f in files:
        im, errors, notes = check(f, cfg, a.draft)
        key = hashlib.sha256(repr(im.size).encode() + im.tobytes()).hexdigest()
        if key in seen:
            errors.append(f"giống hệt {seen[key]}, mỗi asset chỉ xuất một lần")
        seen.setdefault(key, f.name)
        items.append((f, im))
        bad += bool(errors)
        for e in errors:
            print(f"LỖI    {f.name}: {e}")
        for e in notes:
            print(f"LƯU Ý  {f.name}: {e}")
    if a.sheet:
        sheet(items, cfg["colors"], a.sheet)
        print("Sheet:", a.sheet)
    print(f"{len(files)} ảnh, {bad} ảnh có lỗi")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
