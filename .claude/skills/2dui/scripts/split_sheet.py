#!/usr/bin/env python3
"""Cắt sheet PNG đã tách nền thành từng item, thứ tự trái sang phải, trên xuống dưới.

  python3 split_sheet.py sheet.png <thư mục ra> [--names A,B,C] [--gap 12] [--pad 4]

--gap: hai mảnh cách nhau dưới số px này được coi là cùng một item.
"""
import argparse
import sys
from collections import deque
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter


def regions(alpha, gap):
    """Tìm các cụm trên bản thu nhỏ, trả về [(hộp, mặt nạ nhỏ)] và hệ số thu nhỏ."""
    k = max(1, round(max(alpha.size) / 700))
    small = alpha.point(lambda v: 255 if v > 12 else 0).resize((-(-alpha.width // k), -(-alpha.height // k)), Image.BOX)
    small = small.point(lambda v: 255 if v else 0)
    r = max(0, round(gap / 2 / k))
    if r:
        small = small.filter(ImageFilter.MaxFilter(2 * r + 1))
    w, h = small.size
    px = bytearray(small.tobytes())
    found = []
    for start in range(w * h):
        if not px[start]:
            continue
        px[start] = 0
        queue, cells = deque([start]), []
        while queue:
            i = queue.popleft()
            cells.append(i)
            x, y = i % w, i // w
            for nx in (x - 1, x, x + 1):
                for ny in (y - 1, y, y + 1):
                    j = ny * w + nx
                    if 0 <= nx < w and 0 <= ny < h and px[j]:
                        px[j] = 0
                        queue.append(j)
        m = bytearray(w * h)
        for i in cells:
            m[i] = 255
        found.append((len(cells), Image.frombytes("L", (w, h), bytes(m))))
    if not found:
        return [], k
    biggest = max(n for n, _ in found)
    return [m for n, m in found if n > biggest * 0.01], k  # bỏ đốm rác


def main():
    p = argparse.ArgumentParser()
    p.add_argument("sheet", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--names", default="")
    p.add_argument("--gap", type=int, default=12)
    p.add_argument("--pad", type=int, default=4)
    a = p.parse_args()
    im = Image.open(a.sheet).convert("RGBA")
    alpha = im.getchannel("A")
    if alpha.getextrema()[0] > 250:
        sys.exit("Sheet chưa tách nền")
    masks, k = regions(alpha, a.gap)
    if not masks:
        sys.exit("Sheet trống")
    items = []
    for m in masks:
        full = m.resize((m.width * k, m.height * k), Image.NEAREST).crop((0, 0, *im.size))
        one = im.copy()
        one.putalpha(ImageChops.multiply(alpha, full))
        box = one.getchannel("A").point(lambda v: 255 if v > 4 else 0).getbbox()
        if box:
            items.append((box, one.crop(box)))
    items.sort(key=lambda t: t[0][1])  # gom theo hàng: item có tâm nằm trong chiều cao của item đầu hàng
    rows = []
    for it in items:
        cy = (it[0][1] + it[0][3]) / 2
        if rows and cy < rows[-1][0][0][3]:
            rows[-1].append(it)
        else:
            rows.append([it])
    items = [it for row in rows for it in sorted(row, key=lambda t: t[0][0])]
    names = [n.strip() for n in a.names.split(",") if n.strip()] or [f"item_{i + 1:02d}" for i in range(len(items))]
    if len(names) != len(items):
        sys.exit(f"Tìm thấy {len(items)} item nhưng có {len(names)} tên. Chỉnh --gap hoặc --names.")
    a.out.mkdir(parents=True, exist_ok=True)
    clash = [n for n in names if (a.out / f"{n}.png").exists()]
    if clash:
        sys.exit("Đã có file, không ghi đè: " + ", ".join(clash))
    for n, (box, crop) in zip(names, items):
        c = Image.new("RGBA", (crop.width + 2 * a.pad, crop.height + 2 * a.pad))
        c.paste(crop, (a.pad, a.pad))
        c.save(a.out / f"{n}.png")
        print(f"{n}.png {c.width}x{c.height}, vị trí trong sheet {box[:2]}")


if __name__ == "__main__":
    main()
