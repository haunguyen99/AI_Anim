# Đặt joint: quy tắc và số đo

Bảng fit và các bước nạp: `../SKILL.md` mục 2. File này giữ quy tắc giải phẫu và bẫy khi sửa fit.

## Đặt joint cho nhân vật thú / chibi

Rút từ thú chibi (cao 1 m), người dùng chỉnh tay 2026-11-19. người dùng dời 18/33 joint hơn 2 cm (trung bình 2,5, lớn nhất 8,4 cm) sau khi Claude đặt bằng tâm mặt cắt.
**Joint = điểm xoay giải phẫu, không phải tâm hình khối.** Số đo tâm mặt cắt chỉ để tham khảo, kể cả khi nó báo "lệch ≤ 1,5 cm".

| Vùng | Đặt ở đâu | người dùng chốt | Claude đặt sai |
|---|---|---|---|
| Cổ chân | Chỗ chân gặp bàn chân, thấp, trên gót; **không** ở chỗ thắt mặt cắt | y 0,065; đùi / ống chân 12,2 / 11,5 cm | y 0,115; 10,7 / 7,7 cm |
| Gót | Dưới cổ chân, z gần z cổ chân | | lùi sau 4,3 cm, ra ngoài 2,6 cm |
| Hướng bàn chân | Đường gót → mút ngón nhìn từ trên, xoè ra ngoài | Heel→ToesEnd 39° | 5–9° (PCA / tâm đáy) |
| Hông | Gần đường giữa hơn tâm bbox đùi; lấy tâm đùi trung bình hai bên ở độ cao hông | x ±0,068 | x ±0,093 |
| Cột sống | Chia đều | Root 0,316, Spine1 0,409, Chest 0,500, Neck 0,614 | 0,31 / 0,385 / 0,50; Neck thấp 2,9 cm |
| Scapula, Shoulder | Scapula gần đường giữa, Shoulder trong thân, không ở mép tay mọc ra | x ±0,016 và ±0,091 | 0,05 và 0,115 |
| Khuỷu, cổ tay, đầu bàn tay | Theo tâm cánh tay | đúng (khuỷu ≈ 55% từ vai tới cổ tay; cổ tay ở chỗ thắt trước bàn tay) | |
| Tai | Gốc ở chân tai sát đỉnh đầu, vào trong; 2–3 đốt sau theo sống tai | x ±0,11–0,114 | 0,157–0,165 |
| Hàm | Bản lề giữa đầu ngang miệng; JawEnd ở mút môi dưới / cằm trước | Jaw y 0,70 z 0,11; JawEnd y 0,686 z 0,265 | JawEnd ở đáy cằm 0,615 / 0,225 |
| Đỉnh đầu | Đỉnh sọ, không tính chỏm lông / tai | 0,926 | 0,965 |
| Đuôi | Theo tâm đuôi, **thêm đốt ở chỗ cuộn**; điểm cuối nằm trong mesh | thêm 1 đốt, hạ Tail5 / Tail6 3,4 / 8,3 cm | cắt ngang chỗ cuộn |

- Hướng bàn chân: không dùng PCA / tâm đáy (bàn chân là cục tròn có 3 múi). Nhìn ảnh từ trên, lấy đường tới mút các múi. FootSideInner / Outer vuông góc trục đó.
- Mesh bất đối xứng: tai đặt từng bên (side centre, không mirror).
- **Hướng (orient)**: chuỗi đuôi, tai, hàm có X dọc xương về con, Y gần hướng lên. **Thân / cổ / đầu giữ trục thế giới**: aim X dọc xương làm Frolvy build sai (control to, joint bàn chân lệch cả chục cm). Tay / chân do Rig Builder tự aim.
- `api.orient_joint` không đủ (chỉ bù kênh xoay, trục thế giới không đổi). Ghi orient tương đối + translate theo khung cha vào `.fvfit`, nạp xong đưa kênh xoay về 0.
- **Quy trình**: đặt theo hình mesh từng vùng → chụp trước + bên + trên, joint chồng mesh, gửi duyệt **từng bước** trước khi build. Người dùng chỉnh trong scene thì đọc lại vị trí thế giới, giữ nguyên, chỉ aim lại chuỗi rồi dựng lại.
- Trước khi tin bảng joint cũ, so với chính mesh đang rig: mesh Tripo của người dùng lùi 3 cm so với bản retopo (z thân 0,13 so với 0,16) nên cả bảng lệch 2–3 cm.
- FBX nạp mới có thể xoay 90° quanh Y (tay dọc z): xoay đỉnh `x' = z, z' = −x` bằng `set_vertex_positions` trước khi bind.

