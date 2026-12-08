---
name: project-spinelive-paint-brush
description: Spine Live Fix Weight có Quét chọn + Paint brush (2026-12-01), Ctrl+Z từng nét, playblast đã bỏ khỏi máy
metadata:
  type: project
---

Fix Weight (meshbind.js) có 2 chế độ: **Quét chọn** (Q; kéo chuột trái trên khoảng trống quét khung, Shift thêm / Ctrl bớt) và **Paint brush** (B; bấm tên xương hoặc bấm thẳng xương trên hình, kéo cọ; Thêm / Bớt / Làm mượt; `[` `]` cỡ, ô Mạnh; ô «Chỉ điểm đã chọn» = mask như Maya). Ctrl+Z / Ctrl+Y trong Fix Weight có stack riêng (nét cọ, smooth, kéo thanh %); điểm weight luôn hiện đủ màu, hàng % xương giữ thứ tự cố định.

**Why:** người dùng 2026-12-01 muốn sơn weight kiểu Maya; Hoàn tác của trang không chạy khi `__weights` đang dirty; hàng xếp theo weight làm kéo thanh bị giật.
**How to apply:** sửa weight UI giữ thứ tự hàng cố định, đẩy undo riêng; test bằng Chrome headless + CDP trên bản sao trong work/test/spine/_trial_*, xoá cả backup / versions của bản sao sau khi thử. Người dùng nói "chỉ điểm đã chọn không có tác dụng" nhưng thử không tái hiện được: nếu còn báo, hỏi cách chọn điểm.

Playblast của Spine Live (từ main fa42476) đã **bỏ khỏi máy** 2026-12-01 theo yêu cầu người dùng, nhưng vẫn nằm trên main; rương 3 skin không còn skin default nên `poser()` trong bridge.js tự chọn skin đang xem. Liên quan [[project-ruong-anim]], [[project-spine-live-skins-pitfall]].
