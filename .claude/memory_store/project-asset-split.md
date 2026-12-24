---
name: project-asset-split
description: "Asset Split: web tách asset 2D (cổng 8782), trạng thái và phần chưa kiểm"
metadata:
  type: project
---

`tools/asset_split/` (cổng 8782, `/asset`), dữ liệu `work/asset_split/<doc>/`. Cách dùng, thiết kế, việc còn lại: `animation/knowledge/details/asset_split.md`.

- Phân vùng IoU ~0,85–0,87; vải trắng đè vải trắng phải dùng Tô chọn. Phần khuất lớn (tay, vai) vẫn phải tô vùng bù + ghi chú.
- Tạo ảnh bằng skill gpt-image thay Codex (Hậu yêu cầu 2026-12-23), Codex chỉ còn dự phòng. Chưa bấm Gen thật từ trang.
- Tách cả nhân vật để rig: skill `tachlayer` (Hậu duyệt kết quả và cho tạo skill 2026-12-23), không làm trên trang này.
- Tự kiểm: `ASSET_PORT=8792 ASSET_FAKE_CODEX=1`. Đừng `pkill -f asset_split/server` (tắt luôn server thật).

**Why:** tách asset từ ảnh gen cho Spine mà không mở Photoshop; mức chuẩn là PSD mẫu của hoạ sĩ. Liên quan [[reference-codex-img]].
