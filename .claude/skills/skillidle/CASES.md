# Kho case idle (Spine 2D)

Mỗi mục: một loại đã duyệt. Đọc mục gần nhất trước khi làm; thêm mục mới sau mỗi lần duyệt (mẫu ở cuối).

## Nhân vật cưỡi vật sống (cá)
- **Rig**: 36 xương. Ctrl tổng `fish1` ở đầu cá; thân cá `fish2-3`, `fish_tail`; vây `fin_side` / `fin_bottom`. Cừu `spine1` (con fish1) → `spine2` → `head`; tay quạt 3 đốt; tai 2 đốt; khăn `cloth1-2`; chuông `bell1`, `bell2-3`; sừng 1 xương.
- **Yêu cầu**: "ctl tổng cá xoay nhẹ, thân đuôi vây uốn lượn nhẹ, cừu cũng ngả nghiêng overlapped theo, vảy nhẹ tay quạt, 2 chân cử động nhẹ, tai, khăn đầu, 2 chuông overlapped theo vật lý".
- **Lượt 1** (2,4 phút gen): sóng + quán tính, 96F. Không bị chê về chuyển động.
- **Lượt 2** — góp ý:
  - mũi con của miệng; miệng chỉ scale theo chiều mở;
  - nhắm mắt 3 bước như ca treo ô;
  - sừng xoay nhẹ;
  - khăn lắc lư physics thật hơn;
  - vây "chưa ổn".

  Đã sửa:
  - mũi `noScale` (`onlyTranslation` làm mũi không xoay theo đầu);
  - miệng gốc ở mép trên, chỉ scaleX;
  - chớp mắt 3 bước;
  - khăn + vây chuyển sang physics thật.
- **Lượt 3**: "miệng scale mạnh thêm chút (không quá biến dạng)" → +10% thành +18%.
- **Sau khi làm active** người dùng còn yêu cầu:
  - tóc mái chỉ scale, không xoay;
  - sừng "chỉ còn 1 chút" (2,5° + quán tính 0,7 → 0,8° + 0,25).
- **Cấu hình chốt**: `.claude/skills/skillidle/examples/ride_idle_cfg.py`.
- **Người dùng tự key**: không.

## Nhân vật treo dưới ô, tay kia xách giỏ
- **Rig**: 38 xương.
  - `umbrella_ctrl` ở ngọn ô là ctrl → cán → `arm_R` → thân `body1-2` → `head`.
  - Tay giỏ `arm_L1-2` → `basket_ctrl` (`noRotationOrReflection`) → 3 xương rau.
  - Khăn cổ, tai 2 đốt, 4 ruy băng ô (mỗi cái 2 đốt), chân, đuôi.
- **Idle 90F** (`idle/build_idle.py`, hệ "kênh = tổng sóng (biên độ, nhịp, trễ frame)"):
  - ô nhấp nhô 14 px, trôi 6 px, nghiêng 1,5° theo vận tốc;
  - cừu trễ sau ô 20F;
  - chuỗi tay → thân → đầu / chân / đuôi trễ dần.
- **Góp ý theo thứ tự**:
  1. "cừu đang xoay cùng lúc với ô" → tay cầm ô bù góc ô, cừu theo góc thế giới trễ 20F.
  2. "tai phải theo nhịp bay / lắc, chậm như physics thật" → quán tính theo góc đầu + nhịp lên xuống.
  3. "ruy băng mềm hơn, xương cuối xoay rộng hơn".
  4. "chớp mắt mượt hơn" → bóp 60% → ảnh nhắm giữ 2F → mở.
  5. Miệng chậm lại 1 nhịp / vòng.
  6. "tất cả đang quá cứng" → `phys.py` (lò xo + giảm chấn + gió tuần hoàn) cho ruy băng / khăn / tai.
- **Luật rút ra**: `SKILL.md` mục 2, 4; giỏ `noRotationOrReflection` và làm tròn thời gian key ở `spine2d/references/skin-constraint-json.md`.

