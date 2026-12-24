---
name: exportspine
description: Xuất bản giao Spine 2D (JSON + atlas + PNG) cho game theo đúng setting Export người dùng đang dùng trong Spine, kèm bản .spine giao và kiểm bản xuất bằng runtime thật. Dùng khi người dùng gõ /exportspine, hoặc nói "xuất spine", "export spine", "xuất bản giao", "giao file cho game" cho một skeleton Spine đã làm xong anim.
---

# /exportspine: xuất bản giao Spine

Trả lời bằng tiếng Việt. Luật chung Spine ở skill `spine2d`.

Một lệnh làm hết: `tools/spine/export_spine.py`. Không gọi `spine_export` của MCP với setting mặc định: 2026-10-26 bản mặc định của CLI (`.atlas`, PMA, tên theo project) bị báo lỗi trong game.

**Xuất cho người khác dùng: hỏi mục đích trước** (người dùng 2026-12-24): game engine nào, UI hay cảnh game / video / web / tự sửa tiếp. Xuất đúng loại đó kèm hướng dẫn, không gửi cả loạt gói. Bảng loại nào gửi gì: bước 5 của `tools/subsession/briefs/job_template.md`.

## 0. Setting đang áp dụng (người dùng chốt 2026-12-07, ảnh Texture Packer)

| Mục | Giá trị |
|---|---|
| Regions | Strip whitespace X+Y, Rotation, Alias bật; Ignore blank images tắt; Alpha threshold 3 |
| Pages | min 16, max 2048×2048, Power of two + Square bật, Divisible by 4 tắt |
| Padding | X = 2, Y = 2, Edge padding bật, Duplicate padding tắt |
| Runtime | Linear / Linear, ClampToEdge ×2, RGBA8888 |
| Output | PNG, Rectangles, **Premultiply alpha BẬT**, Bleed tắt, **Scale 0.5** (một mức, suffix trống, Bicubic) |
| Options | `.atlas.txt`, Limit memory bật; Flatten paths / Legacy / Debug / Auto scale / Fast / Pretty print tắt |

- **Scale 0.5 là mặc định**, mỗi lần xuất người dùng chỉnh được: hỏi / nhận `--scale`.
- **Bản giao chỉ 1 trang PNG.** Tổng diện tích ảnh × scale² vượt ~85 % của 2048² thì **giảm scale**, không nâng max quá 2048.
- PMA bật là setting mới, thay ghi chú cũ "không PMA" (2026-10-26). Báo người dùng bản xuất có PMA để phía game đặt material đúng.
- Rương Blueprint_Chest: giữ nguyên bản export hiện tại, không xuất lại.
- Phần khác giữ như trước: `cleanUp`, `nonessential` bật, `packTarget` `perskeleton`.

**Script chưa biết setting này:**
- `export_spine.py` lấy setting từ Spine trên máy, không có thì từ `export_settings.json` mới nhất trong `work/`. Chạy `--dry`, so với bảng trên. Lệch thì hỏi người dùng đang dùng setting nào trước khi xuất (họ có thể vừa đổi trong Spine).
- PMA bật thì script in `PMA CÓ (sai)` và `KẾT QUẢ: CÓ LỖI`. Nếu đó là lỗi **duy nhất** thì bản xuất đúng setting mới; mọi dòng khác vẫn phải `OK`.

## 1. Trước khi xuất (1 phút)

1. Xác định file skeleton JSON làm việc và **tên asset giao** (`--name`) → `<Tên>.json`, `<Tên>.atlas.txt`, `<Tên>.png`. Chưa nói tên thì lấy tên thư mục anim.
2. `tools/spine_live_cmd.py history <json>`: lần ghi cuối của người dùng sau lần gen cuối của Claude thì bản xuất đã gồm sửa đó, báo một dòng. Đang sửa dở trên trang thì đợi họ xong.
3. Chọn anim giao.
   - Mặc định: mọi anim trừ `setup`, `rig_test`, `test_*`, tên bắt đầu `_`. **`rig_demo` không bị bỏ tự động**: luôn liệt kê `--anims` khi file có anim này.
   - `mix` chỉ để xem, bỏ khỏi bản giao trừ khi game đòi.
   - Giao biến thể dưới tên khác: `--rename active_fast:active`.
4. Xem trước:
   ```bash
   .venv/Scripts/python.exe -I tools/spine/export_spine.py <json> --name <Tên> [--anims idle,active] [--scale S] --dry
   ```
   Báo người dùng scale và setting lấy từ file nào.

## 2. Xuất (~15 giây)

