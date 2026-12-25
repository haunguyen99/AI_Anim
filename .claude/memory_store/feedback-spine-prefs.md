---
name: feedback-spine-prefs
description: "Luật người dùng về Spine 2D và Spine Live (trỏ tới skill)"
metadata:
  type: feedback
---

Chi tiết ở skill `spine2d` (+ `references/`), `spinelive`, `exportspine`. Người dùng đã dặn:
- Góp ý anim chỉ sửa **anim đang mở** trên Spine Live; góp ý rig / weight sửa cho mọi anim (2026-11-05).
- Xem được quá trình làm: đẩy từng bước lên Spine Live (2026-10-28). Mở trong khung của app đang dùng, không ra Chrome (2026-11-05). Trong Paseo thì dùng trình duyệt của Paseo (2026-11-06).
- Ghi file xong không bảo họ tải lại trang (2026-11-20). Ô "Tự cập nhật" làm ở máy huongbtx **không có trong code hiện tại**: khung ẩn thì trang vẫn không tự nạp.
- Sau mỗi lệnh rig tự làm anim `rig_demo` cho họ xem (2026-11-19).
- File thử làm trên bản sao bằng `tools/spine/trial.py`, có kết quả là ghi sổ và xoá (2026-11-05).
- Setting xuất chốt 2026-12-07 (PMA bật, scale 0.5, một trang PNG): bảng ở `exportspine`. Máy không cài Spine: `tools/spine/export_spine.py` tự đóng gói theo đúng bảng này (2026-12-24).
- Không đổi key họ đã tự đặt (2026-12-01).

**Why:** người dùng cũng là animator Spine, nhận order từ GD, sửa tay song song với AI.
**How to apply:** đọc trước mọi việc Spine. Ca mẫu theo loại: `spine2d/references/cases.md`.
