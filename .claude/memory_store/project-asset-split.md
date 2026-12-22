---
name: project-asset-split
description: "Asset Split: web tách asset 2D (cổng 8782), trạng thái và phần chưa kiểm"
metadata:
  type: project
---

`tools/asset_split/` (cổng 8782, `/asset`), dữ liệu `work/asset_split/<doc>/`. Cách dùng, thiết kế, việc còn lại: `animation/knowledge/details/asset_split.md`.

- Phân vùng IoU ~0,85–0,87; vải trắng đè vải trắng phải dùng Tô chọn. Phần khuất lớn (tay, vai) vẫn phải tô vùng bù + ghi chú.
- **Chưa kiểm với GPT thật:** chế độ "Vẽ cả vật" (mặc định, 2026-11-25), vì Codex hết hạn mức ảnh. Có hạn mức thì thử trên vai phải, tay phải, ống nghiệm.
- Tự kiểm: `ASSET_PORT=8792 ASSET_FAKE_CODEX=1`. Đừng `pkill -f asset_split/server` (tắt luôn server thật).

**Why:** tách asset từ ảnh gen cho Spine mà không mở Photoshop; mức chuẩn là PSD mẫu của hoạ sĩ. Liên quan [[reference-codex-img]].