Trục control FK của rig này (joint dọc xương): Hip / Knee gập quanh z; khuỷu quanh y; vai nâng / hạ quanh z; cột sống, cổ, đầu x = cúi, y = xoay, z = nghiêng; hàm x+ = mở. Bên phải ngược dấu bên trái.

## Nhân vật hình người

- **Gối đặt ở tâm vòng lưới gối**, không theo tỉ lệ đùi / ống chân. Pháp sư 2026-11-03 ("khớp đầu gối đang bị lệch với curve mesh"): Knee 0,29 thấp hơn vòng gối 6,5 cm; đặt 0,355 thì độ gãy ở 90° giảm 141° → 64°. Gối gãy gắt thì kiểm joint trước, skin sau.
- Knee nhô **trước** đường hông–cổ chân vài mm, nếu không IK gập ngược.
- Hip theo tâm cột đùi. Hip x −0,09 trong khi gối / cổ chân −0,11..−0,115 làm gối IK lệch vào trong; đặt −0,11.
- **Rig Builder hướng joint về con ĐẦU TIÊN** (chibi 2026-11-05): ThumbFinger1 đứng trước MiddleFinger1 làm `DEF_Wrist` lệch ~50°. `api.parent` lại không đổi thứ tự: phải tạo lại chuỗi ngón cái (create_joint dưới Wrist, chép orient / translate / nhãn, xoá chuỗi cũ) rồi Rebuild. Kiểm: X của `DEF_Wrist_R` ≈ (−1, 0, 0).
- Tay găng (ngón giữa + ngón cái, chibi trượng): Middle1–3 + Thumb1–3 là đủ, Rig Builder dựng được.

## Chuỗi một bên / không đối xứng

- **"1 chuỗi" là một chuỗi tổng, không phải mỗi bên một** (chibi áo choàng 2026-11-05: "đã bảo là 1 thôi sao vẫn để 2"): đặt x = 0, `set_joint_label(n, "centre", "prop")` → `DEF_Cape*_M`.
- Vải hai bên khác nhau (chibi rìu 2026-11-12: "cần cả bên trái nữa và hãy tắt mirror của xương vải"): mỗi dải một chuỗi tên riêng (`FurR1..`, `FurL1..`), side `centre` hoặc cờ `noMirror`. Đường tâm dải: chiếu đỉnh shell lên trục chính (SVD), lấy tâm từng lát; joint đầu ở nút thắt.

## Bẫy khi sửa fit

- **Sửa trực tiếp trên joint, đừng xoá rồi nạp lại**: chọn `FitSkeleton` rồi `delete_selection()` chỉ xoá vòng, joint còn nguyên, nạp lại thành hai bộ chồng. `load_fit_skeleton` bị từ chối khi scene đã có fit.
- Bỏ phần tử giữa danh sách `.fvfit` làm lệch chỉ số `parent` của các joint sau.
- Thêm đốt: `rename` + `insert_joint(cha)` (tìm tên mới bằng ls trước / sau) + đặt translate, rồi `save_fit_skeleton`.
- `remove_joint` giữ translate **cục bộ** của con (cả cây nhảy) và xoá nhãn joint cha: đặt lại translate con theo vị trí cũ, đặt lại nhãn. Đổi fit có Pelvis sang Root ở hông: dời Root về chỗ Pelvis, xoá Pelvis, lưu weight trước rồi map `DEF_Pelvis_M` → `DEF_Root_M`.
- `api.move(joint, x, y, z)` là translate **cục bộ so với cha**, không phải thế giới.
- `set_joint_orient` tự bù kênh xoay để trục thế giới không đổi: phải đưa kênh xoay về 0.
