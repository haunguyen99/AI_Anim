---
name: clothphysics
description: "Làm physics / overlap cho vải (khăn, váy, áo choàng, đuôi, tóc dài, dải) trong Frolvy theo chuyển động nhân vật: mềm, trễ nhịp, khép vòng loop, không đè / lẹm mesh khác. Có kho vải ĐÃ DUYỆT của team (cóp được) + công cụ tổng quát cho rig bất kỳ. Dùng khi người dùng gõ /clothphysics hoặc nói làm physic vải, overlap vải, khăn / váy đè mesh, vải giật / cứng / thành gió, cóp vải giữa các anim."
---

# /clothphysics: vải theo chuyển động nhân vật, không đè mesh

Bản hiện hành 2026-12-16. Báo kết quả bằng số đo + một dòng việc cần người dùng xem.

| Đọc khi | File |
|---|---|
| Cần mốc biên độ theo loại clip, chọn tham số, tính biên độ đích | `references/team_cloth.md` |
| Chạy mô phỏng tay từng bước, chọn vật cản, sửa xuyên, kết quả đo cũ, việc chưa giải được | `references/simulation.md` |
| Khăn / giáp hông làm bằng lò xo trên key (hero song đao) | `.claude/skills/animation/knowledge/details/user_blocking.md`, các mục "Khăn", "Giáp hông", "Vải / giáp hông" |
| Bẫy key, layer, undo của Frolvy | `.claude/skills/frolvy_rig/references/frolvy_traps.md` |

Trong mã `tools/cloth_*.py`, "mục 10" = `references/simulation.md`, "mục 13" = `references/team_cloth.md` mục 3.

## 0. Chọn cách làm

1. **Có clip cùng loại trong kho vải đã duyệt của team → CÓP, đừng mô phỏng lại** (mục 2).
2. **Chưa có mẫu, thân chuyển động mạnh** (đòn đánh, stun, chạy, death) → mô phỏng (mục 3), rồi đối chiếu bảng mốc.
3. **Idle / thở nhẹ** → lò xo trễ nhịp + key thưa, không va chạm (mục 4).
4. File gốc của team **đã có** vải duyệt mà chỉ đổi rig cùng control → giữ nguyên vải, chỉ cóp anim người sang rig mới.

**Đích của mọi cách** (đo trên file thật của team): khăn phải **sống** (biên độ 22–60°, ngay cả Idle vẫn lắc 9–13° RMS), váy phải **êm** (≤ 3°/frame ở clip thường). Giáp là vật nặng: trễ ít, dưới ~7–8°/frame ("nó là giáp nên cho rotate vừa phải").

**Đã thử, bị bác hoặc hỏng, đừng dùng lại:**
- Chạy loạt 40 file bằng `PARAMS_LOOP` / `--preset soft|medium`: người dùng bác 2026-12-16 ("quá tệ"). Vì đoán tần số mà không đối chiếu vải team: khăn thiếu sống (idle 2° so với 31°), váy giật. Kết quả ở `cloth_test` không giao.
- `jiggle` có sẵn của Frolvy: collider quá mỏng (xuyên 15–40 cm), không có quán tính, bake ghi nhầm vào xương (lệch 15 cm). Chỉ để xem nhanh, tắt trước khi key.
- Va chạm cứng đặt **trong** vòng lò xo + kẹp góc: vải quẫy ở clip nhẹ, lặng ở clip mạnh, "thành gió". Va chạm luôn xử lý **sau**.
- Tin rằng vải team là một lò xo: độ khớp chỉ 0,38 / 0,36 / 0,16. Không bộ tần số nào là "chuẩn", đừng hứa "khớp".

## 1. Trước khi làm

