import sys, json, os
sys.path.insert(0, "/media/tungtq/New Volume/Claude2Danim/AI_Anim/tools/asset_split"); sys.path.insert(0, "/media/tungtq/New Volume/Claude2Danim/AI_Anim/tools")
import numpy as np, cv2
from PIL import Image
import engine
B = "/media/tungtq/New Volume/Claude2Danim/AI_Anim/work/asset_split/Screenshot 2026-11-25 104131_3/"
j = json.load(open(B + "doc.json"))
src = np.asarray(Image.open(B + "layers/L1.png").convert("RGBA"))
H, W = src.shape[:2]
clean, removed = engine.remove_bg(src)
S = clean[..., 3] > 127
print("bóng", S.sum(), "nền bị xoá", round(removed, 3))
def loop_interior(st):
    """nét → ruột vòng khoanh: thử nhân khép 0,3,6,10,16,24,36,54,80 px; trả (mask, r, kind)"""
    h, w = st.shape
    ys, xs = np.where(st)
    md = max(xs.max() - xs.min(), ys.max() - ys.min())
    for r in (0, 3, 6, 10, 16, 24, 36, 54, 80):
        if r > 0.3 * md: break
        s2 = cv2.morphologyEx(st.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))) if r else st.astype(np.uint8)
        inv = (s2 == 0).astype(np.uint8)
        n, lab = cv2.connectedComponents(inv, connectivity=4)
        border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
        inside = np.isin(lab, [k for k in range(1, n) if k not in border])
        if inside.sum() > max(300, 0.01 * st.sum() * 4):
            return inside | (s2 > 0) & False, r, "loop"
    return st.copy(), -1, "scribble"
regs = []
for r in j["regs"]:
    st = np.asarray(Image.open(B + f"regs/{r['id']}_raw.png").convert("RGBA"))[..., 3] > 40
    m, rr, kind = loop_interior(st)
    regs.append(dict(name=r["name"], color=r["color"], zone=m & S, kind=kind, gap=rr, stroke=st))
    print(r["name"], kind, "gap-close r=", rr, "zone px", int((m & S).sum()))
json.dump([dict(n=r["name"], kind=r["kind"], gap=r["gap"]) for r in regs], open("/tmp/v2/proto_regs.json", "w"))
np.save("/tmp/v2/zones.npy", np.stack([r["zone"] for r in regs]))

# ---- bước 2: ruột vòng mở lớn → bao lồi
for r in regs:
    if r["kind"] == "scribble":
        ys, xs = np.where(r["stroke"]); md = max(xs.max() - xs.min(), ys.max() - ys.min())
        if md > 60:
            hull = cv2.convexHull(np.stack([xs, ys], 1).astype(np.int32)); hm = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(hm, hull, 1)
            r["zone"] = (hm > 0) & S; r["kind"] = "hull"; print(r["name"], "→ bao lồi", int(r["zone"].sum()))
n = len(regs)
Z = np.stack([r["zone"] for r in regs])            # n,H,W
cnt = Z.sum(0)
rest = S & (cnt == 0)
print("không vùng nào:", int(rest.sum()), "px; chồng ≥2:", int((cnt >= 2).sum()))
label = np.full((H, W), -1, np.int16)               # -1: chưa; n: còn lại; k: vùng k
label[cnt == 1] = Z[:, cnt == 1].argmax(0)
label[rest] = n
# ---- bước 3: pixel chồng: ưu tiên vùng NHỎ HƠN (khoanh lồng), rồi GrabCut sửa theo màu / cạnh
area = Z.reshape(n, -1).sum(1)
ovl = (cnt >= 2)
prior = np.full((H, W), -1, np.int16)
for k in np.argsort(-area):                          # lớn trước, nhỏ ghi đè → nhỏ thắng
    sel = Z[k] & ovl
    prior[sel] = k
label[ovl] = prior[ovl]
# GrabCut cho từng cặp (a: thắng theo prior, b: các vùng còn lại trong cùng chồng)
bgr = cv2.cvtColor(clean[..., :3], cv2.COLOR_RGB2BGR)
nlab, comp = cv2.connectedComponents(ovl.astype(np.uint8), connectivity=8)
flips = 0
for c in range(1, nlab):
    cm = comp == c
    if cm.sum() < 200: continue
    allowed = [k for k in range(n) if (Z[k] & cm).any()]
    if len(allowed) != 2: continue
    a, b = allowed
    ys, xs = np.where(cm); pad = 12
    y0, y1, x0, x1 = max(0, ys.min() - pad), min(H, ys.max() + pad + 1), max(0, xs.min() - pad), min(W, xs.max() + pad + 1)
    sa = (label[y0:y1, x0:x1] == a) & ~cm[y0:y1, x0:x1]; sb = (label[y0:y1, x0:x1] == b) & ~cm[y0:y1, x0:x1]
    sa = cv2.erode(sa.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; sb = cv2.erode(sb.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    if sa.sum() < 50 or sb.sum() < 50: continue
    gc = np.full((y1 - y0, x1 - x0), cv2.GC_BGD, np.uint8)
    inwin = (Z[a] | Z[b])[y0:y1, x0:x1]
    gc[inwin] = cv2.GC_PR_BGD
    sub = cm[y0:y1, x0:x1]
    gc[sub] = np.where(prior[y0:y1, x0:x1][sub] == a, cv2.GC_PR_FGD, cv2.GC_PR_BGD)
    gc[sa] = cv2.GC_FGD; gc[sb] = cv2.GC_BGD
    # chỉ pixel thuộc cặp a|b: ngoài vùng hợp = nền chắc chắn
    try:
        cv2.grabCut(bgr[y0:y1, x0:x1], gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    except cv2.error as e:
        print("grabcut lỗi", e); continue
    fa = (gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD)
    new = np.where(fa, a, b)
    old = label[y0:y1, x0:x1].copy()
    label[y0:y1, x0:x1] = np.where(sub, new, old)
    flips += int(((new != old) & sub).sum())
    print(f"  chồng {regs[a]['name']}∩{regs[b]['name']}: {int(cm.sum())} px, GrabCut đổi {int(((new != old) & sub).sum())}")
# ---- xuất preview màu
cols = [tuple(int(r['color'][i:i + 2], 16) for i in (1, 3, 5)) for r in regs] + [(160, 160, 160)]
prev = np.zeros((H, W, 3), np.uint8); prev[:] = (30, 30, 30)
base = clean[..., :3].copy(); a = (clean[..., 3] > 127)[..., None]
prev = np.where(a, base, prev).astype(np.float32)
for k in range(n + 1):
    m = label == k
    prev[m] = prev[m] * 0.45 + np.array(cols[k]) * 0.55
prev = prev.astype(np.uint8)
for k in range(n + 1):
    m = (label == k).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(prev, cs, -1, cols[k], 2)
Image.fromarray(prev).save("/tmp/v2/proto_preview.png")
np.save("/tmp/v2/label.npy", label)
for k in range(n + 1): print(("Còn lại" if k == n else regs[k]["name"]), int((label == k).sum()))
