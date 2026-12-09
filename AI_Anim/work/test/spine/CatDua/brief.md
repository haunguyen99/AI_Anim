# CatDua: lấy dưa -> thả lên thớt -> dao chém 10 nhát -> 3 lát bay lên khay (Spine 2D)

Nguồn: `ref/ingamedua.mp4` (30 fps, 446x960, 6,7 s). Đoạn dưa: video n28–n130, anim `cut` F = n − 28 (102 F = 3,4 s, chạy một lần).
Ảnh: thớt, dưa nguyên, dưa có vạch cắt (10 rãnh), 3 lát (độ rộng 199/186/184 px), dao. Nền UI `ui/game.json` = frame cuối video (ô khay số 2 đã xoá lát), tâm thớt (371, 610) px video, 0,1235 px video / đơn vị.

## Phân tích hành động (theo frame anim)
| F (video n) | Hành động | Ghi chú tạo hình |
|---|---|---|
| 0–2 (28–30) | Dưa nằm trong ô lưới, bị chọn: nhấc lên nhẹ | to nhẹ 1.05, ô lưới tối đi |
| 2–6 (30–34) | Bay vòng cung từ ô lưới tới thớt, xoay ~20° | bay lên to dần (1.18) cho cảm giác về phía người xem |
| 6–9 (34–37) | Chạm thớt, **nảy**: F8 to (1.22) -> F9 nhỏ (0.97) -> yên | dưa nằm dốc ~15° |
| 10–15 (38–43) | Dao bay vào từ phải, nghiêng trái ~50° rồi **dựng thẳng** ở mép phải | dao hiện dần (alpha) |
| 15–31 | Dao dựng yên ở mép phải, không còn cú ngả thử (đã bỏ nhịp F19–F29) | |
| 32–86 (60–114) | **10 nhát**, mỗi nhát 6F: 3F ngả trái chém (F32+6k), 3F dựng lại. Điểm chém dịch từ đầu phải sang đầu trái dưa | mỗi nhát dưa nhún (dọc 0,965) + lắc 1,2° |
| 32–88 | Vạch cắt lộ dần theo từng nhát (đầu phải -> trái) | clipping quét theo trục dưa |
| 87–94 | Dưa tách thành 5 lát (dùng lần lượt 3 ảnh lát) ngay tại chỗ rồi **dàn ra, gối lên nhau** dọc trục dưa trên thớt, nằm lại (không bay khỏi thớt) | pop 0,78 -> 0,97 rồi 0,9 |
| 87–95 | Dao ra khỏi khung (xuống phải, mờ dần) | |
Hiệu ứng sao lấp lánh trên thớt (n126+) và vòng timer: không làm trong rig, để VFX.

## Rig
`root > board | cuc (dưa) > clipper | slice1..5 | knife` (8 xương, 8 slot).
- `cuc`: slot `cuc_whole` (dưa nguyên) + clipping `cuc_clip` (xương `clipper`, xoay theo trục dưa 34°) + `cuc_cut` (dưa có vạch). Kéo `clipper` dọc trục = lộ vạch cắt.
- `knife`: pivot ở cán dao; xoay -26° (dựng) / +25° (chém); `scaleX` nhỏ = quay nghiêng mặt.
- `slice1..5`: ẩn tới F87, bay tới ô khay (toạ độ lấy từ video).
- Số hay chỉnh nằm ở bảng THAM SỐ đầu `build_catdua.py` (vị trí, góc, số nhát, nhịp).

