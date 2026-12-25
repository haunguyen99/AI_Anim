"""Asset Split: phần xử lý ảnh cho trang tách asset (tools/asset_split/server.py).

- region():   Auto Region, chọn vùng màu liền kề, bị chặn bởi cạnh (như Object Selection của Photoshop, bản OpenCV)
- grabcut():  tinh chỉnh vùng chọn thô (lasso / brush) bám đúng mép vật
- run_gen():  gọi model ảnh: gpt-image (mặc định, chạy song song được; tools/gpt_image.py) hoặc Codex CLI (dự phòng); ép bằng ASSET_GEN=gpt-image|codex|lama
- lama_part(): dự phòng cuối, lấp phần khuất nhỏ ngay trên máy (lama.py); không theo lời tả, không vẽ được vật mới
- gen_*():    gen lại phần khuyết qua run_gen(): cắt ô vuông quanh vùng, tô magenta vùng cần gen,
              ghép kết quả CHỈ trong vùng đó (ngoài vùng giữ nguyên pixel gốc)
- export_psd(): PSD nhiều layer (psd-tools) + PNG từng layer đã cắt sát + layers.json (toạ độ)
"""
import base64
import io
import json
import os
import subprocess
import sys
import tempfile
import time

import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))


# ---------- ảnh <-> dataURL ----------
def from_dataurl(s):
    return Image.open(io.BytesIO(base64.b64decode(s.split(",", 1)[1]))).convert("RGBA")


def to_dataurl(im):
    b = io.BytesIO()
    im.save(b, "PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def mask_png(m):
    """mask uint8 (0..255) -> PNG RGBA trắng, alpha = mask (trang vẽ thẳng làm vùng chọn)."""
    a = np.zeros(m.shape + (4,), np.uint8)
    a[..., :3] = 255
    a[..., 3] = m
    return to_dataurl(Image.fromarray(a, "RGBA"))


# ---------- Auto Region ----------
def region(rgba, x, y, tol=14, edge=True, grow=2):
    """Vùng màu liền kề quanh (x, y). Cạnh Canny là hàng rào, pixel trong suốt cũng chặn.
    Bấm vào chỗ trong suốt thì chọn cả mảng trong suốt liền kề."""
    h, w = rgba.shape[:2]
    x = int(min(max(x, 0), w - 1))
    y = int(min(max(y, 0), h - 1))
    alpha = rgba[..., 3]
    if alpha[y, x] < 10:
        n, lab = cv2.connectedComponents((alpha < 10).astype(np.uint8), connectivity=4)
        return ((lab == lab[y, x]) * 255).astype(np.uint8)
    bgr = cv2.cvtColor(rgba[..., :3], cv2.COLOR_RGB2BGR)
    sm = cv2.bilateralFilter(bgr, 7, 28, 7)
    lab = cv2.cvtColor(sm, cv2.COLOR_BGR2Lab)
    barrier = np.zeros((h + 2, w + 2), np.uint8)
    barrier[1:-1, 1:-1][alpha < 10] = 1
    if edge:
        g = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY)
        ed = cv2.Canny(g, 35, 105)
        ed = cv2.dilate(ed, np.ones((2, 2), np.uint8))
        barrier[1:-1, 1:-1][ed > 0] = 1
    barrier[y + 1, x + 1] = 0
    flags = 4 | cv2.FLOODFILL_FIXED_RANGE | cv2.FLOODFILL_MASK_ONLY | (255 << 8)
    cv2.floodFill(lab, barrier, (x, y), 0, (tol,) * 3, (tol,) * 3, flags)
    m = (barrier[1:-1, 1:-1] == 255).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    if grow > 0:   # lấy luôn nét viền mỏng quanh vùng
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * grow + 1, 2 * grow + 1))
        m2 = cv2.dilate(m, k)
        m = np.where(alpha < 10, 0, m2).astype(np.uint8)
    return m


