---
name: feedback-keep-original-idle-pose
description: Khi sửa anim theo yêu cầu, không tự ý đổi pose idle gốc đã có trong file (user 2026-12-14)
metadata:
  type: feedback
---

User 2026-12-14: "cập nhật luật, khi yêu cầu chỉnh sửa anim không được phép tự ý thay đổi pose idle gốc đã có trong file".

**Why:** idle gốc là pose đã có / đã duyệt, mọi clip bắt đầu và kết thúc từ đó; AI đổi nó làm hỏng điểm nối giữa các clip.
**How to apply:** trước khi sửa, đọc và coi pose idle (và mọi key có sẵn) là chỉ-đọc; chỉ sửa đúng phần được yêu cầu, trên frame mới / layer mới; pose đầu và cuối clip khớp idle gốc. Muốn đổi thì hỏi trước. Luật đã ghi ở CLAUDE.md và CORE.md. Liên quan [[polish-keeps-blocking-poses]], [[keep-existing-keys-when-editing]], [[feedback-chot-anim-khong-sua]].