1. Xem scene: file đang mở, `*` chưa lưu, dải frame, namespace rig, `api.layers()`. Người dùng có thể đổi file giữa hai lượt.
2. Chỉ làm trên cổng được giao, không đụng cổng phiên khác. Mở file phụ thì dùng cổng riêng.
3. Liệt kê control vải. Rig Hero_Rig_V2: `CTL_ScarfA1-4_R`, `CTL_ScarfB1-3_R`, `CTL_SkirtBack1-2_M`, `CTL_SkirtSide1-2_R/L`, `CTL_SkirtFront1-2_M`. Rig khác: xoay thử control, xem đỉnh nào di chuyển.
4. **Lưu bản trước khi sửa** (pose library `<clip>_before_cloth_physics` hoặc copy `.fv`). Mỗi phiên bản vải một backup tên rõ; người dùng hay đòi quay lại.
5. Vải là **lớp cuối**, làm khi thân đã chốt; không đổi key thân. Thân đổi thì chạy lại vải. Key vải do người dùng đặt thì không đổi.
6. Muốn vải bay nhẹ hơn thì chỉ tác động vải, không lắc thân / hông.

**Phạm vi máy.** Các tool `cloth_*` viết cho máy tungtq (người dùng xưng "bố", Claude xưng "con"; cửa sổ Frolvy đặt ở **màn phải**, ≤ 5 cửa sổ một lần, không dùng cổng 9877 là cửa sổ của bố). Đường dẫn repo, `Hero_Rig_V2.fv` và `~/Applications/Frolvy.AppImage` **ghi cứng** trong `cloth_batch.py`, `cloth_fit_collect.py`, `cloth_ref_*.py`, `cloth_launch.sh`, `frolvy_cloth_drape.py`. Kho vải duyệt (`<kho>` = đường mặc định ghi trong `tools/cloth/cloth_ref_apply.py`) không có trong git. Máy khác (kể cả haunv): sửa đường dẫn và xin kho JSON trước; không có kho thì dùng bảng mốc trong `team_cloth.md`.

## 2. Cóp vải đã duyệt

Kho: `<kho>/<Nhóm>__<file>.json` (40 file anim gốc Book / Hammer / Lyre / Stick, control Hero_Rig_V2). Team cũng làm vậy: Lyre Death = Book dead, Lyre Hit = Book hit, Lyre Stun = Book stun.

```python
exec(open('<repo>/tools/cloth_batch.py').read(), globals()); exec(open('<repo>/tools/cloth_ref_apply.py').read(), globals())
apply_ref(api, 'Hero_Rig_V2', '<kho>/Book__anim_hero_book_hit.json', f0=0, f1=15, gain=1.0)
```
1. Chọn clip cùng loại, số frame gần nhất. Lệnh co giãn thời gian tuyến tính, xoá key vải cũ ở mọi layer, key dày mọi frame lên Base.
2. Clip loop: **khép vòng** (f_cuối = f0, rồi `loop_seam.smooth`). Stick Hit từ Book hit (15 → 16 frame) hở 10,6 cm trước khi khép.
3. Đo xuyên thật bằng `tools/cloth/cloth_eval.py`; chỉ sửa chỗ xuyên bằng `collide_after`, không mô phỏng lại toàn bộ.

Kết quả thử trên Stick Hit: xuyên ≤ 1,6 cm, khăn 44° / 35°, váy 9°, ≤ 16°/frame, tốt hơn bản mô phỏng.

## 3. Mô phỏng khi chưa có mẫu

**Rig bất kỳ** (`tools/cloth/cloth_generic.py`, trong Frolvy):
```python
exec(open('<repo>/tools/cloth_batch.py').read(), globals()); exec(open('<repo>/tools/cloth_generic.py').read(), globals())
ns = '<namespace>'                       # '' nếu rig nằm thẳng trong scene
ch = auto_chains(api, ns)                # a. in danh sách chuỗi; dò sai / thiếu thì hỏi người dùng
rep = run_generic(api, ns, ch, loop=True, write=False, obstacles=['<mũ / khăn khác / vũ khí>'])   # b. chỉ xem số đo
```
c. So biên độ và độ/frame với bảng mốc (đuôi, dải dài ≈ khăn; tà áo ≈ váy). Thiếu biên độ thì tăng `amp={chuỗi: hệ số}`; váy vượt độ/frame thì giảm `amp` / tăng giảm chấn (`params=`). Chỉnh theo **biên độ đích**, không theo tần số.
d. Đạt rồi mới chạy `write=True`, clip loop thì `loop_seam.smooth`.
e. Đo lại mesh thật, báo bảng "máy so với chuẩn team".

