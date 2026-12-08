---
name: feedback-create-session-dont-start
description: Khi user bảo "tạo subagent / phiên con để làm việc X" thì chỉ tạo phiên và chờ lệnh; không cho phiên chạy việc ngay (user 2026-12-03)
metadata:
  type: feedback
---

User: "tạo subagent để làm việc chứ t chưa kêu m tiến hành làm". Bé đã tạo phiên Paseo cho hammer_right với initialPrompt bảo làm luôn, phiên chạy được ~1 phút (tải ref, đọc Frolvy) trước khi user chặn.

**Why:** user muốn tự quyết lúc nào phiên bắt đầu (vào Paseo gõ lệnh), và có thể còn muốn sửa brief trước.
**How to apply:** tạo phiên + brief như thường, nhưng `initialPrompt` chỉ là "đọc brief, KHÔNG làm gì, chờ lệnh của anh ấy trong phiên này". Báo phiên đã tạo và đang chờ. Liên quan [[reference-paseo-subagent]], [[feedback-xung-ho-em-anh]].
