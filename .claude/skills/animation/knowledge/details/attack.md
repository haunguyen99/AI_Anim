# Attack (riêng cho loại đánh)
Bài dùng cho mọi loại nằm ở file chủ đề (`arms_hands`, `props_weapons`, `torso_head`, `legs_feet`, `timing_spline`, `review_process`, `qa_anatomy`, `export`).

## goals
- Thường không loop; anticipation → strike → follow-through → recover; impact frame đọc rõ từ camera game.
- Đòn "ném cả người": lấy đà dài, ra đòn rất nhanh (boss chùy f31 → f33, 2F), giữ impact lâu, dậy chậm.
- Thường có bước chân: đo bằng dải tiếp đất (`legs_feet.md#steps-contacts`).
- Đuôi clip = pose Idle đứng yên (`timing_spline.md#end-on-idle`).

## recipe
1. Phân tích: số đo silhouette mỗi frame + ảnh 5 góc lớn từng pose then chốt; ghi [đo] / [mắt]; kiểm kê xương phụ. Người dùng duyệt trước khi đụng rig.
2. Key pose khó trước (xoắn + hai tay, prop sau lưng, qua đầu, nằm sấp), mỗi pose: chân + hông → prop (đo trục) → thân / đầu → tay → nhìn cận.
3. Phần còn lại: blocking stepped toàn clip → **soi lực (`#force-check`)** → director → duyệt → breakdown → trọng lượng → polish (`user_blocking.md#các-bước`).

## feedback
| Câu gốc | Nguyên tắc |
|---|---|
| "Không pose nào giống ref" / "Tệ quá" (v2, 2026-10-19) | Dựng từng pose với ảnh lớn 5 góc → `review_process.md#eye-vs-iou` |
| "hai cánh tay bị bẻ quá giới hạn và xoắn vặn hỏng anatomy" | → `arms_hands.md#no-overbend` |
| "chia các bộ phận ra làm từng phần..." | → `review_process.md#coarse-to-fine` |
| "check lại Anatomy toàn thân của từng key chính đã key" | → `qa_anatomy.md#anatomy-check` |
| ghi chú chỉ khoanh tròn, "Sai pose" f38 | → `review_process.md#circled-notes` |
| "cần phân tích cả quần áo, vải, phụ kiện... chain tóc, đuôi, tai, áo choàng" | Kiểm kê mọi xương ngoài thân / tay / chân + mảnh mesh rời trước khi phân tích, nhận diện bằng vùng mesh, không tin tên xương |
| "chưa được, tự view lại bằng mắt" (v7) | → `review_process.md#self-review-sheet`, `torso_head.md#square-body` |
| "Tay tương tác với vũ khí chưa được tốt" (v8) | → `props_weapons.md#grip-big-shaft` |
| "Vũ khí đang chưa thể hiện được độ nặng" (Attack 50) | → `timing_spline.md#heavy-prop-weight` |
| "2 tay rìu bị ngược…", "cẳng và cổ tay đều bị xoáy quá đà" (chibi rìu) | → `props_weapons.md#axe-grip` |

- **Hỏi loại đòn trước khi chọn lực: đòn thường (đánh lặp) hay đòn mạnh** (chibi cầm trượng bắn phép khi đang bay, 2026-12-25). Bản đầu làm thân lao 16 cm, giật lùi rõ, 36F, bị trả: "Giật người ra sau mạnh quá, đòn đánh thường thôi mà cần gì nhiều lực như vậy đâu". Bản được chốt: thân lùi 3 cm, tới 5 cm, không giật lùi, lực ở tay và đầu gậy (108 rồi 13, 2 cm/F, khựng 3F), 30F, phóng F14, nối đòn được từ F24.
- Đòn bắn xa: đo góc ngang của vũ khí so với hướng mục tiêu ở frame phóng (từng lệch 18–20° mà ảnh góc bên không thấy). Tay phải vươn xa nhất lúc phóng, co lại lúc dội; ngược lại là lực sai chiều.

