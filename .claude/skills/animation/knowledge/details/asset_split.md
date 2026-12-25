# Asset Split (tách asset 2D kiểu Photoshop)

Trang `tools/asset_split/` (server 8782, `http://127.0.0.1:8782/asset`). Việc: cắt vật ra khỏi ảnh thành layer đủ hình, bù phần bị che bằng model ảnh (`engine.run_gen`: gpt-image mặc định, Codex dự phòng, LaMa cuối cùng, ép bằng `ASSET_GEN=gpt-image|codex|lama`; kiểm máy có gì: `tools/asset_split/check_machine.py`), xuất PSD cho Spine / Photoshop. Phần tạo ảnh đổi sang `gpt-image` ngày 2026-12-23. Script vẽ: `ASSET_GPT_IMAGE` → skill ở `~/.claude/skills/gpt-image/` → `tools/gpt_image.py` của repo (từ 2026-12-25, trước đó máy khác kéo repo về là không có gì để vẽ); địa chỉ + khoá lấy từ cấu hình Claude Code của máy, chưa có thì coi như không có gpt-image.

## luồng-làm — Luồng làm
1. Mở / kéo thả / dán ảnh (hoặc Doc trống, Doc mới từ clipboard Ctrl+Shift+V). Ctrl+V khi đã có doc = thêm layer.
2. **Tool N "Vùng tách":** mỗi lần vẽ = một vùng (màu + số), giữ đúng nét đã vẽ, không gọi server (user: "tool N giữ nguyên vẽ như bình thường, auto detect đưa vào logic khi đưa cho agent gen"). Shift = thêm, Alt = bớt. Thứ tự trước / sau bằng ▲▼; ✎ = ghi chú gen riêng.
3. **① Phân vùng (xem trước):** xoá nền, chia mọi pixel asset cho đúng một phần, tô màu + bảng cảnh báo. Sai thì sửa vòng hoặc **tool F "Tô chọn"** (ép tay, Alt = tẩy, thắng tất cả).
4. **Tool U "Vùng bù":** tô hình phần bị che của vùng đang chọn.
5. **② Tách:** mỗi phần thành layer sao chép pixel gốc; ảnh gốc GIỮ NGUYÊN, ẩn; phần chưa khoanh ≥ 8 % bóng = "Thân còn lại". Rồi bù phần khuất từng phần, tự kiểm anim.
6. File ▸ Xuất PSD.

## nguyên-lý — Nguyên lý (từ PSD mẫu char4: 14 layer)
- Mỗi layer = **một vật hoàn chỉnh**, các layer chồng lấn nhau, có z-order. Phải bù PHẦN KHUẤT của TỪNG phần, không khoét ảnh gốc rồi lấp (lỗ ~95 % → GPT bịa ra nhân vật khác).
- **Phần khuất nhỏ / một che → tự động đủ. Phần khuất LỚN hoặc nội dung khác phần nhìn thấy (tay → bàn tay, vai) → bắt buộc tô Vùng bù + ghi chú ✎.**

| Phần (Codex thật, so layer PSD) | Chế độ | Bù trúng | Thừa |
|---|---|---|---|
| Ống nghiệm | tự động | 92–96 % | ~0–10 % |
| Tay phải (khuất 61 %) | tự động | 10–14 % | 6 % |
| Tay phải | Vùng bù + ghi chú "bàn tay da + cổ tay áo xanh" | 83–89 % | 0 |
| Tay phải | Vùng bù, không ghi chú | 89–96 % | 0, nhưng toàn vải trắng |
| Vai phải (khuất 93 %) | Vùng bù | 91 % | ~0 |

- **"Vẽ cả vật"** (mặc định, `mode: object`): gửi phần nhìn thấy trên nền key + ảnh gốc có viền, bảo vẽ lại vật hoàn chỉnh. Đã kiểm với `gpt-image` 2026-12-23 (chibi mặc giáp, 1226×1283): 12/12 ảnh dùng được ngay lượt đầu, 30–72 giây / ảnh, chạy song song 4 được. Trong trang mới chạy với model giả, chưa bấm Gen thật từ trang. Bốn phần khó nhất:

| Phần | Phủ đúng phần nhìn thấy | Lệch màu sau khớp màu (0–255) |
|---|---|---|
| Đầu trọc dưới tóc | 99 % | 5 |
| Áo choàng (thân che gần hết) | 99,8 % | 8,5 |
| Bím tóc bị cẳng tay cắt đôi | 97 % | 12 |
| Tay sau khiên (gần như khuất hết, phải tô Vùng bù) | không đo được, thấy quá ít | không khớp màu |

