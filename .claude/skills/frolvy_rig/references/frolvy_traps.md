# Bẫy của Frolvy

Phiên bản ghi kèm là bản **gặp** bẫy; bản mới có thể đã sửa, thử nhanh trước khi né. Máy haunv: `dpkg -l frolvy` (0.9.99 ngày 2026-12-22). Tiêu đề cửa sổ có bản ghi "Fovy" (0.9.78).

## Đã sửa ở bản sau 0.9.79 (Rigbuilder `a9e3177`, 2026-11-21)

Bản cũ hơn vẫn phải né:
- **`delete_selection()` ở component mode** xoá nhầm mặt của mesh khác vì chỉ số mặt / đỉnh là chung cả scene (2026-10-31: Body mất nửa dưới, Ctrl+Z không lấy lại). Bản mới: `select_components(kind, idx, add, object="Body")` nhận chỉ số riêng của mesh. Ở mọi bản: trước `delete_selection` đặt `set_component_mode("object")` và kiểm `api.selection()`. Khôi phục: nạp lại FBX gốc, bind, chép weight theo vị trí.
- **Layer additive cộng đôi** (0.9.36): `set_key` lưu tổng thay vì phần cộng thêm và key mọi kênh. Bản mới lưu đúng phần cộng thêm. Bản cũ còn cộng đôi ở `flatten_layers`, `bake_keys`, `export_scene` (ghi chú bản sửa chỉ nói "flatten giữ nguyên", chưa đo lại): vẫn dùng `frolvy_layers.bake_for_export` trên bản sao.
- **Layer additive làm hỏng `space` của `CTL_IKWrist_*`** (hero song đao 2026-11-05: `space` 2 → 3, tay nhảy 22 cm). Cách né: `delete_key(node + ".space", f)` mọi frame trên layer, đọc lại `space` hai tay.

## Layer (chưa có ghi nhận đã sửa)

- Layer additive ghép xoay chứ không cộng từng kênh Euler: thay đổi lớn ở vai lệch sang kênh khác 8–13°. Cách né: `user_blocking.md#sửa-anim-trên-frolvy` (skill animation).
- `delete_layer` trên layer có key làm Frolvy sập (2026-11-30). `merge_layer_down` từ chối layer additive.
- `set_active_layer` nhận **số** (0 = Base).

## Key và frame

- **Trước khi ghi key: timeline có đang phát không?** API không có lệnh dừng. Gọi `current_frame()` ở hai lần `execute_code` liên tiếp; khác nhau thì nhờ người dùng dừng. chibi pháp sư v4: 318 kênh có key ở mọi frame lẻ.
- **Ghi cả clip trong MỘT `execute_code`** (app bị khoá lúc chạy). Mỗi `set_attr` khi Auto key bật sinh key ở frame đang đứng. Xong thì đếm key ngoài các frame định key (phải 0).
- **Frame 0 ghi sai**: `set_key` đầu tiên lên kênh xoay ở F0 ghi 0 (IdleShop 2026-11-13). Key xong cả clip thì đặt lại giá trị F0 rồi `set_key` **ngay**, không gọi `set_frame(0)` giữa chừng (nó đọc lại đường cong, F0 lệch cả người, Attack v7 2026-11-14). Kiểm cả F0 và frame cuối.
- `set_transform(c, t, r, s)` trên rig tham chiếu rồi `set_key()`: rx / ry / rz bị key = 0 (chibi trượng). Đặt xoay bằng `set_attr` từng kênh.
- **Xoá hết key của một kênh làm kênh "chết"** (xoay không ăn, key sau ghi 0): key 0 mọi frame trước rồi ghi giá trị.
- Giá trị thử trên control đã có key không bị curve ghi đè khi `set_frame` qua lại: thử xong `undo` ngay.
- **Góc Euler tích luỹ** (chibi pháp sư Showcase v13: 7560°): `api.transform` trả góc đã rút gọn nên key chèn thêm làm khớp quay vòng. Đưa cả đường cong về gọn (trừ cùng một bội 360) và quy key mới về cùng nhánh với key trước.
- **Idle tay duỗi ~93% tầm với**: cổ tay dời 2,4 cm dọc cánh tay → khuỷu xoay ~15°. Muốn "dời nhiều, xoay ít": trong khung ngực, thành phần dọc cánh tay × 0,1, tiếp tuyến × 1,4–2,5, xoay `Weapon` / `IKWrist.ry` còn 0,3–0,4 quanh trung bình.
- **`set_attr` xoay ghi sang góc tương đương** (0.9.99, 2026-12-23): đang ở |ry| > 90 mà đặt `ry = v` thì ghi 180 − v; đặt 0 có thể thành 360, và giá trị dư còn giữ khi `open_scene` file khác. Bộ giới hạn đọc giá trị thô nên bị kẹt. Đọc lại sau mỗi lần đặt, sai thì đặt 180 − v, dư vòng thì lùi từng 120°; trước khi lưu file rig thì mở Frolvy mới và kiểm control = 0.
- **Cửa sổ Frolvy mở từ lệnh của Claude tắt khi hết lượt** (Linux, 2 lần 2026-12-23): mở bằng `systemd-run --user --unit=<tên> --setenv=DISPLAY=$DISPLAY --setenv=XAUTHORITY=$XAUTHORITY frolvy <file>`.

