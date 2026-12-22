---
name: reference-codex-img
description: "Tạo ảnh key pose bằng Codex (gói ChatGPT): tools/codex_img.py, không chạy song song"
metadata:
  type: reference
---

- `tools/codex_img.py "prompt" --out x.png [--ref char.png] [-n 3]`, ~80–120 giây mỗi ảnh. Trên Windows dùng `codex.exe` đi kèm app Codex; máy haunv chưa có Codex.
- **Không chạy song song**: nhiều lệnh cùng làm mới đăng nhập thì tất cả bị 401 (2026-10-28).
- Có `--ref` thì giữ được tạo hình nhân vật. Hay sai cơ cấu vũ khí (dây nỏ, mũi tên): ghi chú từng chỗ lệch.
- Ảnh chỉ để đọc ý và dáng, không đo góc. Quy trình chuỗi ảnh + concept gốc bắt buộc: `gdd_stage0.md`.
