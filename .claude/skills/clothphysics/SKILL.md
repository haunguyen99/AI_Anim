---
name: clothphysics
description: "Làm physics / overlap cho vải (khăn, váy, áo choàng, đuôi, tóc dài, dải) trong Frolvy theo chuyển động nhân vật: mềm, trễ nhịp, khép vòng loop, không đè / lẹm mesh khác. Có kho vải ĐÃ DUYỆT của team (cóp được) + công cụ tổng quát cho rig bất kỳ. Dùng khi bố gõ /clothphysics hoặc nói làm physic vải, overlap vải, khăn / váy đè mesh, vải giật / cứng / thành gió, cóp vải giữa các anim."
---


> ## ĐỌC TRƯỚC (tóm tắt cập nhật 2026-12-16 — thắng các mục cũ nếu mâu thuẫn)
> 1. **Có clip cùng loại trong kho vải duyệt của team → CÓP, đừng mô phỏng lại** (mục 12: `tools/cloth_ref_apply.py`, dữ liệu `work/rpg2_hero/cloth_ref/*.json`). Sau khi cóp: khép loop, đo xuyên (`tools/cloth_eval.py`), chỉ sửa chỗ xuyên.
> 2. **Chưa có clip mẫu → mô phỏng** bằng `tools/cloth_generic.py` (mục 14, rig bất kỳ, tự dò chuỗi + capsule thân) hoặc `cloth_job.py` (Hero_Rig_V2, mục 9). Đối chiếu kết quả với bảng mốc 12.2: khăn phải SỐNG (biên độ 22–60°, sàn 13° ngay cả Idle), váy phải ÊM (≤ 3°/frame ở clip thường).
> 3. **Vải team KHÔNG phải lò xo thuần** (mục 13: độ khớp 0,38 / 0,36 / 0,16). Đừng tin bộ tần số nào là "chuẩn": chọn theo biên độ đích, chỉnh `amp` tới khi khớp bảng mốc; idle cần thêm sóng nền.
> 4. Mục 9 (chạy 40 file) và mục 11 (preset `soft` / `medium`) **đã bị bố bác ("quá tệ")**: không dùng làm mặc định. Mục 10 (nguyên nhân đè mesh, `collide_after`, `cloth_eval.py`) vẫn đúng.
> 5. Luôn: file gốc không đụng; cửa sổ Frolvy mở ở MÀN PHẢI, mỗi lần ít cửa sổ (≤ 5, bố làm việc ở màn trái); không dùng cổng 9877; báo thật phần chưa nhìn bằng mắt.

# /clothphysics: physics vải theo chuyển động nhân vật, không đè mesh

Gom từ mọi phiên đã làm vải (Hammer StormGod 04/12, Hammer Hit + Stun 07/12, Stick Hit 12/12, Lucky God / Nova idle 11/2026, Stick idle 11/12). Chi tiết số đo ở `.claude/skills/animation/knowledge/details/user_blocking.md` mục "Physics vải". Người dùng xưng "bố", Claude xưng "con", trả lời tiếng Việt, báo bằng số đo + 1 dòng việc cần bố xem.

## 0. Chọn cách làm theo loại clip

| Loại clip | Cách làm | Công cụ |
|---|---|---|
| Có thân chuyển động mạnh (đòn đánh, stun, chạy, death) | **Tự mô phỏng + va chạm mesh**, key từng frame lên control vải | `tools/frolvy_cloth_sim.py` |
| Clip LOOP (Hit 16F, run, stun loop) | Như trên nhưng `simulate_loop` (nhiều vòng, lấy vòng cuối) → khép vòng | `simulate_loop` + `write_keys(loop=True)` + `loop_seam.smooth` |
| Idle / thở nhẹ (thân gần đứng yên) | Lò xo trễ nhịp tự tính rồi đặt key, mỗi đoạn trễ hơn đoạn trước, **mỗi chuỗi lệch nhịp nhau** | script riêng, key thưa Catmull-Rom (xem mục 5) |
| Cần vải "bay bổng nhẹ" mà không lắc người | Chỉ tác động vải, không đụng thân / hông (user 26/11, 30/11) | như idle |

**Không dùng `jiggle` có sẵn của Frolvy** (đã thử 04/12 và 30/11): collider mặc định quá mỏng (đùi 6,9 cm so với mesh 14–16 cm) → xuyên 15–40 cm; kéo vải về dáng rig nên vải dính ngực rồi bay lên cùng tay, không có quán tính; lệnh bake có sẵn ghi nhầm vào xương (lệch 15 cm); khi người không lắc thì vải đứng im. Jiggle chỉ để xem nhanh, tắt trước khi key (`collect` tự tắt).

## 1. Trước khi làm (một lượt)

1. `tools/frolvy_port.py scene` / `mcp__frolvy__get_scene_info`: file đang mở, `*` chưa lưu, dải frame, rig có namespace không (vd `Hero_Rig_V2:`). Người dùng có thể đổi file giữa hai lượt.
2. Cổng: chỉ làm trên cổng được giao. Phiên khác dùng 9878/9879/9880: không đụng. Cần mở file khác để tham chiếu thì mở Frolvy phụ cổng riêng.
3. Liệt kê control vải: `CTL_ScarfA1-4_R`, `CTL_ScarfB1-3_R`, `CTL_SkirtBack1-2_M`, `CTL_SkirtSide1-2_R/L`, `CTL_SkirtFront1-2_M` (rig Hero_Rig_V2). Rig khác: xem joint skin của vải (`vertex_weights`), **xác nhận joint nào là đốt nào bằng cách xoay thử control rồi xem đỉnh nào di chuyển**. Có thể scene chỉ có chuỗi R (khăn B không có L).
4. **Lưu bản trước khi sửa**: pose library (`save_anim` / tên `<clip>_before_cloth_physics`) hoặc copy `.fv`. Người dùng hay đòi quay lại bản cũ → mỗi phiên bản vải một backup tên rõ.
5. Không đổi key thân đã duyệt. Vải là lớp cuối, làm sau khi thân chốt. Thân đổi thì chạy lại vải.
6. Control vải phải = 0 (hoặc dáng nghỉ) lúc `collect`. Đang có key sim cũ thì xoá key vải trước (`anim_ops clear`), nếu không `collect` đọc nhầm kết quả sim làm chuyển động nền. Control có xoay nghỉ ≠ 0 (ScarfA1 = 15.6/−16.2/2.8): sim ghi giá trị tuyệt đối nên giữ nguyên dáng nghỉ, không ép về 0.

## 2. Quy trình chạy (tools/frolvy_cloth_sim.py, chạy TRONG Frolvy qua `execute_code`)

