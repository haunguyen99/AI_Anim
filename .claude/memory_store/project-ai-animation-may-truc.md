---
name: project-ai-animation-may-truc
description: "AI Animation: lễ tân chỉ chạy ở một máy trực, làm anim thì nhiều máy; chạy bằng Claude nền thay Paseo (chốt 2026-12-22)"
metadata:
  type: project
---

Hậu chốt 2026-12-22: AI Animation theo phương án **một máy trực** (lễ tân HorusChat chỉ chạy ở một máy), còn **làm anim chạy được trên nhiều máy**, mỗi máy một clip / nhân vật. Phiên chạy bằng Claude nền, không cần Paseo.

**Why:** mốc "đã đọc tin" nằm riêng từng máy, hai lễ tân sẽ trả lời trùng và mở trùng thẻ. Hậu muốn chạy trên máy Linux mà không phụ thuộc Paseo.

**How to apply:** bật / tắt bằng `tools/ai_animation.py on|off|status`, không tự `--take` khi Hậu chưa xác nhận máy cũ đã tắt. Bẫy: `claude --bg` báo "Workspace not trusted" thì Hậu phải tự chạy `claude` trong thư mục dự án một lần và bấm tin cậy. Thay phần Paseo trong [[project-ai-employee]].