## Bản hiện tại (2026-12-09, theo góp ý người dùng) — thay các mốc frame ở bảng trên
91 F = 3,03 s. Dao: F0 đã hiện ở bên phải thớt, trượt vào F10–F18, 10 nhát F21–F75 (mỗi nhát 3F ngả xuống vệt + 3F dựng lại), rồi HỒI VỀ đúng vị trí + góc của F0 (F78–F86), luôn hiện, không mờ / biến mất. Dưa tách 5 lát ở F76, dàn xong F83, nằm lại trên thớt. Đã bỏ: nhịp dao quay mỏng F20, cú ngả thử F19–F29, đoạn chờ, key giữa nhát, scale / xoay khi vào ra.
**Cập nhật cuối (2026-12-09):** 102 F = 3,4 s. Sau nhát cuối (F75) dao nghỉ 2F rồi **lướt qua hàng lát từ trái sang phải (F77–F85), hold 6F (F85–F91)**, 5 lát xếp sát nhau lần lượt bật ra thành hàng đúng lúc lưỡi tới từng lát; rồi dao **hồi về** đúng vị trí + góc của F0 (F91–F99). Lát không còn tự dàn.
**Số nhát = 7 (2026-12-09, người dùng "thái 7 nhát thôi"):** nhát F21–F57 (mỗi nhát 6F), dưa tách lát F58, dao lướt dàn F59–F67, hold F67–F73, hồi về F73–F81, giữ tới F83. Tổng 84 F = 2,8 s. Các mốc frame ở các đoạn trên đã cũ; đổi `CUTS` ở đầu `build_catdua.py` để đổi số nhát.
**Chuyển dưa -> lát (2026-12-09):** dưa có vạch (`cuc_cut`) KHÔNG tắt ở F58 mà ở lại tới hết lượt dao lướt (F59–F67); mép clipping chạy theo lưỡi dao (trái -> phải) xoá dần dưa, mỗi lát hiện + bật ra dàn đúng lúc lưỡi tới nó (F61–F63). `cuc_whole` tắt ở F60 (sau khi nhát cuối lộ hết vạch).

