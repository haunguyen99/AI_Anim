---
name: project-studio
description: "AI Anim Studio + Home: cửa vào làm việc, cách sửa code, cầu nối lệnh, điều người dùng muốn ở Pose / Rig"
metadata:
  type: project
---

Studio (http://127.0.0.1:8780, `tools/studio`) gộp Mesh / Rig / Pose Lab; Home ở `/home`. Thiết kế: `docs/studio_design.md`. Lệnh: `tools/studio_cmd.py` (xem đầu file).

**Người dùng muốn:**
- Studio là "môi trường để AI làm việc", workspace chỉ là bố cục (2026-10-28).
- Pose: chọn thẳng chấm khớp, KHÔNG vẽ vòng control kiểu Maya (2026-10-27). Họ nói "thiếu CTL" thì hỏi thiếu gì.
- Khớp điều khiển, giới hạn khớp, collider, khối lượng đặt ở bước Rig, Pose chỉ đọc (2026-10-27).
- Rig theo file mẫu .ma: làm trong Studio, không mở Maya (2026-11-09).
- Việc nhỏ (xoá, đổi tên mesh) xong trong vài giây (2026-10-27): đọc đủ tên một lần, gom một lượt. Nỏ = crossbow, cung = bow.
- Tab Góp ý gọn, bấm vào góp ý là nhảy đúng frame (2026-10-29).

**Bẫy:**
- Auto key bật: chỉ MỘT tiến trình ghi, kiểm frame + version trước mỗi lần key, ghi xong đọc lại mọi frame (2026-10-30 sinh key thừa hai lần). Dặn người dùng không bấm trang lúc chạy.
- `snap` xong trả viewport `view 1 persp all az=30 el=15`, nếu không người dùng không xoay được.
- Nhiều trang Studio cùng mở: `clients` rồi dùng `--cid`. Thử nghiệm thì mở `?ns=studio_test_<x>`, xong xoá kho.
- Không sửa tay `pose_engine.js`, `rig_engine.js`: sửa nguồn / `pose_patches.py` rồi chạy `port_pose.py`, `port_rig.py`.
- Vật liệu thay thế trên SkinnedMesh (three r128) cần `skinning: true`.
- Rig Studio bỏ xương prop / tóc của team: clip cần các xương đó thì dùng `tools/rigpose.py` + `tools/poselab_model.py` (đỉnh tính bằng mét).
- Sửa `server.py` phải khởi động lại Home.

**How to apply:** giữ `stage` / `note` trong `work/clips.json` đúng (có chữ "chờ" khi đợi góp ý), Home đọc từ đó. Ghi chú vẽ: chạy nền `tools/notes_watch.py`, không hỏi vòng (tốn lượt AI); `/check_fb` là đường dự phòng.
