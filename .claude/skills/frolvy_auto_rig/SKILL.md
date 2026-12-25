---
name: frolvy_auto_rig
description: Cả quy trình rig một nhân vật game mới trong Frolvy từ model trần tới rig chạy được, theo đúng cách đã làm với hero song đao (2026-11-04) - đo model theo từng mảnh rời, đặt joint fit từ số đo, giữ joint người dùng sửa rồi đặt lại joint con, thêm chuỗi joint cho váy / vạt áo / khăn / áo choàng, Build Rig kiểu game, dọn bản nhân đối xứng, vẽ control ôm sát mesh (snug), kiểm rig. Dùng khi người dùng nói "rig con <nhân vật>", "làm rig nhân vật mới", "rig từ đầu", "đặt lại joint các xương còn lại", "thêm joint váy / khăn", "build rig" cho một nhân vật mới trong Frolvy. Luật chi tiết (skin, switch, picker, bẫy Frolvy) ở skill frolvy_rig.
---

# Rig nhân vật mới trong Frolvy (trình tự)

**Đọc `frolvy_rig/SKILL.md` trước**: cách kết nối, đoạn nạp `A` / `R` / `FC`, luật rig game đã chốt. Skill này là **trình tự + công cụ** cho một nhân vật mới; luật skin, control, picker, bẫy nằm ở `frolvy_rig/references/`.

Mỗi bước dừng ở **cổng duyệt**: báo số đo bằng chữ, người dùng xem trực tiếp trong Frolvy. Chỉ chụp màn hình khi được yêu cầu. Riêng nhân vật thú / chibi: gửi ảnh joint chồng mesh (trước, bên, trên) để duyệt vị trí joint.
Người dùng sửa joint thì ý họ thắng, kể cả khi lệch số đo; thấy rủi ro thì nói một dòng.
Tin gửi người dùng / người order (người dùng 2026-11-18): câu đầu là kết quả, mỗi ý một dòng ngắn gạch đầu dòng, không dồn một đoạn dài.

| Đọc khi | File |
|---|---|
| Lưới chưa đạt, retopo + bake bằng Blender | `references/retopo_blender.md` |
| Muốn xem số thật của một nhân vật đã làm | `references/cases.md` |
| Mẫu bảng fit | `references/make_fit_template.py` |
| Hàm và tham số | docstring `scripts/auto_rig.py`, `scripts/ctl_rings.py` |

## 0. Tìm nhân vật

- `work/<dự án>/` và `MAP.md` cho biết model, file rig, phạm vi. GDD hay ghi "chuyển động phụ" (mảnh vải nào cần joint riêng).
- `list_instances`: Frolvy nào đang mở file nào. Scene có thay đổi chưa lưu thì hỏi trước khi mở file khác.
- Nhân vật đã có khung xương (rig team, Studio Rig `ref_skeleton.json`): lấy vị trí đó làm khởi điểm, đo lại trên mesh. Frolvy **chỉ Build từ fit**, không Build thẳng từ bộ xương đầy đủ: viết bảng fit, bỏ joint `Part` (inbetween), sao lưu file, xoá mesh + xương cũ rồi dựng.

## 0b. So với hero đã rig cùng game (trước khi đo, đặt joint)

Model mới hay dùng chung thân với hero cũ: khi đó joint và skin thân chép được, không làm lại. Hỏi / tìm FBX rig của các hero cùng game rồi chạy (cần Frolvy **trống** ở cổng riêng cho bước 3):
1. `.venv/Scripts/python.exe -I tools/hero_reuse.py so <model.fbx> --hero <thư mục rig hero>`: vài giây, báo KHỚP / KHỚP MỘT PHẦN / KHÔNG theo từng vùng. KHÔNG thì sang bước 1.
2. `... chep <model.fbx> [vũ khí.fbx] --hero <rig.fbx> --out <thư mục> [--vu-khi R]`: ghi fit, bộ xương, weight và `BAO_CAO.md` (mảnh nào **phải làm riêng**, chỗ nào cần nhìn lại). Có váy / tóc / đạo cụ thì thêm chuỗi bằng `--them`, mảnh cứng bằng `--cung`, rồi chạy lại.
3. `... dung <thư mục> --port <cổng riêng> --save <file.fv>`: nhập, Build, gắn bộ xương hero theo DEF, bind, ghi weight, mở lại, thử control (khoảng 15 giây).