## Nhân vật treo dưới chùm bóng bay (6 bóng, vật bay kéo nhân vật)
- **Rig từ PSD** (32 layer tách sẵn, mỗi bóng gồm cả dây): `psd_extract.py` (tự đọc PSD, vì pip bị chặn) → layer PNG; `build_rig.py` dựng 45 xương + mesh weight từ alpha (lưới ô 16-20 px, weight nghịch đảo luỹ thừa 4 theo khoảng cách tới đoạn xương, tối đa 4 xương, hull dò theo biên ô) → ảnh dựng lại lệch 277 / 1,1 triệu pixel so PSD.
- **Xương**: ctrl ở tay nắm dây (cha root xoay 0) → mỗi bóng chuỗi 3 xương `<màu>1` (từ điểm dây hội tụ) → `<màu>2` (tới nút buộc) → `<màu>3` (tới đỉnh bóng); người treo `ctrl → arm_R1 → arm_R2 → body1 → body2 / head / arm_L / leg / bag`. Đầu trục dọc mặt = 110° (đo từ mi mắt nhắm 15° / 24°).
- **Idle 90F** (`idle_cfg.py`): ctrl ±1.5° + nhấp nhô 12 px, người treo trễ 18F (arm_R1 bù translate), chuỗi bóng = `Chain` physics mỗi bóng hz 0.68-0.95 + pha gió 0-5.5 rad, **amp 18** (200 và 30 làm bóng văng ±40-70°), chớp mắt F62. người dùng duyệt idle ngay lượt đầu.
- **Lần sau**: bóng + dây = chain physics amp ≤ 20 (px/s²); quần / thân dưới dính hông bằng `fade`.

## Người cầm 2 ống nghiệm (đứng, nửa người)
- **Rig từ PSD** (27 xương): thân hip → spine → chest → neck → head; 2 tay 2 mảng (bắp tay / cẳng tay layer riêng) + ống nghiệm; mắt mở + con ngươi clipping theo vùng hở mắt + ảnh mí nhắm; 3 xương miệng; tóc 2 bên + râu 2 đốt trong mesh đầu.
- **Yêu cầu**: idle thở, mở mắt nhìn người chơi, chớp mắt, mỉm cười nhẹ, râu / tóc physics nhẹ, tay phải đung đưa.
- **Lượt** (8 vòng, nhiều vòng là sửa rig): v1 lắc lư (đầu ±3°, ống ±8°) bị chê "thở chứ không phải lắc lư"; v3 thở = chỉ dời -> "kết hợp translate + scale spine và ngực"; mask con ngươi phải ôm vùng hở mắt (không chỉ trắng sáng); tay phải "đứng yên đi theo người" -> nhịp riêng lệch pha; "nhẹ nhàng hơn, xa mặt hơn" -> lệch cố định ra ngoài + một nhịp theo thở; tóc "chưa thấy chuyển động" -> weight tóc yếu (sửa rig) rồi ±3°; lúc nhắm tắt ảnh mắt mở + con ngươi.
- **Cấu hình chốt**: 90F; thở: spine dời 0,5 px + scale 0,5 % / 1 %, chest trễ 3F dời 1,5 px + scale 1 % / 1,2 % (cổ / vai noScale); góc thân < 0,5°; râu / tóc Chain 0,7 Hz / 0,45, gió râu 55, tóc 120; tay phải +3 / −5 / +2° + nhịp 0,3 / 0,5 / 0,7°; miệng mép +2,5 px + nhịp 1 px; chớp F60.
- **Người dùng tự key**: vị trí con ngươi (2 lần, nướng vào setup `PUPIL_USER`); weight cẳng tay phải, bắp + cẳng tay trái (Spine Live, `KEEP`).

## Người đứng thủ thế, kiếm + khiên, áo choàng (toàn thân, chibi)
- **Rig** từ concept phẳng (`/tachlayer` → `tools/spine/rig_kit.py`): 55 xương, 44 slot, 8 lưới (áo choàng, bím tóc, tóc trước, lọn mai, váy trước / sau, dải vải, eo), còn lại là ảnh cứng; IK hai chân; tay, cổ, áo choàng `noScale` dưới chest; lòng tay / kiếm / bóng / ngón cùng xương bàn tay, kiếm là xương con.
- **Yêu cầu**: "làm thử anim Idle", không có mô tả thêm.
- **Lượt 1**: 90F, theo dòng "Đứng thở" nhưng biên độ lớn hơn cho nhân vật nhỏ. Tự giảm tay kiếm từ ~7° xuống ~5° trước khi gửi. Người dùng: "Oki đấy!" → duyệt ngay lượt đầu.
- **Số chốt**: bảng preset, dòng "Đứng thủ thế" và áo choàng / bím tóc; chớp mắt F60, mày hạ 3 px, miệng +10 %.
- **Cấu hình chốt**: `.claude/skills/skillidle/examples/stand_guard_idle_cfg.py`.
- **Đo**: F0 = F90 lệch 0 px; gia tốc lớn nhất 0,64 px/f² (trừ chớp mắt).
- **Người dùng tự key**: không.

