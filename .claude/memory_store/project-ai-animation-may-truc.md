---
name: project-ai-animation-may-truc
description: "AI Animation: lễ tân chỉ chạy ở một máy trực, làm anim thì nhiều máy; chạy bằng Claude nền thay Paseo (chốt 2026-12-22)"
metadata:
  type: project
---

Hậu chốt 2026-12-22: AI Animation theo phương án **một máy trực** (lễ tân HorusChat chỉ chạy ở một máy), còn **làm anim chạy được trên nhiều máy**, mỗi máy một clip / nhân vật. Phiên chạy bằng Claude nền, không cần Paseo.

**Why:** mốc "đã đọc tin" nằm riêng từng máy, hai lễ tân sẽ trả lời trùng và mở trùng thẻ. Hậu muốn chạy trên máy Linux mà không phụ thuộc Paseo.

**How to apply:** bật / tắt bằng `tools/ai_animation.py on|off|status`, không tự `--take` khi Hậu chưa xác nhận máy cũ đã tắt. Bẫy: `claude --bg` báo "Workspace not trusted" thì Hậu phải tự chạy `claude` trong thư mục dự án một lần và bấm tin cậy. Thay phần Paseo trong [[project-ai-employee]].

Hậu bật / tắt bằng app `tools/ai_animation_app.py` (biểu tượng AI Animation trên desktop): công tắc cho Quản lý và từng Agent.

**Bẫy (2026-12-22, máy Linux `haunv-System-Product-Name`):** lễ tân bật từ một phiên T3 Code bị tắt theo khi T3 đóng phiên đó vì rảnh (cùng nhóm tiến trình systemd). Đã sửa: `claude_cmd.detached()` chạy mọi thứ trong nhóm riêng `app-ai_animation.slice`. Đừng bật tiến trình chạy lâu trực tiếp từ phiên chat. Khởi động lại máy vẫn phải bật lại.

**Đã kiểm:** tin HorusChat thật (nhận, trả lời, mở phiên làm), bật / tắt bằng app. Chưa kiểm: phiên làm điều khiển Frolvy.