```
exec(open('<repo>/tools/frolvy_cloth_sim.py').read(), globals())   # nạp lại bằng globals(), biến toàn cục giữ qua các lượt
NS = 'Hero_Rig_V2:'                    # nếu rig ref có namespace; bọc api bằng NSApi
data = collect(api, CHAINS_HAMMER, range(f0, f1+1))   # ~1 phút. chuyển động nền (control vải = 0)
add_weights(api, data, CHAINS_HAMMER)  # trọng số skin thật (sai lệch mô hình vs mesh < 1 cm)
collect_extra(api, data)               # elip hông, cầu bàn tay
fit_leg_caps(data)                     # nón cụt đùi / cẳng chân
collect_upper(api, data)               # trụ ngực + nón tay (cho khăn cổ)
collect_obstacles(api, data, [...], radius={'<mũ>':4,'<khăn B>':5,'<thân>':3})   # mesh mỏng / hở = đám cầu tại đỉnh
res = simulate(data, PARAMS_LOOP)      # clip thường
res = simulate_loop(data, PARAMS_LOOP, cycles=6)   # clip loop: in "lệch giữa 2 vòng cuối", phải ≈ 0
print(check(data, res, PARAMS_LOOP)); summary(data, res)   # độ xuyên + tốc độ góc, ĐỌC TRƯỚC khi ghi
write_keys(api, data, res, loop=True, smooth=2)    # clip thường: final_blend=3, smooth=1
loop_seam.smooth(api, nodes=[<control vải>])       # chỉ clip loop: chung tiếp tuyến mối nối
```
Ghi key xong **đọc lại mọi frame so với giá trị định ghi, sai số phải 0**. Tên thông số: dùng `PARAMS_LOOP` (bản mềm đã duyệt). `PARAMS_SOFT` ở cuối file bị phiên Stun ghi đè, đừng tin.

### Mô hình (hiểu để chỉnh đúng chỗ)
Mỗi tấm / đốt = đoạn xoay quanh điểm treo, độ dài giữ nguyên. Lực: lò xo kéo về "bám cứng theo thân + độ lệch đốt cha", giảm chấn, trọng lực **chỉ phần chênh so với dáng nghỉ f0**, 6 bước nhỏ / frame. Xoay đốt = cung ngắn nhất từ hướng nền sang hướng sim.

### Thông số đã duyệt
| Chuỗi | Tần số (Hz) | ζ | Góc tự do / khi va chạm | Va chạm với |
|---|---|---|---|---|
| Váy (back / side / front) | 3,6 – 4,0 | 0,70 – 0,65 | 30° / 55° | nón chân + elip hông (`legs`,`pelvis`) |
| Khăn B | 3,2 – 4,0 | 0,60 – 0,50 | 30° / 55° | mọi mesh (`all`,`pelvis`), contact `hard` |
| Khăn cổ ScarfA (loop) | 3,4 – 4,6 | 0,80 – 0,65 | **6° / 14°** | trụ ngực + tay + mũ + khăn B + thân (đám cầu) |
| Bản "cứng" cũ (bỏ) | 1,8 – 3,2 | 0,3 – 0,5 | 40–70° | — làm vải xuyên và bay quá |

Độ mềm: tần số thấp = bay nhiều và chậm; tần số cao + ζ cao = bám thân, nhẹ. Muốn "mềm hơn nhưng đừng đè" thì **giảm tần số một chút và giữ `maxang` nhỏ**, đừng nới kẹp góc khi va chạm (`S['hot']` làm sim không khép vòng, lệch 60 cm).

## 3. Chống đè / lẹm mesh (phần quan trọng nhất)

**Đo trên MESH đã skin, không đo bằng trục xương.** (User 13/11: "giáp vẫn ăn vào chân" sau khi báo đã kiểm đạt.) Đỉnh vải lấy bằng `mesh_data(posed=True)` + `vertex_weights`; lấy trọng số skin thật.

| Vật cản | Cách mô hình hoá | Vì sao |
|---|---|---|
| Đùi / cẳng chân | **Hình nón cụt** fit từ đỉnh chân (5 đoạn, percentile 85) | Pháp tuyến mesh chân thưa làm đổi dấu → báo xuyên ảo |
| Hông | Elip fit từ đỉnh Root_M trong khung Root | Váy bị đùi gập đỡ lên |
| Bàn tay | Cầu ≤ 11 cm | Tay quét qua váy |
| Ngực + cánh tay (cho khăn cổ) | Trụ elip theo khung Chest_M + nón cụt hai tay (`collect_upper`) | Mesh thân **hở cổ** → va chạm mesh không hội tụ (lệch 40–80 cm giữa 2 vòng) |
| Mũ, khăn B, thân (mỏng, hở) | **Đám cầu tại đỉnh** (`collect_obstacles`, bán kính 3–5 cm) | Tránh dấu pháp tuyến đổi → "xuyên ảo" 20–40 cm |

Luật đo:
- Độ xuyên = **tăng so với f0** (dáng nghỉ f0 có thể đã chạm 2 cm), cap 25 cm, chỉ tính 0,5–8 cm (sâu hơn là đổi dấu; ví dụ đỉnh gần giáp vai báo ±5 cm dù cách mặt 4,6–5,5 cm → coi là sai số đo).
- Đo toàn bộ frame, không đo vài frame; đo vải với **mọi** mesh: thân, mũ, búa, khăn khác, váy khác (khăn cổ chạm váy sau f12 ~1 cm từng bị bỏ sót).
- Mục tiêu đạt được: khăn ≤ 0,7 cm, váy ≤ 2,5 cm, khăn cổ vs mũ ≤ 1,3 / thân ≤ 1,7 cm. Chỗ không giải được: nói thật (hông trái f16 xuyên ~5 cm khi đùi gập mạnh, đỉnh vải sát thắt lưng nên xoay không đủ; khăn cổ vắt khăn B 4,6 cm f6–9) → báo bố, đề xuất sửa thân / đổi vị trí khăn, không giấu.
- Va chạm: váy = lực phạt + giảm chấn tiếp xúc + đẩy cứng khi sâu > 3 cm (cap 1,2 cm / bước). Khăn = xoay đốt bình phương tối thiểu (cap 1,5 cm). **Đừng đẩy cứng xoay cả chuỗi mỗi bước** (tấm văng ngang 80° rồi kẹt). Đỉnh cách điểm treo < 6 cm bỏ khỏi bài toán (xoay không giải được).
- Mesh giáp / thân trên làm vật cản trực tiếp: **KHÔNG** (dấu đổi, đẩy tấm kẹt ở góc tối đa).

### Cách va chạm khi vải "thành gió" (user 07/12)
Lò xo cứng + va chạm cứng trong vòng mô phỏng làm khăn quẫy 20–35° và đổi chiều 7–12 lần. Cách sửa đã chạy tốt: **chạy overlap TRƯỚC với lò xo mềm (2–2,8 Hz), giảm chấn cao, không va chạm; rồi xử lý va chạm SAU** (mỗi frame mỗi chuỗi, đẩy nhẹ ra khỏi mesh) → biên độ 6–15°, tối đa ~4,5°/F, gần như không đổi chiều qua lại.

## 4. Chẩn đoán theo lời góp ý của bố

