# Control, switch, ngón cái, Global, picker

## 1. Cỡ và chỗ của control

Mặc định: `FC.snug(api)` (plugin `tools/frolvy_plugins/fit_controls`; menu *Build Rig + Fit Controls*). Nó cắt mesh bằng mặt phẳng vòng, 16 hướng, giữ lớp ôm sát xương, cộng ~1,2% chiều cao. Control đã vẽ được đánh dấu `snug = 1`, `fitScale = 6`: Rebuild và lần `snug()` sau giữ nguyên, trừ `force=True`. Control chỉnh tay cũng đặt `fitScale = 6`.

`FC.fit` (cũ, đếm chẵn / lẻ trong / ngoài mesh) chỉ dùng cho switch / pole mà `snug` bỏ lại. Nó hỏng trên tấm hở (váy, khăn, mũ trùm: vòng 1–2 m) và mesh low-poly hở (đế giày, cổ áo).

**Kiểm sau mỗi lần vẽ (bắt buộc)**: liệt kê cỡ mọi `CTL_`, so R / L, y thấp nhất của control chân và Main ≥ 0. Lỗi đã gặp:

| Hiện tượng | Nguyên nhân | Sửa |
|---|---|---|
| Vòng ôm cả rìu / đệm vai (chibi rìu: cổ tay 1,46 m; "sửa lại scale ctrl đi, đang bị to quá") | Đạo cụ to dính vào mặt cắt | `frolvy_auto_rig/scripts/ctl_rings.py`: `apply(api, {tên: đường kính}, keep=…)` rồi `tidy` |
| Main, hộp IKAnkle chui xuống sàn, H phình (chibi súng trường) | Đầu nòng súng ở y = −36 bị tính vào thân | Chỉ đo mesh thân, cắt control chân lên sàn |
| Ngực 122 cm, cổ 5, vòng cổ chân ôm hai chân (chibi pháp sư) | Model đơn vị **cm** | `ctl_rings.apply`; bán kính fit nhân ×100 |
| Một bên to: Shoulder_R 0,84 so với L 0,15, HipSwinger lệch 33 cm (thú chibi: "rig chưa ổn") | `FC.fit` phóng một bên | `mirror_curve_shape`, `scale_curve_shape`, `set_curve_points(name, indices, flat_xyz)` |
| Vòng phóng ×6, chạy hai lần nhân dồn ("chưa gọn", 2026-11-02) | `FC.fit` trên mesh hở | Đo mặt cắt bằng đỉnh có skin trội của khớp đó |

Cỡ đã hợp ý (bán kính = mặt cắt + hở): tay chân 2–2,5 cm, ngón 0,8–1 cm, thân 3 cm, IK thân 5,5, Root 8. Vòng FK vuông góc với xương. IK chân / tay là hộp ôm giày / bàn tay. Vòng chìm trong quần / giày thì trượt **dọc xương** tới chỗ chi lộ ra. Scapula là vòng nhỏ áp vai, ngoài vùng đầu. Control đạo cụ đặt ngoài phần mesh phình; đao: vòng nhỏ trước bàn tay. Chỉ đổi điểm curve, không đổi pivot.

**Control trục giữa cùng cỡ, ở giữa, trừ Root** (người dùng 2026-11-04: "cho nằm giữa và cùng kích cỡ trừ root"): RootX, Spine1, Chest, IKMid, IKChest, Neck, Head, HipSwinger, cả Main dùng một bán kính chung = mặt cắt lớn nhất + ~1,2% chiều cao (Hero 0,36). Tâm x = 0, nằm phẳng, Neck / Head giữ độ cao. Hộp IK nửa cạnh = bán kính. Root_M to hơn, không đổi. Kiểm tâm bằng **khung bao**, không lấy trung bình CV (điểm đóng vòng đếm hai lần, lệch 3 cm). Trục pháp tuyến của vòng = trục có **độ trải** nhỏ nhất, không phải giá trị nhỏ nhất.

