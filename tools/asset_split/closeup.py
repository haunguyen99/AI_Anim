"""Phóng to những chỗ người dùng hay bắt lỗi (cổ, hai bàn tay, khuỷu, chân) + quét cả người, concept cạnh bản ghép.
Bắt buộc mở ảnh và viết ra "cái nào đè cái nào" cho concept rồi cho bản ghép (bai-hoc.md mục thứ-tự-lớp): nhìn cỡ nhỏ không thấy các lỗi này.

  python -I tools/asset_split/closeup.py <concept.png> <v_mới_flat.png> --part part.json --out <thư mục> [--before v_cũ_flat.png] [--at 1100,1400,120]
Ghi khop_*.png (mỗi khớp một hàng) và vung_*.png (lưới 2 x 3 cả người). --at x,y,r (px canvas PSD): thêm chỗ tự chọn, lặp lại được.
"""
import argparse
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

BG = (120, 150, 170, 255)
JOINT = [("neck", "cổ - cổ áo", 1.1), ("haR", "bàn tay phải - đồ cầm - cổ tay", 1.), ("haL", "bàn tay trái - đồ cầm - cổ tay", 1.), ("elR", "khuỷu / tay áo phải", 1.),
         ("elL", "khuỷu / tay áo trái", 1.), ("anR", "giày - ống chân phải", 1.), ("anL", "giày - ống chân trái", 1.)]


def flat(p):
    im = Image.open(p).convert("RGBA")
    o = Image.new("RGBA", im.size, BG)
    o.alpha_composite(im)
    return o.convert("RGB")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("concept")
    ap.add_argument("flat")
    ap.add_argument("--part")
    ap.add_argument("--before")
    ap.add_argument("--out", required=True)
    ap.add_argument("--at", action="append", default=[])
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    new = flat(a.flat)
    con = Image.open(a.concept).convert("RGB").resize(new.size, Image.LANCZOS)
    k = new.width / Image.open(a.concept).width
    Z = [("Concept", con)] + ([("Trước", flat(a.before))] if a.before else []) + [("Bản mới", new)]
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 22)
    except OSError:
        font = ImageFont.load_default()
    r0 = new.height * .062
    J = {n: [t * k for t in p] for n, p in json.load(open(a.part, encoding="utf-8"))["joints"].items()} if a.part else {}
    spots = [(t, J[n][0], J[n][1], r0 * s) for n, t, s in JOINT if n in J]
    spots += [("chỗ chọn %s" % s, *map(float, s.split(","))) for s in a.at]
    w = 1920 // len(Z)
    h = int(w * .75)
    out = []
    for i in range(0, len(spots), 3):
        S = spots[i:i + 3]
        o = Image.new("RGB", (w * len(Z), (h + 34) * len(S)), (24, 26, 33))
        d = ImageDraw.Draw(o)
        for y, (t, cx, cy, r) in enumerate(S):
            b = (int(cx - r / .75), int(cy - r), int(cx + r / .75), int(cy + r))
            for x, (n, im) in enumerate(Z):
                d.text((x * w + 8, y * (h + 34) + 4), "%s: %s" % (n, t) if x == 0 else n, (255, 255, 255), font)
                o.paste(im.crop(b).resize((w - 6, h), Image.LANCZOS), (x * w, y * (h + 34) + 34))
        out.append(os.path.join(a.out, "khop_%d.png" % (i // 3)))
        o.save(out[-1])
    bb = Image.open(a.flat).convert("RGBA").getbbox()
    W, H = bb[2] - bb[0], bb[3] - bb[1]
    for i in range(6):
        c, r = i % 2, i // 2
        b = (int(bb[0] + c * W / 2 - 40), int(bb[1] + r * H / 3 - 40), int(bb[0] + (c + 1) * W / 2 + 40), int(bb[1] + (r + 1) * H / 3 + 40))
        q = int(w * (b[3] - b[1]) / (b[2] - b[0]))
        o = Image.new("RGB", (w * len(Z), q))
        for x, (_, im) in enumerate(Z):
            o.paste(im.crop(b).resize((w - 6, q), Image.LANCZOS), (x * w, 0))
        out.append(os.path.join(a.out, "vung_%d.png" % i))
        o.save(out[-1])
    print("Mở từng ảnh, xem khop_* trước:\n  " + "\n  ".join(out))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
