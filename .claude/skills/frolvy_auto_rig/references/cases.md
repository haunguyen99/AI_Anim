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

## Nhân vật khác

boss giáp nặng (giáp nặng, 2 m): `frolvy_rig/references/fit_table_example.md` và `R.BASTION_SKIN`. chibi trượng, chibi kunai, pháp sư chibi, chibi súng trường: bài học đã nằm trong `skin_rules.md`, `joints.md`, `controls_picker.md`.