- **0.9.99 (2026-12-22), key bằng script:** `set_curve_keys(path, [])` làm kênh về 0 và không nhận `set_attr` nữa, kể cả scale (nhân vật co về 0) → để lại 1 key. Đặt tay ở frame khác 0 bằng script, xương ghi ra lệch tới 130° theo góc xoay của thân → đọc pose từng frame, dựng hết ở F0, trả lại curve gốc, ghi, rồi **đọc lại hướng xương từng key** (lệch > 5° là hỏng).
- `joint_info()['world']` là vị trí bind; vị trí thật: `world_matrix(joint)[12:15]`.
- Cửa sổ sập thì lệnh tới cổng đó chạy sang cửa sổ khác: kiểm tên file cạnh `[MCP cổng]` trước **mỗi** lệnh.

- **Đổi ma trận sang Euler đúng lúc trục giữa = ±90°** (2026-12-24, bàn chân trụ khi nhân vật xoay một vòng): rx / rz sai, mũi chân lệch 19 cm ở đúng một key dù mọi key khác lệch < 1 mm. `cos(ry) < 1e-3` thì đặt rz = 0, `rx = atan2(−r12, r11)`. Ghi key xong luôn `set_frame` từng key và so vị trí mọi khớp với pose gốc.

## IK/FK và switch

- `autoSnap` chép pose bên kia khi đổi `fkIk`. **Thứ tự trả lại luôn là: autoSnap tắt → fkIk → control → autoSnap.** Sai thứ tự làm mất pose IK, pole lệch 7,6–24 cm (Hero, chibi kunai). `keep_pose`, `deform_test`, `check_rig_moves` đã sửa. Sau mọi lần tự kiểm vẫn in control khác 0, và đừng coi pole lệch do autoSnap là "pose của người dùng".
- Rig không có switch (pháp sư chibi 2026-11-03): chi chạy bằng IK handle (`api.ik_handles()`), xoay FK không ăn, `set_ik_blend(h, 0)` không đủ → `set_ik_enabled(h, False)` + `set_frame`, xong bật lại.
- Tính lại translate gốc của DEF (`R.sync_rest`) chỉ ở FK, mọi control = 0; tính lúc chân IK thì gối lệch 7–8 mm.
- **Đừng gọi `api.go_to_bind_pose()`**: đẩy joint cuối (HeadEnd, Heel, ToesEnd, FootSide) lệch cả mét. Lỡ gọi thì `R.sync_rest(api)`.
- **IK tay không xoay bắp tay theo pole** (0.9.99, 2026-12-23, hero người que): pole dưới / trên / ngoài thì khuỷu gập lệch bản lề, đo tới 82° sai trục, cổ tay phải gánh xoắn 134°. Cách né: dựng tay bằng FK, khuỷu chỉ nhận `ry`; dò hướng khuỷu với điều kiện vai xoắn ≤ ~65°, cổ tay gập ≤ 25° và xoắn ≤ 45°. Đo cả ba khớp: hết xoắn ở cổ tay thường là dồn sang vai (từng 156°).
- **Chen liên kết / giới hạn mà không Rebuild** (2026-12-23): mỗi kênh `DEF_x.r?` đọc node `wire_DEF_x_r?`; `api.connect(wire, 0, node)` để chen `add` (góc liên kết) + `clamp` (hằng 0 = sàn, 1 = trần). Tỉ lệ đã đo ổn: cổ 40 / đầu 60; Spine1 / Chest chia đôi; bả vai tối đa ~14°, phải trừ lại ở khớp vai để hướng tay không đổi. Khuỷu, gối: `lock_channels` hai trục không phải bản lề.
- **Rig lưng IK: xoay RootX 40° mà hông chỉ xoay 20°** do node `wire_spine_twist_hip_M` trừ ngược; đặt hệ số về 0 là hông theo đủ (2026-12-23).

