---
name: spine2d
description: Rig và làm anim 2D bằng Spine (editor 4.2.43) cho game - dựng xương, slot, mesh có weight, constraint, rồi key, curve, loop, xem trước GIF trên ảnh UI game và export đúng setting của người dùng. Dùng khi người dùng nói Spine, Spine2D, anim 2D, file .spine / skeleton JSON / atlas, "rig 2D", "tay tut", anim UI/tutorial/icon/nhân vật 2D, hoặc Game design order một anim 2D.
---

# /spine2d: rig và anim bằng Spine

Claude làm như một animator 2D Spine. Người dùng là animator, nhận order từ Game design (GD). Trả lời bằng tiếng Việt.

Spine editor không có API điều khiển từ ngoài. Mọi việc đi qua **file JSON** (script dựng hoặc tool MCP sửa) và **Spine CLI**. Người dùng xem trực tiếp trên trang **Spine Live** `http://127.0.0.1:8781/spine?json=<work/...json>`: trang tự nạp lại khi file đổi, không cần mở lại Spine.

## Đọc khi…

| Việc | Đọc |
|---|---|
| Mở Spine Live (app Claude, Paseo, VS Code, Linux) | skill `spinelive` |
| Dựng idle loop | skill `skillidle` (bộ máy + kho case), không viết script từ đầu |
| Dựng active một lần, mix | skill `skillactive` |
| Xuất bản giao JSON + atlas + PNG | skill `exportspine` |
| Báo cáo phiên làm việc | skill `skillreport` |
| Tách concept phẳng thành layer | skill `tachlayer` |
| Tách PSD, mask, màu, cập nhật PSD mới | [references/psd-asset.md](references/psd-asset.md) |
| Đặt xương, lưới, weight, mắt / miệng, tay, vải | [references/rig-mesh-weight.md](references/rig-mesh-weight.md) |
| Nhiều skin, skin bone, constraint, IK, clipping, draw order, bẫy JSON 4.2 | [references/skin-constraint-json.md](references/skin-constraint-json.md) |
| Nhịp, overlap, physics, loop, giảm key, giữ key tay | [references/anim-timing.md](references/anim-timing.md) |
| Lệnh `spine_live_cmd.py`, công cụ trên trang, phiên bản, sửa / test code Spine Live | [references/spine-live.md](references/spine-live.md) |
| Ca đã làm (số đã duyệt, góp ý gốc) | [references/cases.md](references/cases.md) |

Tìm nhanh: `grep -rn "<từ khoá>" .claude/skills/spine2d .claude/skills/skillidle .claude/skills/skillactive`.

`work/` không nằm trong git. Đường dẫn `work/...` trong skill là chỗ file nằm trên máy đã làm; máy khác có thể không có. Có thì dùng làm mẫu, không có thì làm theo luật viết ở đây.

## Luật bắt buộc

**Không làm mất sửa tay của người dùng** (đã mất nhiều lần)
1. NGAY TRƯỚC mỗi lần chạy script ghi file (kể cả giữa hai lượt liền nhau): đọc `spine_live_cmd.py history <json>`, `notes --all` và `anim_kit.user_edits(<json>, <anim>)`. Có key / lưới / weight mới của người dùng thì đưa vào script hoặc hỏi, rồi mới gen. Không lọc bỏ dòng `[Spine Live] keypose người dùng trong sổ` khỏi output.
2. Script gen bắt buộc gọi `spine_live_cmd.claude_backup(path, "Claude gen <anim>")` ngay trước khi ghi (`anim_kit.write_anim` đã làm). Script rig dùng nhãn `"Claude dựng rig <tên>"`, vì nút **Về rig gốc** tìm chữ "rig".
3. Script dựng một anim phải giữ các anim khác trong file.
4. Người dùng đã sửa lưới / weight / key tay nhiều thì KHÔNG chạy lại script dựng. Vá thẳng JSON hoặc chạy script vá nhỏ, có backup.
5. Pose và key người dùng đặt là chuẩn: gen tiếp từ đó, không đè, không tự nhân tỉ lệ.
6. Không ghi đè file `.spine` người dùng đã chỉnh. Export `.spine` hiện tại ra JSON, so sánh, giữ phần của họ; import ra file `.spine` mới.
7. Trang đang mở có sửa dở (`[...ed.dirty]` khác rỗng) thì báo người dùng trước khi ghi file. Sửa thẳng JSON khi họ đang thao tác dễ bị ghi đè / Hoàn tác mất: báo họ và kiểm lại file sau đó.

**Phạm vi góp ý** (người dùng 2026-11-05)
- Góp ý anim (nhịp, overlap, curve, pose): chỉ sửa **anim đang mở trên Spine Live**, không đổi tham số / hàm dùng chung làm anim khác đổi theo. Script nhiều anim thì thêm nhánh riêng, ghi riêng, rồi kiểm chỉ anim đó đổi.
- Góp ý rig / weight / mesh: sửa ở rig, áp cho mọi anim.

