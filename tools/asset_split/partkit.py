"""Bộ hàm tách nhân vật 2D từ concept phẳng thành layer (skill /tachlayer), rút từ ca chibi mặc giáp 2026-12-23.

Lệnh:
  python -I tools/asset_split/partkit.py guide  <part.json> --out <thư mục>     hình khớp + khối chi (gửi model) và bản đè lên concept (tự xem)
  python -I tools/asset_split/partkit.py review <part.json> --layers <thư mục PNG + layers.json> --out <thư mục> [--tag v2]
        compare_* (concept | ghép lại), layers_sheet_* (mọi phần CÙNG tỉ lệ), edges_* (viền trên nền hồng), bend_* (bẻ thử), in IoU bóng
part.json (toạ độ = pixel concept): {"concept": "a.png", "cut": "a_da_xoa_nen.png",
  "joints": {"shR": [570,480], ...}, "radii": {"shR": 38, ...}, "limbs": [["shR","elR"], ...],
  "pivots": {"uarm": ["shR","torso"], "torso": [[676,690], null], ...}  (gốc = tên khớp hoặc [x,y]; cha),
  "bind": {"upper_arm_R": "uarm", ...}, "face": ["eye_","iris_"], "poses": [{"uarm": 45, "head": 8}, ...], "hide": {"1": ["eye_white_R"]}, "show": {"1": ["eye_closed_R"]}}
Dùng trong script (sys.path thêm tools/asset_split): make_sheet -> engine.run_gen -> cells -> place -> bleed -> engine.export_psd.
Mọi layer là RGBA uint8 cỡ canvas; canvas nên gấp 2 concept (ảnh gen có sẵn 2-3x chi tiết).
"""
import argparse
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

KEY = (0, 255, 0)
GREEN, PINK = (60, 160, 90, 255), (255, 120, 220, 255)


# ---------- mask ----------
def _k(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def dil(m, r):
    return cv2.dilate(m.astype(np.uint8), _k(r)) > 0


def ero(m, r):
    return cv2.erode(m.astype(np.uint8), _k(r)) > 0


def soft(m, s=1.3):
    """mask -> alpha mép mềm ~2 px."""
    return np.clip((cv2.GaussianBlur(m.astype(np.float32), (0, 0), s) - .25) / .5, 0, 1)


def smooth(m, s):
    """hết răng cưa của mask."""
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), s) > .5


def biggest(m):
    n, c, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    return c == 1 + st[1:, 4].argmax() if n > 1 else m.astype(bool)


# ---------- màu / alpha ----------
def premul(a):
    q = a.astype(np.float32)
    q[..., :3] *= q[..., 3:] / 255
    return q


def unpremul(q):
    al = q[..., 3:] / 255
    return np.dstack([np.where(al > .02, q[..., :3] / np.maximum(al, .02), 0), q[..., 3]]).clip(0, 255).astype(np.uint8)


def bleed(a, pad=4, soft_part=False):
    """bơm màu mép ra vùng trong suốt: hết viền tối / viền lạ khi runtime lọc ảnh. Gọi cuối cùng cho mọi layer.
    soft_part=True cho khói / quầng sáng: chỉ bơm vào chỗ alpha = 0, giữ màu của vùng mờ thật."""
    a = a.copy()
    al = a[..., 3]
    al[al < 5] = 0
    src, dst = (al == 0, al == 0) if soft_part or not (al >= 230).any() else (al < 230, al < 64)
    if src.all():
        return a
    ix = nd.distance_transform_edt(src, return_distances=False, return_indices=True)
    a[..., :3] = np.where(dst[..., None], a[..., :3][tuple(ix)], a[..., :3])
    a[..., :3][~dil(al > 0, pad)] = 0
    return a


def outline(a, m, col=(28, 15, 14), w=5):
    """vẽ lại nét viền tối dọc mép mask m (chỗ vừa cắt)."""
    t = soft(m & ~ero(m, w), 1.2)[..., None]
    a[..., :3] = (a[..., :3] * (1 - t) + np.array(col) * t).astype(np.uint8)
    return a


def _excess(c, key):
    """độ ngả về màu key của từng pixel (key bão hoà bất kỳ)."""
    k = np.array(key)
    hi, lo = np.where(k > 127)[0], np.where(k <= 127)[0]
    c = np.asarray(c).astype(np.float32)
    return c[..., hi].min(-1) - (c[..., lo].max(-1) if len(lo) else 0), hi


