---
name: skillidle
description: Dựng anim idle (loop) cho nhân vật Spine 2D đã rig, bằng bộ máy có sẵn (tools/spine/idle_engine.py) và kho case đã duyệt (nhân vật treo dưới ô / bóng bay, cưỡi vật, người đứng) để ra bản dùng được ngay lượt đầu. Dùng khi người dùng gõ /skillidle, hoặc xin "làm idle", "anim idle", "loop đứng / lơ lửng / thở" cho một skeleton Spine (sau khi rig xong).
---

# /skillidle: idle loop Spine từ kho case

Mục tiêu: idle đạt trong **1–2 lượt** (cừu váy cần 3 lượt, 6,8 phút gen + 11 phút người xem; cừu cầm ô nhiều hơn).
Mọi số mặc định dưới đây là số **người dùng đã duyệt**, không phải đoán. Trả lời bằng tiếng Việt. Luật chung Spine ở skill `spine2d`.

## 0. Trước khi làm (2 phút)
1. Đọc [CASES.md](CASES.md): tìm case gần nhất (nhân vật cưỡi / cầm vật bay / treo dưới bóng bay / đứng thở). Bắt đầu từ cấu hình của case đó.
2. Kiểm sửa tay của người dùng trên file (không đè):
   `.venv/Scripts/python.exe -I -c "import sys; sys.path.insert(0,'tools/spine'); import anim_kit as K; print(K.user_edits('<json>', 'idle'))"`
   Có `user_since_claude` → hỏi / chép key đó vào cấu hình trước khi dựng.
3. Kiểm rig theo danh sách mục 2. Thiếu thì sửa rig trước (sửa sau tốn cả vòng anim).

## 1. Thông tin cần có (chỉ hỏi cái còn thiếu)
- File skeleton JSON + ảnh (`work/<game>/spine/<anim>/`). Spine Live: `http://127.0.0.1:8781/spine?json=<json>`.
- Mô tả của người dùng: cái gì chuyển động (ctrl tổng, thân, tay cầm đồ, chân, tai, khăn, chuông...).
- Độ dài loop: mặc định **96F** (cưỡi vật) / **90F** (lơ lửng, đứng thở), 30 fps. Xin nhịp chậm hơn: 120F, 1 nhịp / loop, biên độ −20 % (duyệt 2026-11-13).

## 2. Rig phải sẵn (bài học đã trả giá)
- Mặt nghiêng: `head` dọc đường giữa mặt; mắt / mày / miệng / mũi **rotation local 0 theo head** (trục X = dọc mặt) → bóp mắt / mở miệng bằng scaleX không bị xéo.
- **Miệng**: gốc xương ở mép trên miệng (ngay dưới mũi) → scaleX = mở miệng xuống. **Mũi là con của miệng, `inherit: noScale`** (dời + xoay theo đầu, không ăn scale). Không dùng `onlyTranslation`: mũi sẽ không xoay theo đầu.
- Slot mắt có thêm ảnh mắt nhắm (`eyeClose_L/R`). Mắt nhiều layer (lòng trắng + tròng + mi): ảnh nhắm đặt ở slot mi, `EYES` khai thêm lòng trắng và tròng với ảnh nhắm = `None` để tắt cùng lúc.
- Chân đứng: IK hai chân, đích ở cổ chân dưới `root`, giày gắn vào đích. Concept hay vẽ chân gần duỗi thẳng (còn chùng 2–3 px): hông chỉ được nhún xuống, nhún 3–4 px gối đã dịch ~9 px.
- Tóc mái: chỉ scale (người dùng: "tóc chỉ scale nhẹ chứ không rotate").
- Vây / phụ kiện gắn thân: 1 xương, mesh gốc 100% xương thân gần nhất. Khăn: xương 1 kéo cả 2 dây, xương 2 chỉ dây dài. Chuông: cả nơ 100% xương thân.

## 3. Dựng (5 phút)
1. Chép mẫu gần nhất: `examples/ride_idle_cfg.py` (cưỡi vật) hoặc `examples/stand_guard_idle_cfg.py` (đứng thủ thế, cầm vũ khí, áo choàng, IK chân) thành `<thư mục anim>/idle_cfg.py`. Đổi `FOLDER` / `PATH`, đổi tên xương theo bảng **vai trò** ở đầu file mẫu, xoá vai trò không có.
2. Đặt số theo **bảng preset** (mục 4). Mọi số người dùng hay sửa khai báo `P.num(...)` → thanh trượt "Tham số anim" trên Spine Live.
3. Chạy: `.venv/Scripts/python.exe -I <thư mục anim>/idle_cfg.py` (ghi anim `idle`, giữ anim khác, có Hoàn tác trên Spine Live).

