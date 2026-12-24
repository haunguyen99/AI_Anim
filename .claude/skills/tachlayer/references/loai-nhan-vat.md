# Khác khung chuẩn theo loại nhân vật

Nguồn: 5 ca chạy thử 2026-12-23, đã kiểm bằng runtime Spine và xem ảnh, **chưa có người duyệt**. Số px theo concept.

Mục: [thú bốn chân](#thú-bốn-chân) · [người tỷ lệ thật](#người-tỷ-lệ-thật) · [lơ lửng, khói, ánh sáng](#lơ-lửng) · [quái to, da trần, hai tay một cán](#quái-to) · [có cánh, cổ đuôi dài](#có-cánh) · [khớp liền da / lông](#khớp-liền)

## thú-bốn-chân
- Layer: `tail` · chân xa · `torso` · `neck` · `mane_back` · chân sau gần · đai, yên · chân trước gần · `ruff` (bờm ngực, TRƯỚC chân gần) · giáp vai · tai xa · `head` (vẽ nhắm mắt) · `eye` (miếng mắt mở đè lên) · tai gần · `head_open`.
- **Mỗi chân MỘT ảnh liền**, uốn bằng lưới (`rig_kit.path`), không cắt đùi / ống.
- Khớp: trước = vai, khuỷu, cổ chân, bàn; sau = hông, gối, khuỷu chân sau (hock), cổ bàn, ngón.
- Chân sau 3 đốt với IK 2 xương: tay cầm bàn chân → `meta` (gắn NGƯỢC từ cổ bàn lên hock) → `hock` = đích IK của `femur` + `tibia`.
- Cơ thể bên dưới = "con thú cạo lông": đạt ngay lượt đầu. Bụng cạo cao hơn bụng có lông ~45 px, đường bụng cắt lại theo concept.
- Đuôi xù cong chữ S: `rig_kit.geo`. Đai và yên dùng CÙNG hàm weight với thân. Phồng bụng bằng xương `belly` riêng, không scale xương cha của chân.
- Prompt: "the SAME wolf in exactly the SAME pose… as if its long fur had been shaved to a very short smooth coat"; lông: "a few solid pointed shapes and never loose hairs".

## người-tỷ-lệ-thật
Ca này bị bỏ vì "tạo hình ban đầu đã sai" (2026-12-23): chỉ dùng phần kỹ thuật dưới đây, không lấy hình làm mẫu.
- Mặt ~115 px: gen riêng phóng 4,6 lần, một ảnh hai đầu (mở | nhắm), hai ô lệch nhau 0,06 px.
- Áo khoác hở = 2 thân trên + 2 vạt + 1 tấm lưng, đùi nằm giữa; thêm `pelvis`. Miệng ống tay và bao cổ tay có lớp `_back`.
- Dây cung, dây xích mảnh: vẽ bằng mã trên layer riêng, không gen, không đưa vào ECC; dày ≥ 6 px ở canvas gấp đôi thì thu nhỏ mới còn thấy.
- Ảnh cơ thể hay lệch bề ngang chi thon (đùi lệch 6–12 px): kéo theo mép nhìn thấy, còn 1,6 px.
- Chân dài gần duỗi thẳng: nhún hông 3 px làm gối dịch 27–38 px. `rig_kit` in số này; > 12 px thì hông đứng yên, thở bắt đầu từ `spine`.
- Lọn tóc thẳng dài: "top end as WIDE as the strand and simply cut off straight and flat (hidden under other hair), NOT a ball, NO round bulb". Câu "wide rounded ROOT" cho ra cục tròn, chỉ hợp lọn mai cong.

## lơ-lửng
- Không chân, không IK; áo choàng vẽ liền từ cổ tới gấu thay ảnh cơ thể. Tay áo rộng: `sleeve` trước + `sleeve_back` (lòng áo), tay nằm giữa.
- **Khói mờ:** nền xanh lá + `partkit.unkey_soft` (khói tím: sai alpha 28 → 4). Không dùng cho khói ngả lục / cyan. Nháp khói làm mờ dần trước khi gửi. Soi trên cả nền tối lẫn nền sáng.
- **Ánh sáng = layer riêng** tên `*_glow` / `*_halo`, `blend: "additive"` khi `export_psd` (rig_kit đọc lại thành blend của slot). Vật nền vẽ lúc TẮT sáng ("symbols as plain dark engraved grooves, no cyan at all"); quầng tròn vẽ bằng mã. Nhịp sáng: `SLOT_RGBA` trong cấu hình idle.
- Additive cháy trắng trên nền sáng: game nền sáng thì hỏi, có thể cần thêm quầng blend thường (chưa thử).
- Vật bay quanh người là con của `root`, mỗi vật một pha.

## quái-to
- Để trần: thân là MỘT lưới, mỗi tay một lưới, mỗi chân một lưới; không cần ảnh cơ thể. Bụng có xương riêng. Đủ cho idle; đòn đánh xoay > 20° thì cẳng tay méo, phải tách cẳng tay (chưa làm).
- **Hai tay một cán:** vũ khí là CHA của hai bàn tay, cổ tay là đích IK của cánh tay. Tay không trượt cán.
- **Thấy MU bàn tay** (khác ca thấy lòng tay): mu + 4 ngón nằm TRƯỚC cán, ngón cái + lòng tay nằm sau. Nhìn concept hỏi "thấy mu hay thấy lòng" trước khi tách.
- **IK + `noScale`:** xương trong IK phải inherit normal, runtime 4.2 bỏ qua IK trong im lặng. Cần noScale thì thêm xương đệm `shoulder_*` làm cha. `rig_kit` giờ báo lỗi.
- Chi co ngắn theo phối cảnh: dời khuỷu / gối lệch ngang 20–40 px để IK còn tầm gập.

## có-cánh
- Cổ + thân + đuôi + vảy bụng liền da: **một layer, một lưới**, không cắt khớp. Weight `Rig.field(p, đuôi, cổ, 'body')`.
- Mỗi cánh một layer (xương + màng), weight `Rig.fan`, thêm `EXTRA = rails(tâm nan)`; tâm nan đo từ ảnh, đoán tay làm nan gãy khúc. Cùng lưới, `chains` lật 27 tam giác, `fan` 0.
- Gập cánh sát thân: lưới này KHÔNG làm được (gập nửa đã lật). Cần thì vẽ thêm ảnh cánh gập (chưa thử).
- Chuỗi dài > 4 đốt: `anim_kit.Chain` cộng dồn góc (8 đốt tới 111°). Dùng sóng truyền trong `OWN`, mỗi đốt trễ thêm ~4F.
- Prompt thân: "paint the TRUNK ALONE as one single sprite for 2D mesh rigging… Remove the head, wings and ALL legs completely, and paint what is really behind them: plain smooth skin (no leg outlines, no sockets, no scars)".

## khớp-liền
Da trần, lông, vải cùng màu: viền kín quanh đầu chi thành **vòng tối** trên vai, mông, háng. Vẫn gen đủ viền, rồi mờ dần alpha đoạn viền giáp thân 9–18 px (`partkit.feather`), CHỈ ở nơi lớp sau đã đặc; đỉnh lưới ở đầu chi ăn theo weight của thân. Giáp cứng, giày, vũ khí thì giữ viền kín.
