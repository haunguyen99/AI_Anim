# Mô phỏng vải: các bước, vật cản, số đo

Mã: `tools/cloth/frolvy_cloth_sim.py` (chạy trong Frolvy, Python thuần). `cloth_batch.run_cloth(v2=True)` (mặc định) làm trọn các bước dưới cho Hero_Rig_V2; `cloth_generic.run_generic` cho rig bất kỳ.

## 1. Nguyên tắc v2 (2026-12-16)

1. `free_response`: lò xo **không va chạm, không kẹp góc**, tuyến tính theo gia tốc thân. Loop hội tụ sau 2–3 vòng.
2. `collide_after`: mỗi frame xoay từng đốt từ trên xuống (≤ 7°/bước) cho đỉnh ra khỏi vật cản, nhớ hiệu chỉnh frame trước rồi nhả × 0,7, làm mượt theo thời gian. Loop khép đúng 0,00 cm.

Vì sao bỏ cách cũ (`simulate` có va chạm, `maxang` 30/55°, khăn cổ 6/14°): phản ứng vải mất quan hệ với thân (tương quan −0,12..0,61 ở Stick run). Kẹp góc ăn hết biên độ ở clip mạnh (khăn cổ tự do 56–136° còn ~5%), va chạm bật qua lại ở clip nhẹ.
Mô hình: mỗi đốt xoay quanh điểm treo, độ dài giữ nguyên; lò xo kéo về "bám cứng theo thân + độ lệch đốt cha"; trọng lực chỉ tính phần chênh so với f0.

## 2. Chạy tay từng bước (Hero_Rig_V2)

```python
exec(open('<repo>/tools/frolvy_cloth_sim.py').read(), globals())
NS = 'Hero_Rig_V2:'                      # rig có namespace: bọc api bằng NSApi
data = collect(api, CHAINS_HAMMER, range(f0, f1 + 1))   # ~1 phút; control vải phải ở dáng nghỉ, không còn key cũ
add_weights(api, data, CHAINS_HAMMER); collect_extra(api, data); fit_leg_caps(data); collect_upper(api, data); fit_hands2(data)
collect_obstacles(api, data, ['char_main_t2_hood', 'char_main_t2_scarf_2'], radius={'char_main_t2_hood': 4, 'char_main_t2_scarf_2': 5})
free = free_response(data, P, loop, amp={'ScarfA': ...})          # P: tham số theo team_cloth.md mục 3
res, rep = collide_after(data, free, P, loop, collide=dict(COLLIDE_V2, ScarfA=('torso', 'pelvis', 'x:char_main_t2_hood', 'x:char_main_t2_scarf_2')))
summary(data, res)                       # ĐỌC trước khi ghi
write_keys(api, data, res, loop=True, smooth=1)     # một lần: loop=False, final_blend=0, end_zero=False
```
Làm khăn B + váy trước, ghi key, rồi mới khăn cổ (khăn B là vật cản của khăn cổ). Clip một lần: `settle = 8`. Clip nằm đất (death / revive): sàn 20 cm (`--floor 20`).
`PARAMS_SOFT` cuối file là bộ riêng của Hammer Stun, `PARAMS_LOOP` là bộ cũ: không coi là chuẩn.

Dò nhanh ngoài Frolvy: `pickle.dump(data)` ra `/tmp`, nạp bằng venv có numpy, chạy `free_response` / `collide_after` offline (~10–30 giây một clip).

## 3. Vật cản

| Vật | Mô hình | Ghi chú |
|---|---|---|
| Đùi / cẳng chân | Nón cụt fit từ đỉnh chân | Gán đỉnh theo joint skin chính, bán kính ≤ 22 cm |
| Hông | Elip từ đỉnh Root_M | Đỡ váy khi đùi gập |
| Bàn tay | Cầu, tâm trước cổ tay ~10 cm (`fit_hands2`) | r 11–13 cm |
| Ngực + tay (khăn cổ) | Trụ elip + nón cụt (`collect_upper`) | Mesh thân **hở cổ**, dùng trực tiếp không hội tụ |
| Mũ, khăn B, mesh mỏng / hở | Đám cầu tại đỉnh, r 3–5 cm | Tránh pháp tuyến đổi dấu |

