# Nhịp, overlap, physics, key

Idle: `skillidle`. Active, mix, giảm tốc cuối: `skillactive`. File này giữ luật dùng cho mọi anim. 12 nguyên lý: `.claude/skills/animation/knowledge/details/principles.md`; góp ý GD thì gọi tên nguyên lý bị vi phạm.

Mục: [Nhịp](#nhịp) · [Overlap và physics](#overlap-và-physics) · [Curve và số key](#curve-và-số-key) · [Loop và nối anim](#loop-và-nối-anim) · [Giữ key người dùng](#giữ-key-người-dùng) · [Chép anim](#chép-anim-sang-rig--skin-khác) · [Chuyển động hay gặp](#chuyển-động-hay-gặp) · [Đo](#đo)

## Nhịp

- 30 fps mặc định. Có chuẩn bị, hành động nhanh, giữ ngắn, trả về chậm hơn lúc vào.
- **Mốc sự kiện là hằng số** (`T0` chạm, `R` thả, `LAND`…), mọi hàm phụ thuộc mốc. "Rơi nhanh hơn", "nảy cao thêm" chỉ đổi hằng số.
- **Làm nhanh hơn: chỉ nén phần chủ động** (nhún + bật). Giữ nguyên phần người dùng đã tinh chỉnh (lắc, biên độ overlap) và **giãn** các nhịp tắt dần cuối (3 → 5 → 7F, biên độ nhỏ dần). Co đều bị chê mất nhịp .
- **Rút độ dài sau khi đã duyệt diễn**: bớt đoạn đứng đầu / cuối và nhịp giữ, giữ nguyên số frame của phần nhấc và hạ. 90 → 72F (2026-12-25): đầu −5, giữ −8, cuối −5; gia tốc tay 0,6 → 0,7 px/f². Sóng thở, run phải đổi về số chu kỳ nguyên trên độ dài mới.
- **Nhịp overlap thêm phải đủ lớn để thấy**: ≥ 4–8 px trên khung ~1250 px. ±2–4 px gần như không nhìn ra.
- Cú "dứt khoát": ít frame, key giữa dốc đứng, dừng gọn ở đỉnh; nhún nhỏ, nảy mạnh. Anim một lần gọn: rút lấy đà + hồi về trước (nhân vật cầm cờ 50F: lấy đà 8, nhún 11, nảy 7, hồi 24).
- Nảy NẶNG = dẹt sâu giữ 3 frame + nảy thấp.
- "Lắc 5 lần" thì chép curve tay cho các lần đầu, thêm lần sau nhỏ dần.
- "Lao qua và cắt trên đường đi" = không dừng sau khi cắt.

## Overlap và physics

- **Overlap = quan hệ có thứ tự, không phải sóng lắc**: ngực dẫn → cánh tay trễ → bàn tay trễ thêm. Dùng lò xo bậc 2 đuổi theo (trễ ~2ζ/ω0), góc bàn tay suy từ độ trễ so với cánh tay. Không cộng sóng sin riêng.
- Cả chuỗi **cùng một nhịp**, đốt sau = đốt trước trễ vài frame. Mỗi đốt một chu kỳ riêng trông lợn cợn.
- Physics chạy từ F0. Bắt đầu giữa chừng thì cứng rồi giật (nhân vật cầm vali: vali 3° trong 1 frame).
- Vật treo sau cẳng tay: **giảm physics cẳng tay TRƯỚC** khi tính vật treo. Giảm sau thì vật vẫn bị quất (gia tốc 4.4 → 1.4).
- Tay ở xa: góc thế giới trễ dần theo thân (ngực F14 → bắp ~F16 → cẳng ~F19).
- Vải treo dọc: dời dọc không làm vung. Đẩy đích lò xo theo **tốc độ dọc** của tay; cú ngắn 7F cần lò xo cứng hơn, chỉ tăng gain gần như không đổi.
- **Khăn** : đốt gốc mô phỏng Verlet, đốt sau trễ `lag * k`, biên độ `1 + grow * k`; dao động **quanh dáng nghỉ người dùng đặt ở F0** (lấy chênh so với F0 làm đuôi gập một phía); độ gập thêm mỗi khớp chặn mềm ±20° (tanh).
- **Vải + tóc cho clip chiến đấu** (áo choàng 1 tấm + 7 dải, hai vạt, tà, tóc, râu; "quần áo tóc cũng đang cứng quá" → duyệt, 2026-12-24): mỗi chuỗi lò xo quanh dáng nghỉ, đốt sau yếu hơn 14 %. Hz / giảm chấn: tấm lưng 1,25–1,35 / 0,5 · dải 1,4–1,6 / 0,4 · vạt, tà 1,9–2,1 / 0,47 · tóc 1,8–2,3 / 0,35 · râu 2,7 / 0,4 · lông vai 2,6 / 0,4.
  - Gió tính bằng **độ lệch góc**, không bằng lực: Idle 4,5°, đòn 2–3,5°, Walk 3,5° + đều −5° ra sau. Đặt bằng lực thì chuỗi cứng (tóc, râu) đứng im: Idle đo ra 0°.
  - Giới hạn góc **riêng hai chiều** (dải bên xa chỉ 8–10° về phía chân, không thì chui giữa hai chân) và chặn 24° mỗi frame (không thì góc áo cuộn lật).
  - Người hạ thấp: co dọc vải theo độ cao gốc. Ép đỉnh vải lên mặt sàn thì vải cuộn, mũi vạt lật 100° trong một frame.
  - Clip một lần: vào và ra đúng góc vải của idle F0.
- Cờ "mượt mềm" : sóng 80F, trễ 10F mỗi đốt, 3 / 5 / 7°; gia tốc đầu cờ 1.24 → 0.38.
- Tóc / râu trong active: lò xo đuổi theo góc thế giới xương cha, nhân cửa sổ về 0 ở hai đầu để khớp idle.
- Phần trễ phải tắt hẳn ở cuối anim một lần, kẻo F cuối lệch idle F0.
- **Vật bị kẹp / bám máy** (con của root): dời thế giới = (L sinθ, L(1 − cosθ) + D) quanh đỉnh cán, xoay = θ, nhân hệ số bám 0 → 1. Thả ở frame sin(đu đưa) = 0 thì rơi thẳng. Rơi tự do = dy0 (1 − u²).

## Curve và số key

- Nối mốc bằng spline liền, không smoothstep từng đoạn (dừng ở mọi mốc = "hold").
- `reduce_keys(chans, fields, tol, periodic, keep)`: xoay 0.15°, dời 0.3 px, chân IK / chậu 0.2, scale 0.003.
- Hai chuyển động tỉ lệ với nhau (bóng đổ và độ cao, góc lăn và quãng đường) dùng chung curve để không trượt.

## Loop và nối anim

- Key đầu = key cuối, hiệu ứng tắt trước điểm cuối. Kiểm `measure`: "loop F0 vs F cuối" = 0.
- Nghỉ cuối loop: event, không key giữ (`skin-constraint-json.md#bẫy-json-spine-42`).
- Anim sau bắt đầu ĐÚNG tư thế cuối anim trước (Open → Static → Idle). Đổi chỗ yên của Open thì đồng bộ Idle, không thì nhảy.
- Anim một lần đặt cờ "→ 1 lần" trên Spine Live.

## Giữ key người dùng

- Tìm chỗ họ sửa: so file hiện tại với bản backup trước, hoặc với **bản dựng sạch** của script (ghi ra file tạm rồi so từng kênh, lệch > 0.3). History không đủ dài.
- Lưu key tay ra file riêng (`*_user_keys.json`, `active_locked.json`) TRƯỚC khi dựng lại; script đọc file đó.
- **Xương A tính từ xương B, người dùng sửa B → tính lại A từ B của file**, không dựng lại B từ script (vật bị gắp: "mèo bị trôi trái phải", ±78 px).
- Giữ pose tay mà vẫn mềm: cộng **đường hiệu chỉnh mềm** (0 cách mốc ngoài cùng 10F, Hermite, KHÔNG ngoại suy: từng vọt 490 px ở F0), rồi giữ frame đó làm key (`keep=`). Mọi key người dùng lệch < 0.2.
- Bỏ đoạn hold trong anim đã sửa tay: `anim_cut_range.py f0 f1`. Lệnh cắt **cả** pose f0; muốn bỏ đúng 1 frame thì cắt (F, F+1) và thêm key neo ở frame trước.
- Người dùng bảo "sửa biên độ như frame cuối": frame cuối là chỗ yên mới; chỉnh các nhịp giữa theo nó, giữ thời gian + dáng, đồng bộ idle. Cách tính ở `cases.md#ruonganim`.
- Chép nguyên văn key họ đã đặt, không tự nhân tỉ lệ từng skin (rương nhiều skin v2 bị trả lại).

## Chép anim sang rig / skin khác

- Nguồn = bản `*_final.json` đã gồm mọi sửa tay. Giữ tên + cây xương, giữ key xoay / scale, **nhân khoảng dời** (cả tay cầm curve) với tỉ lệ kích thước art mới / cũ.
- Bỏ timeline của xương / slot không còn.
- Chép giữa các skin: chép kênh của xương riêng; xương chung đã tự áp.

## Chuyển động hay gặp

- **Tap tay tut** (tay chỉ, 1 s): ấn F0–8 (vào nhanh, `end_slope`), giữ F8–11, nhả F11–19, nghỉ tới F30. Lúc ấn scale ~0.88, xoay vài độ; ngón cong 4 / 7 / 9°. Giải ngược vị trí tay để đầu ngón đúng gốc ở frame chạm, không chỉnh bằng mắt.
- **Vòng chạm**: scale 0.3 → 1.15, alpha 1 → 0 trong F8–22; trước lúc chạm alpha 0 `stepped`.
- **Nắp mở 2D**: scale Y quanh bản lề, không scale X; xương nắp song song mép dưới nắp; shear Y cho cảm giác quá đà. Cách khác (rương): nắp bay lên + scale dọc giảm tới 0.6, không dẹt thành vạch.
- **Khớp nối hai mảnh rời** (nắp trong / nắp ngoài): đo khe hở mọi frame, mọi skin, theo **mép đục thật** (hàng cuối có ≥ 20 % bề ngang alpha > 100), không theo bbox (bóng mờ dày 14–34 px). Quy trình: key tự nhiên → đo → bù scale → đo lại.
- **Xu**: khuất dưới nắp, hất lên theo nắp, rơi THẲNG ĐỨNG cùng trọng lực, chạm phía đỉnh đống rồi trượt xuống + ra ngoài.
- **Vẹt**: không scale, ngả từ gốc, thân / đầu trễ 2 / 4F.
- **Gợn quanh vật nổi**: nửa vòng trái / phải (mép mờ ở tâm), sinh luân phiên, khoảng cách ngẫu nhiên có seed (tổng = độ dài loop), mỗi bên xoay vòng 3 slot. Vân nước vào bờ sớm hơn bọt cát.
- **Thở**: `skillidle` (preset đứng).
- **Ảnh đổi theo frame** (cánh quạt): đặt key sớm 0,0001 s, nếu không ảnh lệch một frame do làm tròn thời gian.
- **Vẫy tay chào** (đã duyệt 2026-12-25, 54F = 1,8 s, lặp được): lấy đà 2F, giơ tới F13 (khuỷu dẫn, bàn tay rủ trễ, mở lòng ở F8), vẫy 2 nhịp × 14F, hạ F40–52, lắng tới F54. Chỉ cẳng tay lắc (61° ↔ 98°), bắp gần yên, bàn tay + ngón trễ theo. Vai, đầu lúc vẫy ≤ 4 px (người cao 1130 px): bản nhún 12–14 px bị trả "lắc nhiều quá". Nhịp 14–20F đều đọc tốt; cần ngắn thì **bớt nhịp và chồng giơ / hạ vào nhịp đầu / cuối**, đừng nén nhịp. Bàn tay trễ chưa kịp lắng ở frame cuối: ép độ trễ về 0 trong 4F cuối, đo lại F0 = F cuối.

## Bước đi, dừng, ngã

- Thân / chậu rơi mà chân dùng IK: key chậu ở **mỗi frame** như IK chân. Key cách 2 frame làm chân dãn 1,5 %.
- Bàn chân: bù quanh gót khi hếch mũi chỉ bật dần lúc sắp chạm đất (bật từ trên không thì cổ chân giật: 11,2 → 6,1 px/f² sau khi sửa); bù quanh mũi lúc nhón thì giữ. Góc chạm gót tỉ lệ với độ dài bước.
- Đưa chân phía trong lên trước: dời cả gốc đùi (~28 px); giày co dọc 0,86 lúc hếch mũi để ra phối cảnh.
- Dừng bước: bật dao động quán tính dần trong 6F, bật ngay thì thân trên giật (4,5 → 2,7 px/f²).
- Đổi hai ảnh chân (walk → idle): biến dạng theo **đường viền** (120 cặp điểm, 3 đoạn), không theo 23 điểm mốc; đổi trong 10F, chân cũ mờ ở 20 % cuối.

- **Vị trí chân** (chibi 3/4, bị trả 2 lượt, lượt thứ ba duyệt, 2026-12-24: "không cần bước quá dài", "chân phải bước lên trước nhiều quá, chân trái cần đẩy về sau nhiều hơn"): chân trước chạm đất **ngay dưới hông / dưới tà giữa**, chân sau đẩy hẳn ra sau, gót nhấc. Bước ~15 % chiều cao, 32F một vòng. Lùi cả đường chân thì dời gốc đùi theo, không thì chân bị IK kéo dài 14 %. Đo mũi chân lúc bám đất phải đều (11–12 px/F) và ghi tốc độ di chuyển cho game.
- **Ngã ngửa**: gối quỵ, ngồi phịch ngay sau gót, lưng ngả, đầu chạm sau cùng (~9F). Hông văng ngang ra sau thì đọc thành trượt chân. Nằm xong tay **xuôi về phía chân, đè lên vạt áo** ("Hãy để tay duỗi về phía chân"), không vắt lên đầu.

## Đo

- Đo góc **thế giới** từng khớp theo frame (độ trễ + gia tốc lớn nhất), không nhìn local.
- "A ăn vào B" thì đo A trong hệ xương B bằng `pose`, không đoán.
- Đo mép ảnh thật (khe hở) trong trang, trên skeleton riêng: `anim.apply(sk, 0, t, false, null, 1, spine.MixBlend.setup, spine.MixDirection.mixIn)` → `updateWorldTransform` → `computeWorldVertices` (mesh: `(slot, 0, n, out, 0, 2)`; region: `(slot, out, 0, 2)`).
- Kiểm nối: `measure --from`. Ngưỡng ở `skillidle` mục 5, `skillactive` mục 5.
- Góc nhỏ không thấy trên màn hình nhỏ: 6° không thấy ở cỡ 164 px, cần ~10° .
