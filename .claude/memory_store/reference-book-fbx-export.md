---
name: reference-book-fbx-export
description: "RPG2 Hero_Book — xuất FBX anim chỉ-joint từ Frolvy trên Linux (anim_hero_book_stun.fbx 2026-12-07): giữ root CÓ namespace, bỏ tiền tố, kiểm bằng ma trận thế giới; bẫy nhiều cửa sổ Frolvy cùng một file"
metadata:
  node_type: memory
  type: reference
  originSessionId: d9327968-d13d-49aa-ab85-92d581a02efd
  modified: 2026-12-07T11:53:30.547Z
---

FBX anim-only của Hero_Book nằm ở `/home/ngocvb/Desktop/DataHDD/Ngoc/RPG2/Book/Fbx/` (đã có `anim_hero_book_dead.fbx`, `_hit.fbx`, `_stun.fbx` 2026-12-07). Mẫu chuẩn = file Hit/Dead: ASCII FBX 7.4, 111 Model (`root` + cây joint Root_M… + Book_Root/Pages/Ribbon, 2 node tên `VK_Book`: 1 LimbNode tĩnh + 1 Null), 1 AnimStack `take1`, 0 mesh/Deformer, 30 fps, thời lượng = số frame × 1/30.

**Quy trình (làm tay, ~3 phút; đã kiểm):**
1. Chép `.fv` ra thư mục tạm mới, mở bản sao: `~/.local/share/frolvy/Frolvy.AppImage --no-sandbox <copy.fv>` (`tools/frolvy_open.sh` trỏ AppImage sai trên máy này). Cổng mới xem `list_instances`.
2. `api.set_frame(0); api.export_scene(raw,'fbx_ascii',False,0,<frame cuối>,30)` (raw ~50 MB, kể cả khi scene chỉ 429 node).
3. `python3 -I tools/fbx_ascii_keep.py raw keep --root Hero_Rig_V3_Anim:root --no-meshes` → đúng 111 model. **Không dùng `--root root`**: scene còn một skeleton `root` KHÔNG namespace (64 joint, tàn dư blend Hammer) sẽ bị giữ thay cho rig thật (thiếu vũ khí + sách).
4. `sed 's/Hero_Rig_V3_Anim://g'` → tên joint sạch như Hit/Dead; so danh sách Model + GlobalSettings + Definitions với Hit: giống.
5. Kiểm giá trị: ghép Lcl TRS từ FBX (kể cả Lcl tĩnh của node không có curve, ghép THEO ID vì 2 node cùng tên VK_Book) → so với `api.world_matrix` tại ~12 frame: lệch 0,000 cm / 0,14° là đạt. Layer (layer1 chứa anim sách) và IK chân đều đã nằm trong FBX, không cần bake.

**Bẫy:** người dùng lưu đè file / mở nhiều cửa sổ Frolvy cùng một đường dẫn (cổng 9880–9883 liên tục đổi); trước khi sửa phải `list_instances` + xem mtime file, và nhớ cửa sổ "đang mở" của họ có thể đã đổi nội dung (lần này em sửa chân trên cửa sổ cũ 0–60 rồi mất khi nó đóng). Không chạy vòng `set_frame` dài trên cửa sổ đang làm việc của họ. Chỉ xuất FBX khi họ nói ([[feedback-export-only-on-approval]]); FBX anim = chỉ xương ([[feedback-fbx-base-vs-anim]]). Bài học Hit: [[project-rpg2-book-hit]].
