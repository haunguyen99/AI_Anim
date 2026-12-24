---
name: reference-codex-img
description: "Tạo ảnh key pose bằng Codex (gói ChatGPT): tools/codex_img.py, không chạy song song"
metadata:
  type: reference
---

- `tools/codex_img.py "prompt" --out x.png [--ref char.png] [-n 3]`, ~80–120 giây mỗi ảnh. Trên Windows dùng `codex.exe` đi kèm app Codex; máy haunv (Linux) dùng `/usr/lib/chatgpt/resources/codex` của app ChatGPT, tool tự tìm, đã đăng nhập (2026-12-23).
- **Không chạy song song**: nhiều lệnh cùng làm mới đăng nhập thì tất cả bị 401 (2026-10-28).
- Có `--ref` thì giữ được tạo hình nhân vật. Hay sai cơ cấu vũ khí (dây nỏ, mũi tên): ghi chú từng chỗ lệch.
- Ảnh chỉ để đọc ý và dáng, không đo góc. Quy trình chuỗi ảnh + concept gốc bắt buộc: `gdd_stage0.md`.
- **Pose vung kiếm hay bị chặn vì "violence"** (2026-12-23): Codex từ chối cả 2 lần thử trong một lượt (181 giây), gpt-image qua proxy chặn 3/4 lần dù chữ đã trung tính. Không sửa chữ mò để lách; báo người dùng và chọn cách khác.