- **In bán kính ra xem**: đùi ~14–18, cẳng 8–12, tay 11–13. Từng sai: cầu tay 18–25 cm đặt tại cổ tay đẩy khăn B 50–100° ở clip nhẹ; đùi 40–43 cm khi f0 là pose chạy.
- Không dùng mesh giáp / thân làm vật cản trực tiếp. Đỉnh cách điểm treo < 6 cm: xoay không giải được, bỏ khỏi bài toán. `margin` 1,0 cm.

## 4. Đo xuyên

- Tin nhất: `~/.venvs/ai_anim/bin/python -I tools/cloth/cloth_eval.py <cổng 9921-9929> "<file .fv>" [--step 2]` (30–60 giây, không sửa file). Đếm đỉnh vải nằm trong mesh thân bằng winding number, trừ độ sâu ở f0 (dáng nghỉ có thể đã chạm 2 cm).
- Không dùng dấu pháp tuyến (xuyên ảo 20–40 cm). `check` trên mesh hở và số "còn xuyên" của `collide_after` là proxy: chân nhấc cao báo 10–14 cm trong khi mesh thật 4–5 cm.
- Khăn cổ sát lỗ cổ: số kém tin, phải nhìn bằng mắt.
- Mức từng đạt với bản làm tay (đo kiểu cũ): khăn ≤ 0,7 cm, váy ≤ 2,5 cm, khăn cổ với mũ ≤ 1,3, với thân ≤ 1,7 cm.

## 5. Kết quả v2 trên 4 clip mẫu (cũ → v2)

| Clip | Xuyên mesh thật lớn nhất (cm) | Tốc độ xoay |
|---|---|---|
| Hit 15F loop | khăn cổ 11,1 → 9,7; váy trước 1,5; khăn B 0,8 | váy 3,2 → 3,4°/F |
| Stick run 40F loop | váy trái 7,1 → 3,5; sau 4,3 → 0,7; khăn cổ 5,5 → 2,6; trước 7,7 → 7,7; **phải 0,1 → 5,2; khăn B 0 → 2,5** | váy 12 → **169°/F** |
| Death 30F | trước 9,0 → 6,8; khăn B 3,3 → 1,6; **sau 0,7 → 3,3** | váy 32 → 33 |
| Stun 76F loop | **trước 1,3 → 4,9 (f42)**; phải 1,6 → 2,0; còn lại ≤ 1 | váy 7,4 → 4,9; khăn cổ 5 → 23 |

Đợt này dùng `PARAMS_LOOP` và chỉ kiểm bằng số, chưa xem chuyển động bằng mắt.

## 6. Chưa giải được

- **Chạy, gối nhấc cao** (Stick run, đùi quét ~600°/s): tấm váy 2 đốt phải xoay 80–150° trong 1–2 frame; Euler nhảy 169°/F vì ry qua ±90. `euler_continuous` chưa đủ ở loop. Cần key theo quaternion / đổi thứ tự xoay, hoặc sửa tay váy trước.
- Váy trước giữa hai đùi nhấc: hai chế độ (trên đùi / trước đùi), nón cụt không đủ.
- Stun váy trước 4,9 cm ở f42: chưa rõ nguyên nhân.
- Hông trái khi đùi gập mạnh (StormGod f16) xuyên ~5 cm; khăn cổ vắt khăn B 4,6 cm (Hammer Hit f6–9): đề xuất sửa thân / vị trí khăn.
- Stick Death / Revive chưa làm lại vải.