## Rebuild

- Rebuild **không cập nhật nhóm IK** khi Root / Ankle / Knee đã dời. FK đúng nhưng IK lệch: chibi kunai thân +7,6 cm, bàn chân +7,8 cm; chibi pháp sư cổ chân 6,7 cm. Sửa tay `PIV_Heel_*_grp` = gót − cổ chân, `CTL_IKChest_M_grp` / `CTL_IKMid_M_grp` = Chest / Spine1 − Root. Nhanh hơn: mở lại bản trước Build đầu, sửa fit, Build mới. Luôn đọc cả phần `current` (IK) của `def_vs_fit_both`; lệch 2 mm ở gối IK thì để nguyên.
- **Không bao giờ xoá `wire_DEF_Root_M_*`** (của Rig Builder).
- Chuỗi đạo cụ một bên: control đốt sau không nằm trong `_grp` đốt đầu, xoá đốt đầu vẫn sót và `add_translate_wires` báo `IndexError` → truyền tiền tố chuỗi. `one_side=()` từng xoá toàn bộ bên trái, đã chặn trong code; bị rồi thì `api.rebuild_rig()`.
- **Gỡ rig để sửa mesh rồi build lại trong cùng scene là hỏng** (pháp sư): IK handle và constraint `*_follow` nằm lại, không xoá được, Build sau không tạo IK. Cách chắc: `save_fit_skeleton` + weight theo thứ tự đỉnh → `export_scene` → `new_scene()` → `import_file` (tên thành `Model::body`, đổi lại; thứ tự đỉnh giữ, id toàn cục đổi) → `load_fit_skeleton` → build → chép weight. Unbind ghi transform của object vào đỉnh.

## Undo, scene, file

- **Nhập FBX sau khi rig đã build làm mọi skin về 0** (0.9.101, 2026-12-24, hero nữ váy xoè có 2 model + gậy): `bind_skin` báo True nhưng `mesh_data(o, True)` ra toàn 0, kể cả bind một mảnh vào một khớp. Nhập đủ mọi mesh (các bản model, vũ khí) **trước** Build. Gậy dài làm phình control: lấy hình control từ bản build chỉ có thân rồi ghi lại bằng `set_curve_points`.
- **Undo lẫn thao tác của người dùng.** Ưu tiên sửa tiến; sau undo luôn kiểm lại trạng thái. Người dùng Ctrl+Z có thể khôi phục thứ vừa xoá.
- `open_scene` / `new_scene` trả **False** khi scene có thay đổi chưa lưu; `import_file` ngay sau đó sẽ nhập **chồng** vào rig. Luôn `assert`. Chỉ khi thay đổi là của mình: lưu ra file tạm rồi mở file sạch.
- `save_scene(path)` trả False khi đường dẫn đã có file, hoặc khi người dùng đã "Save As" sang file khác giữa chừng. Lưu tên mới, đọc giá trị trả về.
- Script trong Frolvy chỉ ghi được vào vài thư mục: Windows `Documents\Frolvy` và `%TEMP%` (0.9.36), Linux `/tmp` và `~/.frolvy`. Chép sang thư mục team bằng lệnh ngoài Frolvy. App Claude trên Windows (MSIX): file ghi vào `AppData\Local` có thể bị chuyển chỗ, Frolvy không thấy.
- Cổng không có cửa sổ thì cầu nối có thể âm thầm nối sang cửa sổ khác: kiểm scene trước khi sửa.
- Biến Python dùng chung giữa các lần `execute_code`: đừng tái dùng tên như `region`, `base` cho kiểu khác.

