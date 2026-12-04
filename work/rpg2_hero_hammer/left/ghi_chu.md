# Ghi chú đòn trái (búa)

## 2026-12-04 - đọc blocking đã chốt, phân tích breakdown
- Người dùng đã chốt blocking, đang mở Hero_Hammer_Left.fv (cổng 9878, file đã lưu). Cổng 9877 là đòn phải v3, không đụng.
- Đã lưu bản chuẩn chỉ đọc: Hero_Hammer_Left_blocking_LOCKED.fv (copy y nguyên file Desktop/DataHDD/Ngoc/RPG2/Hero_Hammer_Left.fv, cmp giống hệt).
- Key chốt (64 control x 9 frame): f0, 4, 7, 9, 11, 13, 16, 22, 30. f4 = f7, f13 = f16.
- Chỉ đọc số liệu (vị trí xương + mesh búa theo frame 0-30, đã đưa về frame 0 sau khi đo). KHÔNG key gì, không sửa, không lưu.
- Phân tích + đề xuất: phan_tich.md. Chờ người dùng duyệt từng pose.
- Chưa kiểm: xuyên thân thật (mới đo khoảng cách ngắn nhất), cung búa bằng mắt trong viewport, xoắn tay.

## 2026-12-04 (sau) - người dùng: f2 cần nhịp nhún; f16 là quá đà so với f13
- Kiểm lại file đang mở: f16 vẫn GIỐNG f13 (đầu búa lệch 0.0 cm; chỉ đầu xoay lệch ~0.5°). Chưa có quá đà ở f16. Chưa sửa gì, hỏi người dùng tự key f16 hay để bé làm.
- f2 nhún: đề xuất root hạ ~5 cm (hiện 88 -> ~83), gối gập, thân cúi nhẹ, búa kéo thấp/ra xa hông ~10 cm (cũng gỡ chỗ sát thân 1.5 cm), rồi bật lên vào f4. Chờ duyệt, chưa key.

## 2026-12-04 - sửa f16 thành quá đà (lệnh trực tiếp của người dùng) + lưu v2
- Chỉ đổi hông/cột sống/ngực ry ở f16 (-4.8 / -2.2 / 0.8); búa vượt f13 13 cm. 8 key chốt còn lại lệch 0. Không key breakdown nào.
- Lưu Hero_Hammer_Left_v2.fv (Desktop/DataHDD/Ngoc/RPG2); cửa sổ Frolvy trỏ v2, file gốc Hero_Hammer_Left.fv không đụng.
- Tổng hợp breakdown: phan_tich.md mục 6. Chưa xem viewport / xoắn tay bằng mắt.

## 2026-12-04 - key breakdown (người dùng: "ok thêm vào đi") -> Hero_Hammer_Left_v3.fv
- Key mới f2, f5, f6, f8, f10, f12, f14, f15 (chi tiết + số đo: phan_tich.md mục 7). v2 (f16 quá đà) giữ nguyên; v3 là bản mới, cửa sổ Frolvy trỏ v3.
- Đối chiếu 8 key chốt x 64 control: lệch 0; f16 chỉ 3 kênh thân. Đã lưu v3.
- ĐÍNH CHÍNH: số đo "búa sát thân" trước đó sai (mesh thân đọc ra là T-pose). Đo lại bằng ống quanh xương, vẫn chỉ là ước lượng.
- Chưa kiểm: viewport, xoắn tay (Shoulder_R Euler nhảy tới ~84°/frame ở f8->f9, gốc là key f7->f9 của người dùng, lag f8 làm nặng hơn: 66 -> 83°).
- Không làm: f19-f20, f26 (tùy chọn), trễ đầu / tay trái.

## 2026-12-04 - overlap khăn + váy (Hero_Hammer_Left_Ov.fv, từ Left_Rf của người dùng)
- Chỉ key 14 control khăn/váy (ScarfA2-4_R, ScarfB1-3_R, SkirtBack/Front/Side 1+2) ở f1–f29, f0 và f30 giữ idle. ScarfA1_R (người dùng key) không đụng. Váy ở file này chưa có key của người dùng nên làm cả đốt 1 và 2. Đối chiếu mọi control khác trước/sau: 0 channel-frame đổi, 0 key đổi.
- Cách giống đòn phải (trễ 1/2/3 frame khăn, 1/2 váy; 70% / 60%; tối đa 30° / 20°; tắt dần f24→f30). Đo: đầu khăn A tối đa 50 cm/frame (do ScarfA1_R người dùng quay nhanh), khăn B 12, váy 10–12 cm/frame.
- Bản _Rf người dùng giữ nguyên. Chưa xuất FBX. Chưa xem viewport.

## 2026-12-04 (sau) - overlap chạy lại trực tiếp trên Hero_Hammer_Left_Rf.fv đang mở (chưa lưu)
- Cùng thuật toán và thông số như bản _Ov; không lưu file phiên bản mới. Thay đổi nằm trong cửa sổ Frolvy, file trên đĩa chưa đổi, người dùng tự Ctrl+S. Hero_Hammer_Left_Ov.fv (làm lúc trước) vẫn còn trong thư mục RPG2.

## 2026-12-04 (sau) - tăng sóng khăn trái-phải (trực tiếp trên file _Rf đang mở, chưa lưu)
- Chỉ làm lại 6 đốt khăn (ScarfA2-4_R, ScarfB1-3_R): xóa overlap cũ về 0 rồi tính lại. Váy và control khác không đụng (đối chiếu 0 đổi).
- Thông số mới: trễ khăn A 2/4/6 frame, khăn B 1/3/5 frame; trộn 85%; lệch tối đa 45°; phần xoay theo trục ngang (trái-phải, vuông góc trục khăn và trục X thế giới) nhân 2.2, tắt dần f24→f30. f30 = f0.
- Chưa xem viewport; chưa có ref SyncSketch (không truy cập được).