Bộ máy (`tools/spine/idle_engine.py` + `tools/spine/anim_kit.py`), đã kiểm khớp tuyệt đối với script cừu váy:
- mỗi xương = sóng riêng `OWN` (biên độ, số nhịp / loop, pha) + **quán tính** `INERTIA` (gain, trễ): con giữ hướng thế giới cũ rồi đuổi theo cha → overlap tự đúng thứ tự chuỗi;
- `TRANSLATE` / `SCALE` tuần hoàn; `CHAINS` = physics thật (lò xo + giảm chấn + gió / nước), chạy tới tuần hoàn rồi khép loop;
- `BLINK` = chớp mắt 3 bước (mục 4); key đều 12 / loop, curve bezier khớp sóng (ít key, sửa tay được trong Spine).

## 4. Preset đã duyệt
| Vai trò | Giá trị | Nguồn |
|---|---|---|
| Ctrl tổng (vật cưỡi) | xoay ±3°, nhấp nhô 6 px lệch 1/4 nhịp | cừu váy |
| Ctrl bay (ô) | nhấp nhô 14 px, trôi ngang 6 px, nghiêng 1,5° theo vận tốc | cừu cầm ô |
| Nhân vật đi theo ctrl | trễ **~20F** so với ctrl (người dùng: "cừu đang xoay cùng lúc với ô" = sai) | cừu cầm ô |
| Thân → đầu | 2 / 1,5 / 2,5°, pha 0,10 / 0,18 / 0,28; quán tính 1,0·8F / 0,6·5F / 0,7·6F | cừu váy |
| Thân / đuôi vật cưỡi | nhịp 2: 2 / 3,5 / 7°, pha 0,15 / 0,30 / 0,45 | cừu váy |
| Tay cầm đồ vẫy (quạt) | nhịp 2: 4 / 6 / 10°, pha 0 / 0,10 / 0,22 | cừu váy |
| Tay kia / chân | 4–5°, nhịp 1; hai chân lệch pha | cừu váy |
| Tai | sóng 3 / 4° + quán tính 1,2·8F / 1,2·6F | cừu váy |
| Chuông treo | sóng 4–6° + quán tính 1,3–1,5·6–10F | cừu váy |
| Sừng | **chỉ nhích**: 0,8° + quán tính 0,25 (2,5° bị chê nhiều) | cừu váy |
| Miệng | scaleX +18% tối đa, 1 nhịp / loop (+10% bị chê ít; > 25% méo) | cừu váy |
| Tóc mái | scale 1,5% / 3,5%, không xoay | cừu váy |
| Chớp mắt | ~F60–62: scaleX 100 → 60% (2F) → ảnh nhắm giữ 2F → 60% → 100% (2F); mày hạ 5–6 px | cả hai |
| Khăn / ruy băng (physics) | 0,9–1,0 Hz, giảm chấn 0,22–0,30, gió 170–320 | cả hai |
| Vây (physics) | 1,2 Hz, 0,30, nước 500 (±4–5°) | cừu váy |
| **Đứng thở** | góc thân / đầu **< 0,5°**; spine dời 0,5 px + scale dọc 0,5 % / ngang 1 %; chest trễ 3F, dời 1,5 px + scale 1 % / 1,2 %; cổ và vai `noScale` | người đứng |
| **Đứng thủ thế** (toàn thân, chibi, cao ~1250 px) | hông nhún xuống tối đa 3,2 px (IK ghim chân), spine / chest / cổ dời thêm 1,6 / 2,6 / 1,6 px trễ 2 / 4 / 7F, chest scale 1,2 / 1,6 %, đầu ±1°; tay cầm kiếm 0,6 / 0,8 / 0,7° (kiếm nghiêng tổng ~5°; 7° là nhiều so với kiểu thở), tay khiên 0,9 / 1,1 / 0,8° ngược pha | người cầm kiếm + khiên |
| Áo choàng 3 dải × 3 đốt (physics) | 0,72 Hz, 0,42, gió 95 / 60 / 75, pha 0 / −0,35 / −0,7; đốt cuối ±8–9° | người cầm kiếm + khiên |
| Bím tóc 4 đốt / lọn tóc 2 đốt / dải vải, váy (physics) | 0,95 Hz·0,42·gió 42 / 1,0·0,38·26–36 / 0,9·0,42·30–45 | người cầm kiếm + khiên |
| Râu / tóc khi đứng (physics) | 0,7 Hz, 0,45, gió 55 (râu) / 120 (tóc, ±3°) | người đứng |
| Mỉm cười | mép miệng +2,5 px (lên + ra ngoài) + nhịp 1 px | người đứng |
| Bóng bay + dây (physics) | chuỗi 3 xương, 0,68–0,95 Hz, pha gió khác nhau, **amp 18** (≤ 20; 30–200 làm bóng văng ±40–70°) | treo bóng bay |