## API dễ hiểu nhầm

- `api.parent(n)` một đối số là **gỡ cha**. Hỏi cha bằng `api.joint_info()` hoặc `R.parent(api, n)`.
- `api.constraints()` trả mọi constraint của scene; `rename` constraint trả False. Tìm constraint của mình bằng tập trước / sau khi tạo. `delete_node` có thể trả False.
- `api.mesh_data(o)` là mesh gốc, `api.mesh_data(o, True)` là mesh đã biến dạng. `vertex_weights` dùng id đỉnh **toàn cục** (`R.Mesh(...).G`), không phải chỉ số trong mesh.
- `world_matrix` là 16 số theo cột: vị trí ở [12:15].
- Chỉ xoá node do mình tạo và nhớ tên: `Hero_Rig_V2:camera1` là camera của người dùng, đã bị xoá nhầm.
- OBJ không nhập được; Frolvy không có lệnh tạo mặt (tạo mesh bằng FBX ASCII rồi `import_file`).

## Nhìn và chụp

- Không có lệnh frame vùng chọn: `create_camera` + `set_transform` + `look_through`, xong `look_through("persp")` và xoá camera **do mình tạo**. Camera xoay Y −90 có lúc ra khung trống; dùng +90 từ phía +X.
- Viewport quá nhỏ: đóng bớt panel, hoặc xuất `mesh_data(mesh, True)` ra JSON rồi render ngoài.
- Frolvy **lật V của texture**: PNG / TGA phải lật dọc mới đúng trong Frolvy; Unity dùng ảnh gốc.
- `save_scene` đè lên file `/tmp` lần chạy trước đã lưu có thể trả về False và không ghi gì (0.9.101, gặp 2026-12-25, chưa rõ nguyên nhân): lưu tên mới có giờ, đọc giá trị trả về, mở lại kiểm.
- **Cập nhật gói Frolvy khi cửa sổ khác đang mở làm cửa sổ đó sập** (2026-12-25, 0.9.101 lên 1.0.4): lệnh báo "cửa sổ không còn". Lưu file sau mỗi bước ghi key; mở lại bằng `systemd-run` ở cổng riêng (`--setenv=DCC_MCP_PORT=<cổng>`), mở rig, đo lại control ở dáng gốc rồi mới ghi tiếp.

## Surface Grips và dấu mặt cho đầu trơn (2026-12-25, Frolvy 1.0.4, chibi đầu tròn)
- `auto_generate_surface_grips` trỏ vào **joint** thay vì control khi joint skin được lái qua joint DEF (vải, đốt ngón, joint Part). Cách sửa: chia mặt mesh theo weight lớn nhất rồi `assign_surface_grip` vào `CTL_*`; kiểm `list_surface_grips()` không còn tên nào thiếu `CTL_`.
- Surface Grips theo reference: bản 1.0.4 không mang sang scene anim (đếm được 0), **từ 1.0.5 có** (đếm đủ 40, tên kèm namespace). Vùng chỉ lưu tên control FK; app tự đổi sang control IK theo `fkIk` lúc bấm (theo ghi chú phát hành, chưa kiểm bằng chuột). Vùng gán tay và vùng tự tạo lưu giống nhau.
- Đầu trơn không mắt mũi, "khó phân biệt đâu là mặt": gắn dấu mặt (hai mắt, đường giữa, đường ngang mắt) dưới control đầu trong file rig. Dùng **mesh**, không dùng curve: animator ẩn Curves là curve mất theo. Dựng từ `create_primitive('sphere')` uốn theo mặt cầu, vật liệu unlit, layer hiển thị đặt `reference` để không bấm trúng.
- Dấu bằng mesh **đi vào FBX kể cả khi ẩn layer** (đã đo): xoá các `GUIDE_*` trên bản sao trước khi xuất giao.
