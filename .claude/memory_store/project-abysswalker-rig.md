---
name: project-abysswalker-rig
description: "Hero Abysswalker (Endless-kicker) rig = bản sao rig Windy, đổi mesh + skin lại; 2026-12-16"
metadata:
  node_type: memory
  type: project
  originSessionId: 81dca701-07fb-4be3-b3da-42bb9bc786f8
  modified: 2026-12-16T04:13:07.450Z
---

Anh (ngocvb) 2026-12-16: "rig file Abysswalker giống Windy", tên + cấu trúc xương y chang Hero_Windy.fbx, không thêm/đặt tên xương mới. MC_Abysswalker.fbx chỉ có 2 mesh (body, Abysswalker_Sword), không xương.

Làm: thân Abysswalker (shell 0, 656 đỉnh) trùng đúng thân Windy → dùng nguyên rig Windy (`tvc_source/.../Hero_Windy/Frolvy/Hero_Windy_rig.fv`, xương team gắn parentConstraint vào DEF_) copy thành `Ngoc/EndlessKicker/Hero_Abysswalker/Rig/Hero_Abysswalker_rig.fv`, nhập mesh mới, bind vào 57 xương team, chép weight shell 0 theo vị trí từ body3, shell còn lại skin theo luật (chi tiết `work/endless_kicker/abysswalker_rig/README.md`). Kiếm đặt vào tay phải, ăn 100% joint112 (như cây gậy Windy); điều khiển giữ tên Windy (CTL_Staff...). FBX nháp ở `Hero_Abysswalker/Fbx/` chưa BindPose (fbx_add_bindpose không chạy được vì xương có xoay).

**Why:** hai hero dùng chung khung xương để dùng chung anim / quy trình.
**How to apply:** hero mới cùng khuôn thân Windy: so shell thân bằng toạ độ trước, nếu trùng thì tái dùng rig Windy thay vì dựng lại; vertex id Frolvy KHÔNG theo thứ tự (`Mesh.G` là bảng ánh xạ), ghép theo vị trí. Xem [[project-endless-kicker]].

**2026-12-16 sửa tiếp:** anh bỏ chuỗi Cape chéo của Windy → bé dựng lại `joint124–129` R/L thành 2 tà THẲNG (x ±24, z −18, y 114,5→8; DEF + CTL group + team đều khớp, chain ngắn ×0,77); cape mesh skin: giữa = clo1–4, hai tà = joint124–129. Kiếm: cán ở joint112, lưỡi chúc thẳng xuống (anh nói "vuông góc xuống", không phải nằm ngang).
Bẫy Frolvy: (1) rest tịnh tiến của DEF nằm ở node `wire_DEF_<j>_tx/ty/tz` param 1, set_transform lên DEF bị wire ghi đè; (2) bind pose của joint dùng CHUNG giữa các mesh: dời joint xong phải `unbind_skin` MỌI mesh rồi bind lại cùng lúc, unbind mỗi một mesh thì mesh kia giữ bind cũ → rest offset 94 cm; (3) Rebuild đầy đủ trong scene rig cũ làm vỡ IK chân / tay → chỉ đồng bộ (sync_rest + sync_control_pivots) khi chỉ dời vài joint FK; (4) script AI chỉ ghi được /tmp và ~/.frolvy.

**2026-12-16 chốt cape:** anh chỉ bỏ 2 chuỗi tà thẳng (joint124–129 R/L) và giữ chuỗi `clo1–4_M` (đặt lệch phải x −12→−24), mirror sang trái = dùng lại `joint124–127_L` (DEF_Cape1–5_L, CTL_Cape1–4_L) đặt đúng đối xứng clo (đầu chuỗi DEF_Cape5_L = đầu cuối). Xương còn 49 (bỏ joint124–129_R, joint128/129_L). Skin cape: nửa phải = clo, nửa trái = joint124–127_L, pha ở |x|<5. Xoá joint/DEF/CTL: xoá grp rồi ĐỪNG quên CTL_x ma, constraint mồ côi xoá được bằng api.delete_node.

**2026-12-16 chỉnh Chest + Scapula (anh khoanh X trên ảnh):** Chest hạ 107,65→104,0 (y), Scapula ±4,6→±9,3 (x, dời dọc đúng đường cũ tới Shoulder để giữ trục). Không Rebuild: (1) dời fit bằng set_transform theo ma trận cha, trả con (Neck, Clo1, Shoulder) về toạ độ thế giới cũ; (2) `R.sync_rest` + `R.sync_control_pivots`; (3) IK thân: hạ `CTL_IKChest_M_grp.ty` cùng lượng (curve spline tự theo, IKMid tự theo ràng buộc); (4) joint không có fit (DEF_Cape1_L) chỉnh tay wire rest; (5) vẽ lại vòng control bị lệch pivot (Chest, Scapula); (6) lưu weight → unbind tất cả mesh → bind → nạp weight.

**2026-12-16 tà áo trước (dây vải ngực shell 10):** dựng tay một chuỗi FK mới `tabard1–4_M` (team) / `DEF_Tabard1–5_M` / `CTL_Tabard1–4_M`, 4 xương + đầu cuối, dưới Chest (y 121→70). Không có trong fit: Rebuild sẽ xoá (cape L cũng vậy). Cách dựng tay: create_joint dưới cha → rename → set_transform(loc) → set_joint_orient (nó bù kênh xoay!) → set_transform(loc, rot 0) NGAY trước khi tạo con; frame như clo (x dọc xương xuống, z = +X thế giới, y = z×x; Euler R=Rz·Ry·Rx); control = create_circle(r,'x') + create_group + parent, grp transform = (loc, orient Euler); wire = node `add` nối ctl.ch → DEF.ch (param1 = rest); team joint đặt cùng pose rồi `select([DEF, team]); constrain('parent',True)`. **Bẫy rename:** tên đã từng dùng rồi xoá (hoặc dính connection bị undo) bị khoá — rename trả False; dùng gốc tên mới (Tabard) và undo hết dư.

**2026-12-16 kiểm base FBX (3 lỗi tìm ra khi xuất):** (1) joint đã xoá trong scene (joint124–129_R, joint128/129_L) VẪN bị Frolvy ghi vào FBX (xương ma) → `fbx_ascii_keep.py --drop <tên>` (thêm hôm nay, lặp nhiều lần); (2) Frolvy bỏ vật liệu khi nhập → FBX xuất không có Material/LayerElementMaterial → `tools/fbx_add_materials.py exported original out --scale 100 --skip-check <mesh đã dời>` (tam giác xuất = n−2 mỗi mặt gốc, đúng thứ tự; kiểm tâm tam giác); (3) không có BindPose, mà `fbx_add_bindpose.py` chỉ chạy xương không xoay → `tools/fbx_add_bindpose_rot.py` (ma trận thế giới T·Rpre·Rlcl; khớp TransformLink cluster 0,0001). Chuỗi: export_scene fbx_ascii → keep --root root --drop… → add_materials → add_bindpose_rot. Bản nháp: Hero_Abysswalker/Fbx/Hero_Abysswalker_nhap.fbx (53 xương, chưa thử trong Unity). So Windy: tên/cha-con/trục xoay trùng 100% với xương còn lại; khác = ý anh (Chest, Scapula, clo, tà trái = joint124–127_L, bỏ 8 xương, thêm tabard1–4).