| Bố nói | Nguyên nhân thường gặp | Sửa |
|---|---|---|
| "Vải cứng như gỗ / đứng im" | Jiggle Frolvy; hoặc lò xo quá cứng; thân không lắc nên không có lực | Tự tính lò xo trễ, hạ tần số, tăng gain; idle thì dùng trễ nhịp theo thân (mục 5) |
| "Bị thành gió, quẫy" | Lò xo 3–4 Hz + va chạm cứng đẩy qua lại | Overlap mềm trước, va chạm sau (mục 3); đo số lần đổi chiều |
| "Mềm nhưng quá mạnh" | Biên độ lớn, hoặc key ghi hỏng (khăn bay 83 cm) | Kẹp `maxang` 6°/14° cho khăn cổ; **đọc lại key mọi frame** |
| "Vẫn đè mesh" | Thiếu vật cản (mũ, khăn B, tay…), đo bằng xương, hoặc đo ít frame | Thêm vật cản đúng loại (mục 3), đo lại mesh thật mọi frame |
| "Khi người ngả sau thì khăn phải bay ngược về trước chứ sao bay lên cùng tay" | Vải bám dáng rig (dính ngực) → không có quán tính | Sim treo tự do từ điểm gắn, gốc chạy theo ngực; người đi tới thì vải bị bỏ lại |
| "Váy giữa trước ngả sang phải, phải rũ thẳng xuống" | Va chạm đẩy ngang tới 32° | Rũ thẳng theo hướng Idle, chạm đùi thì chỉ cho vẩy về phía trước, không đẩy ngang (xoay ≤ 18°, ≤ 2,8°/F) |
| "Giật ở frame a–b" (SkirtFront2 f38–42) | Va chạm đẩy ngang rồi bật lên trong 3 frame | Cắt đoạn đó, nội suy theo trục chính (rx smoothstep f36→f43), ry/rz về 0, đo xuyên lại |
| "Giật đầu / cuối loop" | Vận tốc hai đầu nối vòng không liên tục (vị trí đã khớp) | `loop_seam.smooth`; đo vận tốc mọi kênh ở f_cuối → f0, không chỉ vị trí |
| "Cuối clip vải quá đà / về nhanh" | Vải không khép vòng mềm; thân thoát nhanh hơn lúc vào | Khép vòng mềm, soft-limit quá đà; warp thời gian chỉ áp lên thân chậm, KHÔNG lên kênh dao động nhanh |
| "Vải xung quanh giống nhau, không tự nhiên" | Mọi chuỗi cùng pha | Mỗi chuỗi một độ trễ / tần số riêng; đốt sau trễ hơn đốt trước |
| "Đầu vải joint7 rung bần bật" | Key lệch ngẫu nhiên vài độ giữa frame (lỗi đặt key) | Viết lại key theo kiểu chuỗi lớn, đo giật ngang các chuỗi khác |
| "Vải xòe ra khi hạ người thở" | Mọi chuỗi cùng xòe một lúc | Lệch nhịp nhau, nhẹ đi |

## 5. Vải idle / nhịp thở (không mô phỏng va chạm)

Rút từ Lucky God (30/11), Stick Idle (11/12):
- Vải **trễ hơn thân rõ rệt**, mỗi đốt trễ hơn đốt trước: khăn dài A đốt đầu ~8F → đốt cuối ~14F; khăn B 7–11F; váy 5–7F.
- Mỗi chuỗi lệch nhịp / biên độ khác nhau. Hít nhanh hơn thở ra nhẹ (không sin đều).
- Đường chuyển động: lên và xuống đều nhau, đỉnh / đáy bo tròn, không đứng lâu ở đỉnh (bản "lên chậm, đứng đỉnh, nhả nhanh" làm cảm giác mệt).
- Biên độ tham khảo (Lucky God, vải to): vải hông quét ~16 cm ngang, ~14 cm tới lui; vải lưng ~23 cm, vung quá tay rồi về; vải nhỏ nhẹ hơn (~10 / 9 cm).
- Key **thưa + tiếp tuyến Catmull-Rom** (`set_key_tangent(path,f,slope,slope,False)`, slope = (vn−vp)/(2·bước)·fps, slope là **mỗi giây**), đo gia tốc max; key dày + hai đầu loop một phía = giật.
- Loop: frame cuối = frame đầu, không để clip 200F lặp nhiều vòng (user 26/11, 30/11 hỏi "loop nhiều lần?"): chỉ một vòng.

## 6. Bẫy kỹ thuật (đã mất công vì)

- **Ghi key sau `loop_seam.smooth`**: control đã có infinity = cycle, `set_attr` + `set_key` ghi sai frame (khăn bay 83 cm). Trước khi ghi lại: `api.set_infinity(path,'constant','constant')` mọi kênh, ghi xong mới `smooth`. Luôn đọc lại.
- `api.move_key` trên kênh KHÔNG có key ở frame đó âm thầm trả False hoặc phá key khác → `select` + `set_key` mọi frame trước, rồi `move_key`; kiểm giá trị trả về; quét lại danh sách frame key sau mỗi lượt.
- `set_attr` trên kênh đã có key GHI ĐÈ key tại frame hiện tại (nhớ khôi phục).
- `set_key()` tạo luôn key tx/ty/tz = 0 cho control. Xoá hết key một kênh làm kênh chết, để nguyên.
- Frolvy không có numpy: Python thuần. Motion trail làm `set_attr` chậm gấp chục lần → xoá trail khi mô phỏng / giải.
- `delete_jiggle/delete_collider` nhận LIST. Scene mở bằng rig ref đường dẫn máy khác sẽ rỗng → `api.replace_reference`.
- Additive layer trên vai/scapula: delta Euler có liên kết, đừng ghi từng kênh; vải thì ghi thẳng Base control (không qua layer) nhưng vẫn backup. Không xoá layer có key (segfault).
- **Không dùng `jiggle` đã bake của Frolvy**; không playblast khi chưa được yêu cầu; không xuất FBX khi bố chưa nói "chốt". Muốn xuất: anim-only, vải đã nằm trong key xương.
- Clip rất ngắn (16F, 0,5 s) mà thân chuyển 2 Hz gần cộng hưởng lò xo 3–4 Hz: váy bên phải bị đá ngược 2 frame (rz −17°) → `margin=1.0` cho váy.
- Nhiều phiên cùng sửa `frolvy_cloth_sim.py`: kiểm tên tham số bằng cách in thử trước khi chạy; thêm tham số mới dưới tên mới, đừng ghi đè tên cũ.

## 7. Kiểm và báo cáo

Trước khi báo "xong":
1. `check` → độ xuyên từng chuỗi (cm, frame xấu nhất), `summary` → biên độ + °/F lớn nhất. Đạt: ≤ ~8°/F, không đổi chiều dồn dập.
2. Clip loop: hai vòng cuối lệch ≈ 0, f_cuối = f0, vận tốc hai đầu nối khớp.
3. Đo mesh thật (BodyField trên mesh đã skin) với thân, mũ, búa, khăn khác, váy khác, mọi frame.
4. So lớp vải bật / tắt: chỉ control vải đổi, key thân không đổi.
5. Lưu backup `<clip>_cloth_physics_vN` vào pose library.
6. Chưa xem bằng mắt thì **nói thật** ("chỉ kiểm bằng số đo, chưa xem chuyển động"). Không tự chốt đạt.

Báo cáo bằng lời thường (không thuật ngữ): vải nào, bay bao nhiêu độ / cm, chỗ nào còn chạm mấy cm ở frame nào, bản backup tên gì, bố cần xem frame nào. Hỏi một câu nếu mơ hồ ("bên trái" là trái nhân vật hay trái màn hình; "bản cũ" là bản nào).

## 8. Ví dụ đã làm

| Clip | Kết quả |
|---|---|
| Hammer StormGod (9878, 0–57), 04/12 | 11 control; v2 mềm; xuyên 0,5–5 cm (hông trái f16 5 cm); v2b sửa SkirtFront2 |
| Hammer Hit (9879, 16F loop), 07/12 | 15 control + khăn cổ; v3 khăn cổ nhẹ, lệch ≤ 22 cm; mũ ≤ 1,3, thân ≤ 1,7, khăn B 4,6 (f6–9) |
| Hammer Stun (9878, 77F), 07/12 | bản "gió" bỏ, overlap mềm trước, va chạm sau; váy giữa trước rũ thẳng |
| Stick Hit (9879, 16F), 12/12 | 15 control; khăn cổ bỏ vật cản body gốc, dùng torso + mũ + khăn B, 3,4–4,6 Hz |
| Lucky God IdleShop (v5→v9), 30/11 | idle: lò xo trễ nhịp tự tính, joint4 R/L, joint1 M, joint7; loop 48F |

