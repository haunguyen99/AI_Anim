"""LaMa (ONNX, chạy trên máy): lấp vùng trống theo màu và hoạ tiết XUNG QUANH. Dự phòng cuối cho máy không có gpt-image / Codex.

LaMa không hiểu lời tả và không vẽ được vật mới (bàn tay, mặt, dáng khác): chỉ dùng cho phần khuất nhỏ trong một mảng liền đã biết hình.
Mô hình: Hugging Face Carve/LaMa-ONNX, lama_fp32.onnx (~208 MB, giấy phép Apache-2.0, gốc advimman/lama cũng Apache-2.0),
ghim đúng một bản + mã băm; tải lần đầu vào tools/asset_split/models/ (thư mục không lên git).

  .venv/Scripts/python.exe -I tools/asset_split/lama.py download
  .venv/Scripts/python.exe -I tools/asset_split/lama.py fill <phan_nhin_thay.png> <hinh_du.png> --out <layer.png> [--name braid]
        phan_nhin_thay = PNG nền trong, chỉ pixel còn thấy; hinh_du = PNG cùng cỡ, chỗ đục (hoặc trắng nếu không có alpha) = hình đủ của vật.
        In KẾT LUẬN: "được" (mã 0) | "xem kỹ" (mã 0, phải phóng to xem) | "không" (mã 2, KHÔNG ghi ảnh: phần này cần vẽ tay hoặc máy có gpt-image).
"""
import argparse
import hashlib
import os
import re
import sys
import tempfile
import threading

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REV = "c3c0c9e468934d62e79c329e35d82dd09ff8c444"
FILE = "lama_fp32.onnx"
URL = "https://huggingface.co/Carve/LaMa-ONNX/resolve/%s/%s" % (REV, FILE)
SHA256 = "1faef5301d78db7dda502fe59966957ec4b79dd64e16f03ed96913c7a4eb68d6"
SIZE = 208044816
PX = 512   # mô hình chỉ nhận đúng 512 x 512
_LOCK = threading.Lock()
_S = {}


def model_path():
    return os.path.join(os.environ.get("ASSET_MODELS") or os.path.join(HERE, "models"), FILE)


def has_runtime():
    try:
        import onnxruntime  # noqa: F401
        return True
    except ImportError:
        return False


def has_model():
    """đủ dung lượng là coi như có; mã băm kiểm lúc tải và lúc nạp."""
    p = model_path()
    return os.path.isfile(p) and os.path.getsize(p) == SIZE


