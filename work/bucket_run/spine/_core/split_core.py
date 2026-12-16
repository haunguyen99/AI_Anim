"""Lõi tách layer cho nhóm xô chạy (Blue / Purple; Yellow dùng bản riêng split_yellow.py cùng quy trình).
cfg (module) khai báo: NAME, XR=(x0,x1), claims(ctx), DRAW, STRAY, EXT=[(layer, đa giác)], GRAIN_EXT=đa giác|None, FRONT (layer đè lên thân cần vá thân),
BODY_BOX, EYE=(trắng, ngươi)|None, KEEP_DARK (layer không sửa điểm tối).
Mỗi điểm ảnh thuộc đúng 1 layer (theo thứ tự claim: trước = nằm trên); phần khuất được bù; layer sau chồng mí 3 px dưới layer trước kề nó."""
import json, os, sys, types
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi


def run(cfg, here, src_path):
    src = np.array(Image.open(src_path).convert("RGBA")); H, W = src.shape[:2]
    x0, x1 = cfg.XR
    col = np.zeros((H, W), bool); col[:, x0:x1] = True
    rgb = src[..., :3].copy(); A = (src[..., 3] > 8) & col
    Ac = (ndi.binary_closing(np.pad(A, 2), structure=ndi.generate_binary_structure(2, 1))[2:-2, 2:-2] | ndi.binary_fill_holes(A)) & col
    add = Ac & ~A
    rgb = cv2.inpaint(np.where(A[..., None], rgb, 0).astype(np.uint8), add.astype(np.uint8), 2, cv2.INPAINT_TELEA)
    src = src.copy(); src[..., :3] = rgb; src[..., 3] = np.where(add, 252, src[..., 3]); A = Ac
    print("lấp", int(add.sum()), "điểm ảnh hở")

    def poly(pts):
        m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 1); return m.astype(bool)
    def ell(cx, cy, rx, ry, ang=0):
        m = np.zeros((H, W), np.uint8); cv2.ellipse(m, (int(round(cx)), int(round(cy))), (int(rx), int(ry)), ang, 0, 360, 1, -1); return m.astype(bool)
    box = lambda a, b, c, d: poly([(a, b), (c, b), (c, d), (a, d)])
    dil = lambda m, n: cv2.dilate(np.asarray(m, np.uint8), np.ones((2 * n + 1, 2 * n + 1), np.uint8)).astype(bool)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV_FULL).astype(float)
    hue = hsv[..., 0] * 360 / 256; sat = hsv[..., 1] / 255; val = hsv[..., 2] / 255
    claimed = np.zeros((H, W), bool); L = {}; order = []
    bgdist = cv2.distanceTransform(A.astype(np.uint8), cv2.DIST_L2, 3); edge = A & (bgdist <= 2.5)
    def claim(name, m, grow=False):
        if grow: m = m | (dil(m, 2) & edge)
        m = m & A & ~claimed; claimed.__ior__(m); L[name] = m; order.append(name)
    ctx = types.SimpleNamespace(poly=poly, ell=ell, box=box, dil=dil, rgb=rgb, hue=hue, sat=sat, val=val, A=A, claim=claim, L=L, claimed=claimed, W=W, H=H)
    cfg.claims(ctx)
    claim("body", A)
    # điểm lạc -> layer kề
    stray = np.zeros((H, W), bool)
    hole0 = np.zeros((H, W), bool)
    for k in cfg.FRONT: hole0 |= L[k]
    hole0 = dil(hole0 & box(*cfg.BODY_BOX), 1) & A
    for k in cfg.STRAY:
        m = L[k] | (hole0 if k == "body" else 0)       # thân bị tai nghe / tay cắt đôi thì phần dưới layer đè vẫn tính là nối liền
        lab, n = ndi.label(m, structure=np.ones((3, 3)))
        if n > 1:
            sz = ndi.sum(m, lab, range(1, n + 1)); big = 1 + int(np.argmax(sz)); stray |= L[k] & (lab != big)
    print("điểm lạc chuyển layer:", int(stray.sum()))
    owner = np.full((H, W), -1, int)
    for i, k in enumerate(order): owner[L[k] & ~stray] = i
    idx = ndi.distance_transform_edt(owner < 0, return_distances=False, return_indices=True); nearest = owner[idx[0], idx[1]]
    for k in cfg.STRAY: L[k] = L[k] & ~stray
    for y, x in np.argwhere(stray): L[order[nearest[y, x]]][y, x] = True

    # vây mỏng của thân sát chân (viền đùi lọt vào layer thân): mở 9x9 để tìm phần mỏng, trả cho chân gần nhất
    legs = [k for k in getattr(cfg, "LEGS", [])]
    if legs:
        opened = cv2.morphologyEx(L["body"].astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))).astype(bool)
        near = np.zeros((H, W), bool)
        for k in legs: near |= dil(L[k], 14)
        fin = L["body"] & ~opened & near
        own = np.full((H, W), -1, int)
        for i, k in enumerate(legs): own[L[k]] = i
        i2 = ndi.distance_transform_edt(own < 0, return_distances=False, return_indices=True); nn = own[i2[0], i2[1]]
        for y, x in np.argwhere(fin):
            L["body"][y, x] = False; L[legs[nn[y, x]]][y, x] = True
        print("vây thân trả cho chân:", int(fin.sum()))
    # làm mượt ranh giới sở hữu (điểm ảnh xen kẽ giữa hai layer -> tua tủa ở mép): bầu chọn đa số 3x3, 2 lượt, không đụng layer mặt
    names = list(L.keys()); prot = {n in cfg.KEEP_DARK for n in names}; prot = [n in cfg.KEEP_DARK for n in names]
    lab = np.full((H, W), -1, int)
    for i, n in enumerate(names): lab[L[n]] = i
    for _ in range(2):
        cnt = np.stack([ndi.uniform_filter((lab == i).astype(float), 3) for i in range(len(names))])
        win = cnt.argmax(0); cur = lab.copy()
        ok = (lab >= 0) & (win != lab)
        for i in range(len(names)):
            if prot[i]: ok &= ~(lab == i); ok &= ~(win == i)
        lab = np.where(ok, win, lab)
    for i, n in enumerate(names): L[n] = (lab == i)
    def bleed(img, alpha):
        inv = alpha < 8; i2 = ndi.distance_transform_edt(inv, return_distances=False, return_indices=True); return img[i2[0], i2[1]]
    meancol = lambda m: rgb[m].reshape(-1, 3).mean(0) if m.any() else np.array([255, 200, 0.0])
    layer_rgb = {k: rgb.copy() for k in order}; layer_a = {k: np.where(L[k], src[..., 3], 0).astype(np.uint8) for k in order}
    def solid(k, region):
        layer_rgb[k][region] = meancol(L[k]); layer_a[k] = np.where(region | (layer_a[k] > 0), np.maximum(layer_a[k], np.where(region, 255, 0)), 0).astype(np.uint8)
    # chồng phần dưới các layer đè lên nhau (ảnh thật)
    for k, other, n in getattr(cfg, "UNDER", []):
        m = dil(L[k], n) & L[other] & (layer_a[k] == 0)
        layer_a[k] = np.where(m, src[..., 3], layer_a[k]).astype(np.uint8); layer_rgb[k] = np.where(m[..., None], rgb, layer_rgb[k])
    binn = cv2.erode(L["body"].astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
    for k, pts in cfg.EXT: solid(k, (ell(pts[1], pts[2], pts[3], pts[3]) if pts[0] == 'disc' else poly(pts)) & binn)
    if cfg.GRAIN_EXT:
        g = L["grain"]; gext = poly(cfg.GRAIN_EXT) & ~g & A
        gim = rgb.copy(); gim[~g & ~gext] = meancol(g)
        gin = cv2.inpaint(gim, gext.astype(np.uint8), 4, cv2.INPAINT_TELEA)
        layer_rgb["grain"] = np.where(gext[..., None], gin, layer_rgb["grain"]); layer_a["grain"] = np.where(gext, 255, layer_a["grain"]).astype(np.uint8)
    # vá thân dưới các layer đè lên thân
    hole = np.zeros((H, W), bool)
    for k in cfg.FRONT: hole |= L[k]
    hole &= box(*cfg.BODY_BOX)
    hole = dil(hole, 1) & A & box(*cfg.BODY_BOX) | hole
    body_in = rgb.copy(); body_in[~L["body"] & ~hole] = meancol(L["body"])
    patch = cv2.inpaint(body_in, hole.astype(np.uint8), 5, cv2.INPAINT_TELEA)
    layer_rgb["body"] = np.where(hole[..., None], patch, layer_rgb["body"]); layer_a["body"] = np.where(hole, 255, layer_a["body"]).astype(np.uint8)
    for rx0, ry0, rx1, ry1 in getattr(cfg, "BODY_CUT", []):         # chỗ tay thò ra ngoài hình thân: không vá
        cut = hole & box(rx0, ry0, rx1, ry1); layer_a["body"][cut] = 0
    if cfg.EYE:
        w, p = cfg.EYE
        layer_rgb[w] = np.where(L[p][..., None], 255, layer_rgb[w]); layer_a[w] = np.where(L[p], 255, layer_a[w]).astype(np.uint8)
    # vá thêm các layer phụ (ví dụ phần khuất dưới tai nghe)
    for fn in getattr(cfg, "EXTRA", []): fn(ctx, L, layer_rgb, layer_a, solid, rgb, meancol)
    DRAW = cfg.DRAW
    for i, k in enumerate(DRAW):
        front = np.zeros((H, W), bool)
        for j in DRAW[i + 1:]: front |= L[j]
        und = dil(L[k] | (layer_a[k] > 0), 3) & front & (layer_a[k] == 0) & A
        layer_a[k] = np.where(und, 255, layer_a[k]).astype(np.uint8); layer_rgb[k] = np.where(und[..., None], rgb, layer_rgb[k])
    info = {}; os.makedirs(os.path.join(here, "images"), exist_ok=True)
    for k in DRAW:
        a = layer_a[k]; im = layer_rgb[k]
        if k not in cfg.KEEP_DARK:
            v = im.max(-1); bad = (a > 0) & (v < 150); good = (a >= 250) & (v >= 170)
            if bad.any() and good.any():
                i2 = ndi.distance_transform_edt(~good, return_distances=False, return_indices=True); im = np.where(bad[..., None], im[i2[0], i2[1]], im)
        im = bleed(im, a)
        ys, xs = np.where(a > 0); ya, yb, xa, xb = ys.min() - 1, ys.max() + 2, xs.min() - 1, xs.max() + 2
        Image.fromarray(np.dstack([im, a])[ya:yb, xa:xb]).save(os.path.join(here, "images", k + ".png"))
        info[k] = {"x": int(xa), "y": int(ya), "w": int(xb - xa), "h": int(yb - ya)}
    json.dump({"draw": DRAW, "layers": info, "canvas": [W, H]}, open(os.path.join(here, "layers.json"), "w"), indent=1)
    # kiểm: ghép lại so với ảnh gốc
    comp = np.zeros((H, W, 4), np.float32)
    for k in DRAW:
        i = info[k]; im = np.array(Image.open(os.path.join(here, "images", k + ".png"))).astype(np.float32); a = im[..., 3:4] / 255
        sl = (slice(i["y"], i["y"] + i["h"]), slice(i["x"], i["x"] + i["w"])); b = comp[sl]; ba = b[..., 3:4] / 255; oa = a + ba * (1 - a)
        comp[sl] = np.concatenate([(im[..., :3] * a + b[..., :3] * ba * (1 - a)) / np.maximum(oa, 1e-6), oa * 255], -1)
    d = np.abs(comp[..., :3] - src[..., :3].astype(np.float32)).max(-1) * (src[..., 3] > 128) * col
    print("lệch TB:", float(d[(src[..., 3] > 128) & col].mean()), " >30:", int((d > 30).sum()))
    pal = np.random.RandomState(3).randint(40, 255, (len(order), 3))
    viz = np.full((H, W, 3), 255, np.uint8)
    for i, k in enumerate(order): viz[L[k]] = pal[i]
    os.makedirs(os.path.join(here, "preview"), exist_ok=True)
    Image.fromarray(viz[:, x0:x1]).resize(((x1 - x0) * 6, H * 6), Image.NEAREST).save(os.path.join(here, "preview", "_split_check.png"))
    Image.fromarray(np.clip(d * 4, 0, 255).astype(np.uint8)[:, x0:x1]).resize(((x1 - x0) * 4, H * 4), Image.NEAREST).save(os.path.join(here, "preview", "_diff.png"))
    for k in order: print(k, int(L[k].sum()), end=" | ")
    print()
