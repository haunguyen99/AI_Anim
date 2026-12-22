---
name: feedback-anim-review-style
description: "Người dùng duyệt anim thế nào: mắt trước số, giữ key và pose của họ, từng góc một; chi tiết ở CORE.md"
metadata:
  type: feedback
---

Luật đầy đủ ở `.claude/skills/animation/knowledge/CORE.md`. Những điều người dùng nhắc nhiều nhất:
- **Không đụng pose đã duyệt, key họ tự đặt, anim đã "chốt"** (2026-10-30, 2026-11-06, luật chốt 2026-12-07). Muốn đổi thì hỏi → `review_process.md#keep-user-keys`.
- **Mắt trước, số sau** (2026-10-19 "Đừng quá phụ thuộc vào silhouette"): đặt REF cạnh ANIM ở mọi góc, gọi tên lỗi rồi mới sửa. Không nói "khớp" từ ảnh chồng → `#eye-vs-iou`.
- Ảnh gửi đi: REF một bên, ANIM một bên, không trộn (2026-10-22). Duyệt từng góc camera một, xong mới sang góc khác.
- Tay bị bẻ / xoắn là lỗi bị chê nhiều nhất → `arms_hands.md#no-overbend`, `#ik-flip`, `#pole-spec`. Sửa gây xoắn thì tự dò và sửa luôn (2026-11-11).
- Kiểm giải phẫu ở MỌI frame, không chỉ ở key (2026-10-22) → `qa_anatomy.md`.
- Mô tả chi tiết từng pha, chờ duyệt rồi mới dựng, kể cả khi không có ref (2026-10-20).
- **Không tạo anim layer** khi chưa hỏi (2026-11-10). Playblast và xuất FBX khi có lệnh hoặc khi nói "chốt" (2026-11-05, 2026-11-13).
- Idle: thân + đầu yên, chỉ diễn phần được yêu cầu; luôn polish trước khi xuất (2026-11-02).
- Hỏi camera game trước khi xét độ đọc: từng giả định góc ngang trong khi game nhìn từ trên xuống (2026-10-25).
- Ngã vật lý phải lỏng, không như "bức tượng đá đổ"; key cuối chỉ là hướng (2026-10-26) → `physics.md`.

**Why:** đây là các lần bị trả bài tốn nhiều vòng nhất.
**How to apply:** đọc lại trước khi gửi bất kỳ bản nào.