Việc nên làm tiếp (chưa có): Stick Death / Revive chưa sim lại vải; chưa có bước tự kiểm bằng playblast trước khi bố xem; `frolvy_cloth_sim.py` chưa có hàm "va chạm sau" (mục 3) thành lệnh một bước.

## 9. Chạy một lệnh cho cả file (2026-12-16, `tools/cloth_job.py` + `tools/cloth_batch.py`)

Dùng khi bố giao "nối rig V2 mới + làm lại vải cho các file anim":
```
~/.venvs/ai_anim/bin/python -I tools/cloth_job.py <cổng> "<file nguồn .fv>" "<file ra .fv>" [--kind loop|oneshot|auto] [--floor 20]
      [--over '{"SkirtFront":{"freq":[4.2,4.6],"maxang":45}}'] [--radius '{"char_main_t2_hood":5}'] [--keep-open] [--redo]
```
Lệnh tự: mở cửa sổ Frolvy riêng ở `<cổng>` → `replace_reference` nối rig `Hero_Base/Hero_Rig_V2.fv` (giữ namespace cũ: Hero_Rig_V2 / Hero_Rig_Lyre / Hero_Rig_V3_Anim) → xoá key vải (chỉ giữ anim người) → lưu file ra → mô phỏng vải 2 giai đoạn (khăn B + 5 váy, rồi khăn cổ với vật cản mũ + khăn B) → `resolve` từng frame cho chuỗi còn xuyên > 3 cm (chỉ nhận nếu bớt xuyên và không giật hơn) → đo xuyên mesh thật → lưu → ghi `<file ra>.cloth.json`. File gốc không đụng.
- Tự dò loop (đầu = cuối) hay one-shot; death / revive tự đặt sàn 20 cm. Mỗi chuỗi thử 3 bộ tham số, giữ bộ tốt nhất (loop phải hội tụ < 1 cm).
- `--redo`: mở lại file ra, chỉ chạy lại phần vải (có thể kèm `--over` / `--radius`).
- Bẫy: cổng không có cửa sổ thì `frolvy_port.py` âm thầm nối sang 9877 (cửa sổ của bố). Luôn dùng cổng riêng, `cloth_job.py` đã chặn 9877 và kiểm cổng đang nghe.
- Python trong Frolvy bị chặn ghi file ngoài /tmp và ~/.frolvy: báo cáo JSON do `cloth_job.py` ghi ở ngoài.
- `check` trên mesh thân hở (ScarfB "all") hay báo ảo vài chục cm; số đáng tin là `mesh_real` + nhìn bằng mắt. Clip chạy / nhấc chân cao (váy trước, váy bên trái) vẫn xuyên 10–14 cm sau resolve: nói thật, đề xuất sửa tay.

## 10. Bài học lần 2 (2026-12-16, đo trên Hammer Hit / Stick run / Hammer Death / Lyre Stun; đang ghi dần)

Cách đo mới (chạy NGOÀI Frolvy, nhanh): trong Frolvy chạy `collect` + `add_weights` + `collect_extra` + `fit_leg_caps` + `collect_upper`, `pickle.dump(data)` ra /tmp (Frolvy cho ghi /tmp), rồi nạp pickle bằng `~/.venvs/ai_anim/bin/python` (numpy có sẵn) và chạy `simulate` / `collide_after` offline (~10–30 s một clip thay vì 3–8 phút). Đo xuyên THẬT: số đỉnh vải nằm trong mesh thân bằng **winding number** (tổng góc khối, ngưỡng 0,5, chịu được lưới hở) + khoảng cách tới mặt gần nhất, trừ độ sâu ở f0; không dùng dấu pháp tuyến, không chặn 8 cm. Bẫy: khăn cổ sát lỗ cổ của thân nên winding ~0,5 → số khăn cổ kém tin; váy / khăn B thì tin được.

Nguyên nhân đã chứng minh bằng số:
1. **Vật cản sai kích thước làm vải bị đẩy ảo.** (a) Cầu bàn tay `collect_extra` = bán kính 18–25 cm đặt TẠI cổ tay (đo từ mọi đỉnh Wrist/Middle/Thumb) – thực tế bàn tay nằm ~10 cm trước cổ tay, r ≈ 11–13. Cầu 18 cm che cả hông / khăn B khi tay buông: ở Hammer Hit (clip nhẹ) khăn B bị đẩy 50–100° khỏi dáng tự do (tự do chỉ 5–12°). Sửa: `fit_hands2` (tâm = cổ tay + off × hướng cẳng tay, r pct85) → khăn B còn 6–16°. (b) `fit_leg_caps` lấy MỌI đỉnh chân có hình chiếu trong đoạn xương, tại frame đầu của clip: f0 là pose chạy (Stick run, gối gập) thì cẳng chân lọt vào ô của đùi → bán kính đùi 40–43 cm (đúng ~15). Sửa: gán đỉnh theo joint skin chủ yếu (đùi = Hip_*, cẳng = Knee_*/Ankle_*/Toes_*), kẹp bán kính ≤ 22.
2. **Va chạm đặt TRONG vòng lò xo + kẹp góc + 3 bộ tham số** làm phản ứng vải mất quan hệ với chuyển động thân. Đo tương quan vị trí đầu vải với phản ứng tự do (lò xo không va chạm, không kẹp): Stick run bản cũ −0,12…0,61 (váy trước −0,12, váy hông trái 0,17); góc đốt váy trước 109° trong khi tự do chỉ 35°. Hit (nhẹ) váy hông trái 0,41. Tức là vải "quẫy" ở clip nhẹ vì va chạm cứng bật lên bật xuống, và "lặng" ở clip mạnh vì `maxang` 30/55° bão hòa.
3. Chạy loop 6 vòng chưa hội tụ chỉ vì phi tuyến (kẹp góc + va chạm); lò xo tự do là tuyến tính và tắt dần (ζ 0,6 × ω 20 rad/s trong 1,3 s/vòng) nên hội tụ ngay sau 2–3 vòng; va chạm xử lý sau theo vòng kín nên f_cuối = f0 chính xác (lệch 0,00 cm).
4. **Clip có layer anim (Stick run: Base + run_from_lyre + run_stick_adjust) làm batch cũ hỏng.** `clear_keys_cloth` chỉ xoá key ở layer 0; layer override `run_from_lyre` giữ 3690 key vải của Lyre → (a) `collect` đọc chuyển động nền kèm vải cũ (control vải ≠ 0 lúc collect), (b) key vải mới ghi ở Base bị layer override che, mở lại file vẫn thấy vải cũ (đo: xoay control trước = sau, lệch 0,0). Sửa: xoá key vải ở MỌI layer rồi ghi ở Base. Quét 40 file: chỉ 5 file có layer phụ (Stick run: 123 key vải ở layer 1; Book revive + revive_v2: 9 key; Book stun, Lyre Idle: layer phụ không có key vải) → chỉ Stick run và Book revive(_v2) bị ảnh hưởng.
5. **Bẫy kiểm tra "đã ghi chưa"**: sau khi ghi key phải mở lại file (hoặc đọc composite) và so với giá trị định ghi; `list_keys` ở layer 0 vẫn thấy key mới dù layer override che nó.
6. **Ba bộ tham số + kẹp góc làm "lực không đều".** `ScarfA` kẹp 6°/14°: phản ứng tự do của khăn cổ là 21° (Hit), 8–19° (Stun) nhưng **56–136° (Stick run)** → khăn bị nén còn ~30% ở clip nhẹ, ~100% ở Stun, ~5% ở clip chạy: đúng "chỗ thân động mạnh vải lặng, chỗ nhẹ vải quẫy". Cách mới: MỘT bộ tần số / ζ cho mỗi loại vải (bảng dưới), biên độ tỉ lệ tuyến tính với gia tốc thân, loại vải nhẹ (khăn cổ) thì nhân `amp` 0,5 (tuyến tính, không kẹp).

