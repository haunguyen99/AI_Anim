---
name: frolvy_rig
description: Rig nhân vật game trong Frolvy (app rigging giống Maya, điều khiển qua MCP frolvy) - kiểm model, đặt joint fit theo AdvancedSkeleton, Build/Rebuild Rig, skin chỉ bằng joint DEF, sửa skin theo vùng, thu gọn control, switch, picker, xuất cho Unity. Dùng skill này mỗi khi người dùng làm việc trong Frolvy với rig - "check model để đặt joint", "đặt joint", "build rig", "rebuild", "bind skin", "skin bị móp/kéo", "control bé/to quá", "tạo picker", "toggle fit", chỉnh ngón cái / cổ / đầu / giáp - kể cả khi không nhắc tên skill. Không dùng cho Rig Lab trên web (skill /rig) hay Spine 2D.
---

# Rig nhân vật game trong Frolvy

Rig dùng cho **game, xuất sang Unity**. Trả lời bằng tiếng Việt. Skill này giữ **luật và kỹ thuật** của từng bước. Nhân vật **mới từ model trần** thì đi theo trình tự của skill `frolvy_auto_rig`, tra luật ở đây.

## Đọc khi

| Việc | File |
|---|---|
| Bind, sửa skin, đo móp, skin nổ sau khi mở file | `references/skin_rules.md` |
| Cỡ control, snug, switch FK/IK, ngón cái, Global, twist, picker | `references/controls_picker.md` |
| Lệnh `api` chạy lạ, Rebuild lệch, undo, key / layer sai, đổi phiên bản | `references/frolvy_traps.md` |
| Đặt joint cho thú / chibi; dời joint sau khi người dùng chỉnh | `references/joints.md` |
| Xuất FBX, Unity Generic (rig Frolvy lái skeleton của team) | `references/unity_export.md` |
| Mẫu bảng fit đủ ngón (boss giáp nặng) | `references/fit_table_example.md` |
| Lưới có hợp rig không, retopo | `docs/retopology_cho_rig.md`, bước 1b của `frolvy_auto_rig` |

Các đường dẫn `work/<dự án>/…` trong tài liệu là script của từng dự án, nằm trên máy làm dự án đó và **không có trong git**. Không thấy file thì dùng phần mô tả, đừng tìm lâu.

## Kết nối

- MCP `frolvy`: `execute_code` (Python có sẵn `api`; mỗi lần gọi là một bước undo), `get_scene_info`, `find_api`, `check`, `get_viewport_screenshot`, `undo`, `list_instances` / `use_instance`.
- Linux (máy haunv: Frolvy ở `/opt/frolvy`): không có MCP thì `python3 -I tools/frolvy_call.py <cổng> <file.py|->`. Cổng đọc ở tiêu đề cửa sổ `[MCP 98xx]`, không đoán 9877. Mở file: `tools/frolvy_open.sh <file.fv>`.
- Windows: `tools/frolvy_port.py <cổng> <script>`.
- Python trong Frolvy **không có numpy**.

```python
REPO = r"<repo>"      # đường dẫn repo trên máy đang chạy
import sys, importlib
sys.path[:0] = [REPO + "/.claude/skills/frolvy_rig/scripts", REPO + "/.claude/skills/frolvy_auto_rig/scripts"]
import auto_rig as A; importlib.reload(A)      # nạp luôn A.R = frolvy_rig_tools, A.FC = fit_controls
R, FC = A.R, A.FC
```
Các hàm: đọc docstring đầu `scripts/frolvy_rig_tools.py`. Thiếu hàm nào thì xem lịch sử git trước khi viết lại (2026-11-12 một lần gộp đã thay file này bằng bản cũ).

## Luật người dùng đã chốt (rig game)

