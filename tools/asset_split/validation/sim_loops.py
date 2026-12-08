"""P3: mô phỏng nét khoanh thô từ layer của PSD mẫu (char4), chạy engine.segment_regions, đo IoU phần nhìn thấy.
Cần /tmp/char4_out (psd_info.py char4.psd /tmp/char4_out). Chạy: python -I sim_loops.py [seed] [jitter_px] [gap_px]
Mục tiêu: IoU trung bình ≥ 0,9."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import numpy as np, cv2
from PIL import Image
import engine
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
JIT = float(sys.argv[2]) if len(sys.argv) > 2 else 7
GAP = int(sys.argv[3]) if len(sys.argv) > 3 else 12
rng = np.random.default_rng(seed)
SRC = "/tmp/char4_out"
rows = json.load(open(SRC + "/psd_layers.json"))
files = sorted(f for f in os.listdir(SRC) if f.startswith("L") and f.endswith(".png"))
W, H = 1043, 1508
layers = []
for r, f in zip(rows, files):
    if r["kind"] != "pixel" or not r["vis"]:
        continue
    im = np.asarray(Image.open(os.path.join(SRC, f)).convert("RGBA"))
    x0, y0, x1, y1 = r["bbox"]
    full = np.zeros((H, W, 4), np.uint8)
    sx0, sy0 = max(0, x0), max(0, y0)
    w_ = min(W, x1) - sx0; h_ = min(H, y1) - sy0
    full[sy0:sy0 + h_, sx0:sx0 + w_] = im[sy0 - y0:sy0 - y0 + h_, sx0 - x0:sx0 - x0 + w_]
    layers.append((r["name"], full))
names = [n for n, _ in layers]
acc_rgb = np.zeros((H, W, 3), np.float32); acc_a = np.zeros((H, W), np.float32)
for n, im in layers:
    a = im[..., 3].astype(np.float32) / 255; rgb = im[..., :3].astype(np.float32)
    oa = a + acc_a * (1 - a)
    acc_rgb = np.where(oa[..., None] > 1e-5, (rgb * a[..., None] + acc_rgb * (acc_a * (1 - a))[..., None]) / np.maximum(oa[..., None], 1e-5), 0)
    acc_a = oa
src = np.concatenate([acc_rgb, acc_a[..., None] * 255], 2).astype(np.uint8)
cov = np.zeros((H, W), bool); V = {}
for n, im in reversed(layers):
    a = im[..., 3] > 128
    V[n] = a & ~cov
    cov |= a
big = [n for n in names if V[n].sum() >= 4000]
small = [n for n in names if n not in big]
print("phần lớn (sau→trước):", [(n, int(V[n].sum())) for n in big]); print("phần nhỏ bỏ qua:", [(n, int(V[n].sum())) for n in small])
def sim_loop(v):
    """nét khoanh thô quanh phần nhìn thấy: bao lồi nở ra, méo bằng nhiễu mượt, có khe hở"""
    ys, xs = np.where(v)
    if os.environ.get("HULL"):   # khoanh cẩu thả: bao lồi (khắc nghiệt với phần lõm như cánh tay)
        hull = cv2.convexHull(np.stack([xs, ys], 1).astype(np.int32))[:, 0, :].astype(np.float32)
        hm = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(hm, hull.astype(np.int32), 1)
    else:   # khoanh ôm theo hình phần nhìn thấy (đóng 25 px để bỏ lõm nhỏ)
        hm = cv2.morphologyEx(v.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (51, 51)))
    hm = cv2.dilate(hm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * 12 + 1, 2 * 12 + 1)))
    cs, _ = cv2.findContours(hm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)[:, 0, :].astype(np.float32)
    n = len(c)
    # nhiễu mượt dọc đường viền (pháp tuyến xấp xỉ bằng hướng từ tâm)
    ctr = c.mean(0); d = c - ctr; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-3)
    noise = np.zeros(n)
    for k in (2, 3, 5):
        noise += rng.normal(0, JIT / 2) * np.sin(np.arange(n) / n * 2 * np.pi * k + rng.uniform(0, 6.28))
    c = c + d * noise[:, None]
    # khe hở: bỏ một đoạn dài ~GAP px
    per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    s0 = rng.uniform(0, per[-1] - GAP); keep = ~((per > s0) & (per < s0 + GAP))
    st = np.zeros((H, W), np.uint8)
    pts = c.astype(np.int32)
    for i in range(n - 1):
        if keep[i] and keep[i + 1]:
            cv2.line(st, tuple(pts[i]), tuple(pts[i + 1]), 255, 6)
    return st > 0
regs = [dict(raw=sim_loop(V[n])) for n in big]
label, info, rest = engine.segment_regions(src, regs)
ign = np.zeros((H, W), bool)
for n in small:
    ign |= V[n]
tot = []
for k, n in enumerate(big):
    pred = (label == k) & ~ign; gt = V[n] & ~ign
    iou = (pred & gt).sum() / max((pred | gt).sum(), 1)
    tot.append(iou)
    print("  %-22s IoU %.3f  (gt %6d px, pred %6d px) %s" % (n, iou, gt.sum(), pred.sum(), "; ".join(info[k]["warn"])))
print("IoU trung bình %.3f  nhỏ nhất %.3f  | Thân còn lại %d px" % (np.mean(tot), np.min(tot), rest))
# ảnh so sánh
cols = rng.integers(60, 255, (len(big) + 1, 3))
prev = np.zeros((H, W, 3), np.uint8) + 30
a = (src[..., 3] > 127)[..., None]
prev = np.where(a, src[..., :3], prev).astype(np.float32)
for k in range(len(big) + 1):
    m = label == k
    prev[m] = prev[m] * .4 + cols[k] * .6
for k, r in enumerate(regs):
    prev[r["raw"]] = (255, 255, 255)
Image.fromarray(prev.astype(np.uint8)).save("/tmp/v3/sim_preview_s%d.png" % seed)
if os.environ.get("CONF"):
    print("ma trận nhầm: hàng = đáp án, cột = tool đoán (px)")
    print(" " * 14 + " ".join("%7s" % n[:7] for n in big) + "   còn  ngoài")
    for i, n in enumerate(big):
        g = V[n] & ~ign
        print("%-14s" % n[:14] + " ".join("%7d" % int((g & (label == k)).sum()) for k in range(len(big) + 1)) + "%7d" % int((g & (label < 0)).sum()))