Vẫn qua đủ cổng duyệt: kiểm lưới (1b), joint, skin. Weight ghi "tạm" là chưa làm. Số đo lần thử: `references/cases.md`.

## 1. Đo model

- `A.survey(api)`: từng mesh (kích thước, đơn vị, đối xứng) và **từng shell** kèm bounds + số cạnh hở. Đặt vai trò cho từng shell.
- `A.cut(api, "body", [shell…], trục, [giá trị…], side="R")` cắt **đúng các mảnh cần** (cắt cả model sẽ lẫn váy vào chân, giáp vào tay):
  - chân: quần và giày theo y; bàn chân: giày theo z;
  - tay: thân, giáp, bàn tay theo x;
  - cổ / đầu: thân theo y, lấy chỗ hẹp nhất;
  - ngón: quét ngang bàn tay theo z. Liền một khối là **găng** → một chuỗi ngón + ngón cái.
- Báo: cao, đơn vị (mét, Y lên, mặt +Z, phải −X), tay cầm gì, mảnh nào vào joint nào, mảnh vải nào cần chuỗi riêng.
- Model đơn vị **cm** vẫn rig được nhưng `snug` vẽ vòng hỏng: dùng `ctl_rings.py` ở bước 5.

## 1b. Kiểm lưới và Retopology (trước khi đặt joint; cổng duyệt)

Luật lưới: `docs/retopology_cho_rig.md`.
1. **Kiểm**: quad hay tam giác tự động (model AI hay ra 100k–300k tam giác lộn xộn); loop quanh vai, khuỷu, gối, hông, cổ, cổ tay, ngón, mặt; pole ở vùng gập; pose mesh; mảnh lồng nhau; số tam giác so với mức game mobile (~1.500–15.000 tuỳ vai trò). Báo **đạt / chưa đạt, chỗ nào**.
2. **Chưa đạt**: xin bản retopo của người order trước. Không có thì `python3 -I tools/retopo/ai_retopo.py run <mesh> --role hero [--tex ảnh]` (cần Blender; `check <mesh>` để chỉ đo). Decimate **không phải** retopo, chỉ dùng tạm.
3. **Bake texture sang UV mới**, so với bản gốc ở vài góc (mặt, tay, lưng), báo vùng mờ, lệch đường may, lòi màu.
4. Báo người order và người dùng số tam giác trước / sau, chỗ yếu; được duyệt mới sang bước 2. Mesh đạt ngay thì ghi một dòng "đã kiểm, đạt".

Blender **chỉ dùng cho bước này** (người dùng 2026-11-18). Rig, skin, anim vẫn làm trong Frolvy / Studio.

## 2. Đặt joint fit

- Chép `references/make_fit_template.py` vào `work/<dự án>/rig/make_fit.py`, thay **mọi số** bằng số đo mới, chạy **ngoài** Frolvy: `python3 -I work/<dự án>/rig/make_fit.py <thư mục Frolvy>/fit_skeletons/<Tên>.fvfit`, rồi `api.load_fit_skeleton(path)` (bị từ chối khi scene đã có fit).
- Luật bảng: chỉ joint giữa + phải. Root = hông (nhãn `root`), Spine1, Chest, Neck, Head (ngang cằm), HeadEnd; Scapula → Shoulder → Elbow → Wrist; ngón theo số đo, **ngón giữa trước ngón cái**; Hip → Knee → Ankle → Toes → ToesEnd + Heel, FootSideInner / Outer.
- Đạo cụ: mỗi tay một cái (song đao) → `Weapon` + `WeaponEnd` ở lòng bàn tay, nhãn `prop`, giữ cả hai bên. Đạo cụ / khăn một bên → đặt bên phải, xoá bản trái ở bước 5.
- Quy tắc giải phẫu từng vùng, thú / chibi: `frolvy_rig/references/joints.md`.
- Báo bảng vị trí chính, chờ duyệt.

## 3. Người dùng sửa joint → đặt lại phần còn lại