### Cách mới (v2): `free_response` rồi `collide_after` (tools/frolvy_cloth_sim.py; `cloth_batch.run_cloth(v2=True)` là mặc định)
1. `free_response(data, PARAMS_LOOP, loop, amp={'ScarfA':0.5})`: lò xo không va chạm, `maxang`=150 chỉ để chặn nổ, `simulate_loop` 3 vòng (tuyến tính nên hội tụ).
2. `collide_after(data, res, PARAMS_LOOP, loop, collide=COLLIDE_V2)`: mỗi frame xoay từng đốt (trên xuống, bình phương tối thiểu, ≤ 7°/bước) cho đỉnh mẫu ra khỏi vật cản; giữ pose ít xuyên nhất; ứng viên thứ hai = "giữ hiệu chỉnh frame trước nhưng nhả ×0,7" (không có thì váy lật qua lại giữa "trên đùi" / "trước đùi", giật 40–50°/F; có "nhớ" mà không nhả thì dính mãi); rồi làm mượt hiệu chỉnh theo thời gian (vòng kín nếu loop) và đẩy lại phần dư. Loop khép vòng đúng (f_cuối = f0, lệch 0,00 cm).
3. Vật cản chỉ dùng hình đơn giản (`COLLIDE_V2`: ngực+tay `torso`, hông `pelvis`, chân `legs`; khăn cổ thêm đám cầu mũ + khăn B). Không dùng lưới thân hở. Lề `margin` 1,0 cm (mắt không thấy); độ sâu cho phép = độ sâu ở f0.

Bảng tham số v2 (không đổi theo clip; chỉ `over=` khi bố đòi):
| Chuỗi | Tần số (Hz) | ζ | amp | Vật cản (sau) |
|---|---|---|---|---|
| Váy (back / side R,L / front) | 3,6 – 4,0 | 0,70 – 0,65 | 1,0 | chân + hông |
| Khăn B | 3,2 – 4,0 | 0,60 – 0,50 | 1,0 | ngực+tay, hông, chân |
| Khăn cổ ScarfA | 3,4 – 4,6 | 0,80 – 0,65 | 0,5 | ngực+tay, hông, mũ, khăn B |

### Bẫy mới
- `data['hands']` cũ (cầu cổ tay r 18–25) và `fit_leg_caps` cũ làm sai vật cản: nếu sửa `collect_extra` / `fit_leg_caps` hãy in bán kính ra xem (đùi ~14–18, cẳng 8–12, bàn tay ~11–13 cách cổ tay ~10 cm).
- Đo xuyên bằng proxy (`collide_after` in "còn xuyên"): chân nhấc cao (Stick run, đầu gối 70–74 cm) vẫn báo 10–14 cm ở váy trước / váy hông trái dù mesh thật chỉ ~4–5 cm: proxy không bám đúng mesh khi đùi gần ngang. Tin số mesh thật.
- Tấm váy 2 đốt không thể ôm đùi khi đùi nhấc gần ngang và quét 600°/s: váy trước phải xoay 80–120° trong 1–2 frame; nhả từ từ + nhớ frame trước chỉ bớt giật chứ không hết (xem "chưa giải được").
- Frolvy chạy lệnh nhiều lần liên tiếp trong một cửa sổ: `open_scene` bị từ chối khi scene đã sửa; mỗi clip một cửa sổ mới (`cloth_launch.sh kill <cổng>` rồi mở lại).
- `tools/cloth_eval.py <cổng> "<file.fv>"`: đo một file (xuyên thật, tương quan với phản ứng tự do, độ/frame, lệch loop) trong ~30–60 s, không sửa file.

### Số đo trước → sau (2026-12-16, đo bằng `tools/cloth_eval.py`; xuyên = cm tăng so với f0 trên mesh thật, winding number)
Xuyên mesh thật lớn nhất (cm): Hit 15F loop: ScarfA 11,1 → 9,7 (số khăn cổ kém tin, sát lỗ cổ), váy trước 1,5 → 1,5, khăn B 0,8 → 0,8. Stick run 40F loop: váy hông trái 7,1 → 3,5, váy sau 4,3 → 0,7, khăn cổ 5,5 → 2,6, váy trước 7,7 → 7,7, váy hông phải 0,1 → 5,2 (tệ hơn), khăn B 0,0 → 2,5. Death 30F: váy trước 9,0 → 6,8, khăn B 3,3 → 1,6, váy sau 0,7 → 3,3. Stun 76F loop: váy trước 1,3 → 4,9 (tệ hơn, f42), váy hông phải 1,6 → 2,0, còn lại ≤ 1.
Tương quan với phản ứng tự do (1 = vải đúng luật; trước → sau): Hit khăn cổ −0,02 → 0,27, váy hông trái 0,40 → 0,75; Stick run −0,46…0,11 → 0,44…0,87 (váy trước 0,14); Death 0,26…0,94 → 0,50…0,90 (khăn cổ 0,26 → 0,76); Stun ≈ không đổi (0,32–0,99).
Hội tụ loop: bản cũ lệch 2,4–26 cm giữa hai vòng cuối ở Stun / Stick run (SkirtSide_L 26 cm); v2 lệch 0,00 cm (loop khép vòng bằng cách giải theo vòng kín).
Tốc độ xoay Euler lớn nhất (độ/frame, trước → sau): Hit váy 3,2 → 3,4; Stun váy 7,4 → 4,9, khăn cổ 5 → 23 (không còn kẹp 6/14°); Death váy 32 → 33; **Stick run váy 12 → 169, góc 432°: xấu hơn nhiều** (xem dưới).

Chưa giải được (nói thật với bố):
- **Stick run (đầu gối nhấc 70–74 cm, đùi quét ~600°/s)**: váy trước và hông trái vẫn xuyên 4–8 cm và tấm váy phải xoay 100–150° trong 1–2 frame; số Euler nhảy 169°/F vì góc đốt đi qua điểm kỳ dị (ry = ±90). `euler_continuous` đã thêm vào `write_keys` nhưng ở loop bị bỏ lại khi frame cuối không còn trùng frame đầu → chưa hết. Cần: dựng key theo quaternion / đổi thứ tự xoay control, hoặc sửa tay váy trước.
- Váy trước giữa hai đùi nhấc (Stick run, Death): bài toán hai chế độ (trên đùi / trước đùi), proxy nón cụt không đủ; đây là giới hạn của "một tấm 2 đốt".
- Khăn cổ so với lỗ cổ: winding number không tin được; vẫn phải nhìn bằng mắt. Chưa xem chuyển động bằng mắt ở bất kỳ clip nào trong đợt này (chỉ số đo).
- Stun váy trước 4,9 cm f42 (v1 1,3): chưa dò nguyên nhân (nghi do ứng viên "nhớ frame trước").
- Chạy lại cả 40 file: ~1–3 phút / file (cũ 1,3–13 phút), ~70 phút một cổng hoặc ~25 phút trên 3 cổng; chưa nên chạy cho tới khi bố xem 4 file mẫu ở work/rpg2_hero/cloth_fix/ và Euler của clip chạy được sửa.

