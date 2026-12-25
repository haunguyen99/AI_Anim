---
name: reference-frolvy
description: "Frolvy: kết nối trên từng máy, chạy song song, cách gửi báo lỗi"
metadata:
  type: reference
---

App rig + anim giống Maya, làm việc qua MCP `frolvy` (cổng 9877; bản thứ hai tự lấy cổng kế). Luật và bẫy: skill `frolvy_rig` (`references/frolvy_traps.md`), sửa anim: `user_blocking.md`.

| Máy | Cách nối |
|---|---|
| haunv, Linux | `/opt/frolvy` (gói deb), MCP `frolvy` = `/opt/frolvy/Frolvy-mcp` (đăng ký local 2026-12-22). Mở file: `tools/frolvy/frolvy_open.sh <file.fv>`; chạy code: `tools/frolvy/frolvy_call.py <cổng> <file.py>` |
| Linux khác | AppImage trong `~/Applications` hoặc `~/.local/share/frolvy`; cùng hai lệnh trên |
| Windows | `C:\Program Files\Frolvy`; `tools/frolvy/frolvy_port.py <cổng> <script>` (có `scene`, `keys`, `clear`, `reset`) |

- Một cửa sổ = một scene = một cổng. Đọc cổng ở tiêu đề `[MCP 98xx]` (`wmctrl -l | grep -iE 'frolvy|fovy'`), không đoán: 9877 thường là của người dùng hoặc phiên khác.
- Mở đầu mọi việc bằng xem scene: người dùng hay mở lại / đổi file giữa hai lượt.
- Cầu nối cắt lệnh ở ~180 giây, code vẫn chạy tiếp trong app.
- Sau khi Frolvy cập nhật phải nối lại MCP.

**Báo lỗi cho Frolvy** (2026-10-31, rút gọn 2026-11-04 "ghi feedback đơn giản hơn"): mỗi lỗi ba dòng Bug / Cách thấy / Mong muốn, một dòng trong `work/frolvy_feedback.md`. Hỏi trước khi gửi (Help → Send Feedback… hoặc hello@frolvy.com, tiếng Anh). Gửi bằng lệnh được: `api.send_feedback('bug'|'idea'|'other', nội dung, False)`, trả về rỗng = đã gửi (đã dùng 2026-12-23, bản 0.9.99); chạy từ cửa sổ riêng, không nêu tên dự án.