- **Chỉ joint base** (2026-10-31: "tạo rig cho game nên sẽ không cần các joint đó, chỉ cần joint base"): `api.set_helper_set(False)`, `api.set_bendy_limbs(False)`, `twistJoints = 0`. Chỉ thêm twist khi người dùng yêu cầu (chibi pháp sư).
- **Root_M là joint hông** ("lấy joint Root_M là joint của hip"): Root ở hông, nhãn `root`, không có Pelvis; Spine1, Hip, giáp hông nằm thẳng dưới Root. Mặc định của Frolvy từ 0.9.22 (Root ở 0,0,0 + Pelvis) không dùng cho rig game.
- **Joint team `root`** (đầu cây xương, theo `CTL_Main`) **không có skin**. Một rig 2026-11-06: `root` ăn 277/1199 đỉnh, thân méo khi root dời. Trước khi xuất / đẩy rig: `tools/fbx_root_skin.py check <fbx>` phải ra `ok`; lỗi thì `fix in.fbx out.fbx`.
- **Skin chỉ bằng joint DEF** ("Chỉ bind skin bằng joint DEF"), bỏ End, Heel, FootSide, Finger4; thân không ăn joint đạo cụ. Tối đa 4 joint mỗi đỉnh, bỏ weight < 1%.
- **Mảnh cứng** (giáp, mặt nạ, mắt, vòng tay, đệm gối, đạo cụ) 100% vào joint của nó. Không constraint control giáp vào joint (sinh vòng lặp).
- **Không để joint xa ảnh hưởng**: mỗi vùng chỉ ăn joint của nó và joint kề.
- **Control vừa ôm mesh, dễ bấm**, không phải vòng khổng lồ. Vẽ lại control ngay sau mỗi Build / Rebuild, không đợi nhắc.
- Người dùng sửa joint / control / pose thì **ý họ thắng**, kể cả khi lệch số đo. Thấy rủi ro thì nói một dòng, không tự đổi lại.
- Chỉnh xong thì lưu, đọc lại kết quả trả về (`save_scene` có thể trả False). Scene đang có thay đổi chưa lưu thì hỏi trước khi mở file khác.

## Quy trình

### 1. Kiểm model
Kiểm lưới trước (bước 1b của `frolvy_auto_rig`). Đạt rồi mới đo: `R.check_model(api)`, `R.sections(api, "Body", 1, [...])` (cắt theo y) và trục 0 (theo x). Cắt qua cạnh mesh chính xác hơn lấy đỉnh trên model ít poly. `sections` chỉ cắt mảnh lớn nhất; model nhiều mảnh dùng `A.cut` hoặc `main_only=False`.
Báo: chiều cao, đơn vị (chuẩn là mét, Y lên, mặt +Z, phải = −X), đối xứng, từng mảnh rời và joint nó gắn vào, tay nào cầm đạo cụ.

### 2. Đặt joint fit
- Đặt **mới từ số đo của chính model**, không bê bảng cũ. Viết bảng tên AdvancedSkeleton + nhãn (root, spine, chest, neck, head, clavicle, shoulder, elbow, wrist, finger, thumb, thigh, knee, ankle, toe, heel, foot_inner, foot_outer, prop; `""` = joint cuối), chỉ giữa + phải, ra `.fvfit`, rồi `api.load_fit_skeleton(path)`. Mẫu: `references/fit_table_example.md`, `frolvy_auto_rig/references/make_fit_template.py`.
- **Đặt joint cho nhân vật thú / chibi**: joint là điểm xoay giải phẫu, không phải tâm hình khối. Số đo từng vùng ở `references/joints.md`.
- Ngón: quét ngang bàn tay tìm khe giữa các ngón. Tay nằm trong đạo cụ thì đặt đối xứng theo tay kia.
- Cổ / đầu: lấy tâm của mũ / đầu (lát cắt cao, không lẫn giáp thân); Head ngang cằm, HeadEnd ở đỉnh.
- **Ngón giữa / trỏ đứng trước ngón cái và đạo cụ trong bảng**: Rig Builder hướng trục joint về con đầu tiên (chi tiết ở `joints.md`).
- Ngón cái: X dọc xương, Z = X × (hướng về gốc ngón giữa); `set_joint_orient`, đưa kênh xoay về 0, tính lại translate con. Thử: xoay +30° quanh Z, đầu ngón phải lại gần gốc ngón giữa.
- `api.save_fit_skeleton(path)` sau mỗi lần chỉnh. Người dùng tự chỉnh joint rồi bảo "chỉnh các xương còn lại": `A.fit_diff` rồi `A.restore_children` (bước 3 của `frolvy_auto_rig`).

