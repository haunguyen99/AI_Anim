---
name: frolvy_rig
description: Quy trình và luật rig nhân vật game trong Frolvy (app rigging giống Maya, điều khiển qua MCP frolvy hoặc tools/frolvy/cli.py) — từ nhân vật mới hoàn toàn (kiểm lưới/retopo, so tái sử dụng hero, đo model, đặt joint fit, thêm chuỗi vải/khăn, Build Rig, vẽ control ôm mesh, skin DEF, picker) đến sửa rig/skin/control có sẵn và xuất sang Unity. Dùng cho mọi việc rig 3D trong Frolvy; không dùng cho Rig Lab web (/rig) hay Spine 2D.
---

# Rig nhân vật game trong Frolvy (gộp quy trình & luật)

Rig dùng cho **game, xuất sang Unity**. Trả lời bằng tiếng Việt. Skill này gộp trọn **trình tự rig nhân vật mới** (Phần A) và **luật kỹ thuật / sửa rig có sẵn** (Phần B).

## Tra cứu chi tiết (chỉ mở khi cần)

| Việc | File |
|---|---|
| Bind, sửa skin, đo móp, skin nổ sau khi mở file | `references/skin_rules.md` |
| Cỡ control, snug, switch FK/IK, ngón cái, Global, twist, picker | `references/controls_picker.md` |
| Lệnh `api` chạy lạ, Rebuild lệch, undo, key / layer sai, đổi phiên bản | `references/frolvy_traps.md` |
| Đặt joint cho thú / chibi; dời joint sau khi người dùng chỉnh | `references/joints.md` |
| Xuất FBX, Unity Generic (rig Frolvy lái skeleton team) | `references/unity_export.md` (và skill `/fbx_export`) |
| Lưới chưa đạt, retopo + bake bằng Blender | `references/retopo_blender.md`, `docs/retopology_cho_rig.md` |
| Mẫu bảng fit đủ ngón & template Python | `references/fit_table_example.md`, `references/make_fit_template.py` |
| Số đo thật từng nhân vật đã làm | `references/cases.md` |

## Kết nối & nạp thư viện

- **MCP `frolvy`:** `execute_code` (có sẵn `api`, mỗi lần gọi = 1 bước undo), `get_scene_info`, `find_api`, `check`, `get_viewport_screenshot`, `undo`, `list_instances` / `use_instance`.
- **Dòng lệnh đa nền tảng (Windows + Linux):** `.venv/Scripts/python.exe -I tools/frolvy/cli.py <cổng> <script.py|->` (cổng đọc trên tiêu đề cửa sổ `[MCP 98xx]`, không đoán 9877).
- Python trong Frolvy **không có numpy**. Nạp bộ hàm chuẩn (cả `auto_rig` và `frolvy_rig_tools` nay nằm chung trong `scripts/`):

```python
REPO = r"<repo>"
import sys, importlib
sys.path[:0] = [REPO + "/.claude/skills/frolvy_rig/scripts"]
import auto_rig as A; importlib.reload(A)   # A.R = frolvy_rig_tools, A.FC = fit_controls
R, FC = A.R, A.FC
```

## Luật rig game đã chốt (bắt buộc)

- **Chỉ joint base:** `api.set_helper_set(False)`, `api.set_bendy_limbs(False)`, `twistJoints = 0` (chỉ thêm twist khi người dùng yêu cầu).
- **Root_M là joint hông** (nhãn `root`, không Pelvis; Spine1, Hip, giáp hông nằm thẳng dưới Root).
- **Joint team `root` không có skin:** trước khi xuất/đẩy rig chạy `tools/fbx/cli.py check <fbx>` (hoặc `tools/fbx/fbx_root_skin.py check`).
- **Skin chỉ bằng joint DEF** (bỏ End, Heel, FootSide, Finger4; thân không ăn joint đạo cụ; ≤ 4 joint/đỉnh; bỏ weight < 1%).
- **Mảnh cứng** (giáp, mặt nạ, mắt, vòng tay, đạo cụ) 100% vào joint của nó. Không constraint control giáp vào joint (vòng lặp).
- **Control ôm sát mesh (`snug`), dễ bấm**, vẽ lại ngay sau mỗi Build / Rebuild.
- **Cổng duyệt từng bước:** báo số đo ngắn gọn gạch đầu dòng; người dùng sửa joint/control/pose thì **ý họ thắng**. Gọi `/director` ở các mốc `rig-joints`, `rig-skin`, `rig-test` trước khi gửi người dùng.
- Chỉnh xong thì lưu và đọc lại kết quả `save_scene`; scene có thay đổi chưa lưu thì hỏi trước khi mở file khác.

---

## Phần A — Trình tự rig nhân vật mới (0 → 7)

### 0. Tìm nhân vật & so tái sử dụng hero cùng game
- Kiểm `list_instances`, GDD (mảnh vải nào cần chuỗi joint). Nhân vật đã có khung xương thì lấy vị trí làm khởi điểm nhưng vẫn **Build từ fit** (không Build thẳng từ xương đầy đủ).
- **So với hero đã rig cùng game** (trước khi đo đặt joint từ đầu):
  1. `tools/frolvy/hero_reuse.py so <model.fbx> --hero <thư mục rig hero>` → KHỚP / KHỚP MỘT PHẦN / KHÔNG.
  2. `... chep <model.fbx> [vũ khí.fbx] --hero <rig.fbx> --out <thư mục> [--vu-khi R]` → sinh fit, xương, weight, `BAO_CAO.md` (thêm vải bằng `--them`, mảnh cứng `--cung`).
  3. `... dung <thư mục> --port <cổng riêng> --save <file.fv>` → nhập, Build, bind, ghi weight, thử control. Vẫn qua đủ cổng duyệt lưới, joint, skin.

