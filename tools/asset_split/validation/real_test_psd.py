import sys, os, json, time
sys.path.insert(0, "/media/tungtq/New Volume/Claude2Danim/AI_Anim/tools/asset_split")
sys.path.insert(0, "/media/tungtq/New Volume/Claude2Danim/AI_Anim/tools")
import numpy as np, cv2
from PIL import Image
import engine
OUT = "/tmp/real_out"; os.makedirs(OUT, exist_ok=True)
rows = json.load(open("/tmp/char4_out/psd_layers.json"))
files = sorted(f for f in os.listdir("/tmp/char4_out") if f.startswith("L") and f.endswith(".png"))
W, H = 1043, 1508
layers = []
for r, f in zip(rows, files):
    if r["kind"] != "pixel" or not r["vis"]:
        continue
    im = np.asarray(Image.open("/tmp/char4_out/" + f).convert("RGBA"))
    x0, y0, x1, y1 = r["bbox"]
    full = np.zeros((H, W, 4), np.uint8)
    sx0, sy0 = max(0, x0), max(0, y0)
    ex0, ey0 = sx0 - x0, sy0 - y0
    w_ = min(W, x1) - sx0; h_ = min(H, y1) - sy0
    full[sy0:sy0 + h_, sx0:sx0 + w_] = im[ey0:ey0 + h_, ex0:ex0 + w_]
    layers.append((r["name"], full))
names = [n for n, _ in layers]
print("layers back->front:", names)
# ảnh nguồn = ghép các layer (nền trong suốt)
acc_rgb = np.zeros((H, W, 3), np.float32); acc_a = np.zeros((H, W), np.float32)
for n, im in layers:
    a = im[..., 3].astype(np.float32) / 255; rgb = im[..., :3].astype(np.float32)
    oa = a + acc_a * (1 - a)
    acc_rgb = np.where(oa[..., None] > 1e-5, (rgb * a[..., None] + acc_rgb * (acc_a * (1 - a))[..., None]) / np.maximum(oa[..., None], 1e-5), 0)
    acc_a = oa
src = np.concatenate([acc_rgb, acc_a[..., None] * 255], 2).astype(np.uint8)
Image.fromarray(src).save(OUT + "/source.png")
# phần nhìn thấy (ownership): alpha>0.5 và không bị layer phía trước phủ
cov_front = np.zeros((H, W), bool); V = {}
for n, im in reversed(layers):
    a = im[..., 3] > 128
    V[n] = a & ~cov_front
    cov_front |= a
test = sys.argv[1:] or ["vaiphai", "tayphai", "ongnghiem taytrai"]
OUT_TAG = os.environ.get("TAG", "")
OUT = os.environ.get("OUTDIR", OUT)
res_rows = []
for name in test:
    shape = name.endswith("+hid"); name = name.replace("+hid", "")
    idx = names.index(name)
    gt = layers[idx][1][..., 3] > 128
    v = V[name] & (src[..., 3] > 8)
    occ = np.zeros((H, W), bool)
    for n2 in names[idx + 1:]:
        occ |= V[n2]
    ys, xs = np.where(v)
    m = int(np.clip(0.12 * max(xs.max() - xs.min(), ys.max() - ys.min()), 12, 100))   # như server.complete_job
    hid = (gt & ~v & occ) if shape else None
    v, occ = engine.trim_seam(v, occ)
    Hc = engine.hidden_candidates(v, occ, hid, m)
    print(f"[{name}] visible {v.sum()} px ({100*v.sum()/max(gt.sum(),1):.0f}% of GT {gt.sum()}), occ∩near cand {Hc.sum()} px, m={m}", flush=True)
    prep = engine.complete_prepare(src, v, Hc, hid)
    prep["img"].save(f"{OUT}/{name.replace(' ','_') + OUT_TAG + ('_hid' if shape else '')}_in.png"); prep["ref"].save(f"{OUT}/{name.replace(' ','_') + OUT_TAG + ('_hid' if shape else '')}_ref.png")
    occ_names = [n2 for n2 in names[idx + 1:] if (V[n2] & cv2.dilate(v.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)).any()][-4:]
    prompt = engine.build_complete_prompt(name, occ_names, os.environ.get("NOTE", ""), prep["key"], prep["shape"])
    t = time.time()
    outp = f"{OUT}/{name.replace(' ','_') + OUT_TAG + ('_hid' if shape else '')}_out.png"
    out = Image.open(outp) if (os.environ.get('OFFLINE') and os.path.exists(outp)) else engine.run_codex(prompt, [f"{OUT}/{name.replace(' ','_') + OUT_TAG + ('_hid' if shape else '')}_in.png", f"{OUT}/{name.replace(' ','_') + OUT_TAG + ('_hid' if shape else '')}_ref.png"], outp)
    png, x, y, w, h, st = engine.complete_finish(prep, out)
    print(f"   codex {time.time()-t:.0f}s  cov={st['cov']} added={st['added']} fill={st['fill']}", flush=True)
    res = np.asarray(engine.from_dataurl(png))
    full = np.zeros((H, W, 4), np.uint8); full[y:y + h, x:x + w] = res
    Image.fromarray(full[y:y + h, x:x + w]).save(f"{OUT}/{name.replace(' ','_') + OUT_TAG + ('_hid' if shape else '')}_result.png")
    ra = full[..., 3] > 128
    gt_hidden = gt & ~v
    rec = (ra & gt_hidden).sum() / max(gt_hidden.sum(), 1)
    extra = (ra & ~gt & ~v).sum()
    print(f"   so với PSD: phần khuất GT {gt_hidden.sum()} px, model bù trúng {100*rec:.0f}%, bù thừa ngoài GT {extra} px ({100*extra/max(gt_hidden.sum(),1):.0f}% của khuất GT)", flush=True)
    res_rows.append(dict(name=name, vis=int(v.sum()), gt=int(gt.sum()), hidden=int(gt_hidden.sum()), recall=float(rec), extra=int(extra), cov=st["cov"]))
json.dump(res_rows, open(OUT + "/summary.json", "w"), ensure_ascii=False, indent=1)
print("DONE", flush=True)
