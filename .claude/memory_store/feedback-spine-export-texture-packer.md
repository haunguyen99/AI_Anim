---
name: feedback-spine-export-texture-packer
description: Setting Texture Packer người dùng chốt cho mọi lần xuất Spine (2026-12-07): scale 0.5, PMA bật, xoay + alias, pad 2, 2048 vuông luỹ thừa 2, .atlas.txt
metadata:
  type: feedback
---

Xuất Spine (JSON + atlas + PNG) lần sau theo Texture Packer Settings người dùng gửi 2026-12-07 (ảnh chụp):
- Regions: Strip whitespace X+Y bật, Rotation bật, Alias bật, Ignore blank images tắt, Alpha threshold 3.
- Pages: min 16x16, max 2048x2048, Power of two + Square bật, Divisible by 4 tắt.
- Region padding: X=2, Y=2, Edge padding bật, Duplicate padding tắt.
- Runtime: Filter Linear/Linear, Wrap ClampToEdge x2, Format RGBA8888.
- Output: PNG, Rectangles, **Premultiply alpha BẬT**, Bleed tắt, **Scale 0.5** (một mức, suffix trống, resample Bicubic).
- Options: atlas extension `.atlas.txt`, Limit memory bật; Flatten paths / Legacy / Debug / Auto scale / Fast / Pretty print tắt.

**Why:** người dùng muốn bản giao đúng setting của họ, không dùng mặc định hay bản tôi tự đóng gói (2026-12-07 tôi tự pack scale 1.0, không PMA, không xoay).
**How to apply:** Linux có Spine editor ở `~/Applications/Spine/Spine.sh -u 4.2.43` (import JSON -> .spine -> export, xem [[project-ruong-anim]]). Ghi các giá trị trên vào export_settings / pack settings khi chạy `tools/spine/export_spine.py` hoặc đóng gói tay; PMA bật mâu thuẫn ghi chú 2026-10-26 ("PMA bị lỗi trong game") nhưng setting mới của người dùng thắng. Import Spine báo lỗi "Multiple attachments have the same name" nếu default skin và skin có tên cùng attachment: để default chỉ chứa phần dùng chung.

**Cập nhật 2026-12-07:** scale 0.5 chỉ là mặc định, người dùng muốn chỉnh được mỗi lần xuất (hỏi / nhận `--scale`). Mục tiêu: bản giao chỉ **1 trang atlas.png**. Nếu tổng diện tích ảnh × scale² vượt ~85% của 2048² thì **giảm scale** (không bao giờ nâng Max width/height, giữ 2048; người dùng chốt 2026-12-07), rồi kiểm số PNG trong export (phải đúng 1).

Rương Blueprint_Chest: giữ nguyên bản export hiện tại, không xuất lại.
