"""Chạy segment_regions trên doc có nét khoanh (mặc định doc _3) → ảnh xem trước + thống kê. python seg_check.py [doc_dir] [out_dir]"""
import sys, json, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import numpy as np, cv2
from PIL import Image
import engine
B = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "..", "work", "asset_split", "Screenshot 2026-11-25 104131_3")
OUT = sys.argv[2] if len(sys.argv) > 2 else "/tmp/v3"
os.makedirs(OUT, exist_ok=True)
j = json.load(open(os.path.join(B, "doc.json")))
src = np.asarray(Image.open(os.path.join(B, "layers", "L1.png")).convert("RGBA"))
clean, removed = engine.remove_bg(src)
regs = []
for r in j["regs"]:
    st = np.asarray(Image.open(os.path.join(B, "regs", r["id"] + "_raw.png")).convert("RGBA"))[..., 3] > 40
    regs.append(dict(raw=st))
t = time.time()
label, info, rest = engine.segment_regions(clean, regs)
print("thời gian", round(time.time() - t, 2), "s; thân còn lại", rest)
n = len(regs)
cols = [tuple(int(r["color"][i:i + 2], 16) for i in (1, 3, 5)) for r in j["regs"]] + [(160, 160, 160)]
base = clean[..., :3].astype(np.float32); a = (clean[..., 3] > 127)[..., None]
prev = np.where(a, base, 30.0)
for k in range(n + 1):
    m = label == k
    prev[m] = prev[m] * 0.45 + np.array(cols[k]) * 0.55
prev = prev.astype(np.uint8)
for k in range(n + 1):
    cs, _ = cv2.findContours((label == k).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(prev, cs, -1, cols[k], 2)
Image.fromarray(prev).save(os.path.join(OUT, "segment_preview.png"))
for k, i in enumerate(info):
    print(j["regs"][k]["name"], i)