- Cần rig dựng bằng Frolvy (`DEF_` / `CTL_`). Vật cản là capsule theo xương thân. Lệnh chỉ xoá key vải ở layer Base: có layer khác giữ key vải thì xoá trước.
- Không gán được đỉnh vào đốt nghĩa là skin chưa nối vào DEF (chibi trượng: `clo1_M`, `joint123–128`): báo sửa rig.
- Tham số mặc định (2,4–3,0 Hz, ζ 0,34 giảm dần) là ước lượng. Chuỗi một đốt (tai, túm lông) sẽ cứng. Idle cần thêm sóng nền.
- Đã chạy trọn trên Stick Hit; pet chín đuôi, pet chim, chibi trượng mới thử bước dò chuỗi.

**Rig Hero_Rig_V2, cả file một lệnh** (`tools/cloth/cloth_job.py`, ngoài Frolvy): mở cửa sổ riêng → nối rig V2 → xoá key vải → mô phỏng → đo → lưu file ra + `.cloth.json`. File gốc không đụng.
```
~/.venvs/ai_anim/bin/python -I tools/cloth/cloth_job.py <cổng> "<nguồn .fv>" "<ra .fv>" [--kind loop|oneshot|auto] [--floor 20] [--over '{"ScarfB":{"freq":[5,6.3,7.8],"zeta":[0.8,0.8,0.8]}}'] [--radius '{"char_main_t2_hood":5}'] [--redo] [--keep-open]
```
Mặc định của lệnh vẫn là `PARAMS_LOOP`: luôn truyền `--over` theo `team_cloth.md` mục 3 rồi so bảng mốc. Làm **một file**, người dùng xem đạt mới làm tiếp; không chạy loạt.

## 4. Vải idle / nhịp thở

Rút từ hai clip idle:
- Vải **trễ hơn thân**, đốt sau trễ hơn đốt trước: khăn dài đốt đầu ~8F → đốt cuối ~14F; khăn B 7–11F; váy 5–7F.
- **Mỗi chuỗi lệch nhịp và biên độ khác nhau**, không cùng xoè một lúc. Hít nhanh hơn thở ra.
- Lên và xuống đều, đỉnh / đáy bo tròn. Bản "lên chậm, đứng đỉnh, nhả nhanh" trông mệt.
- Biên độ (nhân vật bay áo rộng, vải to): vải hông ~16 cm ngang, ~14 cm tới lui; vải lưng ~23 cm, quá tay rồi về; vải nhỏ ~10 / 9 cm.
- Key **thưa + tiếp tuyến Catmull-Rom**: `set_key_tangent(path, f, slope, slope, False)`, slope = (vn − vp) / (2·bước) · fps (**mỗi giây**). Key dày + hai đầu loop một phía = giật.
- Đúng một vòng loop, frame cuối = frame đầu.

## 5. Chẩn đoán theo lời góp ý

| Người dùng nói | Nguyên nhân thường gặp | Sửa |
|---|---|---|
| "Cứng như gỗ / đứng im" | Biên độ dưới mốc, thân không lắc nên lò xo không có lực, kẹp góc | Tăng `amp` tới mốc; idle dùng trễ nhịp + sóng nền |
| "Vẫn cứng, chưa giống vải / tóc thật" (đã có dao động), mép tà gãy như bìa | Cả vạt quay cùng lúc (trễ 0–2F), ít đốt, va chạm chỉ đẩy đoạn giữa | `references/simulation.md` mục 7: thêm đốt, mô phỏng tấm vải, mở tà từ gốc, chặn góc giữa hai đốt |
| "Thành gió, quẫy" | Va chạm cứng đẩy qua lại | Phản ứng tự do trước, va chạm sau; đếm số lần đổi chiều |
| "Mềm nhưng quá mạnh" | Biên độ vượt mốc, hoặc key ghi hỏng (khăn bay 83 cm) | Giảm `amp`, đọc lại key mọi frame |
| "Vẫn đè mesh" | Thiếu vật cản, đo bằng xương, đo ít frame | Thêm vật cản đúng loại, đo mesh thật mọi frame |
| "Khi người ngả sau thì khăn phải bay ngược về trước" | Vải bám dáng rig, không có quán tính | Sim treo tự do từ điểm gắn |
| "Váy giữa trước ngả sang phải, phải rũ thẳng xuống" | Va chạm đẩy ngang tới 32° | Rũ theo hướng Idle, chạm đùi chỉ vẩy về trước, xoay ≤ 18°, ≤ 2,8°/F |
| "Giật ở frame a–b" | Va chạm đẩy rồi bật lên trong vài frame | Cắt đoạn, nội suy trục chính (smoothstep), ry / rz về 0, đo xuyên lại |
| "Giật đầu / cuối loop" | Vận tốc hai đầu không khớp (vị trí đã khớp) | `loop_seam.smooth`; đo vận tốc mọi kênh |
| "Cuối clip quá đà / về nhanh" | Chưa khép vòng mềm | Khép vòng mềm, giới hạn quá đà; giãn thời gian chỉ áp lên thân chậm, không lên kênh dao động nhanh |
| "Vải xung quanh giống nhau" / "xoè ra khi hạ người" | Mọi chuỗi cùng pha | Độ trễ, biên độ riêng từng chuỗi |
| "Đầu vải rung bần bật" | Key lệch ngẫu nhiên giữa frame | Viết lại key cả chuỗi, đo giật các chuỗi khác |