- **Ghép pixel gốc với phần model vẽ thì lộ đường vá** (nếp vải, lọn tóc không nối nhau) khi bẻ khớp. Phủ ≥ 95 % thì dùng NGUYÊN bản model vẽ, khớp màu LAB theo phần nhìn thấy; đổi lại tư thế gốc lệch concept nhẹ (TB ~4/255). Phần nhìn thấy < 5000 px thì KHÔNG khớp màu (tay giáp bạc bị nhuộm xanh). Tool tự làm: `engine.object_whole`, không đạt mới lùi về `object_finish` (ghép). `occ` truyền vào phải là bản SAU `trim_seam`, không thì phần vẽ bị nứt theo mép cũ.
- Model hay trả ảnh nền trong suốt dù prompt xin nền key: `run_gen` tự đặt lên nền key, không thì rác màu ở vùng trong suốt bị tính là vật.
- `gpt-image` có lúc treo tới hết giờ (4 lượt liền 2026-12-23, cả khi chạy đơn): thử một ảnh nhỏ `--quality low` xem dịch vụ sống không, rồi chạy lại từng lượt với `medium`.
- **Tách cả nhân vật để rig Spine thì theo skill `/tachlayer`** (dựng cơ thể bên dưới, vẽ lại mọi phần, tách trước / sau); trang này hợp với vật ít phần hoặc sửa tay.

## phân-vùng — Luật phân vùng (`engine.segment_regions`)
- Vòng hở: khép thích ứng 0→80 px (≤ 0,3 × cạnh lớn); không khép được + nét trải rộng = bao lồi; nét dày = tô.
- Chỗ chồng: MobileSAM phân xử pixel tranh chấp, mặc định vòng NHỎ hơn thắng, GrabCut theo màu + cạnh; Tô chọn thắng tất cả. Mảnh chưa khoanh < 8 % bóng gộp vào phần kề có biên chung dài nhất.
- IoU mô phỏng 0,885–0,895 (mục tiêu 0,9); nhầm chủ yếu chỗ vải trắng đè vải trắng → Tô chọn.
- MobileSAM ONNX (HF `Acly/MobileSAM`, MIT, ~44 MB) tự tải lần đầu, cần `onnxruntime`; encode ~1,4 s / ảnh.

## bù-khuất — Bù phần khuất
- Vùng khuất = (các phần ở TRƯỚC ∩ dải quanh phần nhìn thấy: 0,12 × cạnh lớn, 12–100 px, cộng bao lồi) ∪ Vùng bù − phần nhìn thấy. Phần < 300 px hoặc không có gì che thì bỏ qua. Có Vùng bù thì vùng gen = đúng nét tô.
- Prompt magenta: "mọi pixel magenta phải thành phần này, không để nền" (cho phép để nền thì model để nền hết). `fill` < 0,3 → thử lại tối đa 3 lần với prompt chặt hơn → vá tạm bằng inpaint + cảnh báo, không im lặng. Codex từ chối an toàn ngẫu nhiên: thử lại.
- Một phần ≈ 75–140 s. (Codex; `gpt-image` ~1 phút.) **Không chạy Codex song song** (khoá `codex_img.lock` chung với `tools/codex_img.py`). "image generator reached its usage limit" = hết hạn mức ảnh gói ChatGPT, chờ reset.
- **Tự kiểm anim** (`engine.qa_report`): ghép các phần so ảnh gốc + dời từng phần ±8 px đếm pixel khớp lộ khuyết; ⚠ khi > 8 % vòng khớp và > 60 px.

## lama — LaMa, dự phòng cuối (2026-12-25)
Máy không có gpt-image lẫn Codex thì `gen_backend()` = `lama`: `engine.lama_part` / `lama.py fill` lấp theo màu và hoạ tiết xung quanh, ~2 giây / phần trên CPU. Không hiểu lời tả, không vẽ được vật mới; `run_gen` báo lỗi rõ. Mô hình HF `Carve/LaMa-ONNX`, `lama_fp32.onnx`, 208 MB, Apache-2.0 (gốc `advimman/lama` cũng Apache-2.0), ghim bản + mã băm.
- **Đo trên 144 phần của 4 nhân vật (3 chibi có viền, 1 sơn 3D), so layer đã duyệt.** Yếu tố quyết định là chỗ khuất **kín** (còn thấy ở hai phía đối nhau) hay **hở** (kéo ra một phía), không phải chỉ tỉ lệ khuất. Lệch màu trung vị (LAB), khoảng cách tính ở khung 512:

| Cách phần nhìn thấy | Kín | Hở |
|---|---|---|
| 0–8 px | 5 | 8 |
| 16–24 px | 9 | 14 |
| 32–48 px | 10 | 19 |
| 64–96 px | 13 | 27 |
| > 96 px | 23 | 42 (xám rêu) |