def _sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def download(log=print):
    """tải + kiểm mã băm. Sai mã băm thì xoá file vừa tải và báo lỗi."""
    p = model_path()
    if has_model() and _sha(p) == SHA256:
        return p
    import urllib.request
    os.makedirs(os.path.dirname(p), exist_ok=True)
    log("Tải mô hình LaMa (%d MB, một lần)..." % (SIZE // 1000000))
    fd, tmp = tempfile.mkstemp(suffix=".part", dir=os.path.dirname(p))   # tên riêng: hai tiến trình tải cùng lúc không đè nhau
    try:
        with os.fdopen(fd, "wb") as f, urllib.request.urlopen(URL, timeout=60) as r:
            for b in iter(lambda: r.read(1 << 20), b""):
                f.write(b)
        if _sha(tmp) != SHA256:
            raise RuntimeError("File LaMa tải về sai mã băm, đã bỏ. Thử tải lại.")
        os.replace(tmp, p)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return p


def _session():
    with _LOCK:
        if "s" not in _S:
            if not has_runtime():
                raise RuntimeError("Thiếu onnxruntime (cài: pip install -r requirements.txt)")
            p = download()
            if _sha(p) != SHA256:
                raise RuntimeError("File LaMa trên máy sai mã băm: xoá %s rồi chạy lại" % p)
            import onnxruntime as ort
            so = ort.SessionOptions()
            so.intra_op_num_threads = max(1, (os.cpu_count() or 4) // 2)
            _S["s"] = ort.InferenceSession(p, so, providers=["CPUExecutionProvider"])
        return _S["s"]


def _run(rgb, hole):
    """rgb uint8 512x512x3, hole bool -> rgb uint8."""
    x = (rgb.astype(np.float32) / 255).transpose(2, 0, 1)[None]
    m = hole.astype(np.float32)[None, None]
    y = _session().run(None, {"image": x * (1 - m), "mask": m})[0][0]
    return np.clip(y.transpose(1, 2, 0), 0, 255).astype(np.uint8)


def window(hole, shape=None, ctx=0.5):
    """khung vuông quanh lỗ, chừa ctx x cạnh lỗ mỗi bên (>= 48 px); không nhỏ hơn 256 để khỏi phóng to quá."""
    ys, xs = np.where(hole)
    L = max(np.ptp(xs), np.ptp(ys)) + 1
    s = int(max(L + 2 * max(48, ctx * L), 256))
    return int((xs.min() + xs.max()) // 2 - s // 2), int((ys.min() + ys.max()) // 2 - s // 2), s


def inpaint(rgb, hole, ctx=0.5, known=None):
    """lấp hole (bool) trong ảnh rgb uint8; ngoài hole giữ nguyên từng pixel. known = chỗ được dùng làm ngữ cảnh (mặc định ~hole);
    chỗ không thuộc hole lẫn known (nền trong suốt quanh vật) được giấu khỏi mô hình, không thì màu nền loang vào phần lấp.
    Trả (ảnh, tỉ lệ thu nhỏ: > 1 là phần lấp mềm hơn ảnh gốc)."""
    if not hole.any():
        return rgb.copy(), 1.0
    un = hole if known is None else ~known
    H, W = hole.shape
    x, y, s = window(hole, ctx=ctx)
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + s, W), min(y + s, H)
    t, b, l, r = y0 - y, y + s - y1, x0 - x, x + s - x1
    if known is None:
        c = cv2.copyMakeBorder(rgb[y0:y1, x0:x1], t, b, l, r, cv2.BORDER_REPLICATE)
        m = cv2.copyMakeBorder(un[y0:y1, x0:x1].astype(np.uint8), t, b, l, r, cv2.BORDER_REPLICATE)
    else:
        c = cv2.copyMakeBorder(rgb[y0:y1, x0:x1], t, b, l, r, cv2.BORDER_CONSTANT, value=(0, 0, 0))
        m = cv2.copyMakeBorder(un[y0:y1, x0:x1].astype(np.uint8), t, b, l, r, cv2.BORDER_CONSTANT, value=1)
    q = cv2.resize(c, (PX, PX), interpolation=cv2.INTER_AREA if s > PX else cv2.INTER_LINEAR)
    mq = cv2.resize(m.astype(np.float32), (PX, PX), interpolation=cv2.INTER_AREA if s > PX else cv2.INTER_LINEAR) > 0.001
    o = cv2.resize(_run(q, mq), (s, s), interpolation=cv2.INTER_CUBIC)
    out = rgb.copy()
    o = o[t:t + (y1 - y0), l:l + (x1 - x0)]
    mm = hole[y0:y1, x0:x1]
    out[y0:y1, x0:x1][mm] = o[mm]
    return out, s / PX


# ---------- xét phần khuất có hợp với LaMa không ----------
# Ngưỡng đo 2026-12-25 trên 144 phần của 4 nhân vật (3 chibi có viền, 1 kiểu sơn 3D), so với layer đã duyệt.
# Đơn vị: pixel sau khi thu / phóng về khung 512 của mô hình.
#   kín = chỗ khuất có phần nhìn thấy ở hai phía đối nhau; hở = kéo ra một phía, mô hình hết chỗ dựa thì ra màu xám rêu.
LIMIT = {"được": dict(kin=64, ho=32, sc=1.3, frac=0.5, lech=0.12), "xem kỹ": dict(kin=90, ho=60, sc=2.0, frac=0.6, lech=0.2)}
NEED_DRAW = re.compile(r"hand|palm|finger|fist|thumb|face|mouth|lip|eye(?!lash)|brow|nose|bàn tay|ngón|nắm tay|khuôn mặt|miệng|môi|mắt|mày|mũi", re.I)
REDRAW = "cần vẽ tay hoặc máy có gpt-image"


def enclosed(V, H, n=8):
    """phần của H có V ở cả hai phía đối nhau, theo ít nhất một trong n hướng."""
    ys, xs = np.where(V | H)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    v = V[y0:y1, x0:x1]
    h, w = v.shape
    c = int(np.ceil(np.hypot(h, w))) | 1
    P = np.zeros((c, c), np.uint8)
    oy, ox = (c - h) // 2, (c - w) // 2
    P[oy:oy + h, ox:ox + w] = v
    acc = np.zeros((h, w), bool)
    for i in range(n):
        M = cv2.getRotationMatrix2D((c / 2, c / 2), 180 * i / n, 1)
        r = cv2.warpAffine(P, M, (c, c), flags=cv2.INTER_NEAREST) > 0
        b = np.maximum.accumulate(r, 1) & np.maximum.accumulate(r[:, ::-1], 1)[:, ::-1]
        b = cv2.warpAffine(b.astype(np.uint8), cv2.invertAffineTransform(M), (c, c), flags=cv2.INTER_NEAREST) > 0
        acc |= b[oy:oy + h, ox:ox + w]
    out = np.zeros_like(H)
    out[y0:y1, x0:x1] = acc
    return out & H


def _lab(x):
    return cv2.cvtColor(x.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)


def off_palette(rgb, V, H):
    """tỉ lệ pixel lấp có màu không hề có trong phần nhìn thấy (dấu hiệu "xám rêu")."""
    L = _lab(rgb)
    p, q = L[V], L[H]
    p, q = p[::max(1, len(p) // 20000)], q[::max(1, len(q) // 20000)]
    cv2.setRNGSeed(1)
    _, _, c = cv2.kmeans(p, min(24, len(p)), None, (3, 20, .5), 1, cv2.KMEANS_PP_CENTERS)
    return float((np.sqrt(((q[:, None] - c[None]) ** 2).sum(2)).min(1) > 10).mean())


def _level(st):
    for lv in ("được", "xem kỹ"):
        L = LIMIT[lv]
        if all(st.get(k, 0) <= L[k] for k in L):
            return lv
    return "không"


def _why(st, L):
    t = []
    if st["ho"] > L["ho"]:
        t.append("phần khuất kéo ra một phía quá xa (%d, nên ≤ %d)" % (st["ho"], L["ho"]))
    if st["kin"] > L["kin"]:
        t.append("lỗ giữa hai phía quá rộng (%d, nên ≤ %d)" % (st["kin"], L["kin"]))
    if st["frac"] > L["frac"]:
        t.append("khuất %d %% hình" % round(100 * st["frac"]))
    if st["sc"] > L["sc"]:
        t.append("vùng lấp to, ảnh lấp sẽ mềm hơn nét gốc %.1f lần" % st["sc"])
    if st.get("lech", 0) > L["lech"]:
        t.append("màu lấp ra lệch hẳn phần nhìn thấy")
    return "; ".join(t)


def judge(V, H, name="", patch=False):
    """(mức, lý do, số đo) chỉ từ hình, chưa chạy mô hình. patch = vá nền / mảng đặc: không xét tỉ lệ khuất."""
    en = enclosed(V, H)
    d = cv2.distanceTransform((~V).astype(np.uint8), cv2.DIST_L2, 5)
    sc = window(H, ctx=0.25)[2] / PX
    f = lambda m: float(np.percentile(d[m], 98)) / sc if m.any() else 0.0
    st = dict(kin=round(f(en)), ho=round(f(H & ~en)), sc=round(sc, 2), frac=0.0 if patch else round(float(H.sum() / max((V | H).sum(), 1)), 2))
    if name and NEED_DRAW.search(name):
        return "không", "bàn tay / mặt phải vẽ thật, không lấp được", st
    lv = _level(st)
    return lv, "" if lv == "được" else _why(st, LIMIT["được" if lv == "xem kỹ" else "xem kỹ"]), st


def _edge_line(rgb, V, S, H):
    """vật có viền tối: kẻ tiếp viền dọc mép MỚI của hình đủ (LaMa không tự kẻ viền ở mép)."""
    d = cv2.distanceTransform(np.pad(S.astype(np.uint8), 1), cv2.DIST_L2, 5)[1:-1, 1:-1]
    far = V & (cv2.dilate(H.astype(np.uint8), np.ones((13, 13), np.uint8)) == 0)
    lum = rgb.astype(np.float32).mean(2)
    prof = [float(np.median(lum[far & (d > i) & (d <= i + 1)])) if (far & (d > i) & (d <= i + 1)).sum() > 30 else np.nan for i in range(12)]
    if np.isnan(prof).any() or min(prof[:3]) > 70 or np.median(prof[8:]) - min(prof[:3]) < 35:
        return rgb
    mid = (min(prof[:3]) + np.median(prof[8:])) / 2
    w = next((i for i in range(1, 12) if prof[i] > mid), 4)
    col = np.median(rgb[far & (d > 0) & (d <= max(w - 1, 1))], 0)
    t = (np.clip(w + 0.5 - d, 0, 1) * H)[..., None]
    return (rgb * (1 - t) + col * t).astype(np.uint8)


def fill(rgba, V, S, name="", patch=False, line=True):
    """rgba: ảnh có pixel đúng ở V; S = hình đủ (bool, chứa V). Trả (RGBA hoặc None, mức, lý do, số đo).
    Mức "không" thì ảnh = None: đừng giao, báo người dùng phần này cần vẽ tay hoặc máy có gpt-image."""
    H = S & ~V
    if V.sum() < 150 or not H.any():
        return None, "không", "phần nhìn thấy quá ít" if H.any() else "không có gì phải lấp", {}
    lv, why, st = judge(V, H, name, patch)
    if lv == "không":
        return None, lv, why, st
    rgb, _ = inpaint(rgba[..., :3].copy(), H, ctx=0.25, known=V)
    st["lech"] = round(off_palette(rgb, V, H), 2)
    l2 = _level(st)
    if l2 != "được":
        lv, why = l2, _why(st, LIMIT["được" if l2 == "xem kỹ" else "xem kỹ"])
    if lv == "không":
        return None, lv, why, st
    if line and not patch and not re.search(r"iris|pupil|tròng|ngươi", name, re.I):
        rgb = _edge_line(rgb, V, S, H)
    soft = np.clip((cv2.GaussianBlur(S.astype(np.float32), (0, 0), 0.8) - .25) / .5, 0, 1) * 255
    al = np.where(V, rgba[..., 3], np.where(H, 255 if patch else soft, 0))
    return np.dstack([rgb, al]).astype(np.uint8), lv, why, st


def main():
    for f in (sys.stdout, sys.stderr):
        if hasattr(f, "reconfigure"):
            f.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("download")
    p = sub.add_parser("fill")
    p.add_argument("visible")
    p.add_argument("shape")
    p.add_argument("--out", required=True)
    p.add_argument("--name", default="", help="tên phần (hand, face... thì từ chối)")
    a = ap.parse_args()
    if a.cmd == "download":
        print("Có mô hình: " + download())
        return 0
    from PIL import Image
    v = np.asarray(Image.open(a.visible).convert("RGBA"))
    m = Image.open(a.shape)
    m = np.asarray(m.convert("RGBA"))[..., 3] if "A" in m.getbands() or "transparency" in m.info else np.asarray(m.convert("L"))
    if m.shape != v.shape[:2]:
        sys.exit("Hai ảnh phải cùng cỡ: %s và %s" % (v.shape[1::-1], m.shape[::-1]))
    V = v[..., 3] > 127
    im, lv, why, st = fill(v, V, (m > 127) | V, a.name)
    if im is None:
        print("KẾT LUẬN: không. %s. Phần này %s, chưa ghi ảnh nào. %s" % (why, REDRAW, st))
        return 2
    Image.fromarray(im).save(a.out)
    print("KẾT LUẬN: %s. %s %s -> %s" % (lv, why, st, os.path.abspath(a.out)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
