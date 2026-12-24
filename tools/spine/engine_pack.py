"""Đổi bản xuất Spine chuẩn của team (JSON + .atlas.txt + PNG, Premultiplied Alpha) thành gói đúng cho từng engine.

  python -I tools/spine/engine_pack.py <file.json> [<file2.json> ...] --engine godot|unreal|unity-linear --out <thư mục>
  godot         : <Tên>.spine-json + <Tên>.atlas, Straight Alpha (spine-godot không nhận Premultiplied)
  unreal        : <Tên>-data.json + <Tên>.atlas (UE 5.3+ cấm trùng tên), Straight Alpha (spine-ue không nhận Premultiplied)
  unity-linear  : giữ tên, Straight Alpha, cho project Unity để Color Space = Linear
Đổi thẳng từ PNG đã xuất: chỗ gần trong suốt mất vài mức màu (không thấy bằng mắt). Có Spine editor thì xuất lại với Premultiply alpha tắt, Bleed bật là tốt nhất.
In cảnh báo khi file dùng kiểu hoà màu engine đó không có. Đối chiếu tài liệu spine-godot / spine-ue 2026-12-24.
"""
import argparse
import json
import os
import re
import sys

import cv2
import numpy as np
from PIL import Image

NOBLEND = {"godot": {"screen"}, "unreal": {"multiply", "screen"}, "unity-linear": set()}


def straight(im):
    """bỏ nhân alpha, kéo màu mép ra vùng trong suốt để không có viền đen khi nội suy."""
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    al = a[..., 3:]
    c = np.where(al > 0, np.minimum(a[..., :3] * 255 / np.maximum(al, 1), 255), 0)
    solid = (al[..., 0] >= 8).astype(np.uint8)   # dưới mức này màu không còn đáng tin: lấy theo điểm rõ gần nhất
    if solid.any():
        _, lab = cv2.distanceTransformWithLabels(1 - solid, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        ys, xs = np.nonzero(solid)
        pick = np.zeros((lab.max() + 1, 3), np.float32)
        pick[lab[ys, xs]] = c[ys, xs]
        c = np.where(solid[..., None] > 0, c, pick[lab])
    return Image.fromarray(np.dstack([c, al]).round().astype(np.uint8))


def pack(f, engine, out):
    base, n = f[:-5], os.path.basename(f)[:-5]
    src = next((base + e for e in (".atlas.txt", ".atlas") if os.path.isfile(base + e)), None) or sys.exit("Không thấy atlas cạnh %s" % f)
    d, t = json.load(open(f, encoding="utf-8")), open(src, encoding="utf-8").read()
    if not d["skeleton"].get("hash"):
        sys.exit("%s thiếu skeleton.hash: chạy tools/setup_doc.py spine trước (tự thêm)." % f)
    pma = bool(re.search(r"^pma:\s*true\s*\n", t, re.M))
    for p in re.findall(r"^(\S.*\.png)\s*$", t, re.M):
        im = Image.open(os.path.join(os.path.dirname(f), p))
        (straight(im) if pma else im).save(os.path.join(out, p), optimize=True)
    t = re.sub(r"^pma:\s*true\s*\n", "", t, flags=re.M)
    names = {"godot": (n + ".spine-json", n + ".atlas"), "unreal": (n + "-data.json", n + ".atlas"), "unity-linear": (n + ".json", n + ".atlas.txt")}[engine]
    json.dump(d, open(os.path.join(out, names[0]), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    open(os.path.join(out, names[1]), "w", encoding="utf-8", newline="\n").write(t)
    bad = {}
    for s in d["slots"]:
        if s.get("blend") in NOBLEND[engine]:
            bad.setdefault(s["blend"], []).append(s["name"])
    for b, v in bad.items():
        print("CẢNH BÁO %s: %s không có kiểu hoà màu %s, sẽ hiện sai ở: %s" % (n, engine, b, ", ".join(v[:8])))
    if any(s.get("dark") for s in d["slots"]) and engine != "unity-linear":
        print("CẢNH BÁO %s: có tint hai màu, %s bản 4.2 không hỗ trợ" % (n, engine))
    print("%s -> %s, %s%s" % (n, names[0], names[1], ", đã đổi sang Straight Alpha" if pma else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--engine", required=True, choices=list(NOBLEND))
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for f in a.files:
        if os.path.abspath(os.path.dirname(f) or ".") == os.path.abspath(a.out):
            sys.exit("--out phải khác thư mục gốc, không ghi đè bản xuất.")
        pack(f, a.engine, a.out)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
