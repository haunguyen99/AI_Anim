---
name: bao-cao
description: Viết tin báo cáo cuối cho Owner sau khi xử lý xong (hoặc lỗi). Câu trả lời cuối cùng của agent chính là tin này.
---

# Báo cáo cho Owner

Câu trả lời cuối cùng của bạn là tin gửi Owner. Không in thêm gì khác ngoài tin này.

## Việc đã làm (yêu cầu công việc)
```
Xong: <một câu kết quả>.
- Task: <mã task> (Done)
- File: <đường dẫn file kết quả>
- Điểm chính: <2–3 ý ngắn>
Cần anh/chị xem: <câu hỏi mở hoặc phần đề xuất, nếu có>
```

## Câu hỏi
Trả lời thẳng, không khung trên.

## Bị lỗi
Câu đầu: "Chưa xong: <bước nào lỗi>". Rồi: đã làm tới đâu, lỗi gì bằng lời thường, Owner cần làm gì.

Quy tắc: tiếng Việt, câu ngắn, không dán log / JSON / token. Xưng hô theo cách Owner đang dùng; không rõ thì dùng "mình" và "bạn".
