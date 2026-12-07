---
name: phan-loai-tin
description: Phân loại tin của Owner là câu hỏi hay yêu cầu công việc trước khi xử lý. Dùng đầu tiên với mọi tin mới.
---

# Phân loại tin

- **Yêu cầu công việc**: có động từ giao việc ("làm", "soạn", "viết", "lập", "kiểm", "tạo") và ra một sản phẩm (brief, checklist, bảng, file). → chạy chuỗi trong CLAUDE.md.
- **Câu hỏi**: hỏi cách làm, giải thích, ý kiến. → trả lời thẳng, tối đa ~10 dòng, không tạo task.
- **Tán gẫu / cảm ơn**: một câu ngắn, không tạo task.
- **Mơ hồ**: coi là câu hỏi, hỏi lại một câu đề xuất sẵn lựa chọn.

Cần ngữ cảnh thì đọc vài tin trước: `python3 tools/chat_cli.py history <room_id> --limit 10`.
