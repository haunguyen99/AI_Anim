---
name: frolvy-0-9-95-whats-new
description: "Frolvy Linux nâng lên 0.9.95 Beta (16/12/2026): tính năng mới 0.9.79–0.9.95, lỗi nào đã sửa so với work/frolvy_feedback.md, cách lấy changelog"
metadata:
  type: reference
---

Frolvy.AppImage trên máy Linux cập nhật 2026-12-16 08:05 lên **0.9.95 Beta** (kiến thức cũ ghi 0.9.78 ngày 20/11). Danh sách đầy đủ (tiếng Anh) lưu ở `work/frolvy_whats_new_0.9.95.txt`; trong app: Help > What's New.

**Cách lấy changelog khi app không có file riêng:** giải nén AppImage (`--appimage-extract` vào thư mục trống), đọc chuỗi trong `usr/bin/Frolvy` từ cụm "Added since you last looked" (tiêu đề theo phiên bản nằm trước các mô tả, mới nhất ở cuối). Đừng chạy `Frolvy.AppImage --version` (mở app, treo).

**Sửa lỗi đã báo (khớp frolvy_feedback.md):** #8 layer additive: 0.9.95 Add Layer mặc định additive, kéo gizmo trên layer additive không nhân đôi pose, **xoá layer không còn crash** (chưa tự thử lại, cần thử trên bản sao). Các #1–#7 không thấy trong changelog (save_scene ghi đè, open_scene hộp thoại, go_to_bind_pose, texture lật, MCP tự nhảy cổng, FBX bake vào scene, channel chết): coi là chưa sửa tới khi thử.

**Hữu ích cho việc đang làm:** Release/Attach Constraint (0.9.91) và Space Switch mọi rig (0.9.92) — hướng thay cho bake đàn Lyre khi parentConstraint bật lại; Paste Keys/Pose/Pose Library khớp theo tên giữa hai namespace (0.9.91); FK/IK snap giữa hai key không giật (0.9.89); Smooth Loop Seam trong menu Animation; Freeze Transformation mọi node (0.9.92–93); Auto Key bật khi mở app; AI app chạy code/file không hỏi (Preferences > AI Agents > Always allow code and files).

Liên quan: [[frolvy-additive-layer-jerky-delete-crash]], [[frolvy-loop-seam-smooth]], [[project-rpg2-lyre-attack]].