## force-check
**Bắt buộc với mọi đòn đánh, trước khi gửi key pose 3D hoặc blocking** (Hậu đồng ý 2026-12-23, sau hai bộ đòn kiếm to bị trả "chưa có lực", "chả có lực gì" dù số đo sạch và director đã duyệt). Chưa có hình này thì chưa gọi director, chưa gửi người dùng.
1. **Vẽ hai đường chồng lên ảnh, ở 3 góc: ngang, trên, chính diện.** Camera game khác ba góc này thì thêm góc đó.
   - Line of action ở từng key chính: chân trụ → hông → ngực → đầu.
   - Đường đi của mũi vũ khí, mỗi frame một chấm, ghi số frame ở các key chính. Đòn tay không: lấy nắm đấm hoặc bàn chân ra đòn. Blocking đang stepped thì chuyển thử sang spline trên bản sao để có chấm từng frame (chưa kiểm). Trong Frolvy có sẵn `tools/frolvy_plugins/motion_trail/`; xoá đường vẽ trước khi lưu / xuất.
2. **Phải thấy:** gập lấy đà → cung ngược → duỗi thành một đường lúc trúng → cung thuận. Chân và hông đi trước, vũ khí tới sau.
3. **Đường mũi vũ khí:** một cung liền, không gãy; chấm thưa dần tới lúc trúng; lưỡi dẫn theo tiếp tuyến cung. Nhát chém nhìn chính diện gần như một đường thẳng.
4. **Chấm theo thứ tự:** lấy đà → lực → trọng lượng vũ khí → rồi mới tới lỗi kỹ thuật (xuyên lưới, góc khớp). Chưa đạt ba ý đầu thì sửa hông và thân trước, đừng sửa tay.
5. Gửi director và người dùng kèm hình này. Bộ nhiều đòn: soi đạt đòn thứ nhất rồi mới dựng đòn kế.

## qa-checklist
Riêng mỗi pose Attack (chung: `qa_anatomy.md#pre-send-checklist`):
- REF | ANIM 5 góc để riêng; đỉnh đầu; bàn chân theo dải tiếp đất; độ rộng từng hàng / cột so ref.
- Tay nào nắm đâu: zoom ref, xét mặt nào của cán bàn tay nằm (camera nào thấy bàn tay).
- Impact frame: đạo cụ đúng vị trí, silhouette rõ ở camera game.

## heavy-pose-notes
Các pose khó của đòn chùy boss chùy (chùy ~250 cm, chân dài 67 cm):
- Xoắn lấy đà: hông xoay ~60° (KHÔNG 85°: góc back mất vạt sau), không hạ hông, ngực xoắn ngược lại; thân gần thẳng, đỉnh đầu chỉ thấp hơn lúc đứng ~10 cm.
- Chùy sau lưng: dồn hông về chân trụ ~26 cm khi chân kia nhấc, thân ngả sau 30°.
- Chùy qua đầu: dời bả vai / vai lên-trước 30–35 cm thì tay mới tới đuôi cán.
- Nằm sấp: hông không lùi xa được vì chân ngắn. Dậy: chùy nhấc ngang khỏi đất, không còn nằm sấp.
- **Chém bằng kiếm to một tay, blocking bị trả** (hero người que, kiếm 221 cm, 2026-12-23; user: "chưa có lực, chưa có sự chuẩn bị, chưa thể hiện được trọng lượng của kiếm", "Hãy để ý line action của kiếm"): bản bị trả có 9F từ đứng yên tới đỉnh, kiếm chỉ giơ lên. Bản sửa, chờ user duyệt: nhún 11 cm → vung kiếm hết ra sau lưng, dồn chân sau, nhấc chân trước → hông bung + giậm chân mà kiếm còn ở sau 1–2F → quất trong 2F → mũi cắm đất → lún thêm. Trúng dời từ F13 sang F16.
- Kiểm hướng kiếm và lực: `#force-check`.