Lệnh trên, bỏ `--dry`; thêm `--out <thư mục>` nếu cần. Script làm:
1. **Setting** → `<thư mục>/export_settings.json` (`"class": "export-json"`). Nguồn: `C:/Users/<user>/Spine/settings/editor-2.json` hoặc `~/.spine/settings/editor-*.json`, khoá `export.json`. File là JSON libgdx không ngoặc kép, `json.load` sẽ lỗi (script có `parse_gdx`).
2. **Bản giao** `<tên>_final.json` chỉ giữ anim giao → `<Tên>_final.spine`. Không đè project làm việc.
3. **Export** vào `export/`; bản cũ dời `export_old/`.
4. **Kiểm**: đủ anim, không thừa; độ dài khớp nguồn (`cleanUp` làm ngắn thì tự thêm event `loop_end` rồi xuất lại); đuôi atlas; trang PNG. Dòng cuối `KẾT QUẢ: đạt` (ngoại lệ PMA ở mục 0). Đếm PNG: đúng 1.

**Linux:** script tìm Spine ở `~/.local/opt/Spine/Spine.sh`. Cài chỗ khác (vd `~/Applications/Spine/Spine.sh`) thì đặt `SPINE_EXE=<đường dẫn>`. Không có Spine thì không xuất được trên máy đó, nói rõ.

## 3. Tự kiểm bằng runtime thật (1 phút)

Trang Spine Live phải đang mở (`spine_live_cmd.py status`).
```bash
.venv/Scripts/python.exe -I tools/spine_live_cmd.py snap <thư mục>/export/<Tên>.json --anim <anim> --frames 0,30,60 [--skin S] --out <thư mục>/_live/export_check.png
.venv/Scripts/python.exe -I tools/spine_live_cmd.py measure <thư mục>/export/<Tên>.json --anim active --from idle
```
- Ảnh lấy từ atlas đã đóng gói: thiếu vùng hay lệch ảnh sẽ lộ ở đây. Xem xong thì xoá ảnh kiểm.
- Nối idle ↔ active lệch ≲ 0,2 px là bình thường (làm tròn khi xuất).

### 3b. Mở thử trong Unity + hướng dẫn cài (bắt buộc khi giao cho người khác, người dùng 2026-12-24)
```bash
.venv/Scripts/python.exe -I tools/spine/unity_check.py <export/*.json> --out <thư mục ảnh kiểm>
.venv/Scripts/python.exe -I tools/setup_doc.py spine <export/*.json> --info <info.json> --image <ảnh lúc chạy đúng> --out <export>/HUONG_DAN_SETUP.pdf
```
- Người nhận "không biết setup vào engine như nào": PDF viết từng bước cho người chưa dùng Spine, để ngay trong gói cho game. Mẫu trường của `info.json` ở đầu `setup_doc.py`.
- Bản tự đóng gói không qua Spine editor thiếu `skeleton.hash`: Spine Live vẫn chạy nhưng Unity báo không đọc được. `setup_doc.py` tự thêm; bản xuất bằng Spine có sẵn.
- PMA + project **Linear**: hình bạc màu thấy rõ (đã chụp trong Unity 2022.3). Hỏi Color Space trước khi xuất; Linear thì đóng lại bằng `engine_pack.py --engine unity-linear` (Straight Alpha, đã thử: màu khớp bản Gamma).
- Engine khác Unity (`tools/spine/engine_pack.py <json> --engine godot|unreal --out ...`, đổi thẳng từ bản xuất chuẩn):

| Engine | Phải khác gì | Đã thử |
|---|---|---|
| Godot 4 | Straight Alpha; đuôi `.spine-json` + `.atlas`; cài bộ Spine TRƯỚC khi kéo file vào; không có hoà màu Screen | Godot 4.7.2 với bộ cài 4.2 / 4.6.1, 2026-12-24 |
| Unreal 4.27+ | Straight Alpha; JSON và atlas khác tên (5.3+); project C++; không có Multiply, Screen, tint hai màu | chưa, chỉ theo tài liệu |

- Bộ cài chính thức giữ ở `work/store/runtime/` (`setup_doc.py runtime unity|godot --out ...`), bỏ vào gói giao. HorusChat chặn file trên 10 MiB nên công cụ bỏ phần cảnh ví dụ (Unity 10,6 → 0,6 MB, đã thử trên project trống) và chia đôi bộ Godot. Game phát hành dùng Spine runtime thì studio phải có license Spine.
- Nhiều trang ảnh trên UI: phải bật Multiple CanvasRenderers. Một trang thì slot cộng sáng chạy đúng với vật liệu mặc định.

## 4. Báo người dùng

- Đường dẫn `export/` và `<Tên>_final.spine`; từng anim kèm độ dài (giây / frame); scale, số trang + kích thước, PMA.
- Anim đã bỏ; event `loop_end` nếu có thêm.
- Skeleton nhiều skin, default trống: bản xuất KHÔNG có skin `default`, trong Unity phải chọn `initialSkinName`, không thì không hiện hình.
- Không commit / push khi người dùng chưa bảo.