## 11. Vải mềm đúng nhịp physics (2026-12-16, bố: "vải còn cứng, chưa mềm, nhịp chưa loop giống physics thực tế")
- **Gốc của "cứng":** `PARAMS_LOOP` cũ là 3,2–4,6 Hz, ζ 0,5–0,8 = lò xo cứng + giảm chấn nặng → vải bám thân, ít trễ, không quá đà. Va chạm đã chuyển ra sau (v2) nên không còn là lý do.
- **Bộ mềm thật (đã thêm `PRESETS` trong `tools/cloth_batch.py`, chạy `cloth_job.py ... --preset soft|medium`):** vải thật = tần số thấp, giảm chấn thấp, đốt càng xa càng chậm.
  | Chuỗi | soft (Hz / ζ) | medium (Hz / ζ) |
  |---|---|---|
  | Khăn cổ ScarfA (4 đốt) | 1,5→2,4 / 0,25→0,18, amp 0,7 | 1,8→2,7 / 0,30→0,22, amp 0,6 |
  | Khăn B (3 đốt) | 1,6→2,2 / 0,25→0,20 | 1,8→2,4 / 0,30→0,24 |
  | Váy (2 đốt) | 2,0→2,4 / 0,30→0,27 | 2,3→2,8 / 0,34→0,30 |
- Clip loop vẫn khép vòng vì lò xo tự do tuyến tính (simulate_loop nhiều vòng, lấy vòng cuối): `loop_diff` 0,0 cm ở cả hai bộ.
- Hạn chế: bộ soft làm khăn cổ vung rộng (đốt 3–4 xoay 60–85°, bước tới 100°/frame ở Hit vì Euler); nếu thấy quẫy thì dùng medium hoặc giảm `amp` (không kẹp góc).
- Đánh giá "mềm" bằng mắt: nhìn vải TRỄ sau thân 1–3 frame, quá đà 1–2 nhịp rồi lắng, không đứng yên cùng thân. Chụp cửa sổ Frolvy toàn màn quá nhỏ để xem vải; phải zoom viewport.


## 12. CHUẨN VẢI ĐÃ DUYỆT CỦA TEAM (thu từ file thật trong .../RPG2/Hero, 2026-12-16) — dùng làm mốc, KHÔNG tự đoán
Bố gạt bản làm hàng loạt ("quá tệ") và yêu cầu lấy dữ liệu các phiên / file đã ưng ý. Đã đọc cả 40 file anim gốc (chỉ đọc, không lưu) bằng `tools/cloth_ref_run.py` → `work/rpg2_hero/cloth_ref/*.json` (xoay 15 control vải + 69 control thân + đầu mút vải + ma trận Root/Chest/Head mọi frame), phân tích bằng `tools/cloth_ref_analyze.py`.

### 12.1 Phát hiện chính
1. **Vải "ưng ý" của team là một bộ dùng chung, cóp qua các hero**: `Lyre Death = Book dead`, `Lyre Hit = Book hit`, `Lyre Stun = Book stun` (dữ liệu vải giống từng con số); Hammer Stun / Hit ≈ cùng gốc. Các clip đã xuất FBX (Book 9 file, Hammer 12 file ngày 12-10; Lyre 6 + Stick 7 file ngày 12-14) là mốc "duyệt". Quy trình team: **cóp vải clip cùng loại / cùng số frame rồi chỉnh**, không mô phỏng lại từ đầu.
2. **Vải của team là key dày mỗi frame (k = 1,0 key/frame/kênh)**: bake từ mô phỏng hoặc vẽ tay, không thưa.
3. **Hai nhóm vải có tính cách khác nhau** (đây là chỗ máy làm lệch "lực không đều"):
   - **Khăn (ScarfA, ScarfB) rất sống**: ngay cả Idle biên độ 22–31°, Hit 35–42°, Stun 33–38°, Death 58°, Run 58–60°. Đầu khăn lệch 13–60 cm trong khung ngực.
   - **Váy (Back/Side/Front) điềm tĩnh**: Idle 9–11° (Front 20°), Hit 8–16°, Stun 6–22°, độ/frame chỉ 1–3 (Run 5–6, Death 5–15).
   Bản máy làm ngược: khăn bị nén (biên độ chỉ 0,5–0,75 ×), váy lại vung to và giật (1,2–1,8 × biên độ, 1,2–2,5 × độ/frame). → khăn cần BIÊN ĐỘ LỚN + trễ, váy cần ÊM + ít giật. Idle: khăn máy 2° so với 31° của team = "cứng".
4. Trễ so với thân: 1–3 frame (Hit 3, Stun 1, Run 3, Move 3–6). Đảo chiều/giây: khăn Hit 5, Move 7, Stun 1–2, Idle 0,2; váy Hit 3–4, Stun ≈ 0, Idle 0. Không "quẫy" quá 7 lần/giây.

### 12.2 Bảng mốc theo loại clip (đỉnh: a = biên độ °, s = độ/frame tối đa, e = cm đầu vải lệch; mỗi ô = khăn A / khăn B / váy)
| Clip (team) | frame | ScarfA a / s / e | ScarfB a / s / e | Váy (Back, Side, Front) a / s |
|---|---|---|---|---|
| Idle (Book idle_v2, loop) | 41 | 31 / 3 / 17 | 22 / 2 / 13 | 9–11 / 1 ; Front 20 / 2 |
| Hit (Book hit) | 15 | 42 / 19 / 36 | 35 / 9 / 25 | 8–16 / 2–3 |
| Stun (Book stun, loop) | 77 | 33 / 5 / 20 | 38 / 6 / 18 | 6–22 / 1–3 |
| Death (Book dead) | 31 | 58 / 18 / 53 | 58 / 12 / 62 | 42–61 / 5–15 |
| Revive (Book revive_v2) | 29 | 32 / 8 / 31 | 42 / 9 / 49 | 0–30 / ≤6 |
| Run (Book run_V2, loop) | 21 | 60 / 17 / 32 | 58 / 17 / 35 | 16–20 / 5–6 ; Front 48 / 13 |
| Move (Hammer Move_v2, loop) | 31 | 54 / 20 / 38 | 23 / 9 / 18 | 29–40 / 6–10 ; Front 83 / 31 |
| Attack (Book attack_V2) | 49 | 116 / 68 / 52 | 58 / 30 / 51 | 21–58 / 3–20 |
| Skill (Book skillfv_V2) | 83 | 74 / 28 / 54 | 86 / 23 / 51 | 20–50 / 5–10 |
Mọi con số đo trên file thật (`cloth_ref_analyze.py`). Mô phỏng của mình phải rơi trong khoảng này theo loại clip; ra ngoài thì chỉnh biên độ (`amp`), không chỉ tần số.