### 1. Kiểm lưới & Retopology (cổng duyệt) + Đo model
- **Kiểm lưới (`docs/retopology_cho_rig.md`):** quad hay tam giác AI, edge loop vùng gập, polycount mobile (~1.500–15.000). Chưa đạt → xin bản retopo của người order; không có thì chạy `tools/retopo/ai_retopo.py run <mesh> --role hero [--tex ảnh]` (chỗ duy nhất dùng Blender) + bake texture, gửi duyệt trước khi sang bước 2.
- **Đo model:** `A.survey(api)` (mỗi mesh & shell) và `A.cut(api, "body", [shell…], trục, [giá trị…], side="R")`. Báo cao, đơn vị (chuẩn mét, Y lên, mặt +Z, phải −X), đối xứng, từng mảnh rời, tay cầm đạo cụ. Model đơn vị **cm** dùng `scripts/ctl_rings.py` ở bước 5.

### 2. Đặt joint fit (cổng duyệt)
- Chép `references/make_fit_template.py` vào `work/<dự án>/rig/make_fit.py`, điền số đo mới, chạy ngoài Frolvy ra `.fvfit`, rồi `api.load_fit_skeleton(path)`.
- Chỉ đặt giữa + phải. **Ngón giữa / trỏ đứng trước ngón cái và đạo cụ trong bảng** (Rig Builder hướng trục về con đầu). Ngón cái: thử xoay +30° quanh Z phải gập về gốc ngón giữa.
- Nhân vật thú / chibi: gửi ảnh joint chồng mesh (trước, bên, trên). Chi tiết: `references/joints.md`.

### 3. Giữ joint người dùng sửa → đặt lại phần còn lại
- Khi người dùng tự chỉnh joint: `A.fit_diff(api, path)` → `A.restore_children(api, path)` (giữ joint người dùng sửa, đưa con trực tiếp về vị trí thế giới cũ) → lưu fit.

### 4. Chuỗi joint cho vải (váy, vạt áo, khăn, áo choàng)
- `A.panels(api, "body", shell, [y…])` và `A.panel_line(...)` (khăn rời: `A.cut`).
- Mỗi vạt 3 joint + 1 End; joint đầu ở **mép trên vạt**, không ở Root. Cha: váy/khăn thắt lưng → Root; khăn cổ/áo choàng → Chest. Nhãn `prop`, joint cuối `""`. `A.add_chains(api, rows, path)`.
- Chuyển động vải làm sau cùng khi thân đã chốt (`/clothphysics`).

### 5. Build / Rebuild Rig & Control
1. `R.zero_controls(api)` **trước mọi Build/Rebuild** (tránh nướng pose vào group offset).
2. `A.build(api, one_side=("ScarfA","ScarfB"), save_to=<file.fv>)` (hoặc từng bước: tắt helper/bendy → `build_rig`/`rebuild_rig` → `R.after_rebuild` → `FC.snug` + `FC.fit` → `R.match_switches`). Cần Global vai/hông FK hay twist thì đặt cờ trên fit **trước** Build (`A.set_global`).
3. Kiểm bắt buộc: `R.def_vs_fit_both(api)` rỗng ở FK, `check_rig` rỗng, `R.check_rig_moves(api)` True ở **cả 4 chi**, không còn bản `_L` của chuỗi một bên, cỡ control R/L bằng nhau. Vòng hỏng sửa bằng `scripts/ctl_rings.py`.

### 6. Skin (cổng duyệt + Director `rig-skin` / `rig-test`)
1. Control = 0 → `api.select([mesh]); api.bind_skin(R.influences(api))`. Đạo cụ bind riêng + `R.set_rigid`.
2. **`A.bind_check(api, meshes)` ngay sau bind** (lệch = 0).
3. Chia weight: thân liền dùng `R.skin_pass(...)`; nhiều mảnh rời dùng `A.write_skin`. Smooth/hammer xong áp lại luật cứng `R.skin_pass(..., profile=False)`.
4. Lưu JSON bằng `A.save_weights` trước và sau mỗi đợt sửa lớn. Thử bằng pose thật trong `A.keep_pose`, chạy `R.skin_report`.

### 7. Picker
- Bản đơn giản theo `references/controls_picker.md` mục 6, xuất `.fvpicker` vào thư mục Rig của nhân vật.

---

## Phần B — Sửa anim trên rig Frolvy (layer hay Base)

- **Hỏi người dùng trước** khi tạo layer additive (`scripts/frolvy_layers.py`, đặt tên `fix_r<N>_<nội dung>`). Dự án nào đã cấm layer (vd hero song đao) thì sửa thẳng Base, chỉ thêm key mới, không đụng key người dùng đã đặt.
- **Không gọi `delete_layer`** trên layer có key khi người dùng đang mở phiên (Frolvy có thể sập).

## Sau mỗi nhân vật
- Báo kết quả bằng gạch đầu dòng: số đo, cái giữ nguyên, cái chưa kiểm, file đã lưu chưa.
- Lỗi của Frolvy ghi 1 dòng vào `work/frolvy_feedback.md`.
- Bài học chung ghi vào đúng file trong `references/`; số đo riêng từng con ghi vào `references/cases.md`. Chạy `tools/knowledge_check.py`.