- **Ngưỡng** (`lama.LIMIT`): "được" = kín ≤ 64, hở ≤ 32, thu nhỏ ≤ 1,3 lần, khuất ≤ 50 %, màu lạ ≤ 12 %; "xem kỹ" = 90 / 60 / 2,0 / 60 % / 20 %; hơn nữa, hoặc tên là bàn tay / mặt: không trả ảnh. Ra 17 "được" (nhìn mắt: 14 ổn; 3 hỏng vì mất khoen túi, đầu tay áo tối, nút dây sai chất), 24 "xem kỹ", 103 "không". Vẫn phải nhìn từng phần.
- Lấp ổn: chuôi kiếm, bím tóc, vạt / tà áo, diềm, gáy sách, thân áo sau tay. Hỏng: đùi, bắp tay, tóc sau, tay áo dài, đầu dải lụa, bàn tay.
- Cách gọi quyết định kết quả: giấu cả nền trong suốt quanh vật khỏi mô hình (`known=V`); tô trắng hoặc kéo màu mép ra nền thì viền đen / màu nền loang vào. Lấp từng lớp từ mép vào (16–32 px) không khá hơn.
- **Cạnh gpt-image, cùng 10 phần, 1 lượt không ghi chú:** LaMa giữ đúng hình vì được cho sẵn hình khuất; gpt-image nét hơn, có viền, nhưng tự đổi mẫu (thêm dải đánh dấu sách, cổ áo mở) và không ép theo hình đích. Chưa phải so với quy trình `/tachlayer` đầy đủ. Vì vậy có gpt-image thì mặc định vẫn gpt-image; `ASSET_LAMA_SMALL=1` cho phép LaMa làm phần mức "được".

## xoá-nền — Xoá nền
- Màu nền = k-means trên viền ảnh (chỉ giữ cụm ≥ 25 % cụm lớn nhất, nếu không ăn nhầm chân nhân vật bị khung cắt); chỉ xoá vùng NỐI với viền; dải mép ±2 px tính alpha rồi gỡ màu nền. Lỗ nền kín (kẽ tóc, khoảng giữa hai chân) và bóng đất KHÔNG tự xoá: phải xoá thêm tay. Không thấy nền (< 1 %) hoặc xoá > 97 % thì bỏ qua và báo.

## giao-diện — Lưu, phiên, History
- User 2026-11-25: "file xổ ra, auto save kiểu Spine Live, lưu các phiên làm việc, xoá ngay cạnh". Tự lưu 15 giây khi có thay đổi; nút tên doc ▾ xổ danh sách phiên giống Spine Live; ✕ chuyển vào `work/asset_split/_trash/`. Cột Phiên bản đã thử rồi BỎ (user không cần). History 100 bước, chỉ trong phiên trang.

## sửa-code — Sửa code
- Canvas layer / vùng chọn / vùng gen **không sửa tại chỗ** (lịch sử giữ con trỏ): clone ra canvas mới.
- Tự kiểm không tốn lượt ảnh: server với `ASSET_FAKE_CODEX=1`, rồi `google-chrome --headless=new --no-sandbox --enable-logging=stderr --user-data-dir=<tmp> "http://127.0.0.1:8782/asset?selftest=1"`, đọc dòng `SELFTEST`. Model giả không bắt được lỗi ngữ nghĩa.
- Kiểm định số: `tools/asset_split/validation/` (`psd_info.py`, `real_test_psd.py`, `seg_check.py`, `sim_loops.py`). PSD tải về là file lạ: thư mục riêng, `python -I`.
- `pkill -f` với chuỗi có trong dòng lệnh giết luôn shell: tắt server thử bằng `kill $(ss -ltnp | grep :<cổng> …)`.