def pick_key(rgba):
    """màu nền gen hợp nhân vật nhất: ít pixel nhân vật ngả màu key nhất, hoà thì lấy màu xa nhân vật nhất.
    Da / vải xanh lá trên nền xanh lá mất 62 % alpha trong thân (ogre 2026-12-23). Trả (key, bảng điểm)."""
    p = rgba[rgba[..., 3] > 200][:, :3].astype(np.float32)
    p = p[:: max(1, len(p) // 60000)]
    sc = {}
    for n, k in {"green": (0, 255, 0), "magenta": (255, 0, 255), "blue": (0, 0, 255)}.items():
        bad = float((_excess(p, k)[0] > 6).mean())
        near = float(np.percentile(np.sqrt(((p - np.array(k)) ** 2).sum(1)), 1))
        sc[n] = (round(bad, 3), -round(near), k)
    b = min(sc, key=lambda n: sc[n][:2])
    return sc[b][2], {n: v[:2] for n, v in sc.items()}


def unkey(im, key=KEY):
    """ảnh model trên nền key phẳng -> RGBA premult float, khử ám màu key. Ảnh đã trong suốt sẵn thì giữ alpha thật của model
    (đừng đặt lại lên nền key rồi tách: ăn mất alpha của phần trùng màu)."""
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    if (a[..., 3] < 128).mean() > .01:
        return premul(a)
    c = a[..., :3]
    k = np.median(np.concatenate([c[:12].reshape(-1, 3), c[-12:].reshape(-1, 3)]), 0)
    g, hi = _excess(c, key)
    kg = float(_excess(k[None], key)[0][0])
    al = 1 - np.clip((g - 6) / max(kg - 14, 1), 0, 1)
    al[al < .05] = 0
    q = np.clip((c - (1 - al[..., None]) * k) / np.maximum(al[..., None], .05), 0, 255)
    e = np.maximum(_excess(q, key)[0] - 2, 0)
    for h in hi:
        q[..., h] -= e
    return np.dstack([q.clip(0, 255) * al[..., None], al * 255])


def unkey_soft(im, core_g=-75, dark=120, sig=10, floor=.03):
    """khói / vải mờ trên nền XANH LÁ: alpha theo màu của vùng đục gần nhất (unkey thường làm khói tím đục hơn thật 28/255 và viền lục;
    hàm này còn ~4). KHÔNG dùng cho màu ngả lục / cyan: ánh sáng loại đó vẽ trên nền đen rồi unblack + blend additive."""
    c = np.asarray(im.convert("RGB")).astype(np.float32)
    k = np.median(np.concatenate([c[:12].reshape(-1, 3), c[-12:].reshape(-1, 3)]), 0)
    gk = k[1] - max(k[0], k[2])
    g = c[..., 1] - np.maximum(c[..., 0], c[..., 2])
    core = ero((g < core_g) | ((g < -25) & (c.max(2) < dark)), 4)
    ix = nd.distance_transform_edt(~core, return_distances=False, return_indices=True)
    F = cv2.GaussianBlur(c[tuple(ix)], (0, 0), sig)
    gF = F[..., 1] - np.maximum(F[..., 0], F[..., 2])
    a = np.where(core, 1, np.clip((gk - g) / np.maximum(gk - gF, 1), 0, 1))
    a = np.clip((a - floor) / (1 - floor), 0, 1)
    C = np.clip((c - (1 - a[..., None]) * k) / np.maximum(a[..., None], .05), 0, 255)
    t = np.clip((a[..., None] - .35) / .5, 0, 1)
    C = C * t + F * (1 - t)
    C[..., 1] = np.minimum(C[..., 1], np.maximum(C[..., 0], C[..., 2]))
    return np.dstack([C * a[..., None], a * 255])


def unblack(im):
    """ánh sáng vẽ trên nền ĐEN -> RGBA uint8 cho slot blend additive."""
    c = np.asarray(im.convert("RGB")).astype(np.float32)
    al = c.max(2)
    return np.dstack([np.where(al[..., None] > 1, c / np.maximum(al[..., None], 1) * 255, 0), al]).clip(0, 255).astype(np.uint8)


def feather(a, edge, back, r=16):
    """mờ dần lớp trước ở khớp liền da / lông (thay viền kín): edge = mask vùng mép cần mờ, back = mask nơi lớp SAU đã đặc.
    Chỉ mờ trên back, không thì lộ nền."""
    d = nd.distance_transform_edt(a[..., 3] > 127)
    t = np.clip(d / max(r, 1), 0, 1)
    w = cv2.GaussianBlur((edge & back).astype(np.float32), (0, 0), max(r / 3, 1)) * back
    o = a.copy()
    o[..., 3] = (a[..., 3] * (1 - w * (1 - t * t * (3 - 2 * t)))).astype(np.uint8)
    return o


# ---------- sheet gửi model ----------
def square(mask, margin=.14, pad=26):
    """khung vuông (x0, y0, cạnh) ôm mask, chừa lề cho phần mọc thêm."""
    ys, xs = np.where(mask)
    s = int(max(np.ptp(xs), np.ptp(ys)) * (1 + margin) + pad)
    return int((xs.min() + xs.max()) // 2 - s // 2), int((ys.min() + ys.max()) // 2 - s // 2), s


def crop(a, box, fill=None):
    """fill = màu chỗ vượt mép ảnh; mặc định: ảnh RGB lấy màu góc (nền concept), RGBA để trong suốt."""
    x, y, s = box
    H, W = a.shape[:2]
    o = np.zeros((s, s) + a.shape[2:], a.dtype)
    if a.ndim == 3 and a.shape[2] == 3:
        o[:] = np.median(a[:12, :12].reshape(-1, 3), 0) if fill is None else fill
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + s, W), min(y + s, H)
    o[y0 - y:y1 - y, x0 - x:x1 - x] = a[y0:y1, x0:x1]
    return o


def make_sheet(images, boxes, cell=627, n=2, key=KEY, fill=None):
    """images: ảnh cỡ canvas cho từng ô (RGBA hoặc RGB); boxes cùng thứ tự -> lưới n x n trên nền KEY.
    Gọi 2-3 lần với CÙNG boxes: nháp, concept, cơ thể bên dưới -> model thấy cùng khung."""
    S = Image.new("RGB", (cell * n, cell * n), key)
    for i, (a, b) in enumerate(zip(images, boxes)):
        im = Image.fromarray(crop(a, b, fill)).resize((cell, cell), Image.LANCZOS)
        S.paste(im, (i % n * cell, i // n * cell), im if im.mode == "RGBA" else None)
    return S


def layout(images, parts, size=(1536, 1024), key=KEY):
    """sheet ô TỰ DO cho phần dài / phần nhỏ: parts = {tên: ((x0, y0, x1, y1) trên canvas, (X, Y) trên sheet, tỉ lệ)}.
    Dùng cho chi thon, thú nằm ngang, mặt nhỏ phóng to (mặt < 200 px thì cho tỉ lệ 4-5). images = {tên: ảnh cỡ canvas}."""
    S = Image.new("RGB", size, key)
    for n, (b, at, z) in parts.items():
        im = Image.fromarray(images[n]).crop(b)
        im = im.resize((round(im.width * z), round(im.height * z)), Image.LANCZOS)
        if at[0] + im.width > size[0] or at[1] + im.height > size[1]:
            raise ValueError("ô %s vượt sheet" % n)
        S.paste(im, at, im if im.mode == "RGBA" else None)
    return S


def take(im, parts, size, sheet=(1536, 1024), key=KEY):
    """ngược của layout: ảnh model -> {tên: RGBA premult float cỡ canvas size=(W, H)}, đúng chỗ theo ô (chưa căn). sheet = cỡ đã dùng ở layout."""
    a = unkey(im, key)
    k = im.width / sheet[0]
    o = {}
    for n, (b, at, z) in parts.items():
        z2 = z * k
        M = np.float32([[1 / z2, 0, b[0] - at[0] / z], [0, 1 / z2, b[1] - at[1] / z]])
        x0, y0 = round(at[0] * k), round(at[1] * k)
        m = np.zeros(a.shape[:2], bool)
        m[y0:y0 + round((b[3] - b[1]) * z2), x0:x0 + round((b[2] - b[0]) * z2)] = True
        src = np.where(m[..., None], a, 0).astype(np.float32)
        if z2 > 1.6:   # thu nhỏ nhiều: làm mượt trước cho khỏi răng cưa
            src = cv2.GaussianBlur(src, (0, 0), z2 * .42)
        o[n] = np.clip(cv2.warpAffine(src, M, size, flags=cv2.INTER_LINEAR), 0, 255)
    return o


def cells(im, n=2, key=KEY):
    a = unkey(im, key)
    c = a.shape[0] // n
    return [a[j // n * c:(j // n + 1) * c, j % n * c:(j % n + 1) * c] for j in range(n * n)]


def place(cell, box, size, ref=None, vis=None, lim=.07, color=True, T=None):
    """đặt một ô về canvas (size = (W, H)); có ref (RGB canvas) + vis (mask phần nhìn thấy) thì căn ECC theo nét gốc:
    dời + xoay trước, co giãn chỉ khi khớp hơn và trong ±lim; rồi bù lệch màu trung vị. Trả (RGBA, info).
    info['after'] < 0.8 = hình vẽ lại khác nét gốc: phải xem bằng mắt; ngược lại ≥ 0.8 vẫn có thể lệch cục bộ ở phần dài (cổ mảnh đi 30 px mà 0.84).
    Phần trơn màu (đùi, hông, lọn tóc) ECC dễ kéo sai: bỏ ref, giữ vị trí ô. info['T'] = phép đặt, truyền lại qua T= để đặt ảnh cùng khung (mắt nhắm)."""
    W, H = size
    x0, y0, s = box
    pm = np.dstack([np.asarray(Image.fromarray(cell[..., i].astype(np.float32)).resize((s, s), Image.LANCZOS)) for i in range(4)])
    M = np.float32([[1, 0, x0], [0, 1, y0]])
    q = np.clip(cv2.warpAffine(pm, M, (W, H)), 0, 255)
    info = {"mode": "không căn", "T": np.vstack([M, [0, 0, 1]])}
    if T is not None:
        q = np.clip(cv2.warpAffine(pm, np.float32(T[:2]), (W, H), flags=cv2.INTER_CUBIC), 0, 255)
        return unpremul(q), {"mode": "theo T", "T": T}
    if ref is not None and vis is not None and vis.sum() > 1500:
        v = next((m for m in (ero(vis, r) for r in (4, 2, 1)) if m.sum() > 400), vis)   # nét mảnh (dây cung) bào 4 px là hết
        ys, xs = np.where(v)
        r = np.s_[max(ys.min() - 40, 0):ys.max() + 40, max(xs.min() - 40, 0):xs.max() + 40]
        gray = lambda z: cv2.GaussianBlur(cv2.cvtColor(z.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 3)[r]
        A, B, mk = gray(ref), gray(q[..., :3]), v[r].astype(np.uint8) * 255
        c0 = cv2.computeECC(A, B, mk)
        best = (c0, None, "giữ")
        for md, nm in ((cv2.MOTION_EUCLIDEAN, "dời + xoay"), (cv2.MOTION_AFFINE, "co giãn")):
            try:
                c, w = cv2.findTransformECC(A, B, np.eye(2, 3, dtype=np.float32), md, (3, 400, 1e-7), mk, 5)
            except cv2.error:
                continue
            sx, sy = np.hypot(*w[:, 0]), np.hypot(*w[:, 1])
            if c > best[0] + .003 and abs(sx - 1) < lim and abs(sy - 1) < lim:
                best = (c, w, nm)
        if best[1] is not None:
            o = np.array([[1, 0, r[1].start], [0, 1, r[0].start], [0, 0, 1.]])
            T = np.linalg.inv(o @ np.vstack([best[1], [0, 0, 1]]) @ np.linalg.inv(o)) @ np.vstack([M, [0, 0, 1]])
            q = np.clip(cv2.warpAffine(pm, np.float32(T[:2]), (W, H), flags=cv2.INTER_CUBIC), 0, 255)
            info["T"] = T
            info["scale"] = [round(float(1 / np.hypot(*best[1][:, i])), 3) for i in (0, 1)]
        info.update(mode=best[2], before=round(float(c0), 3), after=round(float(best[0]), 3))
        vv = ero(vis, 9) & (q[..., 3] > 250)
        if color and vv.sum() > 3000 and best[0] >= .8:   # ít pixel mẫu hoặc căn hỏng thì bù màu sẽ nhuộm sai cả phần (thân sói thành xanh gắt)
            d = np.median(ref[vv].astype(np.float32) - q[..., :3][vv], 0).clip(-22, 22)
            q[..., :3] = np.clip(q[..., :3] + d * (q[..., 3:] / 255), 0, 255)
            info["color"] = [int(i) for i in d]
    return unpremul(q), info


# ---------- cơ thể bên dưới ----------
def limb_mask(shape, joints, radii, a, b, extend=0):
    """khối chi từ khớp a tới b (thuôn theo bán kính), kéo dài extend px qua mỗi đầu."""
    p, q = np.array(joints[a], float), np.array(joints[b], float)
    u = (q - p) / max(np.linalg.norm(q - p), 1e-6)
    p, q = p - u * extend, q + u * extend
    m = np.zeros(shape, np.uint8)
    for t in np.linspace(0, 1, 60):
        cv2.circle(m, tuple(int(i) for i in p + (q - p) * t), int(round(radii[a] + (radii[b] - radii[a]) * t)), 1, -1)
    return m > 0


def guide(shape, joints, radii, limbs):
    pal = [(90, 130, 210), (140, 190, 240), (120, 170, 120), (170, 200, 140), (240, 180, 120), (150, 160, 185)]
    im = np.full(tuple(shape) + (3,), 235, np.uint8)
    for i, (a, b) in enumerate(limbs):
        m = limb_mask(shape, joints, radii, a, b)
        im[m] = pal[i % len(pal)]
        im[m & ~ero(m, 2)] = (40, 40, 50)
    p = Image.fromarray(im)
    d = ImageDraw.Draw(p)
    for a, b in limbs:
        d.line([tuple(joints[a]), tuple(joints[b])], fill=(220, 20, 20), width=4)
    for x, y in joints.values():
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(255, 230, 0), outline=(0, 0, 0), width=2)
    return p


# ---------- xem lại ----------
def load_layers(folder):
    """thư mục engine.export_psd xuất (PNG + layers.json) -> (thứ tự sau→trước, {tên: RGBA cỡ canvas}, tập layer ẩn, (W, H))."""
    m = json.load(open(os.path.join(folder, "layers.json"), encoding="utf-8"))
    W, H = m["width"], m["height"]
    L = {}
    for l in m["layers"]:
        c = Image.new("RGBA", (W, H))
        c.paste(Image.open(os.path.join(folder, l["file"])).convert("RGBA"), (l["x"], l["y"]))
        L[l["name"]] = np.asarray(c).copy()
    return [l["name"] for l in m["layers"]], L, {l["name"] for l in m["layers"] if not l["visible"]}, (W, H)


def flatten(L, names, size, bg=(0, 0, 0, 0)):
    o = Image.new("RGBA", size, bg)
    for n in names:
        if n.endswith(("_glow", "_halo")):   # lớp sáng: xem như additive
            b, a = np.asarray(o).astype(np.float32), L[n].astype(np.float32)
            k = a[..., 3:] / 255
            c = np.minimum(b[..., :3] * (b[..., 3:] / 255) + a[..., :3] * k, 255)
            al = np.maximum(b[..., 3], a[..., 3] * (b[..., 3] < 255))
            o = Image.fromarray(np.dstack([np.where(al[..., None] > 0, c / np.maximum(al[..., None] / 255, .004), 0), al]).clip(0, 255).astype(np.uint8))
            continue
        o.alpha_composite(Image.fromarray(L[n]))
    return o


def layer_sheet(L, names, width=2300, zoom=.62, bg=GREEN):
    """mọi phần CÙNG một tỉ lệ (mỗi ô một cỡ thì người xem đọc thành sai tỷ lệ)."""
    it = []
    for n in names:
        q = Image.fromarray(L[n])
        q = q.crop(q.getbbox())
        it.append((n, q.resize((max(1, int(q.width * zoom)), max(1, int(q.height * zoom))), Image.LANCZOS)))
    it.sort(key=lambda t: -t[1].height)
    x = y = 14
    rh, pos = 0, []
    for n, q in it:
        cw = max(q.width, 125)
        if x + cw > width - 10:
            x, y, rh = 14, y + rh + 34, 0
        pos.append((n, q, x, y))
        x, rh = x + cw + 22, max(rh, q.height)
    im = Image.new("RGBA", (max(width, x), y + rh + 40), bg)
    d = ImageDraw.Draw(im)
    for n, q, x, y in pos:
        im.alpha_composite(q, (x, y + 20))
        d.text((x, y), n, fill="white", font_size=17)
    return im.convert("RGB")


def bend(L, order, size, pivots, bind, rot, scale=2, pad=220, hidden=(), out_w=1200):
    """xoay từng phần quanh khớp (con đi theo cha). pivots: {xương: ((x, y) concept, cha)}; layer không có trong bind đi theo gốc."""
    W, H = size
    P = int(round(pad * scale))
    o = Image.new("RGBA", (W + 2 * P, H + 2 * P), GREEN)

    def M(j):
        (x, y), p = pivots[j]
        a = np.vstack([cv2.getRotationMatrix2D((x * scale, y * scale), rot.get(j, 0), 1), [0, 0, 1]])
        return (M(p) if p else np.eye(3)) @ a
    T = np.array([[1, 0, P], [0, 1, P], [0, 0, 1.]])
    for n in order:
        if n in hidden:
            continue
        w = cv2.warpAffine(premul(L[n]), (T @ (M(bind[n]) if n in bind else np.eye(3)))[:2], o.size)
        o.alpha_composite(Image.fromarray(unpremul(np.clip(w, 0, 255))))
    return o.convert("RGB").resize((out_w, int(out_w * o.height / o.width)), Image.LANCZOS)


def _cfg(path):
    c = json.load(open(path, encoding="utf-8"))
    d = os.path.dirname(os.path.abspath(path))
    for k in ("concept", "cut"):
        if c.get(k):
            c[k] = os.path.join(d, c[k])
    J = c.get("joints", {})
    c["pivots"] = {k: (tuple(J[p] if isinstance(p, str) else p), q) for k, (p, q) in c.get("pivots", {}).items()}
    return c


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["guide", "review"])
    ap.add_argument("cfg")
    ap.add_argument("--layers")
    ap.add_argument("--out", required=True)
    ap.add_argument("--tag", default="v1")
    a = ap.parse_args()
    c = _cfg(a.cfg)
    os.makedirs(a.out, exist_ok=True)
    con = Image.open(c["concept"]).convert("RGB")
    f = lambda n: os.path.join(a.out, n)
    if a.cmd == "guide":
        g = guide((con.height, con.width), c["joints"], c["radii"], c["limbs"])
        g.save(f("anat_guide.png"))
        Image.blend(con, g, .55).save(f("anat_overlay.png"))
        for p, q in c["limbs"]:
            print(p, q, "dài %.0f px" % math.dist(c["joints"][p], c["joints"][q]))
        return print("->", f("anat_guide.png"), f("anat_overlay.png"))
    order, L, off, size = load_layers(a.layers)
    vis = [n for n in order if n not in off]
    k = size[0] / con.width
    cut = Image.open(c["cut"]).convert("RGBA").resize(size, Image.LANCZOS)
    full = flatten(L, vis, size)
    m0, m1 = np.asarray(cut)[..., 3] > 127, np.asarray(full)[..., 3] > 127
    print("bóng ghép lại trùng concept IoU %.3f" % ((m0 & m1).sum() / max((m0 | m1).sum(), 1)))
    half = (1200, int(1200 * size[1] / size[0]))
    o = Image.new("RGB", (2400, half[1]))
    for i, z in enumerate((cut, full)):
        g = Image.new("RGBA", size, GREEN)
        g.alpha_composite(z)
        o.paste(g.convert("RGB").resize(half, Image.LANCZOS), (1200 * i, 0))
    o.save(f("compare_%s.png" % a.tag))
    fc = [n for n in order if n.startswith(tuple(c.get("face", [])) or ("\0",))]
    layer_sheet(L, [n for n in order if n not in fc]).save(f("layers_sheet_%s.png" % a.tag))
    if fc:
        layer_sheet(L, fc, zoom=1.7).save(f("face_sheet_%s.png" % a.tag))
    layer_sheet(L, [n for n in order if n not in fc], width=2600, zoom=1.0, bg=PINK).save(f("edges_%s.png" % a.tag))
    if c.get("poses"):
        im = []
        for i, rot in enumerate([{}] + c["poses"]):
            hid = (set(off) | set(c.get("hide", {}).get(str(i), []))) - set(c.get("show", {}).get(str(i), []))
            im.append(bend(L, order, size, c["pivots"], c["bind"], rot, scale=k, hidden=hid))
        o = Image.new("RGB", (sum(x.width for x in im), im[0].height))
        x = 0
        for q in im:
            o.paste(q, (x, 0))
            x += q.width
        o.save(f("bend_%s.png" % a.tag))
    print("-> %s: compare, layers_sheet, edges%s%s" % (a.out, ", face_sheet" if fc else "", ", bend" if c.get("poses") else ""))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
