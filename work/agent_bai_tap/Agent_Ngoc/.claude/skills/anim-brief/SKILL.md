---
name: anim-brief
description: Soạn bản brief / phân tích một clip anim (idle, walk, attack, hit...) cho animator trước khi block pose. Dùng khi Owner nhờ làm brief, phân tích, checklist cho một clip.
---

# Soạn brief anim

Kết quả là **một file markdown** `outputs/<YYYY-MM-DD>-<ten-ngan>/brief.md`. Hỏi gì ghi đó, thiếu thông tin thì đoán và đánh dấu *(đề xuất)*.

## Cấu trúc file
1. **Tóm tắt** (3 dòng): nhân vật, clip, loop hay một lần, độ dài (frame @ fps).
2. **Ý đồ diễn xuất**: cảm xúc / tính cách, một câu thể hiện được qua chuyển động.
3. **Bảng phase**: phase | frame | chuyện gì xảy ra | bộ phận dẫn (hông, thân, đầu, tay...).
4. **Key pose**: pose chính (đủ ý tưởng, cách đọc silhouette). Clip dài: theo mốc 10 / 25 / 50 / 75 / 90 %.
5. **Timing & spacing**: chỗ nhanh, chỗ chậm, chỗ giữ (hold), ease vào / ra.
6. **Overlap & follow-through**: tóc, đuôi, áo, vũ khí trễ sau thân bao nhiêu frame.
7. **Loop** (nếu loop): frame cuối = frame đầu, kiểm tiếp tuyến chỗ nối.
8. **Lưu ý rig / game**: góc camera game, giới hạn xoay, chỗ dễ xuyên mesh.
9. **Checklist QA** (5–8 dòng tích được): silhouette đọc rõ, không xoắn tay, chân không trượt, loop mượt...
10. **Câu hỏi còn mở** cho Owner.

## Cách viết
- Câu ngắn, từ nghề anim (pose, key, hold, arc, anticipation), không văn hoa.
- Số đo bằng frame / độ / cm kèm "tốt / cần sửa" khi là tiêu chí.
- Dài tối đa ~1,5 trang; animator đọc trong 3 phút.
- Kiểm lại trước khi báo: đủ 10 mục, tổng frame các phase khớp độ dài clip.
