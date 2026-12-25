# Số thật của các nhân vật đã rig

Chỉ để tham khảo và so cỡ. Luật rút ra nằm ở `frolvy_rig/references/`.

## hero song đao (1,90 m, nhiều mảnh rời)

- Shell của `body`: 0 thân + đầu + bắp tay, 1/2 bàn tay, 3 quần, 4/5 giày, 6 khăn thắt lưng (tới y 0,73, không cần chuỗi), 7 váy, 8 thắt lưng, 9/10 + 14/15 giáp cẳng tay, 11/13 đệm vai, 16 vạt trước; mũ trùm và 2 khăn là mesh riêng. Song đao, mỗi tay một.
- Váy shell 7: vạt sau ±155..180, vạt hông −150..−30 / 30..150, xẻ trước và sau.
- 84 joint DEF. Main ở sàn quyết định cỡ vòng trục giữa: hai bàn chân 0,335 → chung 0,36 (thân chỉ cần 0,31); Root rộng 1,23 m.
- Khớp: vai |x| 0,24, khuỷu 0,53, hông y 0,80, cổ chân 0,10; quần tách hai ống ở y 0,71.
- `A.smooth_pairs` giảm cạnh xấu 52 → 43 trên 11 động tác.

## Chibi cầm rìu to

- Vị trí joint lấy từ Studio Rig `ref_skeleton.json` (cm, tên AdvancedSkeleton), đo lại bằng `A.cut`, chỉ sửa cán rìu và đầu ngón.
- Vải `FurR*`, `FurL*` side centre. Vòng control bị rìu / đệm vai phóng to: cổ tay 1,46 m, vai 1,12, mũi chân 1,19, Root 1,85.
- Nhấc đùi 60°: 66 → 54 cạnh xấu; 35°: 16. Lưới quần thưa nên không hết.

## Chibi pháp sư (váy + quần + ủng, đơn vị cm)

- Yêu cầu: "dựng rig, bỏ các xương inbetween cũ và thêm vào ctrl đầu, 2 vai, ngực global, riêng phần vai, cẳng tay sẽ được thêm attribute twist". Vai Global được; đầu dùng `space` World; ngực không làm được.
- Đơn vị cm. Gối y 34, ống ủng tới 30, đỉnh vai 124, cạp quần 66, cổ tay 100. Váy trước đùi: ramp y 76 → 58, chỉ khi z > 2..8 và |x| > 3..8. Quần Hip → Knee y 50 → 37.

## Thú chibi (mesh một khối, cao 1 m)

- Số joint người dùng chốt: `frolvy_rig/references/joints.md`. Lần đầu Claude đặt cổ chân ở "mặt cắt nhỏ nhất" (y 0,115), người dùng bác, chốt 0,065.
- Dựng lại khi đổi joint: scene mới → nạp mesh → `load_fit_skeleton` → `A.build` → sửa cỡ control → bind → skin.

## Hero chibi nữ váy xoè, trượng dài (1,85 m, hai bản game / shop, 2026-12-24)

- Thân trùng hero cũ của cùng game (so đỉnh: 254/254 lệch < 1 mm) → dùng nguyên 41 khớp chung + skin thân chép từ hero đó; một bộ xương cho cả hai bản. So thân với hero có sẵn **trước** khi đo đặt joint: `tools/frolvy/hero_reuse.py`.
- Chạy lại `hero_reuse.py` trên bản sao và so với rig đã duyệt (2026-12-24): khớp thân và đủ 69 control trùng khít ở 7 tư thế; ghim mép trong bàn chân lệch 14 mm (công cụ lấy theo mép đế đo được). Skin thân: 95 % đỉnh chép đúng thân lệch ≤ 6 mm, lớn nhất 5 cm ở đáy cổ, 4,4 cm ở đũng (nhấc đùi 60°), 2,5 cm ở khuỷu (gập 80°), đúng ba chỗ đã sửa tay sau khi chép. Phóng to model 1 % là công cụ báo KHÔNG.
- Công cụ đo lưới báo "cần retopo" vì tam giác ở tóc; thân 95 % quad nên đạt. Vá: mặt trong tà áo một mặt (lùi 2 mm, trùng vị trí thì Frolvy hàn lại), đỉnh khuỷu thiếu một bên.
- Váy: 6 chuỗi × 3 khớp ở góc 41 / 97 / 152°, hai lớp cùng hàm weight, tung tối đa 45–60°. Dao găm hông: khớp riêng, phải dời được chứ không chỉ xoay.
- Trình tự chạy sạch: nhập đủ mesh → fit → Build → dựng bộ xương chung → constraint theo DEF → bind → ghi weight → mở lại file kiểm.

## Nhân vật khác

boss giáp nặng (giáp nặng, 2 m): `frolvy_rig/references/fit_table_example.md` và `R.BASTION_SKIN`. chibi trượng, chibi kunai, pháp sư chibi, chibi súng trường: bài học đã nằm trong `skin_rules.md`, `joints.md`, `controls_picker.md`.
