# Xuất FBX và Unity

Lỗi khi vào Unity và công cụ sửa (bind pose, súng rơi về gốc, mất gốc `root`, đơn vị): `export.md#frolvy-unity` và `#root-motion-mismatch` (skill animation). Ở đây chỉ giữ phần lệnh xuất và rig Generic.

## Lệnh xuất

- `export_scene` **luôn ghi cả scene** (rig, DEF, fit, group). Xoá node trước khi xuất không có tác dụng (node con thành "ma"). Lọc sau khi xuất: `tools/fbx/fbx_ascii_keep.py in.fbx out.fbx --root root [--no-meshes]`.
- `fbx_ascii_keep` cần FBX **ASCII**. Từ Frolvy 0.9.78, `export_scene(path, "fbx")` ra **nhị phân**: dùng `"fbx_ascii"`. Bản cũ hơn thì `"fbx"` đã là ASCII.
- Xuất trên **bản sao** scene: export nướng anim vào scene đang mở.
- Kiểm skin của `root` bằng `tools/fbx/fbx_root_skin.py check` trước khi giao.
- Unity Humanoid bỏ translate của xương tay / chân / cột sống (chỉ giữ hông); translate trên đạo cụ thì vẫn ra.
- Rig dựng lại trong cùng scene để lại joint ma trong FBX: tốt nhất build một lần, hoặc làm lại từ scene mới (`frolvy_traps.md` mục Rebuild).

## Unity Generic: rig Frolvy lái skeleton của team

Khi `.meta` là **Generic** (`animationType: 2`), clip chỉ chạy trên đúng skeleton cũ (tên, cây joint kể cả `*Part1_*`, `root`, đạo cụ, hướng trục). Đừng xuất joint DEF đổi tên. Cách làm của game công nhân:
1. Nhập FBX model có mesh + skin của team. Skeleton team giữ nguyên làm skeleton xuất, mesh giữ skin team.
2. Fit đặt đúng vị trí joint team (chỉ thêm joint cuối / pivot chân), Build Rig, `after_rebuild`.
3. Mỗi joint team `constrain('parent', True)` vào DEF tương ứng; joint phụ theo DEF cha; `root` theo `CTL_Main`; đạo cụ theo control riêng (group là con joint DEF cổ tay).
4. Kiểm: mọi joint team giữ offset với DEF khi kéo IK / FK cả hai bên.
5. Xuất: lưu scene anim → nếu có anim layer thì `frolvy_layers.bake_for_export` trên bản sao → bake joint team → `export_scene` → `fbx_ascii_keep` giữ cây `root` + mesh → nhập lại so tư thế (phải lệch 0).

**Model mới, chưa có skin, cùng thân với hero cũ** (2026-12-24; làm sẵn trong `tools/frolvy/hero_reuse.py`, trình tự ở `frolvy_auto_rig/SKILL.md` mục 0b): chép bảng khớp (tên, cha, ma trận thế giới) từ FBX hero cũ rồi `create_joint` + `set_transform` + `set_joint_orient` trong cảnh rig. Sau `set_joint_orient` kênh xoay còn dư (4,4° ở hông làm lệch ngón tay 6,8 cm): đặt lại `set_transform` và lặp tới khi rx/ry/rz = 0, đo lại (đạt 0,002 mm). Khớp giữa cẳng tay (`ElbowPart1`) = `twistJoints = 1` trên Elbow, trùng vị trí.

## Chép pose Studio → Frolvy (chibi kunai idle 2026-11-03)

- Key Studio: `pose[j] = [qx,qy,qz,qw, tx,ty,tz]` local (three.js, mét). Rig Studio bind mọi khớp góc 0 nên quaternion local = xoay quanh trục thế giới.
- Control FK của Frolvy: Euler theo **Rz·Ry·Rx**. Nhóm offset có thể bị xoay: đo khung A từng control (xoay 90° từng trục) rồi `L = Aᵀ Q A`.
- Trình tự: mọi switch FK, autoSnap 0 → đặt xoay → hạ Root tới khi bàn chân thấp nhất chạm đất → chân autoSnap 1 rồi fkIk 1 (snap đúng 0 mm). Cột sống không có autoSnap, sang IK lệch đầu 14 cm → để FK.
- Kiểm bằng ma trận xoay DEF so với Studio (đạt ≤ 0,13°), không so hướng xương.
- Model có thể bị lật trái / phải giữa hai app (chibi kunai): đổi tên L↔R, quaternion (x, −y, −z, w), dời x → −x.