Lưu hình bằng `curve_points` ra JSON để dựng lại. Ẩn control khi soi mesh: `create_display_layer` + `set_layer_visible`.

## 2. Switch FK/IK

- Nằm dưới `<FK cuối>_follow` (`CTL_Wrist_L_follow`, `CTL_Ankle_L_follow`, `CTL_Chest_M_follow`) nên đi theo ở **cả IK lẫn FK**: `R.reparent_switches`. Gắn dưới control FK thì ở IK nó đứng yên ("khi di chuyển ik tay, switch control chưa đi theo").
- **Không** constraint switch vào DEF: DEF đọc `fkIk` của switch → vòng lặp.
- Hai bên bằng nhau và đối xứng ("shape control switch ở tay phải bé quá", "đặt vị trí giống tay trái để dễ nhìn hơn"): cỡ ~4% chiều cao (Hero 8 cm), rồi `R.match_switches(api)` ở tư thế gốc. Không để lọt trong đạo cụ.
- **Chân chỉ IK** (chibi pháp sư: "ctrl chân chỉ có ik thôi"): FK chân tự ẩn khi `fkIk = 1`; khoá `edit_attr(LegSwitch, "fkIk", default=1, keyable=False)`, bỏ nút FK chân + IK/FK khỏi picker.
- Người dùng nói control "không di chuyển được": kiểm `fkIk` trước khi nghĩ rig hỏng.
- **Kéo hộp IK chân mà chân đứng yên** (chibi pháp sư): `PIV_Heel_*_grp` bị dời ngược đúng bằng lần kéo. Đặt lại = gót − cổ chân (soi gương bên kia). Kiểm: hai bên đối xứng, kéo hộp IK thì `DEF_Ankle` trùng hộp. Chưa rõ cái gì dời nó.

## 3. Ngón cái

- Khi curl / handPose phải **xoay vào lòng bàn tay** (ngang qua lòng, về phía ngón út), không gập xuống hay lật lên mu. Kiểm ở handPose 1 / 2: đầu ngón cái nằm dưới đốt giữa ngón trỏ / giữa, lại gần MiddleFinger1.
- Rig Builder cũ chỉ quay trục Y → `R.thumb_into_palm(api)` (`after_rebuild` đã gọi). Bản mới tự lái trục Z (`wire_…_rz_fng`, không còn `_ry_fng`): xoá `fng_cy_*` treo nếu `check_rig` báo "answer goes nowhere".
- Dấu `fng_c_DEF_ThumbFinger*` khác nhau theo rig: thử ±, chọn dấu làm đầu ngón lại gần (chibi: L âm, R dương; chibi rìu lật cả hai, 13,7 → 11,3 cm). `api.graph_nodes()` mới thấy math node, `api.ls()` không.
- chibi súng trường (chưa có xác nhận bằng mắt của người dùng): cần cả rz (trái +, phải −) và ry = 1,5 × rz, g = 0,55.
- Sau Rebuild kiểm **vòng control ngón cái**: Rebuild giữ hình theo trục cũ, boss giáp nặng lệch 9–10 cm và to gấp đôi. Đặt lại vuông góc xương, tâm ~45% đốt, bán kính boss giáp nặng 5 / 4 / 3,3 cm.
- Rig không ngón: `fix_thumb_curl` thoát sớm, `after_rebuild` vẫn chạy.

## 4. Cờ trên joint fit (Rig Builder đọc khi Build / Rebuild)

`api.add_attr(<fit joint>, "<cờ>", v, 0, 10, "int", "", False)`: `global`, `twistJoints` (số joint twist của đoạn), `noMirror` (joint bên phải + con không nhân sang trái), `inbetween` (số joint chia đều), `rigModule`, `correctiveJoint`.

