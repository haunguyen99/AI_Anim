"""Kiểm máy trước khi tách layer: có gì để vẽ bù phần khuất, thiếu gì, nối thế nào. Không vẽ ảnh, không tải gì, không in khoá.

  .venv/Scripts/python.exe -I tools/asset_split/check_machine.py            # đọc rồi báo người dùng TRƯỚC khi tách
  .venv/Scripts/python.exe -I tools/asset_split/check_machine.py --draw     # vẽ thử một ảnh nhỏ (tốn 1 lượt, ~1 phút)
Mã thoát: 0 = vẽ bù được, 1 = chưa.
"""
import importlib
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..")]
LIBS = (("cv2", "opencv-python"), ("numpy", "numpy"), ("PIL", "pillow"), ("scipy", "scipy"), ("psd_tools", "psd-tools"), ("onnxruntime", "onnxruntime"))


def line(ok, s):
    print(("[CÓ]    " if ok else "[THIẾU] ") + s)


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    miss = []
    for m, pip in LIBS:
        try:
            importlib.import_module(m)
        except ImportError:
            miss.append(pip)
    line(not miss, "Thư viện Python" + ("" if not miss else ": thiếu %s. Cài: .venv/Scripts/python.exe -m pip install -r requirements.txt" % ", ".join(miss)))
    if [m for m in miss if m != "onnxruntime"]:
        print("\nKẾT LUẬN: cài thư viện trước rồi chạy lại lệnh này.")
        return 1
    import engine
    import gpt_image
    own = os.environ.get("ASSET_GPT_IMAGE")
    if own:
        g, msg = bool(engine.gpt_image_script()), "gpt-image: script riêng đặt ở ASSET_GPT_IMAGE (không kiểm được khoá của nó)"
    else:
        g, msg = gpt_image.check()
    line(g, msg.replace("\n", "\n        "))
    try:
        engine.find_codex()
        cx = True
    except (SystemExit, ImportError):
        cx = False
    line(cx, "Codex (app ChatGPT / Codex)" + (": dự phòng, ~2 phút / ảnh, từng ảnh một; lệnh này không kiểm được đã đăng nhập chưa"
                                             if cx else ": không bắt buộc khi đã có gpt-image"))
    sam = all(os.path.exists(os.path.join(HERE, "models", f)) for f in engine._SAM_FILES)
    line(sam, "MobileSAM (chia vùng nhìn thấy)" + ("" if sam else ": chưa tải, lần đầu dùng tự tải ~44 MB"))

    import lama
    line(lama.has_model(), "LaMa (lấp phần khuất nhỏ ngay trên máy)" + ("" if lama.has_model() else ": chưa tải, không bắt buộc khi đã có gpt-image / Codex" if g or cx
         else ": chưa tải (~208 MB, tự tải khi cần), tải sẵn: .venv/Scripts/python.exe -I tools/asset_split/lama.py download"))

    b = engine.gen_backend()
    print()
    if os.environ.get("ASSET_FAKE_CODEX"):
        print("KẾT LUẬN: đang bật chế độ giả lập ASSET_FAKE_CODEX, ảnh vẽ ra không dùng được. Tắt biến này đi.")
        return 1
    if b == "gpt-image" and g:
        print("KẾT LUẬN: vẽ bù bằng gpt-image, đủ cho mọi phần (~1 phút / ảnh, chạy song song 4 ảnh được).")
    elif b == "gpt-image":   # có cấu hình nhưng hỏi API không được: engine vẫn sẽ gọi gpt-image và lỗi
        print("KẾT LUẬN: gpt-image đã cấu hình nhưng đang KHÔNG chạy được (xem dòng trên)." + (
            " Muốn làm ngay bằng Codex thì đặt biến môi trường ASSET_GEN=codex." if cx else " Sửa xong mới tách, đừng tách bằng cách lấp tạm."))
        return 1
    elif b == "codex":
        print("KẾT LUẬN: vẽ bù bằng Codex. Vẽ được mọi phần nhưng chậm, từng ảnh một, có hạn mức theo gói ChatGPT. Nên nối gpt-image như trên.")
    elif b == "lama":
        print("KẾT LUẬN: chỉ có LaMa, KHÔNG đủ để tách cả nhân vật. Nên nối gpt-image như trên trước.\n"
              "  Lấp được: lỗ nhỏ kẹp giữa hai phía còn thấy (chuôi, bím tóc, tà áo), vá nền, bù mép mỏng, khi đã biết hình phần khuất.\n"
              "  Không làm được: bàn tay, mặt, dáng tay mới, đầu chi / tóc / vải khuất dài về một phía, vật khuất quá nửa.\n"
              "  Phần nào công cụ báo \"cần vẽ tay hoặc máy có gpt-image\" thì để trống và nói rõ, không giao ảnh lấp. "
              "Không tự tải thêm rembg, BiRefNet, ISNet: chúng chỉ tách nền.")
        return 1
    else:
        print("KẾT LUẬN: máy này CHƯA vẽ bù được phần khuất. Nối gpt-image như trên rồi hãy tách.\n"
              "Vẫn làm được: xoá nền, chia vùng nhìn thấy, bảng tách, khung khớp. Không tự tải mô hình khác (rembg, BiRefNet, ISNet...) để thay: "
              "chúng chỉ tách nền, không vẽ được phần khuất.")
        return 1
    if "--draw" in sys.argv[1:]:
        from PIL import Image
        t = time.time()
        with tempfile.TemporaryDirectory() as d:
            src, out = os.path.join(d, "in.png"), os.path.join(d, "out.png")
            Image.new("RGB", (512, 512), (0, 255, 0)).save(src)
            try:
                im = engine.run_gen("Draw one simple red apple in the centre, keep the flat green background.", src, out, (0, 255, 0))
                print("Vẽ thử: được, ảnh %dx%d, %.0f giây." % (im.size + (time.time() - t,)))
            except RuntimeError as e:
                print("Vẽ thử: LỖI. %s" % e)
                return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