## 6. Bẫy khi ghi key vải

- **Ghi lại sau `loop_seam.smooth`**: control đang cycle, `set_attr` + `set_key` ghi sai frame. Trước khi ghi: `api.set_infinity(path, 'constant', 'constant')` mọi kênh; ghi xong mới `smooth`.
- **Có layer phụ giữ key vải** (Stick run: 3690 key ở layer override): vải mới ở Base bị che và chuyển động nền bị nhiễm. Xoá key vải ở **mọi** layer rồi ghi Base; kiểm bằng cách mở lại file, không bằng `list_keys` ở Base. Không xoá layer có key (Frolvy sập).
- `api.move_key` trên frame không có key trả False hoặc phá key khác: `set_key` mọi frame trước, kiểm giá trị trả về.
- `set_key()` tạo luôn key tx / ty / tz = 0. Xoá hết key một kênh làm kênh chết.
- Control có xoay nghỉ ≠ 0 (ScarfA1 = 15,6 / −16,2 / 2,8): giữ dáng nghỉ, không ép về 0.
- Chuỗi khăn copy rx của đốt cha có thể đi ngược chiều (hero song đao: "rotate X bị ngược"): xem một lượt trước khi báo.
- `delete_jiggle` / `delete_collider` nhận **list**.
- Motion trail làm `set_attr` chậm hàng chục lần: xoá trail khi mô phỏng.
- Rig ref trỏ đường dẫn máy khác thì scene rỗng: `api.replace_reference`.
- Mỗi clip một cửa sổ mới (`open_scene` bị từ chối khi scene đã sửa). `frolvy_port.py` với cổng không có cửa sổ âm thầm nối sang cửa sổ khác.
- Nhiều phiên cùng sửa `frolvy_cloth_sim.py`: thêm tham số dưới tên mới, đừng ghi đè tên cũ.

## 7. Kiểm và báo cáo

1. Đọc lại mọi frame so với giá trị định ghi: sai số 0.
2. Độ xuyên **trên mesh đã skin**, mọi frame, với mọi mesh (thân, mũ, vũ khí, khăn khác, váy khác). Không đo bằng trục xương (người dùng 13/11: "giáp vẫn ăn vào chân" sau khi đã báo đạt).
3. Biên độ, °/frame, số lần đổi chiều so với bảng mốc.
4. Loop: f_cuối = f0, vận tốc hai đầu khớp.
5. Bật / tắt vải: chỉ control vải đổi, key thân không đổi.
6. Lưu backup `<clip>_cloth_physics_vN`.

Báo bằng lời thường: vải nào, bay bao nhiêu độ / cm, chỗ nào còn chạm mấy cm ở frame nào, tên bản backup, cần xem frame nào. Chỗ không giải được thì nói thật và đề xuất sửa thân / sửa tay. Chưa xem bằng mắt thì **nói thật**, không tự chốt đạt. Hỏi một câu nếu mơ hồ ("bên trái" của nhân vật hay màn hình; "bản cũ" là bản nào).
Không playblast khi chưa được yêu cầu, không xuất FBX khi chưa có chữ "chốt" (xuất anim-only, vải đã nằm trong key xương).