### 3. Build / Rebuild
1. `R.zero_controls(api)` **trước mọi lần build**: Rebuild nướng pose hiện tại vào group offset, rig sẽ nghiêng dù control về 0. Nếu báo group offset bị xoay thì pose đã bị nướng: hoàn tác hoặc làm lại.
2. Tắt helper + bendy, `api.build_rig()` hoặc `api.rebuild_rig()` (giữ skin + hình control).
3. `R.after_rebuild(api, one_side=("Weapon","Arrow"), prop_side="_R")`: xoá đạo cụ bị lật sang bên kia, nối translate cho FK, đặt DEF đúng fit, dời pivot, sửa ngón cái, gắn lại switch, đặt nhãn. `one_side` là **tiền tố chuỗi**. Đạo cụ hai tay thì không đưa vào.
4. `FC.snug(api)` cho control mới, rồi `FC.fit(api, controls=[phần còn lại])` cho switch / pole, `R.match_switches(api)`.
5. Kiểm: `R.def_vs_fit_both(api)` rỗng ở FK, `check_rig` rỗng, `R.check_rig_moves(api)` True ở **cả bốn tay chân** (mặc định chỉ thử tay trái), switch đúng cha, không còn bản đạo cụ bên kia, cỡ mọi control R/L bằng nhau, pole không lệch.

`A.build(api, one_side=…, save_to=…)` làm gộp bước 1–5 cho lần build đầu.
Toggle Fit (`api.toggle_fit()`) để người dùng chỉnh joint; chỉ đổi hiển thị.

### 4. Skin
Tóm tắt; luật từng vùng và số đã duyệt ở `references/skin_rules.md`.
1. Control = 0, tính lại frame, `api.select([mesh]); api.bind_skin(R.influences(api))`. Đạo cụ bind riêng rồi `R.set_rigid`.
2. **`A.bind_check(api, meshes)` ngay sau bind**, mesh thật ở tư thế gốc phải lệch 0.
3. Chia weight: model một thân liền thì `R.skin_pass(...)` với cfg đo lại từ `R.BASTION_SKIN`; model nhiều mảnh rời thì viết luật từng mảnh với `A.write_skin`.
4. Smooth / hammer xong luôn áp lại luật cứng: `R.skin_pass(..., profile=False)`.
5. Thử bằng pose thật của người dùng, bọc trong `A.keep_pose`. Đo cả đỉnh của vùng khác: phải dời 0.
6. `A.save_weights` ra JSON trước mỗi lần sửa lớn và ngay sau khi ghi.

### 5. Control, switch, picker
Tóm tắt; chi tiết ở `references/controls_picker.md`.
- Sau `snug` luôn đọc cỡ từng `CTL_`. Đạo cụ to, vải hở, model cm đều làm hỏng phép đo.
- Switch FK/IK nằm dưới `<FK cuối>_follow`, hai bên cùng cỡ và đối xứng.
- Global cho FK vai / hông: cờ `global` trên joint **fit** rồi Build, không làm tay bằng constraint.
- Sau mỗi constraint / wire mới: `R.check_rig_moves(api)`. Rig đứng thì gỡ ngay.
- Rig Builder đã có `curl`, `spread`, `handPose` trên switch tay; không thêm control ngón riêng trừ khi được yêu cầu.

## Sửa anim: có dùng layer không (theo phạm vi)

- **hero song đao** (người dùng 2026-11-10: "không được tạo thêm anim layer trong quá trình sửa file"): sửa thẳng Base, chỉ thêm key ở frame mới, không đụng key người dùng đã đặt.
- **Dự án khác**: luật gốc 2026-11-04 là mỗi vòng sửa một layer additive `fix_r<N>_<nội dung>` bằng `scripts/frolvy_layers.py`. Sau quyết định 2026-11-10 thì **hỏi người dùng trước** khi tạo layer.
- **Không gọi `delete_layer`** trên layer có key khi người dùng đang mở phiên: Frolvy sập, mất phần chưa lưu (2026-11-30).
- Các bước dùng layer: `.claude/skills/animation/knowledge/details/user_blocking.md`, mục "Sửa anim trên Frolvy". Lỗi layer theo phiên bản: `references/frolvy_traps.md`.

## Báo kết quả

Mở đầu bằng việc đã làm được. Ghi số đo cụ thể (vị trí, %, số đỉnh), cái giữ nguyên, cái chưa kiểm, file đã lưu chưa.
Lỗi của Frolvy: thêm một dòng vào bảng `work/frolvy_feedback.md` (chưa có file thì tạo), ngắn (Lỗi / Cách thấy / Mong muốn, mỗi ý một câu). Hỏi người dùng rồi mới gửi.
Bài học mới: ghi vào đúng file ở bảng "Đọc khi", mỗi bài một nơi.
