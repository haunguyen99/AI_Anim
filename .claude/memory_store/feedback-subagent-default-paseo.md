---
name: feedback-subagent-default-paseo
description: "Mở subagent" mặc định = phiên con Paseo anh gõ trực tiếp được (skill agent-free), không dùng Agent chạy nền
metadata:
  type: feedback
---

Khi anh ra lệnh "mở / tạo subagent" (không nói rõ loại), mặc định mở phiên con mà anh **trao đổi trực tiếp được** (phiên Paseo, skill `agent-free` / `paseo_cmd.py`), không dùng công cụ Agent chạy nền.

**Why:** user 2026-12-07: muốn gõ thẳng với phiên con để sửa hướng; Agent nền chỉ báo cáo ngược về phiên chính, anh không nói chuyện trực tiếp được.

**How to apply:** dùng agent-free (Paseo). Chỉ dùng Agent nền / agent-mini khi anh nói rõ "chạy nền", "báo khi xong". Vẫn theo [[feedback-create-session-dont-start]]: tạo xong thì chờ lệnh, không cho chạy việc ngay.