**Mỗi lượt yêu cầu = một phiên bản** (2026-11-04: "1 prompt chỉ gen ra 1 phiên bản"): đầu lượt có ghi file, chạy `spine_live_cmd.py gen-start "<tóm tắt>"`.

**Cho người dùng thấy quá trình** (2026-10-28: "tôi không thấy được quá trình bạn làm việc trên Spine Live"): mỗi bước đáng xem thì `spine_live_cmd.py show … --say "cần nhìn chỗ nào"`. Ghi file xong chỉ báo "đã ghi", không bảo tải lại trang.

**Demo rig sau MỖI lệnh rig** (2026-11-19: "sau mỗi lệnh rig hãy auto làm 1 anim setup demo rig để demo rig trực quan"): xem bước 3 của quy trình.

**Ít key, không kiểu mocap** (2026-11-05): mẫu theo frame phải qua `tools/spine/key_reduce.py`.

**File thử** (2026-11-05: "lưu lại kết quả thử và tự động lập tức xóa file thử sau khi đã đạt được kết quả"): thử trên bản sao `tools/spine/trial.py new <json> <tên> --why "..."`, xong thì `done <tên> --result "..."` ngay (ảnh cần gửi: `--keep`). Trong Python: `with Trial(json, tên, why) as t: … t.result("…")`. Thử trong bộ nhớ cũng ghi kết quả vào `trials.md`. Không tự tạo file thử trong `_live/`.

**Không khen khi chưa xem**: không nói "khớp" hay "đẹp" khi chưa tự xem ảnh và số đo. Bước lâu (export, pack, render nhiều) thì báo trước.

**Số đo mơ hồ** ("giảm 0.2", "thêm 0.1"): chọn một cách hiểu, nói rõ đã hiểu thế nào và hằng số nào để chỉnh.

## Công cụ

Lệnh viết theo `.venv/Scripts/python.exe -I`. Trên Linux, `bash tools/setup.sh` tạo lối tắt cùng tên; chưa có lối tắt thì dùng `.venv/bin/python -I`.

| Việc | Công cụ |
|---|---|
| Tạo thư mục anim mới + brief + script mẫu + dòng sổ | `tools/spine/new_spine_anim.py <dự án> <Nhân vật> <Anim>` |
| Đẩy bước lên trang, đo, chụp, đọc ghi chú | `tools/spine_live_cmd.py` (`show`, `say`, `status`, `gen-start`, `measure`, `pose`, `snap`, `notes`, `note-done`, `wait`, `history`) |
| Xem lại quá trình dựng từng bước | `tools/spine_live_replay.py <json> --anim <a> [--delay 3] [--ui <tên>] [--only rig\|anim]` |
| Dựng rig từ thư mục layer + bảng khai báo | `tools/spine/rig_kit.py` (mẫu `examples/stand_rig_cfg.py`) |
| Soát lật / đè lưới mọi frame | `tools/spine/mesh_check.py <json> --anim A` hoặc `--pose xương=góc,…` |
| **Soi khe hở giữa các lớp** (mesh_check không thấy) | `tools/spine/gap_check.py <json> --anim A --out <ảnh>`: chạy trước khi đưa director. Phụ kiện treo, lọn tóc rời có thể báo thừa: mở ảnh soi rồi mới kết luận, `--ignore slotA,slotB` để bỏ |
| Demo rig | `tools/spine/rig_demo.py <json>` |
| Bản thử | `tools/spine/trial.py` (`new`, `add`, `done`, `list`, `sweep`) |
| Hàm dựng anim (sóng, physics, spline, chớp mắt, mix, `user_edits`) | `tools/spine/anim_kit.py`; bộ máy `idle_engine.py`, `active_engine.py` |
| Giảm key | `tools/spine/key_reduce.py`; trên trang: Graph > **Giảm key** |
| Cắt bỏ đoạn frame | `tools/spine/anim_cut_range.py <json> <anim> f0 f1 [--keep-start]` |
| Thanh trượt tham số trên trang | `tools/spine/anim_params.py` |
| Ảnh / video bằng runtime thật, **không cần trang mở** | `tools/spine/render_runtime.py <json> --anim A --out x.mp4 [--burn]`; `--frames 0,30 --view x0,y0,x1,y1 --sheet s.png` soi cận; `--seq` nối đoạn; `--scene` nhiều skeleton, nhiều track. Không chép `render.py` theo từng việc nữa |
| Video qua trang Spine Live đang mở | `tools/spine/live_video.py <json> --anim A --frames 0-89 --out x.mp4` |
| Xem trước không cần trang (gần đúng) | `tools/spine/render_spine.py` |
| Xuất bản giao | `tools/spine/export_spine.py` (skill `exportspine`) |
| Sửa nhỏ JSON, CLI Spine | MCP `spine` (`tools/spine_mcp/`): `skeleton_*`, `bone_*`, `slot_*`, `animation_*`, `keyframe_*`, `spine_import`, `spine_export`, `spine_project_info`, `spine_pack_atlas`, `spine_unpack_atlas`, `spine_clean_animations`. Mỗi lần sửa có backup `.spine_mcp_backups/` |

