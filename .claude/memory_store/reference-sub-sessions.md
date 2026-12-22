---
name: reference-sub-sessions
description: "Tạo phiên con: mặc định là phiên người dùng gõ trực tiếp được, tạo xong thì chờ lệnh; chọn công cụ theo app"
metadata:
  type: reference
---

- "Mở / tạo subagent" = phiên người dùng **gõ trực tiếp được** (ngocvb 2026-12-07), không phải agent chạy nền. Chạy nền chỉ khi họ nói "chạy nền", "báo khi xong".
- **Tạo xong thì chờ**, không cho phiên tự làm (2026-12-03 "t chưa kêu m tiến hành làm"): lời đầu chỉ là "đọc brief, chờ lệnh".

| Cần | Dùng |
|---|---|
| Việc dài, trao đổi trực tiếp | `/agent-free` (Paseo, `tools/paseo_cmd.py`) |
| Việc ngắn, trả kết quả về phiên chính | `/agent-mini` |
| VS Code / terminal | skill `subsession` (`claude --bg`) |
| AI Animation trực chat | Claude nền, không cần Paseo (Hậu 2026-12-22): [[project-ai-animation-may-truc]] |

- Luật quan trọng ghi ngay trong brief đầu: phiên con nghe lời người dùng hơn tin nhắn thêm. Mỗi phiên một việc. Brief chỉ ghi điều đã kiểm.
- Phiên đứng im: thường đang chờ bấm "cho phép" (`paseo inspect <id>`).
- Paseo qua llmpro chỉ nhận `claude-opus`, `claude-sonnet`, `claude-haiku` (thêm `[1m]` cho ngữ cảnh dài); mã khác báo 401. Mã thoát 255 vẫn là đã tạo.
- Paseo AppImage 0.16.x trên Linux: lối tắt không được có `--gtk-version=3` (bấm biểu tượng không lên). Không tắt Paseo khi phiên đang chạy trong đó.
Hướng dẫn: `docs/paseo_phien_con.md`.