# ---------- GrabCut ----------
def grabcut(rgba, mask, iters=5):
    """Tinh chỉnh vùng chọn thô: trong vùng = có thể là vật, quanh vùng = có thể là nền, xa hơn = chắc chắn nền."""
    h, w = mask.shape
    sel = mask > 127
    ys, xs = np.where(sel)
    if len(xs) < 30:
        return mask
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    bw, bh = x1 - x0, y1 - y0
    m = int(max(12, 0.18 * max(bw, bh)))
    cx0, cy0, cx1, cy1 = max(0, x0 - m), max(0, y0 - m), min(w, x1 + m), min(h, y1 + m)
    img = cv2.cvtColor(rgba[cy0:cy1, cx0:cx1, :3], cv2.COLOR_RGB2BGR)
    s = sel[cy0:cy1, cx0:cx1].astype(np.uint8)
    al = rgba[cy0:cy1, cx0:cx1, 3]
    e = max(3, int(0.06 * min(bw, bh)))
    gc = np.full(s.shape, cv2.GC_BGD, np.uint8)
    band = cv2.dilate(s, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * m // 2 + 1,) * 2))
    gc[band > 0] = cv2.GC_PR_BGD
    gc[s > 0] = cv2.GC_PR_FGD
    core = cv2.erode(s, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * e + 1,) * 2))
    gc[core > 0] = cv2.GC_FGD
    gc[al < 10] = cv2.GC_BGD
    bgd = np.zeros((1, 65), np.float64)
    fgd = np.zeros((1, 65), np.float64)
    try:
        cv2.grabCut(img, gc, None, bgd, fgd, iters, cv2.GC_INIT_WITH_MASK)
    except cv2.error:
        return mask
    r = ((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD)).astype(np.uint8) * 255
    r = cv2.morphologyEx(r, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    r = cv2.morphologyEx(r, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    out = np.zeros_like(mask)
    out[cy0:cy1, cx0:cx1] = r
    return out


# ---------- Gen vùng khuyết ----------
MAGENTA = np.array([255, 0, 255], np.float32)
KEYS = [(0, 255, 0), (0, 0, 255), (255, 255, 0), (0, 255, 255), (255, 128, 0)]
GEN_PX = 1024   # cạnh ảnh gửi cho model


def gen_prepare(layer, mask):
    """layer: RGBA (cỡ doc), mask: uint8 cỡ doc (vùng cần gen). Trả về dict gửi model + thông tin để ghép lại."""
    H, W = mask.shape
    mask = (mask > 127).astype(np.uint8) * 255
    ys, xs = np.where(mask > 0)
    if len(xs) == 0:
        raise ValueError("Chưa có vùng cần gen")
    bx0, bx1, by0, by1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    side = int(max(bx1 - bx0, by1 - by0) * 1.6) + 48
    side = max(side, 256)
    cx, cy = (bx0 + bx1) // 2, (by0 + by1) // 2
    x0, y0 = cx - side // 2, cy - side // 2
    pad = (max(0, -y0), max(0, y0 + side - H), max(0, -x0), max(0, x0 + side - W))
    sx0, sy0 = max(0, x0), max(0, y0)
    sx1, sy1 = min(W, x0 + side), min(H, y0 + side)
    crop = np.zeros((side, side, 4), np.uint8)
    cm = np.zeros((side, side), np.uint8)
    crop[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = layer[sy0:sy1, sx0:sx1]
    cm[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = mask[sy0:sy1, sx0:sx1]
    # nới vùng gen vài pixel để mép hoà vào ngữ cảnh
    cmg = cv2.dilate(cm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    inside = np.zeros((side, side), bool)
    inside[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = True
    # layer có phần trong suốt quanh vùng gen (hoặc ô vuông vượt mép) thì gen trên nền phẳng rồi tách nền
    transp = (crop[..., 3] < 245) & (cmg == 0) & inside
    key = None
    if transp.mean() > 0.01 or not inside.all() and (crop[..., 3][inside] < 245).mean() > 0.01:
        px = crop[..., :3][(crop[..., 3] > 200)]
        best, bd = KEYS[0], -1
        for k in KEYS:
            d = np.abs(px.astype(np.int32) - np.array(k)).sum(1).min() if len(px) else 999
            if d > bd:
                best, bd = k, d
        key = best
    rgb = crop[..., :3].astype(np.float32)
    a = crop[..., 3:4].astype(np.float32) / 255
    if key is not None:
        flat = rgb * a + np.array(key, np.float32) * (1 - a)
    else:
        flat = rgb
        if not inside.all():
            flat = np.pad(rgb[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0], ((pad[0], pad[1]), (pad[2], pad[3]), (0, 0)), "reflect")
    flat = flat.copy()
    flat[cmg > 0] = MAGENTA
    img = Image.fromarray(np.clip(flat, 0, 255).astype(np.uint8), "RGB").resize((GEN_PX, GEN_PX), Image.LANCZOS)
    return dict(img=img, x0=x0, y0=y0, side=side, crop=crop, cm=cm, cmg=cmg, key=key,
                bounds=(sx0, sy0, sx1, sy1), W=W, H=H)


def gen_finish(prep, out_img):
    """Ghép kết quả model vào vùng gen. Trả về (png dataURL, x, y, w, h) đúng phần nằm trong doc."""
    side = prep["side"]
    out = np.asarray(out_img.convert("RGB").resize((side, side), Image.LANCZOS)).astype(np.float32)
    key = prep["key"]
    crop = prep["crop"].astype(np.float32)
    if key is not None:
        k = np.array(key, np.float32)
        d = np.sqrt(((out - k) ** 2).sum(2))
        al = np.clip((d - 40) / 90, 0, 1)[..., None]
        out = np.where(al > 0.02, (out - (1 - al) * k) / np.maximum(al, 0.02), out)
        patch = np.concatenate([np.clip(out, 0, 255), al * 255], 2)
    else:
        patch = np.concatenate([out, np.full(out.shape[:2] + (1,), 255, np.float32)], 2)
    m = prep["cmg"].astype(np.float32) / 255
    m = cv2.GaussianBlur(m, (0, 0), 1.6)[..., None]
    m = np.where(prep["cm"][..., None] > 0, np.maximum(m, 0.97), m)   # trong vùng vẽ: lấy gần như 100% kết quả
    # alpha-aware: ghép premultiplied để mép trong suốt không viền
    pa, ca = patch[..., 3:4] / 255, crop[..., 3:4] / 255
    pre = patch[..., :3] * pa * m + crop[..., :3] * ca * (1 - m)
    na = pa * m + ca * (1 - m)
    rgb = np.where(na > 1e-4, pre / np.maximum(na, 1e-4), 0)
    res = np.concatenate([rgb, na * 255], 2).clip(0, 255).astype(np.uint8)
    sx0, sy0, sx1, sy1 = prep["bounds"]
    x0, y0 = prep["x0"], prep["y0"]
    res = res[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0]
    return to_dataurl(Image.fromarray(res, "RGBA")), int(sx0), int(sy0), int(sx1 - sx0), int(sy1 - sy0)


def build_prompt(user, key, has_mag=True):
    s = ("Edit the attached image. The region filled with solid MAGENTA (#FF00FF) is missing or must be repainted. "
         "Repaint ONLY the magenta region so it continues the surrounding artwork naturally: same art style, line weight, "
         "palette, lighting, shading, texture and perspective; complete any cut-off shapes plausibly. "
         "Keep everything outside the magenta region exactly as it is, same framing, same size, no borders or text, "
         "no magenta left in the result. "
         "The magenta region is where a part of the character/object was cut away so it can animate separately: "
         "rebuild ONLY what the remaining body of the object would show behind the removed part (the hidden continuation of the "
         "object itself), so no gap is revealed when the removed part moves. "
         "NEVER extend the object outward and never paint new objects: where the magenta region lies against empty background "
         "(outside the object's silhouette), paint it as that same empty background. ")
    if key:
        s += ("The flat background colour (RGB %d,%d,%d) is a transparent-background stand-in: keep it perfectly flat and unchanged "
              "and do not paint any shadow or object on it; use exactly this colour for any magenta area that is outside the object. " % key)
    if user and user.strip():
        s += "What the missing part should be: " + user.strip() + ". "
    return s


_SKILL_GPT = os.path.join(os.path.expanduser("~"), ".claude", "skills", "gpt-image", "gpt_image.py")
_REPO_GPT = os.path.normpath(os.path.join(HERE, "..", "gpt_image.py"))


def gpt_image_script():
    """Script vẽ gpt-image dùng được trên máy này, hoặc None. Thứ tự: ASSET_GPT_IMAGE -> skill ở máy -> tools/gpt_image.py của repo.
    Có file mà máy chưa có địa chỉ + khoá API thì vẫn là None."""
    own = os.environ.get("ASSET_GPT_IMAGE")
    if own:   # người dùng tự chỉ script: tự lo cấu hình của nó
        own = os.path.expanduser(own)
        return own if os.path.isfile(own) else None
    try:
        import gpt_image
        c = gpt_image.find_config()
    except ImportError:
        return None
    if not c:
        return None
    # skill ở máy chỉ biết cặp ANTHROPIC_*; cấu hình riêng cho ảnh (GPT_IMAGE_*) thì phải dùng bản của repo
    return _SKILL_GPT if c[2] == "ANTHROPIC_BASE_URL" and os.path.isfile(_SKILL_GPT) else _REPO_GPT


def gen_backend():
    """'fake' | 'gpt-image' | 'codex' | 'lama' | None. gpt-image khi máy có cấu hình dùng được (không hỏi mạng; muốn chắc thì check_machine.py), không thì Codex,
    không thì LaMa (chỉ lấp phần khuất nhỏ qua lama_part; run_gen sẽ báo lỗi)."""
    if os.environ.get("ASSET_FAKE_CODEX"):
        return "fake"
    want = os.environ.get("ASSET_GEN")
    if want not in ("codex", "lama") and gpt_image_script():
        return "gpt-image"
    if want == "gpt-image":
        return None
    if want != "lama":
        try:
            find_codex()
            return "codex"
        except (SystemExit, ImportError):
            pass
    if want == "codex":
        return None
    try:
        import lama
        return "lama" if lama.has_runtime() else None
    except ImportError:
        return None


def lama_small():
    """bật bằng ASSET_LAMA_SMALL=1: phần khuất nhỏ mức "được" thì lấp bằng LaMa cho nhanh dù máy có gpt-image. Mặc định TẮT: mới so 10 phần."""
    return os.environ.get("ASSET_LAMA_SMALL") == "1"


def lama_part(rgba, V, Hc, hid=None, name="", patch=False, band=16):
    """Lấp phần khuất bằng LaMa. hid = hình phần khuất đã biết (nét Vùng bù); chưa có thì chỉ lấp khe kẹp giữa hai phía nhìn thấy và dải mép `band` px.
    Trả (dataURL, x, y, w, h, stat) như complete_finish, hoặc (None, lý do) khi phần này cần vẽ tay / máy có gpt-image."""
    import lama
    if hid is not None and hid.any() or patch:
        H = Hc & ~V
    else:
        d = cv2.distanceTransform((~V).astype(np.uint8), cv2.DIST_L2, 5)
        H = Hc & ~V & ((d <= band) | (lama.enclosed(V, Hc & ~V) & (d <= lama.LIMIT["được"]["kin"])))
    im, lv, why, st = lama.fill(rgba, V, V | H, name, patch)
    if im is None:
        return None, "%s (%s)" % (lama.REDRAW, why)
    ys, xs = np.where(im[..., 3] > 8)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()) + 1, int(ys.min()), int(ys.max()) + 1
    n = int(H.sum())
    s = dict(cov=1.0, added=n, fill=round(n / max(int((Hc & ~V).sum()), 1), 3), lama=lv, why=why)
    return to_dataurl(Image.fromarray(im[y0:y1, x0:x1], "RGBA")), x0, y0, x1 - x0, y1 - y0, s


def flat_on_key(im, key):
    """Model hay trả nền trong suốt dù prompt xin nền key: đặt lên nền key, không thì rác màu dưới alpha 0 bị tính là vật."""
    im = im.convert("RGBA")
    if key is None:
        return im.convert("RGB")
    bg = Image.new("RGBA", im.size, tuple(int(v) for v in key) + (255,))
    bg.alpha_composite(im)
    return bg.convert("RGB")


def run_gen(prompt, in_png, out_png, key=None, timeout=600, size="1024x1024", raw=False):
    """Một lượt tạo ảnh bằng backend đang có. in_png: một đường dẫn hoặc danh sách (ảnh 1, ảnh 2…). Trả ảnh RGB trên nền key;
    raw=True trả nguyên ảnh model (RGBA nếu có alpha) cho partkit.unkey: phần trùng màu key không bị ăn.
    size: 1024x1024 (thật ra nhận 1254x1254), 1536x1024, 1024x1536; xin lớn hơn vẫn chỉ được các cỡ này."""
    b = gen_backend()
    if b is None:
        raise RuntimeError("Máy này chưa có công cụ tạo ảnh (gpt-image hoặc Codex): chạy tools/asset_split/check_machine.py để xem cách nối")
    if b == "lama":
        raise RuntimeError("Máy này chỉ có LaMa: lấp được phần khuất nhỏ, không vẽ theo lời tả được. Phần này cần vẽ tay hoặc máy có gpt-image "
                           "(cách nối: tools/asset_split/check_machine.py)")
    if b != "gpt-image":
        return run_codex(prompt, in_png, out_png)
    if os.path.exists(out_png):   # script không ghi đè
        os.remove(out_png)
    ins = [in_png] if isinstance(in_png, str) else list(in_png)
    cmd = [sys.executable, gpt_image_script(), "--prompt", prompt, "--size", size, "--out", os.path.abspath(out_png)]
    for f in ins:
        cmd += ["--image", os.path.abspath(f)]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        raise RuntimeError("gpt-image không trả lời sau %d giây" % timeout)
    if p.returncode or not os.path.exists(out_png):
        raise RuntimeError("gpt-image lỗi: " + (p.stderr or p.stdout).strip()[-300:])
    return Image.open(out_png) if raw else flat_on_key(Image.open(out_png), key)


def find_codex():
    import codex_img
    return codex_img.find_codex()


def _fake_codex(prompt, in_png, out_png):
    """Chỉ để tự kiểm. Chế độ lấp (1 ảnh): tô xám chỗ magenta. Chế độ bù phần khuất (2 ảnh, prompt có 'TWO images'):
    magenta → màu trung bình của phần (giả lập model vẽ tiếp phần khuất)."""
    import re
    ins = [in_png] if isinstance(in_png, str) else list(in_png)
    a = np.asarray(Image.open(ins[0]).convert("RGB")).copy()
    mg = (a[..., 0] > 200) & (a[..., 1] < 70) & (a[..., 2] > 200)
    if "COMPLETE standalone" in prompt:   # chế độ "vẽ cả vật": giả lập model vẽ thêm một dải quanh phần nhìn thấy
        key = np.array([int(v) for v in re.search(r"RGB\((\d+),(\d+),(\d+)\)", prompt).groups()])
        notkey = np.abs(a.astype(int) - key).sum(2) > 60
        grow = cv2.dilate(notkey.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (161, 161))) > 0
        a[grow & ~notkey] = a[notkey].mean(0) if notkey.any() else (120, 160, 200)
    elif "TWO images" in prompt:
        key = np.array([int(v) for v in re.search(r"RGB\((\d+),(\d+),(\d+)\)", prompt).groups()])
        notkey = (np.abs(a.astype(int) - key).sum(2) > 60) & ~mg
        a[mg] = a[notkey].mean(0) if notkey.any() else (120, 160, 200)
    else:
        a[mg] = (120, 160, 200)
    Image.fromarray(a.astype(np.uint8)).save(out_png)
    return Image.open(out_png).convert("RGB")


def run_codex(prompt, in_png, out_png, timeout=420):   # in_png: một đường dẫn hoặc danh sách (ảnh 1, ảnh 2…)
    """Một lần codex exec: ảnh vào = in_png (kèm -i), ảnh ra = out_png. Xếp hàng chung khoá với codex_img.py."""
    if os.environ.get("ASSET_FAKE_CODEX"):   # chỉ để tự kiểm: giả lập model (chép phần trắng của mặt nạ lên nền key)
        return _fake_codex(prompt, in_png, out_png)
    codex = find_codex()
    lock = os.path.join(tempfile.gettempdir(), "codex_img.lock")
    t0 = time.time()
    while True:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            try:
                if time.time() - os.path.getmtime(lock) > timeout + 60:
                    os.remove(lock)
            except OSError:
                pass
            time.sleep(2)
    try:
        if os.path.exists(out_png):
            os.remove(out_png)
        task = ("Generate exactly ONE image with your built-in image generation tool (not the CLI fallback), "
                "using the attached image(s) as the reference. Request:\n" + prompt.strip()
                + "\n\nThen copy the generated PNG to this exact path: " + os.path.abspath(out_png)
                + "\nReply with only that path. Do not create any other files.")
        ins = [in_png] if isinstance(in_png, str) else list(in_png)
        cmd = [codex, "exec", "--skip-git-repo-check", "-s", "workspace-write",
               "-C", os.path.dirname(os.path.abspath(out_png)), "--json"]
        for f in ins:
            cmd += ["-i", os.path.abspath(f)]
        cmd.append("-")   # prompt qua stdin: -i nhận nhiều file nên sẽ nuốt prompt đứng sau
        try:
            p = subprocess.run(cmd, input=task, capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=timeout)
        except subprocess.TimeoutExpired:   # Codex treo: báo như lỗi thường để server thử lại / bỏ qua phần này
            raise RuntimeError("Codex không trả lời sau %d giây (dịch vụ gen chậm hoặc kẹt)" % timeout)
        if not os.path.exists(out_png):
            last = ""
            for line in p.stdout.splitlines():
                try:
                    ev = json.loads(line)
                except ValueError:
                    continue
                it = ev.get("item") or {}
                if it.get("type") == "agent_message":
                    last = it.get("text", "")
            raise RuntimeError("Codex không trả ảnh sau %ds: %s" % (time.time() - t0, last or p.stderr[-400:]))
        return Image.open(out_png).convert("RGB")
    finally:
        os.close(fd)
        try:
            os.remove(lock)
        except OSError:
            pass


# ---------- PSD / PNG ----------
def export_psd(doc_dir, name, w, h, layers):
    """layers: [{name, x, y, vis, opacity, img(PIL RGBA)}] dưới -> trên. Ghi PSD + PNG cắt sát + layers.json."""
    from psd_tools import PSDImage
    from psd_tools.api.layers import PixelLayer
    out = os.path.join(doc_dir, "export")
    pngs = os.path.join(out, name + "_layers")
    os.makedirs(pngs, exist_ok=True)
    for f in os.listdir(pngs):
        os.remove(os.path.join(pngs, f))
    psd = PSDImage.new("RGB", (w, h))
    meta = []
    comp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for i, L in enumerate(layers):
        im = L["img"]
        bb = im.getbbox()      # cắt sát phần có pixel
        if bb is None:
            bb = (0, 0, 1, 1)
        im = im.crop(bb)
        x, y = int(L["x"]) + bb[0], int(L["y"]) + bb[1]
        pl = PixelLayer.frompil(im, psd, L["name"], top=y, left=x)
        pl.opacity = int(round(255 * float(L.get("opacity", 1))))
        pl.visible = bool(L.get("vis", True))
        psd.append(pl)
        fn = "%02d_%s.png" % (i, "".join(c if c.isalnum() or c in "-_" else "_" for c in L["name"]))
        im.save(os.path.join(pngs, fn))
        meta.append(dict(name=L["name"], file=fn, x=x, y=y, w=im.width, h=im.height, visible=pl.visible,
                         opacity=float(L.get("opacity", 1))))
        if L.get("blend", "normal") != "normal":   # "additive": rig_kit đọc lại thành blend của slot
            from psd_tools.constants import BlendMode
            meta[-1]["blend"] = L["blend"]
            pl.blend_mode = {"additive": BlendMode.LINEAR_DODGE, "multiply": BlendMode.MULTIPLY, "screen": BlendMode.SCREEN}[L["blend"]]
        if pl.visible:
            tmp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            tmp.paste(im, (x, y))
            if L.get("opacity", 1) < 1:
                a = tmp.getchannel("A").point(lambda v: int(v * L["opacity"]))
                tmp.putalpha(a)
            comp = Image.alpha_composite(comp, tmp)
    path = os.path.join(out, name + ".psd")
    psd.save(path)
    comp.save(os.path.join(out, name + "_flat.png"))
    with open(os.path.join(pngs, "layers.json"), "w", encoding="utf-8") as f:
        json.dump(dict(doc=name, width=w, height=h, layers=meta), f, ensure_ascii=False, indent=1)
    return path, pngs


# ---------- Xoá nền tự động (matte mềm: không lẹm vào asset, không viền nền) ----------
def bg_colors(rgb):
    """Các màu nền suy từ viền ảnh (k-means ≤ 3 màu: nền đặc, nền caro 2 màu, nền gradient nhẹ)."""
    h, w = rgb.shape[:2]
    border = np.concatenate([rgb[0], rgb[-1], rgb[1:-1, 0], rgb[1:-1, -1]]).astype(np.float32)
    k = 3 if len(border) > 60 else 1
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    _, lab, cen = cv2.kmeans(border, k, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    cnt = np.bincount(lab.ravel(), minlength=k)
    keep = cen[(cnt >= 0.06 * len(border)) & (cnt >= 0.25 * cnt.max())]   # cụm nhỏ (vd chân nhân vật bị khung ảnh cắt) không phải màu nền
    return keep if len(keep) else cen[:1]


def matte(rgba, tol=30):
    """Trả (alpha float 0..1, rgb float đã gỡ màu nền ở mép, removed = tỉ lệ ảnh bị coi là nền).
    Ảnh đã có trong suốt thì giữ nguyên alpha. Ảnh nền đặc: nền = vùng gần màu nền NỐI với viền ảnh (lỗ kín bên trong asset được giữ);
    mép asset (dải ±2 px) tính alpha bằng phép chiếu màu pixel lên đoạn nền→màu asset gần đó, rồi gỡ màu nền khỏi pixel (không viền, không ăn vào asset)."""
    h, w = rgba.shape[:2]
    a = rgba[..., 3].astype(np.float32) / 255
    rgb = rgba[..., :3].astype(np.float32)
    if (a < 0.8).mean() > 0.01:
        return a, rgb, float((a < 0.05).mean())
    bgc = bg_colors(rgba[..., :3])
    dists = np.stack([np.sqrt(((rgb - c) ** 2).sum(2)) for c in bgc], 0)
    d, which = dists.min(0), dists.argmin(0)
    near = (d < tol).astype(np.uint8)
    n, lab = cv2.connectedComponents(near, connectivity=4)
    ext = np.zeros(n, bool)
    for e in (lab[0], lab[-1], lab[:, 0], lab[:, -1]):
        ext[np.unique(e)] = True
    ext[0] = False
    E = ext[lab] & (near > 0)
    if E.mean() < 0.01:   # không thấy nền (nền không đều / ảnh không có nền): không xoá gì
        return np.ones((h, w), np.float32), rgb, 0.0
    # bỏ đốm nền nhỏ nằm trong asset không nối viền đã loại ở trên; giữ mảnh asset nhỏ (≥ 30 px) ở ngoài
    k5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    Eu = E.astype(np.uint8)
    band = (cv2.dilate(Eu, k5) > 0) & (cv2.dilate(1 - Eu, k5) > 0)
    alpha = np.where(E, 0.0, 1.0).astype(np.float32)
    fg = rgb.copy()
    inner = (cv2.erode(1 - Eu, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0).astype(np.float32)   # chắc chắn là asset
    wsum = cv2.GaussianBlur(inner, (0, 0), 3)
    fsum = cv2.GaussianBlur(rgb * inner[..., None], (0, 0), 3)
    F = np.where(wsum[..., None] > 1e-3, fsum / np.maximum(wsum[..., None], 1e-3), rgb)
    B = bgc[which]
    FB = F - B
    den = (FB ** 2).sum(2)
    num = ((rgb - B) * FB).sum(2)
    al = np.clip(num / np.maximum(den, 1.0), 0, 1)
    al = np.where(den < 20 ** 2, np.where(E, 0.0, 1.0), al)   # asset gần giống màu nền: không tách mềm được, giữ nhị phân
    alpha = np.where(band, al, alpha).astype(np.float32)
    dec = (rgb - (1 - alpha[..., None]) * B) / np.maximum(alpha[..., None], 0.05)
    t = np.clip(alpha / 0.5, 0, 1)[..., None]   # alpha thấp: màu gỡ nền không tin được (chia cho số nhỏ), dùng màu asset lân cận
    fg = np.where(band[..., None] & (alpha[..., None] > 0.02), t * np.clip(dec, 0, 255) + (1 - t) * F, rgb)
    alpha[alpha < 0.02] = 0
    return alpha, fg, float((alpha < 0.05).mean())


def remove_bg(rgba, holes=None):
    """RGBA uint8 → (RGBA uint8 đã xoá nền, tỉ lệ nền bị xoá). Khói / quầng sáng mờ bị cắt cụt: đừng dùng kết quả làm mẫu cho phần đó.
    holes: None = chỉ xoá nền nối viền ảnh; mask bool (có thể toàn False) = xoá CẢ mảng nền kín (kẽ tóc, giữa dây cung và cung, giữa hai chân)
    trừ chỗ mask True (mắt, răng, vật màu giống nền)."""
    alpha, fg, removed = matte(rgba)
    if holes is not None:
        c = rgba[..., :3].astype(np.float32)
        d = np.min([np.sqrt(((c - b) ** 2).sum(2)) for b in bg_colors(rgba[..., :3])], 0)
        n, lab, st, _ = cv2.connectedComponentsWithStats(((d < 14) & (alpha > .5)).astype(np.uint8), connectivity=4)
        hit = np.bincount(lab[holes], minlength=n) > 0
        kill = (st[:, cv2.CC_STAT_AREA] >= 25) & ~hit
        kill[0] = False
        m = cv2.dilate(kill[lab].astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        alpha = np.where(m, np.where(kill[lab], 0, np.clip((d - 10) / 60, 0, 1)), alpha)
        removed = float((alpha < .05).mean())
    out = np.concatenate([np.clip(fg, 0, 255), (alpha * 255)[..., None]], 2).astype(np.uint8)
    return out, removed


# ---------- Tự dò asset cho vùng tách ----------
def silhouette(rgba):
    """Hình bóng của asset (uint8 0/255) và vùng 'có chút asset' (alpha > 0.02, gồm cả mép mềm)."""
    alpha, _, _ = matte(rgba)
    sil = (alpha > 0.5).astype(np.uint8)
    h, w = sil.shape
    n, lab, st, _ = cv2.connectedComponentsWithStats(sil, connectivity=8)
    keep = np.zeros(n, bool)
    keep[1:] = st[1:, cv2.CC_STAT_AREA] >= max(30, 0.0005 * h * w)
    return (keep[lab] * 255).astype(np.uint8), ((alpha > 0.02) * 255).astype(np.uint8)


def part_region(rgba, raw):
    """Nét vẽ thô (raw, 0/255 cỡ doc) → vùng ôm đúng pixel asset: bỏ phần nền, GrabCut ôm mép, nở 1 px để không lẹm mép mềm."""
    sil, anyp = silhouette(rgba)
    cand = ((raw > 127) & (sil > 0)).astype(np.uint8) * 255
    area = int((cand > 0).sum())
    if area < 30:
        return np.zeros_like(cand)
    work = rgba.copy()
    work[..., 3] = sil   # nền (ngoài hình bóng) = trong suốt để GrabCut coi là nền chắc chắn
    r = grabcut(work, cand)
    r = ((r > 127) & (sil > 0)).astype(np.uint8)
    if r.sum() < 0.35 * area:   # GrabCut co quá tay: giữ phần nét trúng asset
        r = (cand > 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(r, connectivity=8)
    if n > 2:   # chỉ giữ mảnh nào chứa phần lớn nét
        cnt = np.bincount(lab[cand > 0], minlength=n)
        cnt[0] = 0
        keep = cnt >= 0.1 * max(cnt.max(), 1)
        r = keep[lab].astype(np.uint8)
    inv = (r == 0).astype(np.uint8)   # lấp lỗ nhỏ bên trong (không phải lỗ do nền)
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv, connectivity=4)
    for k in range(1, n):
        if st[k, cv2.CC_STAT_AREA] < 0.002 * r.size and not (sil[lab == k] == 0).any():
            r[lab == k] = 1
    r = cv2.dilate(r, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))   # nở 1 px lấy nốt mép mềm (chỉ trong vùng có asset)
    r = r & (anyp > 0).astype(np.uint8)
    return (r * 255).astype(np.uint8)


# ---------- MobileSAM (ONNX): tách vật theo điểm / khung ----------
_SAM_URL = "https://huggingface.co/Acly/MobileSAM/resolve/main/"
_SAM_FILES = ("mobile_sam_image_encoder.onnx", "sam_mask_decoder_multi.onnx")
_SAM = {}


def sam_available():
    try:
        import onnxruntime  # noqa: F401
    except ImportError:
        return False
    return True


def _sam_load():
    if "enc" in _SAM:
        return _SAM
    import onnxruntime as ort
    md = os.path.join(HERE, "models")
    os.makedirs(md, exist_ok=True)
    for f in _SAM_FILES:
        p = os.path.join(md, f)
        if not os.path.exists(p):   # lần đầu: tải mô hình (~44 MB, MIT) từ Hugging Face
            import urllib.request
            urllib.request.urlretrieve(_SAM_URL + f, p + ".part")
            os.replace(p + ".part", p)
    so = ort.SessionOptions()
    so.intra_op_num_threads = max(1, (os.cpu_count() or 4) - 1)
    pv = ["CPUExecutionProvider"]
    _SAM["enc"] = ort.InferenceSession(os.path.join(md, _SAM_FILES[0]), so, providers=pv)
    _SAM["dec"] = ort.InferenceSession(os.path.join(md, _SAM_FILES[1]), so, providers=pv)
    return _SAM


def sam_embed(rgba):
    """Ảnh RGBA → (embedding, scale). Ghép lên nền xám để vùng trong suốt không thành màu lạ. Nhớ embedding của ảnh gần nhất."""
    import hashlib
    key = hashlib.md5(rgba.tobytes()).hexdigest()
    if _SAM.get("key") == key:
        return _SAM["emb"], _SAM["scale"]
    s = _sam_load()
    a = rgba[..., 3:4].astype(np.float32) / 255
    rgb = rgba[..., :3].astype(np.float32) * a + 128.0 * (1 - a)
    h, w = rgb.shape[:2]
    scale = 1024.0 / max(h, w)
    nh, nw = int(round(h * scale)), int(round(w * scale))
    img = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
    emb = s["enc"].run(None, {"input_image": img.astype(np.float32)})[0]
    _SAM.update(key=key, emb=emb, scale=scale)
    return emb, scale


def sam_predict(rgba, box=None, pos=(), neg=()):
    """Trả (masks bool (k,H,W), iou (k,)): 4 mặt nạ (từ phần nhỏ tới cả vật). box = (x0,y0,x1,y1) toạ độ ảnh; pos / neg = [(x,y)]."""
    emb, scale = sam_embed(rgba)
    H, W = rgba.shape[:2]
    pts, lab = [], []
    if box is not None:
        pts += [(box[0], box[1]), (box[2], box[3])]
        lab += [2, 3]
    for p in pos:
        pts.append(p)
        lab.append(1)
    for p in neg:
        pts.append(p)
        lab.append(0)
    if box is None:   # decoder cần một điểm đệm nhãn -1 khi không có khung
        pts.append((0, 0))
        lab.append(-1)
    pc = (np.array(pts, np.float32) * scale)[None]
    out = _sam_load()["dec"].run(None, {"image_embeddings": emb, "point_coords": pc, "point_labels": np.array(lab, np.float32)[None],
                                       "mask_input": np.zeros((1, 1, 256, 256), np.float32), "has_mask_input": np.zeros(1, np.float32),
                                       "orig_im_size": np.array([H, W], np.float32)})
    return out[0][0] > 0, out[1][0]


# ---------- Phân vùng đa nhãn: nét khoanh thô của các vùng → mỗi pixel asset thuộc đúng một phần ----------
def loop_interior(st, S=None):
    """Nét một vùng (bool) → (zone bool, kind, gap). kind: loop (vòng kín / khép được khe) | hull (vòng hở lớn, lấy bao lồi) | fill (nét tô)."""
    h, w = st.shape
    ys, xs = np.where(st)
    if len(xs) == 0:
        return st.copy(), "empty", -1
    md = max(xs.max() - xs.min(), ys.max() - ys.min())
    su = st.astype(np.uint8)
    hull0 = cv2.convexHull(np.stack([xs, ys], 1).astype(np.int32))
    hull_area = max(cv2.contourArea(hull0), 1.0)
    for r in (0, 3, 6, 10, 16, 24, 36, 54, 80):
        if r > 0.3 * md:
            break
        s2 = cv2.morphologyEx(su, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))) if r else su
        n, lab = cv2.connectedComponents((s2 == 0).astype(np.uint8), connectivity=4)
        border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])).tolist())
        inside = np.isin(lab, [k for k in range(1, n) if k not in border])
        if inside.sum() > max(300, 0.04 * st.sum(), 0.2 * hull_area):   # ruột đủ lớn so với bao lồi của nét (không phải túi nhỏ do nét tự cắt)
            return inside | st, "loop", r
    hull = cv2.convexHull(np.stack([xs, ys], 1).astype(np.int32))
    hm = np.zeros((h, w), np.uint8)
    cv2.fillConvexPoly(hm, hull, 1)
    if md > 60 and st.sum() < 0.4 * hm.sum():   # nét mảnh trải rộng = vòng hở lớn → bao lồi; nét dày đặc = tô
        return hm > 0, "hull", -1
    return cv2.morphologyEx(su, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0, "fill", -1


def _neighbor_label(label, comp, own):
    """Nhãn (≥ 0, ≠ own) kề nhất với mảnh comp (bool), theo độ dài biên chung; -1 nếu không kề nhãn nào."""
    ring = (cv2.dilate(comp.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & ~comp
    v = label[ring]
    v = v[(v >= 0) & (v != own)]
    return int(np.bincount(v).argmax()) if len(v) else -1


def _core_points(mask, k=3, margin=6):
    """Tối đa k điểm nằm sâu trong mask (cực đại khoảng cách tới mép, lấy cách xa nhau) → [(x, y)]."""
    m = mask.astype(np.uint8)
    dt = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    if dt.max() < 1:
        return []
    pts = []
    work = dt.copy()
    r = max(8, int(dt.max() * 0.9))
    for _ in range(k):
        y, x = np.unravel_index(work.argmax(), work.shape)
        if work[y, x] < max(2.0, min(dt.max() * 0.35, margin)):
            break
        pts.append((int(x), int(y)))
        cv2.circle(work, (x, y), r, 0, -1)
    return pts


def _mode_smooth(label, region, n, r=5):
    """Làm mượt biên: trong `region`, mỗi pixel lấy nhãn chiếm nhiều nhất ở lân cận (2r+1)² (bỏ răng cưa / chấm lẫn do hai nguồn phân xử)."""
    h, w = label.shape
    best = np.full((h, w), -1.0, np.float32)
    out = label.copy()
    ks = (2 * r + 1, 2 * r + 1)
    for k in range(-1, n + 1):
        m = (label == k).astype(np.float32)
        if not m.any():
            continue
        sc = cv2.blur(m, ks)
        up = sc > best
        best = np.where(up, sc, best)
        out = np.where(up & region, k, out)
    return out.astype(np.int16)


def sam_refine(rgba, Z, cnt, label, S, force=None):
    """Mỗi vùng k: nhờ MobileSAM tách đúng VẬT (khung = nét vòng, điểm dương = lõi vùng độc quyền, điểm âm = lõi các vùng khác),
    chọn trong 4 mặt nạ cái khớp vòng nhất. Chỉ dùng để phân xử pixel ĐANG TRANH CHẤP (nằm trong ≥ 2 vòng nở 3 px):
    pixel do một hoặc nhiều mặt nạ nhận → vùng ở TRƯỚC nhất (chỉ số lớn = trước) trong số đó thắng; không mặt nạ nào nhận → giữ nhãn cũ.
    Trả (label mới, [iou chọn / None từng vùng])."""
    n, H, W = Z.shape
    k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    Zd = np.stack([cv2.dilate(Z[k].astype(np.uint8), k3) > 0 if Z[k].any() else Z[k] for k in range(n)])
    contested = Zd.sum(0) >= 2
    excl = [Z[k] & (cnt == 1) for k in range(n)]
    claims = np.zeros((n, H, W), bool)
    scores = [None] * n
    for k in range(n):
        if not Z[k].any():
            continue
        ys, xs = np.where(Z[k])
        box = (max(0, xs.min() - 4), max(0, ys.min() - 4), min(W - 1, xs.max() + 4), min(H - 1, ys.max() + 4))
        core = excl[k] if excl[k].sum() > 300 else Z[k]
        core = cv2.erode(core.astype(np.uint8), k3) > 0
        pos = _core_points(core if core.any() else Z[k], 3)
        if force is not None and force[k] is not None and force[k].any():
            pos += _core_points(force[k], 2, 2)
        if not pos:
            continue
        neg = []
        bx = np.zeros((H, W), bool)
        bx[box[1]:box[3] + 1, box[0]:box[2] + 1] = True
        for j in range(n):
            if j == k or not excl[j].any():
                continue
            ej = excl[j] & bx & ~Zd[k]   # lõi vùng khác nằm trong khung (ngoài vòng k)
            if ej.sum() > 200:
                neg += _core_points(cv2.erode(ej.astype(np.uint8), k3) > 0, 1, 2)
        if force is not None:
            for j in range(n):
                if j != k and force[j] is not None and (force[j] & bx).any():
                    neg += _core_points(force[j] & bx, 1, 2)
        try:
            masks, _ = sam_predict(rgba, box, pos, neg[:6])
        except Exception:
            return label, None
        best, bs = None, 0.0
        for m in masks:
            m2 = m & S
            iou = (m2 & Z[k]).sum() / max((m2 | Z[k]).sum(), 1)
            if iou > bs:
                best, bs = m2, iou
        scores[k] = round(float(bs), 3)
        if best is not None and bs >= 0.3:
            claims[k] = best & Zd[k]
    out = label.copy()
    idx = np.arange(n)[:, None, None]
    any_claim = claims.any(0)
    front = np.where(claims, idx, -1).max(0)   # chỉ số vùng lớn nhất (= ở trước nhất) trong số mặt nạ nhận pixel
    sel = contested & any_claim & S
    out[sel] = front[sel].astype(np.int16)
    near = cv2.dilate(contested.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0
    out = np.where(near & S & (out >= 0), _mode_smooth(out, near & S, n), out).astype(np.int16)   # biên mượt (không sang pixel ngoài asset)
    return out, scores


def segment_regions(rgba, regs, merge_frac=0.08, remainder_name_idx=None, use_sam=True):
    """rgba: ảnh (nên đã xoá nền). regs: [{raw: bool (H,W) nét thô, force: bool|None (hạt giống ép tay)}] theo thứ tự sau → trước.
    Trả (label int16 (H,W): -1 ngoài asset, 0..n-1 = vùng k, n = "Thân còn lại"; info [{kind, gap, px, overlap_pct, warn[]}], rest_px).
    Luật: pixel chỉ thuộc một vòng = chắc chắn vòng đó; pixel trong ≥ 2 vòng: mặc định vòng NHỎ HƠN thắng, rồi GrabCut theo màu + cạnh sửa lại;
    pixel không vòng nào phủ: mảnh nhỏ (< merge_frac × bóng) gộp vào phần kề có biên chung dài nhất, mảnh lớn = Thân còn lại.
    Hạt giống ép tay (force) luôn thắng."""
    H, W = rgba.shape[:2]
    n = len(regs)
    a = rgba[..., 3]
    if (a < 250).mean() > 0.01:
        S = a > 127
    else:
        S = silhouette(rgba)[0] > 0
    info = []
    Z = np.zeros((n, H, W), bool)
    for k, r in enumerate(regs):
        st = r["raw"]
        zone, kind, gap = loop_interior(st)
        zone = zone & S
        warn = []
        if kind == "hull":
            warn.append("vòng hở lớn (đã tự khép bằng bao lồi): kiểm lại ranh giới")
        elif kind == "loop" and gap > 3:
            warn.append("vòng hở %d px (đã tự khép)" % gap)
        if int(zone.sum()) < 40:
            warn.append("vùng không trúng asset (rỗng)")
            zone[:] = False
        Z[k] = zone
        info.append(dict(kind=kind, gap=int(gap), warn=warn))
    F = [(r.get("force") if r.get("force") is not None else None) for r in regs]
    cnt = Z.sum(0)
    label = np.full((H, W), -1, np.int16)
    label[S & (cnt == 1)] = Z[:, S & (cnt == 1)].argmax(0)
    ovl = S & (cnt >= 2)
    area = Z.reshape(n, -1).sum(1) if n else np.zeros(0)
    prior = np.full((H, W), -1, np.int16)
    for k in np.argsort(-area):   # lớn trước, nhỏ ghi đè ⇒ nhỏ thắng
        prior[Z[k] & ovl] = k
    label[ovl] = prior[ovl]
    bgr = cv2.cvtColor(np.ascontiguousarray(rgba[..., :3]), cv2.COLOR_RGB2BGR)
    nlab, comp = cv2.connectedComponents(ovl.astype(np.uint8), connectivity=8)
    for c in range(1, nlab):
        cm = comp == c
        if cm.sum() < 150:
            continue
        allowed = [k for k in range(n) if (Z[k] & cm).any()]
        if len(allowed) == 2:
            a_, b_ = allowed
            ys, xs = np.where(cm)
            pad = 20
            y0, y1, x0, x1 = max(0, ys.min() - pad), min(H, ys.max() + pad + 1), max(0, xs.min() - pad), min(W, xs.max() + pad + 1)
            lw = label[y0:y1, x0:x1]
            sub = cm[y0:y1, x0:x1]
            er = np.ones((3, 3), np.uint8)
            sa = cv2.erode(((lw == a_) & ~sub).astype(np.uint8), er) > 0
            sb = cv2.erode(((lw == b_) & ~sub).astype(np.uint8), er) > 0
            if sa.sum() < 50 or sb.sum() < 50:
                continue
            gc = np.full(sub.shape, cv2.GC_BGD, np.uint8)
            gc[(Z[a_] | Z[b_])[y0:y1, x0:x1]] = cv2.GC_PR_BGD
            gc[sub] = np.where(prior[y0:y1, x0:x1][sub] == a_, cv2.GC_PR_FGD, cv2.GC_PR_BGD)
            gc[sa] = cv2.GC_FGD
            gc[sb] = cv2.GC_BGD
            try:
                cv2.grabCut(bgr[y0:y1, x0:x1], gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
            except cv2.error:
                continue
            fa = (gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD)
            fa = cv2.medianBlur(fa.astype(np.uint8) * 255, 9) > 127   # biên mượt, bớt răng cưa của GrabCut
            label[y0:y1, x0:x1] = np.where(sub, np.where(fa, a_, b_), lw)
        elif len(allowed) >= 3:   # ≥ 3 vòng chồng: màu gần nhất với phần chắc chắn của từng vòng
            lab_img = cv2.cvtColor(np.ascontiguousarray(rgba[..., :3]), cv2.COLOR_RGB2LAB).astype(np.float32)
            means = []
            for k in allowed:
                ex = Z[k] & (cnt == 1)
                means.append(lab_img[ex].mean(0) if ex.sum() > 30 else lab_img[Z[k]].mean(0))
            d = np.sqrt(np.stack([((lab_img[cm] - m) ** 2).sum(1) for m in means], 1))
            ok = np.stack([Z[k][cm] for k in allowed], 1)
            d[~ok] = 1e9
            al_arr = np.array(allowed, np.int16)
            pri = prior[cm]
            dp = np.where(pri[:, None] == al_arr[None, :], d, 0).sum(1)   # khoảng cách tới màu của nhãn ưu tiên (vòng nhỏ nhất)
            best = d.argmin(1)
            sw = d[np.arange(len(best)), best] < 0.5 * dp   # chỉ đổi khi màu nghiêng hẳn về vùng khác (giữ luật "vòng nhỏ thắng" ở chỗ màu không phân biệt được)
            label[cm] = np.where(sw, al_arr[best], pri)
    sam_scores = None
    if use_sam and n and sam_available():
        try:
            label, sam_scores = sam_refine(rgba, Z, cnt, label, S, F)
        except Exception:
            sam_scores = None
    for k in range(n):   # hạt giống ép tay thắng tất cả
        if F[k] is not None and F[k].any():
            label[F[k] & S] = k
    for k in range(n):
        if info[k]["kind"] != "empty":
            tot = int(Z[k].sum())
            info[k]["overlap_pct"] = round(100 * int((Z[k] & (cnt >= 2)).sum()) / max(tot, 1), 1)
    rest = S & (label < 0)
    label[rest] = n   # tạm: thân còn lại
    nS = int(S.sum())
    # dọn từng nhãn: mảnh vụn của vùng k (ngoài mảnh lớn nhất) → chuyển sang phần kề
    for k in range(n + 1):
        m = (label == k).astype(np.uint8)
        if not m.any():
            continue
        nc, lb, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
        areas = st[1:, cv2.CC_STAT_AREA]
        big = areas.max()
        for i in range(1, nc):
            ar = st[i, cv2.CC_STAT_AREA]
            small = ar < (merge_frac * nS if k == n else max(40, 0.06 * big))
            if k < n and F[k] is not None and (F[k] & (lb == i)).any():
                small = False
            if small:
                cm = lb == i
                nb = _neighbor_label(label, cm, k)
                if nb >= 0:
                    label[cm] = nb
                elif k < n:
                    label[cm] = n
    # lỗ nhỏ giữa vùng: pixel Thân còn lại bị vùng k bao kín (không chạm nhãn khác) → vùng k
    rm = (label == n).astype(np.uint8)
    nc, lb, st, _ = cv2.connectedComponentsWithStats(rm, connectivity=4)
    for i in range(1, nc):
        if st[i, cv2.CC_STAT_AREA] < 0.01 * nS:
            cm = lb == i
            ring = (cv2.dilate(cm.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~cm
            v = label[ring]
            v = v[v >= 0]
            if len(v) and len(np.unique(v)) == 1 and v[0] != n:
                label[cm] = v[0]
    for k in range(n):
        px = int((label == k).sum())
        info[k]["px"] = px
        if px < 40 and "vùng không trúng asset (rỗng)" not in info[k]["warn"]:
            info[k]["warn"].append("bị các vùng khác lấy hết")
        if info[k].get("overlap_pct", 0) > 60 and px >= 40:
            info[k]["warn"].append("chồng %d%% với vùng khác: kiểm bằng Tô chọn (F) nếu sai" % round(info[k]["overlap_pct"]))
    rest_px = int((label == n).sum())
    for k in range(n):
        info[k]["sam"] = None if not sam_scores else sam_scores[k]
    return label, info, rest_px


# ---------- Bù phần khuất của TỪNG phần (vẽ đủ hình như PSD mẫu) ----------
def hidden_candidates(V, occ, hid, m):
    """V (phần nhìn thấy), occ (hợp các phần ở TRƯỚC nó), hid (nét 'Vùng bù' người dùng vẽ, hoặc None): bool (H,W).
    Vùng có thể là phần khuất: (occ ∩ nở(V, m)) ∪ hid, trừ V."""
    # phần che nở 3 px: lấp khe hở giữa phần nhìn thấy và phần che (pixel mép nửa trong suốt thuộc cả hai nên không thuộc bên nào)
    occ = cv2.dilate(occ.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
    if hid is not None and hid.any():   # người dùng đã vẽ hình đích: dùng đúng nó + dải mỏng sát mép để liền mạch
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))
        u = (V | hid).astype(np.uint8)
        bridge = cv2.morphologyEx(u, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))) > 0   # nối khe nhỏ giữa phần thấy và hình đã tô
        return (hid | (occ & ((cv2.dilate(V.astype(np.uint8), k) > 0) | bridge))) & ~V
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * m + 1, 2 * m + 1))
    near = cv2.dilate(V.astype(np.uint8), k) > 0
    # nối các mảnh nhìn thấy rời nhau (vd ống nghiệm bị ngón tay che giữa, tay bị thân che giữa): bao lồi của phần nhìn thấy, chỉ lấy phần bị che
    ys, xs = np.where(V)
    if len(xs):
        pts = np.stack([xs, ys], 1).astype(np.int32)
        hull = cv2.convexHull(pts)
        hm = np.zeros(V.shape, np.uint8)
        cv2.fillConvexPoly(hm, hull, 1)
        near = near | (hm > 0)
    return (occ & near) & ~V


def trim_seam(V, occ, rs=(8, 5, 3)):
    """Pixel nhìn thấy sát phần che nó mang màu viền / bóng đổ của phần che: bỏ ra khỏi V và coi là bị che, để model vẽ lại, không còn
    đường lạ chạy giữa phần nhìn thấy và phần bù. Thử bề dày lớn trước (8 → 5 → 3 px), giữ lại ≥ 80 % phần nhìn thấy."""
    if not occ.any():
        return V, occ
    for r in rs:
        k = np.ones((2 * r + 1, 2 * r + 1), np.uint8)
        trim = V & (cv2.dilate(occ.astype(np.uint8), k) > 0)
        Vt = V & ~trim
        if Vt.sum() >= 0.8 * V.sum():
            return Vt, occ | trim
    for r in rs[:2]:   # phần thấy chỉ là dải mỏng (vai bị che gần hết): vẫn bỏ viền, giữ ≥ 25 % lõi làm mẫu màu
        k = np.ones((2 * r + 1, 2 * r + 1), np.uint8)
        trim = V & (cv2.dilate(occ.astype(np.uint8), k) > 0)
        Vt = V & ~trim
        if Vt.sum() >= 0.25 * V.sum():
            return Vt, occ | trim
    return V, occ


def _pick_key(px):
    best, bd = KEYS[0], -1
    for k in KEYS:
        d = np.abs(px.astype(np.int32) - np.array(k)).sum(1).min() if len(px) else 999
        if d > bd:
            best, bd = k, d
    return best


def complete_prepare(rgba, V, Hc, hid=None):
    """Ảnh gửi model: ảnh 1 = chỉ phần đó (pixel gốc) trên nền key + magenta ở vùng cần bù; ảnh 2 = ảnh gốc cùng khung (tham chiếu)."""
    H, W = V.shape
    allm = V | Hc
    ys, xs = np.where(allm)
    bx0, bx1, by0, by1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    side = max(int(max(bx1 - bx0, by1 - by0) * 1.3) + 40, 256)
    cx, cy = (bx0 + bx1) // 2, (by0 + by1) // 2
    x0, y0 = cx - side // 2, cy - side // 2
    sx0, sy0, sx1, sy1 = max(0, x0), max(0, y0), min(W, x0 + side), min(H, y0 + side)
    crop = np.zeros((side, side, 4), np.uint8)
    Vc = np.zeros((side, side), bool)
    Hcc = np.zeros((side, side), bool)
    Hidc = np.zeros((side, side), bool)
    crop[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = rgba[sy0:sy1, sx0:sx1]
    Vc[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = V[sy0:sy1, sx0:sx1]
    Hcc[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = Hc[sy0:sy1, sx0:sx1]
    if hid is not None:
        Hidc[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = hid[sy0:sy1, sx0:sx1]
    key = _pick_key(crop[..., :3][Vc & (crop[..., 3] > 200)])
    a = crop[..., 3:4].astype(np.float32) / 255
    rgb = crop[..., :3].astype(np.float32)
    kf = np.array(key, np.float32)
    part = np.where(Vc[..., None], rgb * a + kf * (1 - a), kf)
    part[Hcc] = MAGENTA
    ref = rgb * a + kf * (1 - a)
    # viền màu quanh phần nhìn thấy trên ảnh tham chiếu: chỉ rõ "phần này" là cái nào trong cả bức
    oc = next(c for c in ((255, 128, 0), (255, 0, 128), (128, 0, 255)) if np.abs(np.array(c) - kf).sum() > 150)
    th = max(2, side // 260)
    edge = cv2.dilate(Vc.astype(np.uint8), np.ones((2 * th + 1, 2 * th + 1), np.uint8)) > 0
    edge &= ~cv2.erode(Vc.astype(np.uint8), np.ones((2 * th + 1, 2 * th + 1), np.uint8)).astype(bool)
    ref[edge] = oc
    f = lambda x: Image.fromarray(np.clip(x, 0, 255).astype(np.uint8), "RGB").resize((GEN_PX, GEN_PX), Image.LANCZOS)
    return dict(img=f(part), ref=f(ref), outline=oc, shape=bool(hid is not None and hid.any()), x0=x0, y0=y0, side=side, key=key, Vc=Vc, Hcc=Hcc, Hidc=Hidc, crop=crop, W=W, H=H,
                bounds=(sx0, sy0, sx1, sy1))


def complete_finish(prep, out_img):
    """Kết quả model → phần đủ hình: pixel nhìn thấy giữ nguyên 100 %, chỉ lấy phần model vẽ trong vùng cần bù.
    Trả (dataURL, x, y, w, h, thống kê). thống kê.cov = tỉ lệ phần nhìn thấy mà model giữ đúng chỗ (thấp = model dời / vẽ lại)."""
    side, key = prep["side"], prep["key"]
    out = np.asarray(out_img.convert("RGB").resize((side, side), Image.LANCZOS)).astype(np.float32)
    k = np.array(key, np.float32)
    d = np.sqrt(((out - k) ** 2).sum(2))
    al = np.clip((d - 40) / 90, 0, 1)
    rgb = np.where(al[..., None] > 0.02, (out - (1 - al[..., None]) * k) / np.maximum(al[..., None], 0.02), out)
    Vc, Hcc, crop = prep["Vc"], prep["Hcc"], prep["crop"]
    # viền magenta còn sót ở mép vùng bù (model làm mịn biên magenta): xa phần nhìn thấy thì trong suốt dần theo độ gần magenta;
    # sát phần nhìn thấy thì GIỮ alpha (tránh khe hở) và vá màu từ lân cận không ám hồng
    dm = np.sqrt(((out - MAGENTA) ** 2).sum(2))
    nearV9 = cv2.dilate(Vc.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    al = np.where(nearV9, al, al * np.clip((dm - 100) / 90, 0, 1))
    pinkish = (out[..., 0] > 140) & (out[..., 2] > 140) & (out[..., 1] < np.minimum(out[..., 0], out[..., 2]) - 35)   # hồng/tím ám magenta
    tint = (((dm < 170) | pinkish) & Hcc & (al > 0.02)).astype(np.uint8)
    # mối nối: model hay vẽ một đường mảnh đúng ở biên vùng magenta; dải 3 px sát phần nhìn thấy được vá lại từ hai phía (liền mạch)
    seam = (cv2.dilate(Vc.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0) & Hcc & (al > 0.02)
    base = np.where(Vc[..., None], crop[..., :3].astype(np.float32), rgb)
    msk = ((tint > 0) | seam).astype(np.uint8) * 255
    if msk.any():
        rgb = np.where(Vc[..., None], rgb, cv2.inpaint(np.clip(base, 0, 255).astype(np.uint8), msk, 3, cv2.INPAINT_TELEA).astype(np.float32))
    cov = float((al[Vc] > 0.5).mean()) if Vc.any() else 0.0
    # chỉ giữ mảnh model vẽ trong vùng bù mà dính vào phần nhìn thấy (bỏ đốm rời / vật lạ)
    cand = ((al > 0.5) & Hcc).astype(np.uint8)
    n, lab = cv2.connectedComponents(cand, connectivity=8)
    near = cv2.dilate(Vc.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
    keep = np.zeros(n, bool)
    for i in range(1, n):
        keep[i] = bool((near & (lab == i)).any())
    good = (keep[lab] & Hcc) | ((al > 0.5) & prep["Hidc"] & Hcc)   # nét 'Vùng bù' của người dùng luôn được giữ (dù rời)
    # mép ngoài của vùng bù hay còn viền magenta: bào 2 px, trừ chỗ sát phần nhìn thấy (giữ liền mạch)
    nearV = cv2.dilate(Vc.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    core = cv2.erode(good.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0
    good = core | (good & nearV)
    soft = cv2.GaussianBlur(good.astype(np.float32), (0, 0), 0.8)
    pa = np.where(good, al, 0) * np.clip(soft * 1.2, 0, 1)
    ca = crop[..., 3].astype(np.float32) / 255
    wv = Vc.astype(np.float32)
    thin = Vc.sum() < 0.12 * (Vc | Hcc).sum()   # phần thấy chỉ là dải mỏng so với hình đủ (vd vai bị che 93 %): lấy bản model vẽ cho cả phần đó
    if thin and cov >= 0.85:
        wv = np.zeros_like(wv)
        good = good | (Vc & (al > 0.5))
        pa = np.where(good, al, 0) * np.clip(cv2.GaussianBlur(good.astype(np.float32), (0, 0), 0.8) * 1.2, 0, 1)
    a_out = np.clip(ca * wv + pa * (1 - wv), 0, 1)
    pre = crop[..., :3].astype(np.float32) * (ca * wv)[..., None] + rgb * (pa * (1 - wv))[..., None]
    rgb_out = np.where(a_out[..., None] > 1e-4, pre / np.maximum(a_out[..., None], 1e-4), 0)
    res = np.concatenate([np.clip(rgb_out, 0, 255), (a_out * 255)[..., None]], 2).astype(np.uint8)
    added = int(((pa > 0.5) & ~Vc).sum())
    return _pack_result(res, prep, dict(cov=round(cov, 3), added=added, fill=round(added / max(int(Hcc.sum()), 1), 3)))


def _pack_result(res, prep, stat):
    """res: RGBA uint8 trong khung crop của prep → (dataURL, x, y, w, h, stat) cắt sát, toạ độ doc."""
    x0, y0 = prep["x0"], prep["y0"]
    sx0, sy0, sx1, sy1 = prep["bounds"]
    res = res[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0]
    ys, xs = np.where(res[..., 3] > 8)
    if len(xs) == 0:
        raise ValueError("Model không trả phần nào (ảnh toàn nền)")
    tx0, tx1, ty0, ty1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    return to_dataurl(Image.fromarray(res[ty0:ty1, tx0:tx1], "RGBA")), int(sx0 + tx0), int(sy0 + ty0), int(tx1 - tx0), int(ty1 - ty0), stat


def complete_fallback(prep, band):
    """GPT không bù được: kéo dài màu mép phần nhìn thấy ra vùng bị che một dải `band` px (inpaint), đủ để dời khớp không lộ khuyết.
    Trả cùng dạng complete_finish."""
    Vc, Hcc, crop = prep["Vc"], prep["Hcc"], prep["crop"]
    rgb = np.clip(crop[..., :3].astype(np.float32), 0, 255).astype(np.uint8)
    unknown = (~Vc).astype(np.uint8) * 255
    fill = cv2.inpaint(rgb, unknown, 5, cv2.INPAINT_TELEA)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * band + 1, 2 * band + 1))
    ext = (cv2.dilate(Vc.astype(np.uint8), k) > 0) & Hcc & ~Vc
    ca = crop[..., 3]
    out = np.zeros(crop.shape, np.uint8)
    out[..., :3] = np.where(Vc[..., None], crop[..., :3], fill)
    out[..., 3] = np.where(Vc, ca, np.where(ext, 255, 0))
    return _pack_result(out, prep, dict(cov=1.0, added=int(ext.sum()), fill=round(int(ext.sum()) / max(int(Hcc.sum()), 1), 3), fallback=True))


# ---------- Bù phần khuất kiểu "vẽ cả vật" (không magenta) ----------
def object_prepare(rgba, V, allowed, hid=None):
    """Ảnh 1 = chỉ phần NHÌN THẤY của vật trên nền key (không magenta); ảnh 2 = ảnh gốc cùng khung, viền màu quanh phần nhìn thấy.
    Khung rộng hơn (1,7 × cạnh lớn) để vật có chỗ mọc ra. allowed = vùng được phép nhận phần bù (sau các phần che)."""
    H, W = V.shape
    ys, xs = np.where(V | allowed)
    bx0, bx1, by0, by1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    side = max(int(max(bx1 - bx0, by1 - by0) * 1.35) + 60, 256)
    cx, cy = (bx0 + bx1) // 2, (by0 + by1) // 2
    x0, y0 = cx - side // 2, cy - side // 2
    sx0, sy0, sx1, sy1 = max(0, x0), max(0, y0), min(W, x0 + side), min(H, y0 + side)
    crop = np.zeros((side, side, 4), np.uint8)
    Vc = np.zeros((side, side), bool)
    Ac = np.zeros((side, side), bool)
    crop[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = rgba[sy0:sy1, sx0:sx1]
    Vc[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = V[sy0:sy1, sx0:sx1]
    Ac[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = allowed[sy0:sy1, sx0:sx1]
    Hd = np.zeros((side, side), bool)
    if hid is not None:
        Hd[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = hid[sy0:sy1, sx0:sx1]
    key = _pick_key(crop[..., :3][Vc & (crop[..., 3] > 200)])
    a = crop[..., 3:4].astype(np.float32) / 255
    rgb = crop[..., :3].astype(np.float32)
    kf = np.array(key, np.float32)
    part = np.where(Vc[..., None], rgb * a + kf * (1 - a), kf)
    ref = rgb * a + kf * (1 - a)
    oc = next(c for c in ((255, 128, 0), (255, 0, 128), (128, 0, 255)) if np.abs(np.array(c) - kf).sum() > 150)
    th = max(2, side // 260)
    k = np.ones((2 * th + 1, 2 * th + 1), np.uint8)
    edge = (cv2.dilate(Vc.astype(np.uint8), k) > 0) & ~(cv2.erode(Vc.astype(np.uint8), k) > 0)
    ref[edge] = oc
    oc2 = None
    if Hd.any():   # hình đủ của phần khuất do người dùng vẽ (Vùng bù): viền màu thứ hai trên ảnh tham chiếu
        oc2 = next(c for c in ((0, 255, 255), (255, 255, 255), (0, 0, 0)) if np.abs(np.array(c) - kf).sum() > 150 and c != oc)
        e2 = (cv2.dilate(Hd.astype(np.uint8), k) > 0) & ~(cv2.erode(Hd.astype(np.uint8), k) > 0)
        ref[e2] = oc2
    f = lambda x: Image.fromarray(np.clip(x, 0, 255).astype(np.uint8), "RGB").resize((GEN_PX, GEN_PX), Image.LANCZOS)
    return dict(img=f(part), ref=f(ref), outline=oc, outline2=oc2, x0=x0, y0=y0, side=side, key=key, Vc=Vc, Ac=Ac, crop=crop, W=W, H=H, bounds=(sx0, sy0, sx1, sy1), Hcc=Ac & ~Vc)


def build_object_prompt(name, occ_names, note, key, shape=False):
    s = ("You are given TWO images of the same view. Image 1 shows ONE object of a 2D game character (%s), isolated on a flat background colour RGB(%d,%d,%d). "
         "In the original artwork this object is partly hidden behind other parts (%s), so image 1 only shows its visible portion. Image 2 is a reference of the whole artwork "
         "at the same crop; the visible portion of the object is outlined by a thin coloured line there (ignore the outline itself, it must not appear in the result). "
         "TASK: redraw this object as a COMPLETE standalone game-asset sprite, as the artist would have painted it on its own layer before it was covered: "
         "paint the hidden portions too (the whole object, every end finished naturally and closed, nothing cut off, nothing missing), same art style, line weight, palette, shading and perspective. "
         "Keep the visible pixels at exactly the same position, scale and orientation as in image 1 (do not move, rotate, crop or rescale the object; same framing and canvas size). "
         "Draw ONLY this object: no other parts, no covering parts, no background elements, no text, no shadows; flat background colour RGB(%d,%d,%d) everywhere else. "
         % ((name or "part",) + tuple(key) + (", ".join(occ_names) if occ_names else "other parts",) + tuple(key)))
    if shape:
        s += ("In image 2 a second thin line (different colour) marks the exact shape that the HIDDEN portion of this object must occupy: the object continues inside that line, "
              "so paint that whole area as the continuation of this same object (same material and colours); it must not appear as an outline in the result. ")
    if note and note.strip():
        s += "Artist note about this object: " + note.strip() + ". "
    return s


def object_whole(prep, out_img, occ=None):
    """Dùng NGUYÊN bản model vẽ (không ghép pixel gốc: ghép thì lộ đường vá khi bẻ khớp), khớp màu LAB theo phần nhìn thấy.
    occ (bool cỡ doc) = các phần ở trước, lấy bản SAU trim_seam (không thì dải vừa bào bị cắt thành vết nứt): phần vẽ lòi ra ngoài (phần nhìn thấy + occ) bị cắt để tư thế gốc không đổi bóng.
    Trả None nếu không đủ khớp (phủ < 95 %), khi đó dùng object_finish."""
    side, Vc, crop = prep["side"], prep["Vc"], prep["crop"]
    a = np.asarray(flat_on_key(out_img, prep["key"]).resize((side, side), Image.LANCZOS)).astype(np.float32)
    kf = np.array(prep["key"], np.float32)
    al = np.clip((np.sqrt(((a - kf) ** 2).sum(2)) - 40) / 110, 0, 1)
    nv = int(Vc.sum())
    thin = nv < 0.12 * max(int((Vc | prep["Hcc"]).sum()), 1)   # gần như khuất hết: phủ không nói lên gì, vẫn dùng nguyên bản
    cov = float((al[Vc] > 0.5).mean()) if nv else 0.0
    if cov < (0.85 if thin else 0.95):
        return None
    rgb = np.clip((a - (1 - al[..., None]) * kf) / np.maximum(al[..., None], 0.05), 0, 255)
    src = crop[..., :3].astype(np.float32)
    V = (cv2.erode(Vc.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & (al > 0.95)
    if V.sum() > 5000 and not thin:   # ít pixel mẫu quá thì khớp màu làm nhuộm sai cả phần
        A = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
        S = cv2.cvtColor(crop[..., :3].copy(), cv2.COLOR_RGB2LAB).astype(np.float32)
        for c in range(3):
            A[..., c] = (A[..., c] - A[..., c][V].mean()) * np.clip(S[..., c][V].std() / max(A[..., c][V].std(), 1), 0.8, 1.25) + S[..., c][V].mean()
        r2 = cv2.cvtColor(np.clip(A, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)
        if np.abs(r2 - src)[V].mean() < np.abs(rgb - src)[V].mean():
            rgb = r2
    if occ is not None:
        x0, y0 = prep["x0"], prep["y0"]
        sx0, sy0, sx1, sy1 = prep["bounds"]
        ok = np.zeros((side, side), np.uint8)
        ok[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = occ[sy0:sy1, sx0:sx1]
        ok = cv2.dilate(ok | Vc.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
        al = al * np.clip(cv2.GaussianBlur(ok.astype(np.float32), (0, 0), 0.8), 0, 1)
    al[al < 0.06] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats((al > 0).astype(np.uint8), connectivity=8)
    if n > 2:   # bỏ đốm rời nhỏ
        small = st[:, cv2.CC_STAT_AREA] < 0.03 * st[1:, cv2.CC_STAT_AREA].max()
        al[small[lab]] = 0
    res = np.concatenate([rgb, (al * 255)[..., None]], 2).clip(0, 255).astype(np.uint8)
    added = int(((al > 0.5) & ~Vc).sum())
    return _pack_result(res, prep, dict(cov=round(cov, 3), added=added, fill=round(added / max(int(prep["Hcc"].sum()), 1), 3), whole=True))


def object_finish(prep, out_img):
    """Vật GPT vẽ đủ → phần bù. Căn lại theo phần nhìn thấy (dời ≤ 24 px), pixel nhìn thấy giữ 100 % bản gốc, chỉ nhận phần vẽ thêm nằm trong
    vùng được phép (sau các phần che) và dính vào phần nhìn thấy. Trả (dataURL, x, y, w, h, stat{cov, added, fill, shift})."""
    side, key, Vc, Ac, crop = prep["side"], prep["key"], prep["Vc"], prep["Ac"], prep["crop"]
    out = np.asarray(out_img.convert("RGB").resize((side, side), Image.LANCZOS)).astype(np.float32)
    kf = np.array(key, np.float32)
    d = np.sqrt(((out - kf) ** 2).sum(2))
    al = np.clip((d - 40) / 90, 0, 1)
    R = (al > 0.5).astype(np.float32)
    # căn: dịch phần model vẽ cho khớp phần nhìn thấy
    vf = cv2.GaussianBlur(Vc.astype(np.float32), (0, 0), 2)
    rf = cv2.GaussianBlur(R, (0, 0), 2)
    (sx, sy), _ = cv2.phaseCorrelate(vf, rf)
    sx, sy = float(np.clip(sx, -24, 24)), float(np.clip(sy, -24, 24))
    if abs(sx) >= 1 or abs(sy) >= 1:
        trial = cv2.warpAffine(R, np.float32([[1, 0, sx], [0, 1, sy]]), (side, side))
        base_cov = float((R[Vc] > 0.5).mean()) if Vc.any() else 0.0
        new_cov = float((trial[Vc] > 0.5).mean()) if Vc.any() else 0.0
        if new_cov > base_cov + 0.02:
            M = np.float32([[1, 0, sx], [0, 1, sy]])
            out = cv2.warpAffine(out, M, (side, side), borderValue=tuple(float(c) for c in key))
            R = trial
            al = cv2.warpAffine(al, M, (side, side))
        else:
            sx = sy = 0.0
    cov = float((R[Vc] > 0.5).mean()) if Vc.any() else 0.0
    Rb = R > 0.5
    ext = Rb & Ac & ~Vc
    n, lab = cv2.connectedComponents(ext.astype(np.uint8), connectivity=8)
    near = cv2.dilate(Vc.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
    keep = np.zeros(n, bool)
    for i in range(1, n):
        keep[i] = bool((near & (lab == i)).any())
    ext = keep[lab] & ext
    core = cv2.erode(ext.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))) > 0   # bào 1 px viền key còn sót, trừ chỗ sát phần nhìn thấy
    ext = core | (ext & (cv2.dilate(Vc.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0))
    ca = crop[..., 3].astype(np.float32) / 255
    wv = Vc.astype(np.float32)
    soft = cv2.GaussianBlur(ext.astype(np.float32), (0, 0), 0.8)
    ea = np.clip(soft * 1.2, 0, 1) * ext
    a_out = np.clip(ca * wv + ea * (1 - wv), 0, 1)
    pre = crop[..., :3].astype(np.float32) * (ca * wv)[..., None] + np.clip(out, 0, 255) * (ea * (1 - wv))[..., None]
    rgb_out = np.where(a_out[..., None] > 1e-4, pre / np.maximum(a_out[..., None], 1e-4), 0)
    res = np.concatenate([np.clip(rgb_out, 0, 255), (a_out * 255)[..., None]], 2).astype(np.uint8)
    added = int(ext.sum())
    fill = round(added / max(int(prep["Hcc"].sum()), 1), 3)
    return _pack_result(res, prep, dict(cov=round(cov, 3), added=added, fill=fill, shift=[round(sx, 1), round(sy, 1)]))


def build_complete_prompt(name, occ_names, note, key, shape=False, strict=False):
    s = ("You are given TWO images of the same view. Image 1 shows ONE part of a 2D game character (%s) isolated on a flat background colour "
         "RGB(%d,%d,%d) (#%02X%02X%02X). In the original artwork this part is partly hidden behind %s. The area that must be completed is filled "
         "with solid MAGENTA (#FF00FF). Image 2 is a reference of the whole artwork at the same crop (it shows the part in place and what covers it). "
         "Task: output Image 1 again with ONLY the magenta area repainted so that the part continues naturally underneath the covering parts: "
         "same art style, line weight, palette, shading, texture and perspective; give hidden ends a simple natural finish (they will be tucked under the covering part), "
         "no new details. Do NOT add other objects, other body parts, text, shadows or borders. "
         "Keep every non-magenta pixel exactly as in image 1: same position, same size, same framing, no cropping, no scaling. No magenta in the result. "
         "EVERY magenta pixel must become part of this same character part (extend its own shapes, colours and outline into the magenta area, tucked under the covering parts); "
         "never leave magenta area as flat background colour. "
         % ((name or "part",) + tuple(key) + tuple(key) + (", ".join(occ_names) if occ_names else "other parts",)))
    s += ("In image 2 the visible part is outlined in a thin coloured line: that outlined area is the part you are completing (ignore the outline itself, it must not appear in the result). ")
    if shape:
        s += ("IMPORTANT: the artist drew the magenta area as the exact full shape of the hidden portion of this part, so fill ALL of the magenta area with the "
              "continuation of this same part (same material and colours as its visible portion); do not leave any magenta area as background. ")
    if strict:
        s += ("IMPORTANT: your previous attempt left the magenta area empty or as plain background. This time paint the magenta area fully with the continuation of this part, "
              "using the same colours and shading as the nearest visible edge of the part. ")
    if note and note.strip():
        s += "Artist note about this part: " + note.strip() + ". "
    return s


# ---------- Tự kiểm anim: ghép lại == gốc, dời từng phần có lộ khuyết không ----------
def _over(layers, w, h):
    """layers: [(rgba uint8 cỡ canvas, dx, dy)] từ sau ra trước → (rgb float, alpha float)."""
    acc_rgb = np.zeros((h, w, 3), np.float32)
    acc_a = np.zeros((h, w), np.float32)
    for im, dx, dy in layers:
        a = im[..., 3].astype(np.float32) / 255
        rgb = im[..., :3].astype(np.float32)
        if dx or dy:
            M = np.float32([[1, 0, dx], [0, 1, dy]])
            a = cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_NEAREST)
            rgb = cv2.warpAffine(rgb, M, (w, h), flags=cv2.INTER_NEAREST)
        out_a = a + acc_a * (1 - a)
        acc_rgb = np.where(out_a[..., None] > 1e-5, (rgb * a[..., None] + acc_rgb * (acc_a * (1 - a))[..., None]) / np.maximum(out_a[..., None], 1e-5), 0)
        acc_a = out_a
    return acc_rgb, acc_a


def qa_report(ref, parts, shift=8, max_side=640):
    """ref: RGBA ảnh gốc đã xoá nền; parts: [{name, rgba (cỡ doc), vis (bool cỡ doc: phần nhìn thấy gốc, tuỳ chọn)}] từ sau ra trước.
    - miss: % bóng gốc mà ghép các phần không phủ (tư thế gốc); diff: sai màu trung bình nơi cả hai có.
    - lộ khuyết ở khớp: pixel nhìn thấy của phần i nằm sát phần khác (vòng khớp = V_i ∩ nở(V_khác, shift)); dời phần i ±shift px,
      đếm pixel vòng khớp không còn phần nào phủ (alpha<0.5). Mép ngoài của bóng không tính (phần dời thì mép đương nhiên dời)."""
    h0, w0 = ref.shape[:2]
    k = min(1.0, max_side / max(h0, w0))
    rs = (lambda a, nn=False: cv2.resize(a, (int(w0 * k), int(h0 * k)), interpolation=cv2.INTER_NEAREST if nn else cv2.INTER_AREA)) if k < 1 else (lambda a, nn=False: a)
    R = rs(ref)
    h, w = R.shape[:2]
    P = [rs(p["rgba"]) for p in parts]
    V = [(rs(p["vis"].astype(np.uint8), True) > 0) if p.get("vis") is not None else (q[..., 3] > 127) for p, q in zip(parts, P)]
    sh = max(2, int(round(shift * k)))
    sil = R[..., 3] > 127
    n_sil = max(1, int(sil.sum()))
    rgb, a = _over([(p, 0, 0) for p in P], w, h)
    miss = sil & (a < 0.5)
    both = sil & (a > 0.9)
    diff = float(np.abs(rgb[both] - R[..., :3][both].astype(np.float32)).mean()) if both.any() else 0.0
    kern = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * sh + 1, 2 * sh + 1))
    out = []
    for i, p in enumerate(parts):
        others = np.zeros((h, w), bool)
        for j, v in enumerate(V):
            if j != i:
                others |= v
        ring = V[i] & (cv2.dilate(others.astype(np.uint8), kern) > 0)
        nr = int(ring.sum())
        worst, wd = 0, "-"
        if nr:
            for dx, dy, nm in ((sh, 0, "phải"), (-sh, 0, "trái"), (0, sh, "xuống"), (0, -sh, "lên")):
                layers = [(q, dx if j == i else 0, dy if j == i else 0) for j, q in enumerate(P)]
                _, a2 = _over(layers, w, h)
                m2 = int((ring & (a2 < 0.5)).sum())
                if m2 > worst:
                    worst, wd = m2, nm
        out.append(dict(name=p["name"], ring_px=int(nr / (k * k)), reveal_px=int(worst / (k * k)), reveal_pct=round(100 * worst / max(nr, 1), 1), worst=wd))
    return dict(miss_pct=round(100 * int(miss.sum()) / n_sil, 3), diff=round(diff, 2), shift=shift, parts=out,
                bad=[o["name"] for o in out if o["reveal_pct"] > 8 and o["reveal_px"] > 60])