## throw-attack
game bắn ngang Attack (ném dao, thân trên, không ref), chốt polish v5 (2026-10-21): 26F, ném F6, dao cắm F12, Idle F20–F26.
- Đọc ở camera ingame: follow-through "vung về hông trái" chui ra sau thân → vung xuống trước thân; tay thả dao giơ cao che mặt → duỗi tới, thả ngang cằm, đường tay dưới cằm mới lộ mắt.
- Nhịp recover ("từ lúc phóng dao đến khi về Idle gấp quá"): 18F → 26F (0,87 s), phần ném giữ nguyên, giãn phần sau: moving hold 2F, tay ngắm lại trước, tay ném về F21, lắng 5F.
- Hai tay lệch pha khi về: tay ngắm về mục tiêu sớm (F14; F11 là "về quá nhanh trong 2 frame"), không co trước bụng lâu (hai tay chồng lên thân = mất hình); tay ném kết thúc thấp (~ngang đùi) rồi leo lên sau.
- **Tay đối trọng lúc ném phải co lại** (cánh tay trên ra trước-xuống, khuỷu ~90°, nắm tay hướng lên), không buông thẳng xuống; delay overlap = 0 tới frame thả.
- Góp ý vòng đầu đều nằm ở pose Idle P0 vì Attack dùng lại P0: chốt P0 trước.

## walk-attack
chibi rìu Walk_Atk (2026-11-10): user xin thêm đòn vào walk, giữ số frame. Bài về trục rìu, cổ tay, hai tay cùng bổ: `props_weapons.md#axe-grip`.

## frolvy-attack
hero song đao Attack_02, chibi súng trường Attack, chibi pháp sư Attack (11/2026), làm trong Frolvy: giữ đà, overshoot, thêm key → `user_blocking.md#thêm-breakdown-frolvy`; tay lật → `arms_hands.md#ik-flip`; áo choàng → `timing_spline.md#secondary-cloth`.
- chibi súng trường Attack: súng 133 cm, tay 42 cm → tay trái phải là khối cứng với súng + key vai; thân trễ theo chuỗi hông → Spine → ngực → cổ → đầu, vai / tay / khuỷu trễ 1–1,7F.

## one-hand-greatsword — Đại kiếm một tay, chỉ có design + video ref (KHÔNG đạt)
Hero người que đầu to, kiếm 2,2 m, 6 clip, AI tự dựng blocking từ design. Hậu 2026-12-22 → 23, sau ~10 vòng: "Thôi dừng lại đi mày chưa làm được task phức tạp này rồi". Đọc để không đi lại đường này; cách sửa ở cuối chưa được duyệt.
- **Các câu bị trả, theo thứ tự:** "cánh tay trái như đang bị liệt" → "tự review lại blocking… để dạng step by step" → "các pose chưa rõ ý tưởng, body mechanic chưa ổn" → "chả có lực gì" → "xem lại line action và chuyển động của vũ khí".
- **Sai thứ tự (gốc):** dựng cả 4–6 clip rồi mới hỏi; 4 vòng sửa tay phụ và xuyên lưới trong khi thân chưa có lực. Lần sau: MỘT đòn, chốt line of action + đường mũi vũ khí bằng ảnh, rồi mới dựng clip thứ hai. Bị trả 2 lần cùng một ý thì mời người dùng key blocking (quy trình B), đừng tự dựng tiếp.
- **Dựng pose bằng số (góc từng khớp + bộ giải tay) cho ra pose đúng khớp mà không có lực:** lưng giữ một độ cong suốt clip, vũ khí đi vòng bên hông. Số đo sạch không nói gì về lực.
- **Soi trước khi gửi:** nay là bước bắt buộc, `#force-check`.
- **Bản cuối (chưa duyệt):** kiếm xoay 16–32°/F khi nhấc, khựng ~5° ở đỉnh, rồi 37 / 65 / 106° tới lúc trúng; chân trước chạm đất trước khi quật 1F; mũi chân sau ghim đất qua lúc trúng.
- **Lượt hai, chỉ một clip skill (2026-12-24), vẫn không được duyệt:** có phân tích chi tiết, đã qua `#force-check`, director Duyệt, nhưng GD chê thừa động tác và Hậu nhận tự làm key chính. Hai chỗ sai: dựng trọn 125 frame (56 key) rồi mới hỏi, bỏ qua bước ảnh pose chính để duyệt (`gdd_stage0.md#body-base`); chấm "có lực" mà không chấm "có cần". Skill game nhìn từ xa: ít pose, mỗi pose một ý.
- Vũ khí lưỡi hai mặt dựng bằng script: chọn góc lăn của từng pose theo pose trước, không giải riêng từng pose, nếu không bàn tay lật 115–158° trong 1 frame. Rút kiếm khỏi đất: kéo dọc thân kiếm, mũi rời đất rồi mới vung (cách làm chưa được người dùng duyệt).