## Dưa tách layer lát + draw order (2026-12-09, theo góp ý người dùng)
- `extract_pieces.py` tách `src/cuc_cut.png` (ảnh dưa đã thái, đã chuyển khỏi `images/`) thành 7 layer `images/pc1..pc7.png` theo 7 rãnh bên phải (rãnh trái cùng bỏ; phần dưa còn lại dùng ảnh dưa nguyên). Ranh giới lát = mép trái dải kem của rãnh (cong), dải kem thuộc lát bên phải = mặt cắt. Ghi `pieces.json` (bbox, tâm, polygon cắt, tâm rãnh).
- Rig: slot xếp phải -> trái `pc7..pc1`, rồi `cuc_clip` (clipping 7 polygon cong, đổi theo từng nhát) + `cuc_left` (dưa nguyên, phần chưa cắt bên trái), rồi 5 lát dàn, `knife` trên cùng.
- Nhát j: lát pc(7-j) hiện + clipping đổi sang polygon j; **draw order**: `knife` tụt xuống 7 slot ngay dưới `cuc_clip` (F-1 so với lúc chạm, về lại trên cùng sau 2F) = lưỡi dao nằm trên các lát bên phải, dưới phần dưa bên trái, như kẹp giữa hai lát.
- Dao đặt đúng giữa rãnh (lấy từ `pieces.json`), không còn theo 5 vạch tay.
- Dao lướt: từng lát pc / phần dưa còn lại biến mất đúng lúc lưỡi tới nó, thay bằng lát dàn.
- Góc dao lúc thái (2026-12-09): lưỡi ngả 50 độ so với phương thẳng đứng (trước 27, nhìn đứng quá thẳng), lúc dựng lên ~6 độ ngả phải; mỗi nhát xoay 55 độ. Chỉnh bằng `LINE_LEAN` (KNIFE_DOWN = LINE_LEAN - 20.5).
- Nhịp nhấc dao giữa hai nhát (2026-12-09): lưỡi nhấc lên vẫn ngả ~28 độ về trái (`KNIFE_LIFT`), không dựng thẳng; chỉ lúc đứng chờ F0 / hồi về mới dựng (`KNIFE_REST`).
- Nhát chặt (2026-12-09, người dùng: "vẫn không giống thái chặt"): bỏ kiểu chỉ xoay quanh cán. Mỗi nhát dao TỊNH TIẾN theo pháp tuyến lưỡi (`LIFT_D` = 120 đơn vị, chéo lên phải) giữ độ ngả ~50 / 36 độ: 3F bổ xuống nhanh dần (ease-in) vào rãnh, 3F nhấc lên chậm dần; mỗi nhát thớt nhún 3 px + dưa nhún.
- Nhát thái (2026-12-09, bản chốt hướng người dùng: "thớt đứng yên, dao nhịp thái bằng rotate lên xuống"): thớt KHÔNG nhún; dao XOAY quanh cán, cán đứng yên trong lúc xoay (chỉ dịch sang rãnh kế khi đang nhấc): hạ lưỡi ngả 75 độ (gần nằm ngang, rot +54,5) <-> nhấc lưỡi ngả ~25 độ (rot +5), biên độ ~50 độ, 3F hạ nhanh dần + 3F nhấc chậm dần. Đổi bằng `LINE_LEAN`, `KNIFE_LIFT`.
- Thêm translate cho dao (2026-12-09): mỗi nhát cán dao còn dịch chéo lên phải `LIFT_V` = (55, 70) lúc nhấc và dịch ngược lại lúc hạ, cộng với xoay; cán vẫn đúng chỗ rãnh lúc chạm.
- Giảm khoảng xoay (2026-12-09): nhấc lưỡi ngả ~50 độ (`KNIFE_LIFT` = 30, trước 5), hạ ngả 75 độ: biên độ xoay còn ~25 độ (trước ~50), phần còn lại do dịch `LIFT_V`.
- Sửa giật draw order F58-F59 (2026-12-09): dao ở dưới dưa-trái (draw order) tới khi dưa-trái mờ hết (F59-F62, mờ 3F) mới lên trên cùng; slot lát dàn đặt DƯỚI cuc_clip/dưa-trái và dưới dao nên dao luôn nằm trên lát, không còn đổi lớp đột ngột (dao chỉ tụt 2 slot).
- Xử lý giật lớp F58-59 bằng nhịp dao (2026-12-09, thay cách làm dưa mờ): sau nhát cuối (F57) dao NHẤC LÊN thêm một nhịp xoay (F60, lưỡi ra khỏi dưa) rồi mới hạ xuống đầu hàng lát (F63) bắt đầu lướt dàn (F63-F71), hold 6F (F71-F77), hồi về (F77-F85), giữ tới F87; draw order đổi lại "dao trên cùng" lúc dao đã nhấc xong (f+3) nên không còn thấy nhảy lớp. Dưa-trái không mờ, biến mất khi dao lướt qua nó. N = 88 F.
- Dàn lát + dao lướt theo đường cong (2026-12-09, người dùng vẽ đỏ trên ảnh): 5 lát nằm dọc đường cong bậc 2 (`CURVE`, đầu trái nằm ngang, đầu phải ngóc lên ~50 độ), cách đều theo độ dài cung, xoay theo 40% độ dốc; dao lướt dọc cùng đường cong (cán đi theo, xoay theo 30% độ dốc `ROT_FOLLOW`), lát bật ra đúng lúc lưỡi tới. Khoảng cách lát ~72 (rộng hơn 62 cũ một chút vì phải trải hết đường cong).
- 2026-12-09: lát xếp sát hơn (`SLICE_SP` = 54 dọc đường cong, trước 72; cụm nằm giữa đường cong). Đường dao lướt dịch gần dưa: bám trục dưa (không bám đường cong) tới ~55% rồi hòa về đường cong ở đầu phải, nâng thêm `SW_RAISE` = 42 để thân lưỡi phủ giữa dưa; lát đầu hiện ngay khi phần dưa còn lại biến mất (không để trống).
- 2026-12-09: người dùng chọn lại **bản 26** (dao lướt thẳng, lát cách 62 dọc trục dưa) và chỉ xin hàng lát cong nhẹ: `KNIFE_CURVE = False` (đường cong theo nét vẽ + dao lướt cong của bản 27 vẫn còn trong script, bật bằng True), `SAG` = 12 (giữa hàng võng xuống 12 đơn vị, hai đầu nằm trên đường thẳng), lát xoay ±7 độ theo độ cong (trái nghiêng xuống, phải ngóc lên).
