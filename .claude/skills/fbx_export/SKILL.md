---
name: fbx_export
description: "Xuất và kiểm tra file FBX nhân vật (Base) và file anim từ Frolvy / Studio trước khi giao vào Unity (hoặc engine khác): lọc ASCII, sửa BindPose, kiểm joint root không có skin, kiểm mesh/vũ khí gắn đúng xương, nhập thử Unity và sinh hướng dẫn HUONG_DAN_SETUP.pdf. Dùng khi sắp xuất FBX, kiểm FBX trước khi giao, hoặc khi import Unity bị méo, co quắp, mất mesh, sai tỉ lệ."
---

# /fbx_export: xuất & kiểm FBX trước khi giao cho Unity

Gộp quy trình xuất từ Frolvy + kiểm tra tiền bàn giao FBX. Trả lời bằng tiếng Việt.
Tham chiếu chi tiết:
- Lỗi import Unity & cách sửa: `references/checklist_fbx.md`
- Trình tự Frolvy → Unity Generic: `.claude/skills/frolvy_rig/references/unity_export.md`
- Chọn script xử lý FBX: `.claude/skills/animation/knowledge/details/export.md#frolvy-unity`

## Cần hỏi người dùng (nếu thiếu)
1. File nào là **Base** (mesh + xương), file nào là **Anim** (chỉ xương + clip)?
2. Xuất từ công cụ nào (Frolvy / Studio / Maya), đơn vị (`cm` hay `m`)?
3. Vũ khí / prop treo vào xương nào? Engine đích (Unity Gamma/Linear, Godot, Unreal)?

## Bước làm chuẩn

### 1. Phân loại & xuất sạch
- **Base (`<Tên>_Base.fbx`):** cây xương + toàn bộ mesh + skin + BindPose, ở T-pose, **0 clip animation** (`tools/fbx/fbx_strip_anim.py` nếu còn clip thừa).
- **Anim (`<Tên>_<Clip>.fbx`):** **0 mesh, 0 vật liệu**, tên và số xương khớp Base, tên take = tên clip.
- **Lọc FBX ASCII từ Frolvy:** dùng `tools/fbx/cli.py fix-unity` (hoặc từng bước `fbx_ascii_keep.py`, `fbx_unity_bind.py` / `fbx_unity_bind_rot.py` nếu rig có joint orient, `fbx_add_bindpose.py`).

### 2. Kiểm tự động bằng CLI (bắt buộc trước khi giao)
```
.venv/Scripts/python.exe -I tools/fbx/cli.py check <file.fbx> --kind base|anim
```
Kiểm các mục bắt buộc:
- **Joint `root` không có skin** (`fbx_root_skin.py check` phải ra `ok`; lỗi thì sửa bằng `fix`).
- **Base:** có BindPose cho mọi xương skin; không còn clip tĩnh; mọi mesh (kể cả vũ khí/prop) nằm dưới đúng xương cha, không rơi ra ngoài cây xương.
- **Anim:** 0 mesh; khớp danh sách xương với Base; đủ số frame; clip loop có `F_cuối = F1`.
- **Đơn vị & trục:** `UnitScaleFactor` đúng, scale = 1.

### 3. Chấm Director (`pre-export`) & thử trong Unity thật
- Gọi `/director` mốc `pre-export` kèm số đo QA (giới hạn khớp, xuyên prop = 0, bàn chân trên sàn, ảnh cận bàn tay cầm vũ khí).
- Nếu máy có Unity: import thử vào tab Rig, xem preview T-pose, đếm đủ số mesh, kéo clip chạy thử. Máy không có Unity thì ghi rõ **"chưa kiểm trong Unity"**, không đoán.

### 4. Hướng dẫn cài đặt (khi bàn giao cho team / khách)
- Sinh `HUONG_DAN_SETUP.pdf` bằng `.venv/Scripts/python.exe -I tools/setup_doc.py fbx ...` nếu giao gói cho người nhận ngoài team anim.

## Định dạng báo cáo đầu ra
Trả bảng ngắn: `Mục kiểm | Đạt / Lỗi / Chưa kiểm | Ghi chú & cách sửa`. Mọi mục lỗi đều kèm lệnh sửa cụ thể trong `tools/fbx/`.
