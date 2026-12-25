# text_brief: quy trình C, chỉ có yêu cầu bằng lời (không ref, không blocking)

Người dùng thêm nhánh này ngày 2026-10-24: "thêm một nhánh nữa là những anim chưa có ref chưa có blocking, chỉ có yêu cầu đơn giản" (vd "boss chùy bị đánh trúng"). Đã chạy trọn: boss chùy Hit (duyệt + xuất), lính ném dao Idle + Shoot.

Không có gì làm chuẩn để "khớp": mọi pose và nhịp là **thiết kế** của AI, rủi ro nằm ở chỗ hiểu sai ý. Vì vậy có nhiều cổng duyệt sớm và rẻ (chữ, ảnh tĩnh) trước chuyển động.

## các-bước — Các bước và cổng duyệt
| # | Bước | Ra gì | Cổng |
|---|---|---|---|
| C1 | **Intake: hỏi gộp một lần**, chỉ cái chưa biết: nhân vật; tên clip; độ dài (F @ fps hoặc AI đề xuất); loop; tại chỗ hay root motion; camera game; sự kiện gameplay (frame trúng đòn, lúc được huỷ); prop và khớp cha; pose đầu / cuối (mặc định Idle F1 đã duyệt). | `brief.md` | — |
| C2 | **Bản thiết kế:** tính cách + tư thế từ clip đã duyệt; số đo trên rig (tỉ lệ, prop, tầm với); ý đồ từng pha có frame; **bảng timing** (tầng 10 / 25 / 50 %); từng bộ phận; chuyển động phụ; sự kiện game. Mỗi ý ghi nguồn [yêu cầu] / [nhân vật] / [thiết kế] / [game]. Mơ hồ thì đưa 2–3 phương án. | `analysis.md` | **Duyệt thiết kế** |
| C2b | **Ảnh pose chính + GIF** (chính thức từ 2026-10-30; tắt phụ kiện che người và duyệt bằng GIF từ 2026-12-23, `gdd_stage0.md#body-base`): một pha một key, chép vào `keys/keypose.json`, sinh theo `gdd_stage0.md`; duyệt GIF của từng anim; xem thêm bằng **▶ Chạy ảnh** trong Studio / Home `/keypose`. Bỏ khi người dùng nói không cần. | `keys/k*.png`, `review/<anim>_keypose.gif` | **Duyệt GIF** |
| C3 | **Pose kể chuyện (10 %)**: 3–8 pose dựng theo ảnh đã duyệt, thô → tinh; ảnh tĩnh ở camera game + trên. User có thể tự chỉnh: AI đọc key, không ghi đè. | `k10_vN` | **Duyệt pose chính** |
| C4 | **Blocking 25–50 %**: anticipation, contact, extreme theo bảng timing; stepped; luật dựng pose ở `CORE.md`. | `b50_vN` | **Duyệt blocking** |
| C5–C8 | Đi tiếp nhánh B từ bước 3 (`user_blocking.md#các-bước`). | | **Duyệt 75 %**, **duyệt polish** |

Làm trong Studio, hoặc trọn trong Frolvy nếu nhân vật đã rig ở đó. Giai đoạn trong sổ: `analysis` → `p0` → `blocking` → `polish` → `export`.

## luật-thiết-kế — Luật thiết kế (khi không có gì để chép)
- **Đọc ở camera game**, bản tối giản trước → `review_process.md#no-ref-clips`.
- **Tính cách có sẵn** từ clip đã duyệt (boss chùy: vũ phu, nặng, tấn thấp, chùy to): hành động mới cùng "giọng" đó.
- **Độ nặng ngay từ thiết kế:** ghi rõ trong bảng timing chỗ nhún lấy sức, chỗ ì, chỗ lún sau va chạm → `timing_spline.md#heavy-prop-weight`.
- **Pose đầu và cuối = Idle F1** để chuyển clip không giật.
- **Mọi con số tầm với / khoảng hở phải ĐO trên rig thật** trước khi gửi (cuốc đất 2026-11-10: ước tay 35 cm, thật 42–48 → Director bắt 3 lỗi A: tầm tay, cán xuyên bụng, cán xuyên đầu).
- Mỗi clip khép kín một ý: hỏi / tóm tắt hành động 1 câu cho user xác nhận (`other_types.md#skill`).

## bài-kỹ-thuật — Bài kỹ thuật
- Dựng pose bằng script: hàm hông, sống, đầu, nhún vai, chân, tay (IK giữ hướng cổ tay), tay FK xoay ở vai; `measure()` so với Idle và tự kiểm chiều (pitch > 0 = ngả sau). Pitch / roll của tay buông: đo hướng cổ tay sau mỗi thao tác.
- Blocking 25–50 % dựng theo thiết kế, không nội suy, giữ nguyên pose đã duyệt. Kiểm kỹ từng key ở 75 % thì polish ít lỗi hẳn.
- Ảnh duyệt blocking: một góc mỗi tấm, key theo lưới trái → phải, key mới tô màu khác.
- Ma trận có scale tự báo "lệch 12,5°" với chính nó: trực chuẩn hoá trước khi đo góc (Idle boss chùy có Wrist_R scale 1,026/0,935/1,012).
- Đọc key user chỉnh trên Pose Lab về Python: local three.js = local FBX (cm), riêng `root` thêm Rx(−90); kiểm bằng phép đi một vòng.
- FBX nguồn để xuất: cần một FBX của rig có đường cong cho mọi xương (vd clip đã xuất của chính nhân vật) → `export.md#team-fbx-curve-swap`.
- **Trình tự đã được chốt lượt đầu** (3 clip theo video ref, 2026-12-24): bản phân tích có cột "mẫu làm gì / nhân vật này khác gì" + 5 câu hỏi có đề xuất → P0 một ảnh cạnh mẫu → làm trọn MỘT clip khó nhất tới khi director duyệt lực → rồi mới tới clip khác. Khác hẳn lần làm cả bộ rồi mới hỏi (`attack.md#one-hand-greatsword`).
- **Đọc video ref phải phóng to từng vùng:** xem khung thu nhỏ đã đọc ngược chân trụ và hướng ngực. Cắt riêng phần chân, phần gậy, từng frame ở đoạn nhanh.
- **Quay người 360°:** góc cầm, góc khuỷu phải nội suy theo hướng ngực, không theo thế giới, nếu không tay bị kéo ngược lại mỗi frame. Vận tốc quay: vào chậm, giữa nhanh, ra chậm (18 / 26 / 31 / 31 / 28 / 23 / 14 °/F); vật cầm trễ nửa đầu, vượt ở cuối.