## Người cưỡi thú bốn chân, nhiều lớp vải, cờ (toàn thân)
- **Rig**: 111 layer, 166 xương, 38 lưới; người là con của yên, bốn chân thú IK.
- **Lượt 1** (96F): "oki rồi". Chỉ vá hình: khe hở giữa cằm và cổ áo (thêm layer `neck` sau thân áo), bờm cằm sáng hơn; không đổi key.
- **Số chốt**: thú cao nhất F0, hông người F6, đầu người F8; cờ, đuôi, áo choàng dùng sóng truyền, không `Chain`.
- **Người dùng tự key**: không.

## Người đứng tay không, áo choàng nhiều dải (toàn thân, chibi, cao ~1190 px)
- **Rig**: 62–65 layer, 149 xương (46 xương ngón), IK hai chân, rig 2.5D (`spine2d/references/rig-mesh-weight.md#rig-25d`).
- **Lượt 1** (cả bộ 6 anim): theo dòng "Đứng thủ thế", hông hạ 9 px cùng lúc ngực lên 7 px. Góp ý: "Idle cần nhịp thở lên xuống mạnh hơn. Ở hai bàn tay các ngón khá cứng".
- **Nguyên nhân**: hông và ngực đi ngược nhau nên triệt tiêu. **Sửa**: hông, lưng, ngực, vai cùng NÂNG khi hít, đốt trên trễ 2–5F.
- **Số chốt** (90F, hít F0–40, thở ra F40–84, duyệt): hông +9, lưng +7, ngực +17 px + scale 3,6 / 2 %, vai +9; cộng lại ngực đi 33 px, đầu 38 px. Tay trễ 8–17F, cổ tay 12–14°, ngón lệch pha. Lớn gấp ~10 lần dòng "Đứng thở": người toàn thân nhỏ trên màn hình cần mức này.
- **Người dùng tự key**: không.

---
Mẫu mục mới:
```
## Người đứng nhiều lớp trang phục, 90–104 layer (toàn thân, chibi, cao 1000–1300 px): 4 ca
Nhịp duyệt ngay lượt đầu cả bốn (2026-12-24); phần bị trả sau đó chỉ là hình. Công thức chung: thân rất ít, đồ treo và vải làm phần sống động.

| | Giáp samurai, kiếm | Pháp sư váy tầng, gậy chống đất, sách | Quỷ có cánh, kiếm to | Cáo nhiều đuôi, quạt, lụa |
|---|---|---|---|---|
| Vòng | 90F | 96F | 108F | 96F |
| Hông nhún | 0,7 px (chân duỗi gần thẳng) | 2,2 px | 1,6 px | 2,2 px |
| Đầu | ±1,2° | ±1,3°, vành mũ ±1,3° ngược | 1,1° | ±1,2° |
| Tay | ≤ 1,2° | gậy ±0,7° quanh chân gậy | kiếm 0,6–0,9°, tay xoè 1,2 → 3° ngược pha | 0,8 → 1,3°, quạt 1,8° |
| Vải (Hz · giảm chấn · gió) | tà 0,62–0,75 · 0,42–0,45 | áo choàng 0,70 · 0,42 · 45–80; váy 0,9 · 0,42 · 53–72 | áo choàng 0,70 · 0,42 · 48–75; váy 0,85 · 0,42 · 38–40 | tay áo 0,70–0,75 · 0,45 · 30–40; tà chạm sàn 0,7 · 0,48 · 10 |
| Tóc | đuôi ngựa 0,62–0,75 · 0,42–0,50 · 20–38 | 0,8 · 0,42 · 44; bím 0,95 · 0,42 · 30 | 0,80–0,95 · 0,41 · 42–46 | như vải |
| Đồ treo | 0,85–1,1 · 0,36 | 1,15–1,25 | xích 0,85 · 0,34 · 28–30; mặt dây 1,0–1,3 · 0,24 · 50–75 | dây hạt 1 đốt cần gió 120–170 mới thấy |
| Riêng | ba xương chung lưới váy lệch pha ≤ 0,15 | gậy là cha của bàn tay | cánh 2,2–2,4°, nan trễ dần; đuôi 1,1 + 0,55·i°, trễ 0,075 vòng / đốt | đuôi 4 đốt 1 / 1,7 / 2,6 / 3,8°, trễ 0,10 vòng / đốt, 0,09 / đuôi; lụa 7–8 đốt 0,72 · 0,45 · 8–15 (gió 20 là quăng ±45°) |

## <loại nhân vật + tình huống>   (không ghi tên nhân vật, dự án, đường dẫn)
- Rig: ... (vai trò xương khác preset)
- Yêu cầu: "<nguyên văn>"
- Lượt N (phút gen): góp ý "<nguyên văn>" → đã sửa gì
- Số khác preset: ...
- Người dùng tự key: <xương, frame> hoặc không
```
