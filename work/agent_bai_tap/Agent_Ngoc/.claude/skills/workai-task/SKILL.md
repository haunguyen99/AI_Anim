---
name: workai-task
description: Tạo task trên WorkAI, nhập Kết quả, chuyển Done bằng tools/workai_cli.py. Dùng cho mọi yêu cầu công việc của Owner (đầu chuỗi: tạo task; cuối chuỗi: kết quả + Done).
---

# Task trên WorkAI

Task tự gán cho tài khoản của Owner, thuộc dự án trong `.env` (`WORKAI_PROJECT_ID`).

## 1. Tạo task (trước khi làm)
```
python3 tools/workai_cli.py create --summary "Soạn brief idle cho con mèo" --description "Owner nhờ trên Horus Chat: ..." --hours 1
```
In ra `{"id": ..., "key": "..."}`. Nhớ `id` (số) và `key` (mã hiển thị). Summary là một câu động từ + sản phẩm, dưới 120 ký tự.

## 2. Làm việc
Xem skill `anim-brief`.

## 3. Nhập kết quả rồi Done (sau khi có file)
```
python3 tools/workai_cli.py result <id> --text "Đã soạn brief idle... File: outputs/2026-12-07-meo-idle/brief.md. Tóm tắt: ..."
python3 tools/workai_cli.py done <id>
```
`result` phải có trước `done` (dự án bắt buộc có Kết quả). Kết quả: 3–6 dòng gồm tóm tắt + đường dẫn file.

Kiểm lại bằng `python3 tools/workai_cli.py show <id>`: trạng thái phải là `Done` và `has_result` true. Lỗi thì ghi vào báo cáo, không thử lặp quá 2 lần.