**Chạy thử, chưa ai duyệt** (2026-12-23; dùng làm điểm bắt đầu, đừng coi là chuẩn):

| Loại | Số |
|---|---|
| Thú bốn chân, 96F | thân nhún ≤ 4,4 px, bụng scale 2 / 5 %; cổ 1,1°, đầu 1,5° ngược cổ; tai giật 13° một lần (`N_KEYS=32`); đuôi 0,62 Hz·0,42·62 |
| Người tỷ lệ thật, 100F | hông 0; spine / chest / cổ 3 / 3,8 / 2 px (người cao 2850 px); đầu ±0,54°; tay ≤ 1,2°; vạt áo 0,7·0,42·25 |
| Lơ lửng, 90F | nhấp nhô 14 px, ngang 5 px lệch 1/4 nhịp, nghiêng 1,2°; khói 0,62–0,68·0,40·75–80; vật bay 15–18 px lệch pha; sáng alpha 0,80 ± 0,18 |
| Quái to, 108F | hông 3,6 px, ngực 1,4 %, bụng 2 / 3,6 % trễ 3F, vũ khí ±0,75°. Xem lại thấy quá nhẹ: tăng bụng và vai |
| Bay vỗ cánh, 72F (2 nhịp) | cánh ±20 / ±10°, pha `u + 0,28·sin u`; thân ±14 px lệch 1/4 nhịp với cánh; đuôi sóng truyền 1,6 + 0,75·i độ, trễ 4F / đốt; gia tốc đầu cánh 25 px/f² là bình thường |

Góp ý thường gặp → sửa gì:
- "cứng / như máy" → chuyển phần mềm sang `CHAINS` physics, đốt sau trễ hơn đốt trước.
- "xoay cùng lúc" → tăng trễ quán tính (`lag`) hoặc trễ nhân vật sau ctrl.
- "lợn cợn" → mỗi chuỗi một nhịp chung, đốt sau trễ vài frame. Không cho mỗi đốt một chu kỳ riêng.
- "chớp mắt giật" → cơ chế 3 bước ở trên, không đổi ảnh thẳng.
- "thở chứ không phải lắc lư mạnh" → đầu ±3°, đồ cầm ±8° là quá; dùng dòng **Đứng thở**. Chỉ dời cũng bị chê: phải kết hợp dời + scale của spine và ngực.
- "chưa thấy chuyển động" (tóc, râu) → kiểm weight trước, rồi mới tăng biên độ (`spine2d/references/rig-mesh-weight.md#weight`).

## 5. Tự kiểm trước khi báo (2 phút)
- `spine_live_cmd.py measure <json> --anim idle --rot <xương chính>`: loop F0 = F cuối **0 px**; gia tốc lớn nhất ≲ 15 px/f² (trừ chớp mắt); góc nằm trong preset.
- `tools/spine/mesh_check.py <json> --anim idle`: 0 lật, 0 đè.
- Không có trang nào đang mở: xem `spine2d/references/spine-live.md#không-có-trang-mở`.
- `spine_live_cmd.py snap <json> --anim idle --frames 0,24,48,72 --out <anim>/_live/idle_check.png`: xem ảnh, không rách mesh. Xem xong thì xoá ảnh.
- **Ảnh cận chỗ nối** (cổ, vai, cổ tay, eo, cổ chân, mặt) ở frame biên độ lớn nhất, đặt cạnh hình người duyệt đã vẽ nếu có; đưa cho director, thiếu thì director không Duyệt (2026-12-24).
- `spine_live_cmd.py show <json> --anim idle --say "..."` để người dùng xem ngay.
- Import `.spine` mới (bản cũ dời `_vN/`); cập nhật dòng của anim trong `MAP.md`.

## 6. Sau khi duyệt: nạp vào kho
Thêm một mục vào [CASES.md](CASES.md): yêu cầu gốc, số lượt, từng góp ý → đã sửa gì, số chốt (chỗ khác preset), thời gian, phần người dùng tự key. Số chốt khác preset mà được duyệt ở ≥ 2 nhân vật thì sửa bảng preset.