Câu thường gặp: "mình đặt lại joint thân, đặt lại các joint còn lại", "đặt lại joint từ joint chest".
- `A.fit_diff(api, path)`: joint **đã đổi** so với file đã lưu, và joint chỉ bị kéo theo.
- `A.restore_children(api, path)`: giữ joint người dùng đổi, đưa **con trực tiếp** về vị trí thế giới cũ (joint sâu hơn tự về), rồi lưu fit. Joint bị kéo theo phải về đúng mesh (bàn tay, súng, giày).
- Joint con bị chỉnh vài mm cũng là sửa: giữ nguyên, ghi một dòng.
- Ví dụ Hero: hạ Root / Spine1 / Chest / Neck / Head 4–13 cm → đưa lại Hip, Scapula, ScarfA1, ScarfB1, HeadEnd. Dời Chest ra trước 2,9 cm → đưa lại Neck, Scapula, ScarfA1.

## 4. Chuỗi joint cho vải (váy, vạt áo, khăn, áo choàng)

- `A.panels(api, "body", shell, [y…])`: nhìn từ trên, góc 0 = trước, ±180 = sau, âm = phải; in khoảng có vải và khe xẻ.
- `A.panel_line(api, "body", shell, góc_đầu, góc_cuối, [y…])`: đường tâm từng vạt và mép thấp nhất. Khăn là mesh riêng: `A.cut(api, "scarf_1", [0], 1, ys)`.
- Mỗi vạt 3 joint + 1 joint cuối. Joint đầu ở **mép trên vạt** (cạp váy), không ở Root; joint cuối ở mép dưới. Cha: váy, khăn thắt lưng → Root; khăn cổ, áo choàng vai → Chest.
- Nhãn `prop`, joint cuối `""`. Vạt giữa side `centre`; vạt hông đặt bên phải, Build nhân sang trái. Vải hai bên khác nhau hoặc "1 chuỗi": xem `joints.md` mục "Chuỗi một bên".
- `A.add_chains(api, rows, path)` tạo, gắn cha, đặt vị trí, kiểm cha, lưu fit.
- Dải vải ngắn không cần chuỗi, skin theo Root / Hip; hỏi nếu người dùng muốn nó đung đưa.
- Chuyển động của vải sau khi rig xong: skill `clothphysics`.

## 5. Build Rig

`A.build(api, one_side=("ScarfA","ScarfB"), save_to=<file .fv>)` làm trọn: đưa control về 0 → tắt helper / bendy, build → `after_rebuild` → `snug` + `fit` phần còn lại → `match_switches` → kiểm → lưu.
Cần Global (vai / hông FK) hoặc twist thì đặt cờ trên joint fit **trước** khi build (`A.set_global`; `frolvy_rig/references/controls_picker.md` mục 4).

Kết quả phải là:
- không twist / helper (trừ khi được yêu cầu), không còn bản `_L` của chuỗi một bên;
- switch dưới `CTL_*_follow`, hai bên cùng cỡ, đối xứng;
- `DEF vs fit` ở FK rỗng (IK lệch vài mm ở gối chấp nhận được), `check_rig` rỗng, `rig moves: True`;
- group offset bị xoay chỉ do hướng joint (Hero: `SkirtSide1`, `MiddleFinger1`, `Heel`), không phải pose bị nướng.

Rồi **đọc cỡ từng control** (bảng lỗi ở `controls_picker.md` mục 1). Vòng hỏng thì `scripts/ctl_rings.py`: `apply(api, {tên: đường kính}, keep={"CTL_IKWrist_*": "hand"})`, `tidy(api)`. Control trục giữa cùng một cỡ, trừ Root.
Báo số control đã vẽ, cỡ các vòng chính, chỗ còn bị váy che. `snug()` chạy lại không ghi đè hình đã vẽ.

## 6. Skin

Bind → `A.bind_check` → chia weight → thử → lưu JSON, theo `frolvy_rig/references/skin_rules.md`.
Nhân vật nhiều mảnh rời: viết bảng luật theo shell từ `A.survey` rồi `A.write_skin` (cách B). Thân một mảnh: `R.skin_pass` (cách A).
Xong: `R.skin_report` mọi mesh (không ăn bên kia, không joint ngoài DEF, ≤ 4 joint).

## 7. Picker

Bản đơn giản cho người làm anim, theo `controls_picker.md` mục 6. Xuất `.fvpicker` vào thư mục Rig của nhân vật.

## Sau mỗi nhân vật

- Luật áp cho mọi rig: ghi vào đúng file trong `frolvy_rig/references/`. Số đo riêng của nhân vật: một mục ngắn trong `references/cases.md`. Mỗi bài một nơi, kèm ngày và câu người dùng.
- Hàm còn thiếu thì thêm vào `scripts/auto_rig.py` (Python thuần).