### 12.3 Quy trình mới (thay mục 2, 9 khi làm clip mới)
1. **Có clip cùng loại, cùng số frame trong kho (bảng trên) → COPY vải đã duyệt**: `tools/cloth_ref_apply.py` (`apply_ref(api, ns, 'work/rpg2_hero/cloth_ref/Book__anim_hero_book_hit.json', f0, f1, gain)`; co giãn thời gian tuyến tính; ghi key dày mọi frame, xoá vải cũ ở MỌI layer trước). Thử trên Stick Hit (từ Book hit): xuyên mesh thật ≤ 1,6 cm (váy trước 1,5, váy trái 1,6, khăn 0,7–1,3), biên độ khăn 44° / 35°, váy 9°, ≤ 16°/F — tốt hơn bản máy (tương đương xuyên, nhưng đúng biên độ team). Còn lệch đầu/cuối loop 10,6 cm khi số frame khác (15 → 16): phải khép vòng mối nối sau khi copy (`loop_seam.smooth` / ép f_cuối = f0 + tiếp tuyến chung).
2. Sau copy: đo xuyên thật (`tools/cloth_eval.py`), chỉ sửa chỗ xuyên bằng `collide_after` (đẩy ra liên tục), KHÔNG mô phỏng lại toàn bộ.
3. **Chưa có clip mẫu** (clip mới hẳn): mô phỏng bằng `cloth_job.py`, rồi đối chiếu với bảng 12.2: khăn thiếu biên độ → tăng `amp` hoặc hạ tần số; váy vượt độ/frame → tăng giảm chấn / giảm `amp`. Tự dò: `python3 tools/cloth_ref_analyze.py __sim` in cùng thước đo cho file máy làm.
4. Báo bố bằng bảng "máy so với chuẩn team" thay vì chỉ số xuyên.

### 12.4 Việc sai đã mắc (đừng lặp)
- Mục 9/11 (chạy 40 file bằng `PARAMS_LOOP` / preset `soft`, `medium`) **không đối chiếu với vải team**: đoán tần số, kết quả khăn thiếu sống, váy giật — bố: "làm quá tệ". `PRESETS` trong `cloth_batch.py` chưa có bằng chứng, đừng dùng làm mặc định.
- Thay vải đã duyệt bằng vải máy mà không so số: các file Book / Hammer / Lyre gốc ĐÃ có vải duyệt, phần cần là cóp anim người sang rig mới (giữ nguyên vải team nếu rig cùng control), không làm lại.
- Bản 40 file trong `work/rpg2_hero/cloth_test` là bản máy (kém hơn chuẩn); giữ để so sánh, không giao.

## 14. LÀM VẢI CHO NHÂN VẬT / ANIM KHÁC (không chỉ hero RPG2) — `tools/cloth_generic.py` (2026-12-16)
Bố: "phân tích học hỏi để làm cho nhiều anim vải khác chứ không chỉ các con hero đấy". Các công cụ ở mục 2/9 gắn cứng với Hero_Rig_V2 (tên control, mesh `char_main_t2_*`, joint10/11/13…, nón chân Hip_L…). Bản tổng quát bỏ hết phần đó:
```
exec(open('<repo>/tools/cloth_batch.py').read(), globals()); exec(open('<repo>/tools/cloth_generic.py').read(), globals())
ns = '<namespace rig>'        # '' nếu rig nằm thẳng trong scene (pet, Windy…)
ch  = auto_chains(api, ns)    # tự dò chuỗi vải
rep = run_generic(api, ns, ch, loop=True, obstacles=['<mesh mũ / khăn khác / vũ khí nếu cần>'])   # mô phỏng tự do + va chạm capsule + ghi key
```
- **Dò chuỗi (`auto_chains`)**: theo quy ước Frolvy `DEF_<Tên><i>_<L|R|M>` + `CTL_<Tên><i>_<side>`; họ nào có tên không thuộc xương chuẩn (Root/Hip/Spine/Chest/Arm/Leg/Finger…) và ≥ 2 control liên tiếp là chuỗi vải; đầu mút = `DEF_<Tên>End_<side>`, hoặc xương DEF kế cuối, hoặc xương DEF cuối (khi đó control cuối không điều khiển đoạn nào). Hiểu cả tên có số họ (`Tail2_1_L`).
- **Gán đỉnh vải**: đỉnh có xương skin trội trùng toạ độ thế giới (< 0,3 cm) với xương DEF của đốt → (chuỗi, đốt). Lấy vị trí bằng `world_matrix` (joint_info trả NaN cho DEF của Hero_Rig_V2).
- **Vật cản = capsule theo xương thân**: mỗi xương DEF thân (trừ ngón, mắt, hàm, họ vải) → capsule, bán kính = percentile 85 khoảng cách của đỉnh thân gán cho xương gần nhất ở f0. Không cần nón chân / elip hông / trụ ngực riêng từng rig. Mesh rời (mũ, khăn khác, vũ khí) thêm bằng `obstacles=[...]` (đám cầu).
- Va chạm: dùng lại `free_response` + `collide_after` (phản ứng tự do → đẩy ra liên tục sau), nên đã có mọi cải tiến của mục 10.
**Đã thử**: (1) Hero_Rig_V2 Stick Hit: dò ra đúng 6 chuỗi như `CHAINS_HAMMER` (ScarfA 4, ScarfB 3, váy ×4), 471 đỉnh vải (= bản gắn cứng), chạy cả quy trình 10 giây, xuyên so với capsule ≤ 1,9 cm (số tự đo trên proxy; phải kiểm lại bằng `cloth_eval.py` / mắt). (2) Dò chuỗi (chưa mô phỏng) trên rig khác: Kitsune (9 đuôi × 4 đốt + tai), Tengu (Hair, Tuft, Fan), Pinchy (BandA, BandB), Windy (Cape_R/L 6 đốt, Clo_M 4 đốt).
**Giới hạn (nói thật)**: cần rig dựng bằng Frolvy (DEF_/CTL_ + `_grp`); Windy: xương skin `clo1_M`, `joint123–128` KHÔNG khớp vị trí xương DEF (rig cape chưa nối skin vào DEF) nên không gán được đỉnh → báo bố sửa rig; chuỗi 1 đốt (tai, tuft) chỉ có 1 đoạn nên vải "cứng"; tham số mặc định `default_params` (2,4–3,0 Hz, ζ 0,34 giảm dần) là ước lượng, CHƯA học từ team (xem mục 13 khi agent nhận dạng xong); chưa có bước tự đối chiếu với bảng 12.2 cho loại vải mới (đuôi, tóc, cờ).
**Quy trình cho một nhân vật mới**: (a) `auto_chains` in danh sách → hỏi bố nếu chuỗi dò sai / thiếu; (b) `run_generic(write=False)` xem số đo; (c) so biên độ / độ-frame với bảng 12.2 (loại vải gần nhất: đuôi / dải dài ≈ khăn, tà áo / váy ≈ váy); (d) ghi key, `loop_seam.smooth` nếu loop; (e) đo bằng `cloth_eval.py`; (f) báo bố bằng bảng máy-so-với-chuẩn, nói rõ phần chưa nhìn bằng mắt.


## 13. Tham số vải học từ team (2026-12-16, nhận dạng hệ thống trên 10 clip đã duyệt)
Câu hỏi: lò xo (tần số, giảm chấn, biên độ, trễ) có tái hiện được vải team không, để áp cho nhân vật / anim khác? **Kết luận thật: chỉ một phần, khoảng 0,16 – 0,38 tương quan.** Vải team KHÔNG phải lò xo thuần tuý; đừng hứa "khớp" với bố.