## cả-cảnh — Tách một tranh phẳng cả cảnh (key art, màn hình loading) rồi làm idle
Ca đã duyệt 2026-12-24: tranh sơn 1920×1070 không viền nét, nhiều nhân vật + sóng nước + nền rừng, chỉ có ảnh phẳng. PSD 60 lớp, rig 67 xương (+ 38 hạt bụi), loop 120F. Kiểm bằng runtime Spine trong Chrome ẩn; chưa mở bằng Spine editor.
- **Giữ pixel gốc ở chỗ nhìn thấy, phần AI vẽ chỉ nằm dưới lớp che** (ngược với nhân vật có viền trong `/tachlayer`, vẽ lại mọi phần). Dùng nguyên bản AI vẽ thì đủ hình nhưng gắt màu, mất sương. Bản vẽ khớp màu theo vùng (mờ 16 px) rồi mới ghép: ghép lại lệch tranh 1,2–1,5 / 255.
- **Tách vùng nhìn thấy chạy trên máy** bằng MobileSAM (`engine.sam_predict`, mỗi phần một khung + vài điểm có / không, cắt cửa sổ ~700 px): 41 phần đúng gần hết ở lượt đầu, sửa 3 lượt bằng đa giác.
- **Vẽ bù:** 13 ảnh (10 tờ 2×2 + nền sạch + nước + mắt nhắm), ~1 phút / ảnh, 4 ảnh song song; không phải vẽ lại tờ nào. Mắt nhắm: gửi 4 ô cắt từ tranh, bảo "chỉ đổi mắt", căn ECC 0,97–0,998.
- **Hở mép** (director trả "Cần sửa": vệt sáng ở tay, cạnh mặt): lớp dưới bị cắt sát mép lớp trên, lệch 5 px là lộ nền. Cho MỌI lớp dưới luồn thêm 14 px dưới lớp che, nền kéo màu lân cận vào dưới mép. `mesh_check` không bắt được lỗi này: phải phóng to chỗ hai lớp giáp nhau ở các frame lệch nhau nhất (F31, F46, F61, F76). Chỉ luồn dưới lớp che ĐẶC: dưới vệt nước bán trong thì mẩu luồn thò ra ngoài viền (bản sau phải xoá ở mép ngón ủng), và màu kéo theo mép dễ sai chất (vạch xanh lá trong khe tối), soi lại từng chỗ luồn.
- **Nước:** các mảng sóng kề nhau gộp một lớp, dùng chung một trường weight với khối nước sâu; tách rời thì lộ đường nối thẳng. Mép khung ghim vào `root`.
- **Lượng chuyển động được duyệt:** thân nhấp nhô 6 px, đầu 1,3°, khăn dài 7 đốt sóng truyền 1,8 + 0,42·i độ trễ 9F / đốt, nền dời ≤ 4 px, sóng 6,5 px. Lớp cộng sáng trên nền sáng: nắng alpha 0,22 ± 0,12, ánh nước 0,28 ± 0,12 (gấp đôi thì cháy trắng).
- **"Cô gái tôi nghĩ không cần cho chớp mắt"**: nhân vật chính đang nháy một mắt trong tranh thì giữ nguyên biểu cảm, đừng thêm chớp mắt. Nhân vật phụ (ếch) chớp thì được.
- **"Thêm ít hiệu ứng kiểu bụi không khí"**: 38 hạt cộng sáng 17–36 px + 5 hạt mờ 46–84 px, mỗi hạt sống đúng một vòng loop, tránh vùng mặt. Bản đầu 9–20 px gần như không thấy.
- **Thanh loading "hiệu ứng phù hợp với concept":** lấy mô típ của chính tranh làm phần chạy (lưỡi ếch đuổi đom đóm, đầy thì đớp trúng), duyệt ngay lượt đầu. Làm skeleton riêng, 3 anim: `loop`, `fill` (100F, frame = phần trăm, game đặt thời gian), `complete`. Người dùng gửi ảnh khoanh vị trí thì quy toạ độ theo tỉ lệ ảnh chụp. Phần chạy ghép từ hai mảnh (thân co giãn + đầu): key dời của đầu phải có y hệt trên thân, lệch 3 px là thấy bậc (director trả). Con mồi giữ cách đầu lưỡi ≥ 12 px suốt đường chạy, chạm sẵn thì cú đớp mất lực.
- **Thời gian thật:** nhận việc → demo đầu 78 phút (gồm chờ duyệt ~7 phút, hai lượt director ~14 phút); ba vòng góp ý + đóng gói thêm ~110 phút, phần lớn là chờ người xem.
- Bẫy: Chrome ẩn dựng liền 360 frame lúc máy tải nặng thì đứt giữa chừng, chia đoạn 60 frame. Máy không có Spine: tự đóng atlas, so runtime Chrome khớp bản duyệt (scale 1 lệch 0,1 / 255) **mà Unity vẫn không đọc được**, phải gửi gói thay sau 43 phút: chưa qua `unity_check.py` thì chưa giao (`exportspine` mục 3b). Lần đó còn gửi liền 4 gói khi chưa hỏi dùng để làm gì. Cảnh phủ kín màn hình ở scale 0,5 mềm thấy rõ: hỏi cỡ màn hình rồi chọn một cỡ.

## chưa-làm — Chưa làm
Tách mắt / ngươi / mí / mắt nhắm ngay trong trang (đã làm được bằng script riêng), ghép nhiều phần một lượt gen, tự xoá lỗ nền kín, phóng 2× trước gen, xuất pivot Spine, nút chọn model ảnh trên trang.
