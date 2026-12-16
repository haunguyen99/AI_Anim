---
name: project-bucket-run-rig
description: Bucket Run - 3 xô chạy (xanh dương / tím / vàng) tách layer + rig Spine từ 1 ảnh phẳng, 2026-12-16; chưa có anim chạy
metadata:
  type: project
---

Anh đưa 1 ảnh phẳng 3 xô chạy, nhờ "tự tách layer rồi rig bằng spinelive". Đã làm cả 3 ở `work/bucket_run/spine/{Blue,Purple,Yellow}/` (xương + lưới weight + anim `rig_demo`), lõi dùng chung `_core/`. Chưa làm anim chạy (run cycle), chưa export.

**Why:** ảnh không có PSD nên phải tách bằng màu + đa giác; ảnh nhỏ (xô vàng ~190 px) nên mọi lỗi mép đều lộ.
**How to apply:** muốn làm anim chạy thì dùng 18-19 xương có sẵn (hip > body > grain/mặt/tay, hip > đùi > bàn chân, tóc 3 đốt ở Purple, tai nghe ở Blue). Bẫy mép / chồng mí / điểm lạc ghi ở cuối `.claude/skills/spine2d/SKILL.md`. Môi trường Linux dùng `~/venvs/anim/bin/python` (không dùng `.venv/Scripts/python.exe`). Xem [[reference-spine-live]].