### 13.1 Cách đo (chạy lại được: `~/.venvs/ai_anim/bin/python -I tools/cloth_fit.py collect|grid|report`)
- 10 clip: Book idle_v2, hit, stun, dead, run_V2, revive_v2, attack_V2; Hammer Move_v2, Left_Rf, Right_Rf. File gốc chỉ đọc, một cửa sổ cổng 9921, KHÔNG lưu; xoá key vải trong bộ nhớ lấy chuyển động nền (`tools/cloth_fit_collect.py` → `work/rpg2_hero/cloth_ref/fit_data/*.json`).
- Team: dựng lại đầu mút vải từ xoay control bằng FK, trùng `DEF_*End` đo thật **0,00 cm** (xác nhận quy ước Euler Rz·Ry·Rx, ctl = [tx ty tz rx ry rz]).
- Sim: `free_response` (không va chạm, không kẹp), tần số đốt k = `f0 * r^k`, ζ chung, `gain` trọng lực. Lưới 2 đợt (2.160 bộ × 60 chuỗi-clip). So bằng độ lệch HƯỚNG từng đốt trong khung control đầu chuỗi (bỏ xoắn quanh trục đốt, sim không có xoắn), tương quan gộp sau khi bỏ trung bình, dịch pha −3..+3 frame, biên độ `amp` = bình phương tối thiểu theo clip. Kết quả đầy đủ: `work/rpg2_hero/cloth_ref/fit_params.json`.

### 13.2 Bộ tham số tổng quát tốt nhất (một bộ cho cả 10 clip)
| Loại | f0 Hz | r (đốt sau ×r) | tần số theo đốt (Hz) | ζ | gain | tương quan TB |
|---|---|---|---|---|---|---|
| Khăn A (4 đốt) | 10 | 1,0 | 10 · 10 · 10 · 10 | 1,0 | 0 | **0,38** |
| Khăn B (3 đốt) | 5 | 1,25 | 5 · 6,3 · 7,8 | 0,8 | 0 | **0,36** |
| Váy (2 đốt) | 3 | 2,0 | 3 · 6 | 0,3 | 8 | **0,16** |
- Đọc đúng: khăn tối ưu ở **lò xo rất cứng, giảm chấn nặng** (≈ độ lệch tỉ lệ gia tốc thân, gần như không trễ, không quá đà). Vùng 4–10 Hz, ζ 0,6–1,0 cho kết quả gần như nhau (khăn B: 0,36 ở cả 5 Hz và 8 Hz) → **tần số không xác định được từ dữ liệu**; con số trong bảng là điểm cao nhất, không phải "tần số thật" của team. Lò xo mềm (1–3 Hz, ζ 0,2) cho tương quan thấp hơn hẳn (preset `soft` của mục 11: 0,07 / 0,08 / 0,03; `PARAMS_LOOP`: 0,12 / 0,31 / 0,08).
- Váy: 0,16 là ngang nhiễu; váy team gần như không phải hàm của chuyển động điểm treo (gain 8 chọn được vì ăn theo nghiêng thân, không đáng tin).
- "Trần" tham khảo: nếu chọn bộ tốt nhất riêng cho TỪNG clip, TB chỉ 0,51 / 0,62 / 0,59 (đã bị thổi phồng vì chọn max trên 1000+ bộ). Hồi quy tuyến tính tuỳ ý (trễ 0–5 frame của gia tốc / tốc độ góc / hướng trọng lực của điểm treo, kể cả xoay control thân) kiểm chéo bỏ-một-clip chỉ 0,05–0,24: **kém hơn lò xo** → vải team không suy ra được từ chuyển động điểm treo bằng một quy luật tuyến tính chung.

### 13.3 Độ khớp thật theo loại clip (tương quan TB, dịch pha 0 / dịch tốt nhất ±3 frame)
| Clip | Khăn A | Khăn B | Váy |
|---|---|---|---|
| calm: idle, stun | 0,23 / 0,31 | −0,03 / 0,14 | 0,20 / 0,34 |
| hit, dead, revive, attack | **0,54** / 0,55 | 0,37 / 0,40 | 0,00 / 0,20 |
| run, Move, Left_Rf, Right_Rf | 0,30 / 0,39 | **0,56** / 0,62 | 0,30 / 0,41 |
- Số clip đạt ≥ 0,5: khăn A 3/10, khăn B 4/10, váy 2/10. Dịch pha cho thêm 0,05–0,15 (team trễ / sớm không đều giữa clip, không có một độ trễ cố định).
- Kênh Euler rx / ry / rz (tương quan TB sau amp): khăn A 0,16 / 0,22 / 0,35; khăn B −0,14 / 0,32 / 0,30; váy 0,17 / 0,18 / 0,24; sai số RMS thường 3–18°. Thấp hơn độ khớp hướng vì Euler lẫn **xoắn** quanh trục đốt (sim không có).
- Sai số đầu mút (cm, chỉ phần động): sim giảm sai số so với đứng im ở clip mạnh (khăn B Left_Rf 15,2 → 6,1; khăn B dead 22 → 12; khăn A revive 27 → 17) nhưng gần như không đổi ở clip nhẹ, và váy nhiều clip còn xấu hơn đứng im.

### 13.4 Quy luật biên độ theo năng lượng thân (đo trên team)
Biên độ vải team (độ RMS mỗi đốt, TB các đốt) = sàn + hệ số × gia tốc điểm treo (cm/s², RMS, chia 1000, trong khung control đầu chuỗi):
| Loại | sàn (độ) | + độ / (1000 cm/s²) | R² | tương quan với gia tốc / tốc độ góc |
|---|---|---|---|---|
| Khăn A | 13,3 | 2,9 | 0,63 | 0,79 / 0,61 |
| Khăn B | 9,5 | 3,1 | 0,43 | 0,65 / 0,45 |
| Váy | 5,3 | 1,9 | 0,20 | 0,44 / 0,40 |
- Cách dùng: gia tốc điểm treo của clip mới (như `energy()` trong `tools/cloth_fit.py`) → biên độ đích; chỉnh `amp` cho tới khi swing sim bằng đích. `amp` bình phương tối thiểu của bộ ở 13.2 dao động 0,05–1,0 (khăn A có clip 1,7–3,7 ở idle / hit), tức **không có hệ số amp cố định**: bám biên độ đích, không bám `amp`.
- **Sàn** là điểm quan trọng: khăn idle (gia tốc 14–22 cm/s²) team vẫn lắc 9–13° — chuyển động "sống" vẽ tay / sóng nền mà lò xo không sinh ra (amp phải 3,7 mới tới biên độ mà tương quan vẫn 0,25). Khăn idle cần thêm sóng nền (đề xuất, chưa thử: sin chậm 0,2–0,5 Hz, lệch pha theo đốt) cộng vào; váy idle chỉ ~3–4°.
- Tần suất / giật: dùng bảng mục 12.2 làm trần (độ/frame, đảo chiều/giây).

### 13.5 Hạn chế, đừng tin quá
- Mô hình sai chủ yếu ở: (1) váy (hàm của chân, không phải điểm treo; chưa thử mô hình theo xương đùi), (2) vải idle / stun nhẹ (sàn "sống" vẽ tay), (3) clip một lần bắt đầu từ vải đứng yên trong khi team đã có dáng cho trước, (4) xoắn đốt, (5) team đã chỉnh tay tránh xuyên mesh (sim ở đây không va chạm).
- Chỉ 10 clip của 2 hero (Book, Hammer cùng rig); tham số học được là cho rig `Hero_Rig_V2` + khối lượng / chiều dài chuỗi này, nhân vật khác chiều dài chuỗi khác thì f0 phải co theo (đề xuất theo vật lý ~ 1/√L, CHƯA đo).
- Dùng: bộ ở 13.2 làm điểm xuất phát thay cho `PARAMS_LOOP` / `soft` (đã đo cao hơn rõ), rồi đối chiếu biên độ với 13.4 / 12.2 bằng mắt; **không** coi là chuẩn đã kiểm chứng.