- **Global cho FK vai / hông**: `A.set_global(api, ("Shoulder",), 10)` rồi Build. Rig Builder tự dựng kênh `Global` 0–10, group `_global`, constraint và IK Orient; IK tay không bị ảnh hưởng, Rebuild giữ. Đo chibi rìu: Global 10 → xoay ngực 36°, vai 0°. Chỉ gốc chi có; **Chest và Head không ra gì**. Đầu dùng `space` có sẵn, mặc định World.
- Đừng tự dựng Global bằng constraint, IK phụ hay driven key: đã thử, đều sai. Bài học: trước khi kết luận app không làm được, tìm trong chính Frolvy (`find_api`, chuỗi trong file chạy) và xem cách người dùng làm ("vẫn thêm được global bằng add attribute mà?").
- **Twist** (chỉ khi người dùng yêu cầu): `twistJoints = 2` trên Shoulder + Elbow → `DEF_<j>_Twist_01/02`. Cổ tay xoay 60° → cẳng tay 20 / 40°. Không có núm twist trên control, API không chỉnh được góc.

## 5. Constraint và wire

- `api.constrain()`: từ 0.9.101 (2026-12-24) đúng như mô tả, node chọn **sau cùng** bị ràng buộc theo node chọn trước. Bản cũ hơn thì ngược lại (node chọn đầu bị ràng buộc). Thử một khớp rồi `R.check_rig_moves`: sai chiều thì rig đứng im.
- Ràng buộc đọc một node đã bị ràng buộc / joint DEF làm node đó đứng cứng, mà `check_rig()` vẫn rỗng: luôn thử chuyển động cả 4 chi. Đạo cụ: đặt group control làm **con trực tiếp của joint DEF**.
- **Dời control mà joint đi hướng khác** (chibi: "control đi 1 đằng vũ khí đi 1 đằng"): nhóm offset và cha của DEF khác trục. `after_rebuild` đã gọi `fix_translate_wires`. Kiểm: dời control 5 cm từng trục ở FK, `inv(ctl)·DEF` không đổi.
- Driven key và node toán **không lái được trọng số constraint** (`parentConstraintN.w0/w1`): không làm công tắc không gian kiểu đó. Prop theo một control trong tay + control đích world, nướng theo đích khi cần bay tự do.

## 6. Picker

- `add_picker_button(pk, label, x, y, w, h, nodes)`: **x, y là TÂM nút**. Tạo bằng `api.create_picker`, xuất `api.export_picker(pk, <đường dẫn .fvpicker>)`, mở bảng `show_panel("Tool Picker")`.
- Nhìn chính diện: bên phải nhân vật nằm **bên trái** trang. Định nghĩa bên phải rồi lật x = W − x − w (theo góc nút; đổi sang tâm khi gọi).
- Màu: phải đỏ, trái xanh dương, giữa vàng, giáp / vải / đạo cụ xanh lá, IK/FK tím, All xám. FK chữ nhật, IK tròn.
- **Bản đơn giản cho người làm anim** (boss giáp nặng 37 nút; Hero 57 nút, khung 420×640; "tạo picker dễ nhìn dễ sử dụng"):
  - Thân chỉ FK: Head, Neck, Chest, Spine, Hip (= RootX), Root, Main dưới đáy. Nút nhỏ 64×20, cùng cỡ, xếp dọc giữa hai tay; Root 84×20 ("cho nhỏ lại và nằm ở giữa 2 tay").
  - Tay: Clav, Sh, El, Wr + IK Hand tròn to + Pole + IK/FK + vũ khí.
  - Chân ưu tiên IK (IK Foot to, Knee = pole, Toes); FK nhỏ, nhạt ở cột ngoài.
  - Vải: vạt hông cạnh hông, vạt trước / sau ở cột giữa hai chân, khăn một bên ở góc trên.
  - Không nút ngón (dùng curl / handPose), không IK thân, HipSwinger, công tắc thân.
- Bản đầy đủ: thêm hai bảng bàn tay. Trang đơn giản là trang riêng, không đè bản đầy đủ.
- Đổi cỡ control 3D thì đổi luôn nút picker. Xoá nút thì sửa cả nút All (chứa mọi control).
- Kiểm: `select_picker_button` từng nút = `picker_button_nodes`; không nút nào đè nhau; liệt kê control không có nút.
