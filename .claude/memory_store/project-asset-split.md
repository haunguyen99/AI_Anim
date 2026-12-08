---
name: project-asset-split
description: Asset Split — công cụ web kiểu Photoshop tách asset 2D (vùng khoanh N, phân vùng xem trước, Tô chọn F, bù phần khuất qua Codex, xuất PSD), dựng 2026-11-21, phân vùng đa nhãn 2026-11-25
metadata:
  type: project
---

tools/asset_split/ (server :8782, `/asset`, start.sh/.bat), dữ liệu work/asset_split/<doc>/. Workspace kiểu Photoshop: khoanh vùng (N), ① Phân vùng xem trước, 🖍 Tô chọn (F) ép chỗ chia sai, ② Tách + bù phần khuất từng phần (GPT qua Codex), kiểm anim, xuất PSD.

**Why:** tách asset từ ảnh gen (cho Spine 2D) nhanh, không phải mở Photoshop; mức chuẩn = PSD mẫu char4.psd của họa sĩ.
**How to apply:** chi tiết knowledge/details/asset_split.md + asset_split_plan(_v2).md. Phần khuất lớn (tay, vai) vẫn BẮT BUỘC tô ▨ Vùng bù + ghi chú ✎; tự động chỉ đủ cho phần khuất nhỏ. Phân vùng đạt IoU ≈ 0,85–0,87 trên mô phỏng (chưa 0,9): chỗ vải trắng đè vải trắng phải dùng Tô chọn. Còn lại: mắt/ngươi/mí, ghép nhiều phần một lượt gen, phóng 2×, pivot Spine. Gen dùng Codex CLI (hạn mức ảnh gói ChatGPT; lượt vai phải 2026-11-25 treo 420 s). Chạy selftest: server ASSET_PORT=8792 ASSET_FAKE_CODEX=1 + chrome headless; ĐỪNG `pkill -f asset_split/server` vì giết luôn server thật. Xem [[reference-codex-img]], [[reference-spine-live]].

**2026-11-25 chiều:** thêm MobileSAM ONNX (tách vật, onnxruntime) + chế độ bù "Vẽ cả vật" (mặc định, CHƯA kiểm GPT thật vì Codex hết hạn mức ảnh) — PSD mẫu = mỗi layer là vật hoàn chỉnh, không phải bù dải quanh chỗ chồng. Khi hạn mức reset: chạy thử object_prepare/object_finish trên vaiphai/tayphai/ongnghiem, so với magenta; chi tiết asset_split.md mục MobileSAM.