## 7. Váy nhiều tà + bím tóc: mô phỏng tấm vải ngoài Frolvy (2026-12-24)

Phạm vi: chibi cầm trượng, váy 6 tà, 3 clip (kỹ năng, showcase có xoay, idle). Người dùng trả bản lò xo từng chuỗi: "tóc và váy vẫn cứng quá, chưa giống vải với tóc ngoài thực tế". Bản tấm vải: director duyệt, người order chốt 2026-12-25 ("Ổn rồi đấy"). Khối tóc lớn trên đầu vẫn cứng theo đầu, chỉ làm mềm bím.

- **Nguyên nhân cứng:** trễ gốc → ngọn chỉ 0–2F, cả vạt quay như tấm bìa; mỗi tà 3 đốt. Sửa: váy 4 đốt, bím 5 đốt; mô phỏng lưới 24 × 11 hạt (bím 13 hạt) rồi ép về xương. Trễ sau đó 4–8F.
- **Mép tà gãy chữ Z, tà idle đứng im:** bước va chạm đẩy riêng điểm ngang gối, và ghim tà vào đùi. Sửa: đẩy theo tỉ lệ chiều dài từ gốc (mở cả tà), chia 30–45% sang tà bên cạnh; idle dùng một độ đẩy cố định cả loop để giữ dao động. Biên độ ngọn 3° → 11°.
- **Chặn góc giữa hai đốt liền nhau**, phần dư chia cho hai đốt: ~13° idle / lúc đứng, ~23° lúc mạnh. Giới hạn từng đốt so với dáng nghỉ không chặn được chỗ gãy.
- **Người đứng rồi váy còn quật ("như có gió"):** tăng dần giảm chấn từ frame người dừng, nhưng chừa một nhịp trả lại nhỏ (hãm hết ngay thì váy lắng cùng lúc với người).
- **Cú cắm / hạ người:** cộng lực ra ngoài khi hông rơi, đỉnh sau cú chạm 2–4F, giảm lực ở phía vũ khí để tà nằm trong gậy.
- **Đoạn xoay:** tà phía gậy khép vào trong gậy (cách ~11 cm vì mesh dày hơn trục xương), nới ra trước khi đùi đưa lên.
- **Bím nhảy qua tay trong 2F sau cú xoay:** cho đi vòng trên vai 6–8F thay vì cắt thẳng qua tay.
- **Đo:** góc gập phải lấy giữa hai hướng đốt liền nhau; hiệu hai góc có dấu so với dáng nghỉ cho số ảo (báo 108° khi thật ≤ 23°).

## 8. Clip làm tay đã có (để tham khảo)

| Clip | Ghi chú |
|---|---|
| Hammer StormGod 0–57 (04/12) | 11 control; sửa riêng SkirtFront2 f36→f43 |
| Hammer Hit 16F loop (07/12) | Bộ `PARAMS_LOOP` được duyệt **cho riêng clip này**: váy 3,6–4,0 Hz ζ 0,70–0,65; khăn B 3,2–4,0 / 0,60–0,50; khăn cổ 3,4–4,6 / 0,80–0,65, kẹp 6°/14°. 15 control + khăn cổ, lệch ≤ 22 cm; clip 0,5 s gần cộng hưởng lò xo 3–4 Hz, váy phải bị đá ngược → `margin=1.0` |
| Hammer Stun 77F (07/12) | Bản "gió" bỏ; overlap mềm 2–2,8 Hz trước, va chạm sau → 6–15°, ≤ 4,5°/F; váy giữa trước rũ thẳng |
| Stick Hit 16F (12/12) | Khăn cổ dùng torso + mũ + khăn B |
| nhân vật bay áo rộng IdleShop 48F (30/11) | Idle, lò xo trễ nhịp tự tính |
| chibi pháp sư Attack (14/11) | Đòn nhanh quán tính × 1, giảm chấn 0,93; Showcase chậm × 3 / 0,97 |