- Tự kiểm: ưu tiên `measure` / `pose` / `snap` (runtime thật, trang phải mở, 20–150 ms).
- `render_spine.py` chỉ vẽ translate / rotate / scale, alpha và đổi ảnh slot, region, mesh. Nó **không** vẽ IK, path, clipping, deform, draw order, `inherit`, `translatex` / `translatey`, `scalex` / `scaley`. Anim dùng những thứ đó mà chỉ kiểm bằng nó thì phải nói rõ là chưa kiểm runtime thật.
- Không có tool `mcp__spine__*` (cần `uv`, phiên mới) thì gọi CLI: `"C:/Program Files/Spine/Spine.com" -u 4.2.43 -i <in> -o <out> -e <settings.json>`; Linux dùng `Spine.sh` (đường dẫn ở skill `exportspine`).

## Thư mục mỗi anim

`work/<game>/spine/<Anim>/`:
- `images/`: mỗi attachment một PNG (tên = tên attachment); `src/`: PSD gốc, bản cũ `src/_vN/`.
- `build_<anim>.py`: dựng JSON; `<anim>.json` → `<Anim>.spine`: project import từ JSON.
- `export/`: bản giao. `preview/`: GIF, contact sheet. `ui/<tên>.json`: nền UI game cho Spine Live.
- `_v1`, `_v2_<ghi chú>`…: bản cũ, mỗi vòng duyệt một thư mục, không ghi đè.

Thêm game / anim thì ghi một dòng vào `MAP.md`.

## Quy trình

1. **Nhận order** (hỏi gộp một lần, chỉ phần chưa biết):
   - game, tên asset, anim dùng ở đâu (tut, UI, nhân vật); ảnh nguồn, kích thước hiển thị;
   - fps (mặc định 30), độ dài, loop hay một lần, khoảng nghỉ cuối loop; hướng / biến thể;
   - ảnh chụp UI game để ghép xem thử; định dạng giao.

   Xem anim cũ cùng loại của team trước khi thiết kế: `E:\tvc_source\2D ANIM\Export\_InLibrarys` (anim tut, máy Windows).
2. **Thiết kế, chờ duyệt**: mô tả từng pha theo frame (chuẩn bị → hành động → giữ → trả về → nghỉ), xương nào chuyển động, gốc skeleton ở đâu. Chưa OK thì chưa dựng.
3. **Rig**: đọc `psd-asset.md` + `rig-mesh-weight.md`. Dựng bằng script, in số đỉnh, tam giác, tổng weight theo xương. Trừ ảnh tư thế gốc với PSD. Rồi demo rig:
   - `rig_demo.py <json>` (mỗi xương lần lượt lắc ±18° rồi về setup, xương ctrl dời + phồng, cuối cùng cả rig cùng lắc);
   - rig có cơ cấu riêng (kéo mở / khép, chuỗi dải, IK) thì viết `build_demo()` riêng, vẫn đặt tên anim `rig_demo`;
   - `show <json> --anim rig_demo --bones`; kiểm bằng `snap --anim rig_demo` xem xương nào méo / lòi mép rồi báo.
4. **Anim**: blocking trước, xem, rồi mới chỉnh curve. Đọc `anim-timing.md`; idle / active dùng skill riêng.
5. **Xem trước**: tự xem `snap` + `measure` trước. Ghép ảnh UI game để GD thấy đúng chỗ (`render_spine.py --cross --bg --at --scale`, hoặc `show --ui <tên>`). Gửi GIF / MP4 kèm contact sheet frame key.
6. **Góp ý GD**: mỗi vòng một version; ghi nguyên văn câu góp ý và đã đổi gì. Hỏi nhiều phương án thì làm 2–4 bản cạnh nhau, tên theo tham số (`_v2_-170`). Chỉnh hướng / góc thì sửa xương `dir`, không key lại.
7. **Import** ra file `.spine` **mới**, không đè project gốc.
8. **Export + kiểm**: theo skill `exportspine`. Không dùng setting mặc định của CLI (2026-10-26 bản mặc định bị báo lỗi trong game).
9. **Sau khi duyệt**: cập nhật dòng `MAP.md`; bài học mới ghi vào đúng nơi (dưới). Commit / push khi người dùng bảo.

## Ghi bài học mới

- Mỗi bài học ở **một nơi**: idle → `skillidle`, active → `skillactive`, xuất → `exportspine`, còn lại → đúng file trong `references/`. Ca mới: thêm mục vào `cases.md` (số đã duyệt + câu góp ý gốc), không chép lại luật chung.
- Ghi dạng lỗi → nguyên nhân → cách sửa, kèm ngày. Bài mới thay bài cũ thì xoá bài cũ. Không ghi nhật ký từng phiên bản ở đây (sổ của ca đó giữ).
