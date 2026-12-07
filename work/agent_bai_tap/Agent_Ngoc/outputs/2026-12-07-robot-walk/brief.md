# Brief: Robot nhỏ – Walk cycle 24F loop (camera top-down)

## 1. Tóm tắt
- Nhân vật: robot nhỏ *(đề xuất: ~1 m, thân hộp, đầu tách rời, 2 chân, 2 tay)*.
- Clip: Walk, **loop**, 24 frame @ 24 fps = 1 s cho 2 bước (1 chu kỳ đủ L+R). Frame 24 = frame 0 (không key trùng).
- Camera game: top-down, nên **đọc chuyển động theo mặt phẳng ngang** (trượt trái/phải, xoay yaw), không dựa vào bob dọc.

## 2. Ý đồ diễn xuất
Robot nhỏ, lon ton, máy móc nhưng dễ thương: bước ngắn, nhanh, thân lắc ngang rõ, đầu hơi trễ so với thân.

## 3. Bảng phase (8 phase × 3F = 24F)
| Phase | Frame | Chuyện gì xảy ra | Bộ phận dẫn |
|---|---|---|---|
| Contact L | 0–2 | Chân trái chạm đất phía trước, chân phải ở sau | Hông, chân |
| Down L | 3–5 | Trọng lượng dồn lên chân trái, hông lệch trái | Hông, thân |
| Passing L | 6–8 | Chân phải vung qua chân trái | Chân phải, hông |
| Up L | 9–11 | Đẩy người lên, chân phải sắp chạm | Hông, chân |
| Contact R | 12–14 | Chân phải chạm đất phía trước (đối xứng F0) | Hông, chân |
| Down R | 15–17 | Dồn trọng lượng chân phải | Hông, thân |
| Passing R | 18–20 | Chân trái vung qua | Chân trái |
| Up R | 21–23 | Đẩy lên, chân trái sắp chạm, nối về F0 | Hông, chân |

## 4. Key pose
- **F0 Contact L**: bước dài nhất (~35–40% chiều cao, *đề xuất*); tay phải ra trước, tay trái ra sau; thân xoay yaw ~8° ngược hướng hông.
- **F6 Passing L**: chân thẳng dưới hông, hai chân chồng nhau trên hình chiếu top-down; thân ở vị trí giữa.
- **F12 Contact R**: đối xứng F0 (lật trái/phải, tay ngược lại).
- **F18 Passing R**: đối xứng F6.
- Từ trên xuống, silhouette đọc qua: vị trí 2 bàn chân (trước/sau), vai xoay yaw, tay vung, đầu lệch.

## 5. Timing & spacing
- Contact và Passing là key chính; Down/Up là breakdown.
- Chân: ease-out vào Contact (chạm nhanh, dứt khoát), ease-in/out ở Passing.
- Thân lắc ngang (X) ±3–4 cm, đỉnh ở Down; hông xoay yaw ±6–8°, đỉnh ở Contact.
- Bob dọc ±2 cm: thấp ở Down, cao ở Passing/Up (từ top-down gần như không thấy, nên giữ nhỏ).
- Không hold dài; robot máy móc có thể hold 1F ở Contact cho "cứng".

## 6. Overlap & follow-through
- Đầu trễ thân 2F (yaw ngược nhẹ ±3°).
- Ăng-ten / dây (nếu có) trễ 3–4F, vẩy ngang.
- Tay trễ vai 1–2F; cẳng tay gập thêm ~10° ở cuối vung.

## 7. Loop
- F24 = F0: cycle tự lặp, không key dư.
- Kiểm tiếp tuyến (tangent) F0/F23 của hông, chân, tay: cùng độ dốc, không giật.
- Root đứng yên tại chỗ (in place); tốc độ di chuyển game phải khớp bước dài × 2 / 1 s để chân không trượt.

## 8. Lưu ý rig / game
- Top-down: tránh phụ thuộc chiều cao; tăng biên độ ngang và xoay để đọc được.
- Chân to / thân hộp dễ xuyên nhau ở Passing: giữ khoảng cách 2 chân ≥ 2 cm.
- Giới hạn xoay: hông yaw ≤ 10°, vai ≤ 15°, đầu ≤ 8°.
- Root ở sàn, trục Z hướng đi *(đề xuất)*.

## 9. Checklist QA
- [ ] Silhouette top-down đọc được bước trái/phải.
- [ ] F24 = F0, loop mượt, không giật tiếp tuyến.
- [ ] Chân không trượt khi Contact (khớp tốc độ di chuyển).
- [ ] Tay không xoắn, vung ngược pha với chân.
- [ ] Hai chân không xuyên nhau ở Passing.
- [ ] Hông/thân lắc ngang trong ±4 cm, yaw ≤ 10°.
- [ ] Đầu và phụ kiện trễ đúng 2–4F, không rung.
- [ ] Nửa sau chu kỳ (F12) = lật đối xứng của F0.

## 10. Câu hỏi còn mở cho Owner
1. Camera top-down thẳng 90° hay nghiêng (3/4 nhìn xuống)?
2. Robot có tay không? Có ăng-ten / phụ kiện cần overlap không?
3. Tốc độ di chuyển trong game (m/s) để khớp độ dài bước?
4. Phong cách: cứng máy móc hay mềm dễ thương?
