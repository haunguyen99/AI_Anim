# Timing, spline, overlap, chi tiết phụ, loop (mọi loại anim)
Vật lý / ragdoll của Pose Lab: `physics.md`. Bẫy tangent, Euler của Frolvy: `user_blocking.md#frolvy-bẫy-key`. Vải trong Frolvy: skill `/clothphysics`.

## shared-curve
- **Một nhịp chung, nhiều độ trễ.** Chuyển động chu kỳ (thở, nhún, lắc) điều khiển cả cơ thể bằng MỘT đường cong; mỗi bộ phận
  đi theo với độ trễ riêng. Nắn lại timing key từ ref thì các bộ phận đạt đỉnh lung tung (Idle_Front v8: F22..F40).

## easing
- Dùng sine. Smootherstep có hai đầu phẳng quá lâu → "khựng" (Idle: "hông lên tới đây thì đứng luôn... SlowIN"). Pha về
  (thở ra, hạ xuống) thường dài hơn pha lên.
- Key giữa pha về sát đáy → "đập đáy" (đầu giật): để pha về là một đường S, bỏ key giữa.

## polish-basics
- Overlap = **dời key** dọc chuỗi, trễ lấy từ phân tích; mốc đã dùng: hông → ngực +2 → bả vai +3 → tay +3/+4/+5 → prop +3.
- Đừng nướng key từng frame rồi cộng chuyển động lên trên: sẽ rung.
- Chỉnh hằng số (vd roll khiên) = nhân quaternion lên key sẵn có, giữ dấu quaternion nhất quán giữa các key.
- Đánh giá độ mượt bằng gia tốc / jerk, so bản gốc nếu có (đòn quất được phép nhanh).
- Biến thể của clip đã duyệt (Idle_Front: không liếc, 60F): dùng lại đoạn key sạch, khoá cái brief cấm (yaw đầu), làm các chu kỳ khác
  nhau rõ (biên độ 1,1 / 0,75; 28 / 31F; lệch 12 % trông như copy). Chỉ scale biên độ ở key đỉnh để mọi chu kỳ rời đáy cùng tốc độ.
- Đoạn hạ xuống êm = ít key neo + spline, không key từng frame.

## overlap
- **Overlap = trễ thời gian theo chuỗi dẫn → bị kéo.** Thân: hông → lưng → ngực → vai → cổ → đầu; tay: vai → khuỷu → cổ tay →
  ngón; đạo cụ trễ sau phần cầm nó. Chỉ đổi thời điểm, KHÔNG đổi tư thế lấy mẫu (lấy mẫu tại độ trễ mới làm đầu đạt đỉnh trước ngực,
  tay nhấc 16 cm).
- **Resample trễ** (game bắn ngang Attack polish v1), đọc curve local của xương con tại `f − delay`: Chest/Neck 1F, Head 1,5F, tay trái 1→2F.
  Tay ném: delay 0 tới frame thả dao, ramp vào ở follow-through, chỉ 0,5/0,5/1F (1/1,5/2F làm khuỷu gập quá, da 0,07, ở pha về).
  Delay về 0 ở 3 frame cuối để frame cuối = Idle tuyệt đối.
- **Người xem chấm frame hiển thị, không chấm key** (game bắn ngang polish v5): delay của tay đối trọng cũng phải = 0 tới frame thả, nếu không key
  đúng mà frame hiển thị vẫn trễ 1–2F.

## lag-measure
- Phần xoay → đo cực trị góc xoay trong không gian; phần tịnh tiến → đo độ cao / vị trí. Đo độ cao của bộ phận xoay sẽ sai (ngực
  ưỡn làm thấp điểm đo).

## all-keyed-loop
- Loop ngắn đã key mọi frame (lính súng trống đạn Shoot 12F, 4 phát): đổi stepped → Bezier không đổi gì ở 30 fps. Spline thật = dựng lại từ MỘT đường
  giật liên tục mỗi phát (lên gắt ~0,35F, về exp(−0,75t)·cos(0,6t): 1 / 0,39 / 0,08 / −0,02), mỗi bộ phận lấy mẫu với độ trễ LẺ frame
  (súng 0, vai 0,4F, ngực 0,8F, đầu 1,6F), cộng các phát của vòng trước/sau để F13 = F1; chuẩn hoá để đỉnh trên frame nguyên = blocking
  đã duyệt. Súng + tay LINEAR (giật gắt), thân / cổ / đầu / bả vai Bezier có key F0 = F12, F13 = F1.

## blocking-to-spline
Người order 2026-12-24 (showcase hero chibi nữ cầm trượng): bản nháp stepped "rất lực", bản spline "không được như vậy". Đo hai bản cạnh nhau mới thấy: hông tới đúng key nhưng mỗi frame đi đều 2,5–4 cm; đầu lệch 15 cm, tay trái 20 cm ở đúng frame nhấn vì độ trễ và làm mềm áp lên cả frame nhấn. Bản sửa **chưa có xác nhận của người order**.
- Stepped giữ pose rồi nhảy nên tự có lực; nội suy đều giữa các key là mất. **Trước khi gửi spline: đo lệch từng key so với blocking (đầu, ngực, tay) + bảng cm/F của hông và ngực.**
- Frame nhấn (đỉnh giơ, chạm đất, trúng, hất): độ trễ và làm mềm = 0, mọi khớp tới cùng lúc. Trễ để SAU cú nhấn: dư chấn tắt dần (hông 1 cm, ngực 3°, đầu 5°, tay 6–9°, chu kỳ 8–12F).
- Đoạn vào cú nhấn: giữ rồi lao (u^1,4–2,3). Cú rơi nhiều key liền nhau phải là MỘT đường tốc độ hình chuông (1,0 / 4,5 / 4,8 / 3,5 / 3,2 / 0,3 cm/F), không để mỗi đoạn key một nhịp.

## spacing
- Đo cm/F của tay / prop từng frame trước khi gửi. ~70 cm duỗi tay cần ≥ 5F (đỉnh ≤ 16 cm/F) (game bắn ngang polish v4, "về quá nhanh trong 2 frame").
- Cú ném (game bắn ngang): tay đi ~1,1 m; dồn vào 1 frame (F5→F6) là "nhảy". Đặt F5 = 40 % đường ném (tay qua đỉnh vai) → 55 + 76 cm, đọc được cung.
- Đường về tăng rồi giảm đều (5→12→21→27→23→14→7 cm/F), không dồn > 40 cm/F (game bắn ngang spline v2).
- **Breakdown sai frame làm tay vọt khỏi hold** (Idle Wipe 2026-11-02): BD ở 57 % quãng sau 4/12 frame → 1,8 → 9,3 → 16,3 cm/F. Dời FRAME của
  BD theo đường ease (72→74, 76→77), không chèn key phụ (key F70 thêm vào làm vọt 20,6).
- Cú vẩy dừng phắt (15,7 → 4 cm/F): thêm key vung tiếp 1 frame sau, cho đà vòng ra SAU hông nếu đi thẳng thì tay hết tầm: 14,6 → 8 → 3,4.
- BD nội suy dễ đẩy tay ra xa thân nhất: kiểm khoảng cách cổ tay–thân + góc khuỷu ở mọi inbetween của động tác nhanh.

## idle-rejoin
- **Về lại idle gốc không khựng** (Idle Wipe polish v2, user 2026-11-02: "đang có một đoạn khựng"): đừng key dáng idle TĨNH chờ idle gốc
  chạy lại (đứng chết 8 frame rồi vọt). Idle gốc lặp N frame thì các frame trước chỗ nối chính là idle gốc lùi N → key thẳng idle đang
  thở rồi hoà động tác vào: tay đang có đà dùng ease-out (1−(1−t)²), thân / tay kia smoothstep ~14F. Đo tổng chuyển động thân mỗi frame
  so với mức thở idle.

## split-timing
- Tách thời gian thân khỏi thời gian prop để giãn thân mà dao vẫn thả F6 / cắm F12 (game bắn ngang spline v2).
- Tách riêng một chuỗi xương: dời key của Scapula / Shoulder / Elbow / Wrist_L (F11 → F14) trước khi làm overlap (game bắn ngang polish v4).

## breakdowns
Thêm breakdown vào blocking stepped mà không đổi key / nhịp (boss chùy Attack b75_v1, 2026-10-23):
- Mỗi khoảng ≥ 3F một BD (khoảng dài nhất hai); các frame liền nhau không chèn được.
- Slerp từng xương giữa hai key với trọng số t riêng mỗi khoảng + lệch nhóm: **LEAD** (thân kéo prop: hông +0,12, sống +0,06, ngực 0, tay
  −0,04, đầu −0,1, chùy −0,12, vải −0,2); **PULL** khi prop nặng kéo thân (nhấc, văng ra sau); **SETTLE** trong hold (chỉ đầu / vải trễ).
- Prop trộn trong không gian NGỰC → vung vòng quanh thân, không đi dây cung. Prop nằm đất ở cả hai key thì trộn trong THẾ GIỚI (trong
  ngực nó bật lên 14 cm).
- Tay cầm ở cả hai key: trộn điểm cầm trong không gian prop rồi IK. Chân cắm ở cả hai key: khoá bằng IK; mũi chân ghim: cổ chân xoay quanh
  mũi; chân đi: cung nhấc 4t(1−t)·min(15, 0,25·quãng) cm.
- **Cung nhấc chân chỉ dùng giữa HAI lần chạm đất.** Key đích đã là đỉnh bước / chân đã nhấc sẵn mà cộng cung thì gối gập ngược (142→87° trong
  2F; user: "pose 50 nhấc lên rồi nhưng pose 52 lại giật về trước đó"). Sửa một chỗ thì rà mọi BD có chân di chuyển.
- Kiểm: khuỷu / gối trong khoảng của key gốc ±5°, không xương nào đi vòng (A→BD + BD→B > 1,4× A→B), prop ≥ sàn, vẽ cung đầu prop.

## heavy-prop-weight
User 2026-10-23: "Vũ khí đang chưa thể hiện được độ nặng". Đo tốc độ đầu prop + độ cao hông trước, gọi tên từng chỗ, rồi sửa breakdown (giữ key):
- Nhấc từ trạng thái nghỉ: LẤY SỨC trước, thân nhún 4 cm và chúi vào khi prop gần như chưa động (t 0,05), rồi mới nhấc.
- Vung lên từ sàn: trộn prop trong thế giới với t nhỏ (0,06 / 0,3) để prop ì trên đất khi thân bật lên, rồi tăng tốc vào key sau (spacing
  đều 0,16 m/F đọc ra không trọng lượng).
- Sau va chạm thân LÚN thêm 1 frame (hông −3 cm), không nảy lên ngay.
- Nhặt khỏi sàn: đầu prop lê đất khi cán nâng: trộn bình thường rồi xoay prop quanh tay cho điểm thấp nhất chạm sàn (ghim đầu prop tại chỗ
  cũ làm khuỷu duỗi 180°).
- Giơ lên: prop trễ (t 0,25 / 0,6), ngực ngả ngược 4–6°.
- Đưa về vai: cân bằng ở đỉnh (1°/F) rồi rơi nhanh dần vào điểm chạm (5→7→12°/F), thân nhún 3,5 cm lúc đỡ, rồi lắng.
- **Đặt lên vai** (user: "đoạn đặt lên vai lúc trở về đang bị nhẹ"): dừng phắt rồi chìm chậm = đặt, không phải rơi. Đúng: rơi nhanh dần VÀO
  điểm chạm (7→12→13°/F), frame chạm quá mức nghỉ (36 so 40°), bả vai bị ép −8°, ngực lăn về phía prop, hông thấp nhất (−5 cm); frame sau
  nảy (42), lắng (40) khi thân dâng lên. Kiểm prop chạm thật: khe cán–khớp vai = khe lúc nghỉ (6 cm).

## polish-bake
Spline + polish nướng từng frame bằng Python (boss chùy Attack / Hit, 2026-10-23/24):
- PCHIP từng kênh (phẳng ở đỉnh, không vượt, dốc 0 ở hai đầu) trên quaternion local đã đồng dấu; key đã duyệt chép nguyên.
- Ràng buộc mỗi frame phủ lên spline: prop trong không gian ngực (thế giới khi nằm đất), tay cầm + IK, khoá cổ chân / mũi chân cắm, đế và
  prop ≥ sàn.
- Vải / mặt dây: lò xo điểm ở đầu xương, gần tới hạn (k 0,3–0,4; giảm chấn 0,38–0,48 mỗi F), kẹp TRẠNG THÁI ở 15° (kẹp đầu ra thì vung
  tới trần rồi không lắng), 6F cuối hoà về pose. Kẹp cứng làm lò xo nằm phẳng ở trần 5 frame lúc sập → dùng tanh.
- QA mọi frame: góc khớp trong khoảng key đã duyệt ±5°; **pops** = tốc độ > 12°/F và gấp 3 hai frame bên; **fold_backs** = khớp bản lề đổi
  chiều > 10° trong 6F; chân cắm trượt; tay rời prop; sàn. Xem từng mục "giữa key"; mục cố ý (nén va chạm, nhún đỡ, gối bước) giữ lại.
- Chi tự do cho t riêng đều, không theo t của thân (tay tụt 22 cm trong 1F).
- Spline làm lộ thứ blocking stepped giấu: sửa sàn hai key cạnh nhau bằng góc khác nhau (−4,7 / −11,2°) → chùy nằm yên bị trượt rồi khựng. Prop
  nằm nghỉ phải cùng pose thế giới suốt đoạn giữ.
- User báo lỗi / "nhầm bản" thì so frame **giữa key** (key của spline và blocking giống nhau), quét tốc độ prop + hông / gối quanh frame đó trước.
- Chạy lại script phía trước ghi đè model đã DUYỆT: giữ cờ dựng lại đúng bản duyệt và so sha256 với file đang đăng.

## jitter
User 2026-10-24 (boss chùy Hit): "phần đầu đang bị giật ở f13 đến f15. hãy check curves".
- "Lắc đầu" dựng bằng breakdown 1 frame luân phiên (+6 / −3,5 / +6,5° yaw) = đổi chiều 10°/F = rung. Lắc thật cần ≥ 3–4F mỗi nhịp, biên độ tắt
  dần: 0, +3, +5, +3, 0, −2, −3, −2, 0 (≤ 3°/F). Xem curve của bộ phận được nhắc trước mọi thứ khác.
- QA: "jitter" = đổi chiều ở ≥ 2 frame liền với cả hai bước > 3° (phép "pops" không thấy vì tốc độ đều); "sharp_turns" = một lần đảo nhanh ở đỉnh
  động tác lớn, thường cố ý, liệt kê cho người duyệt.

## inertia-layer
boss chùy Hit polish_v3–v5 (đã duyệt cho tay), user: "Hai tay cùng với vũ khí đang khá cứng" → "cổ tay đã mềm rồi. nhưng khuỷu tay với vai thì vẫn cứng".
- Sửa quá tay một cánh tay đu (khoá vào ngực) lại ra lỗi ngược: vai, khuỷu, cổ tay quay CÙNG góc mỗi frame = một khúc cứng. Đo từng khớp so
  với cha nó, không chỉ đường đi bàn tay.
- Sửa không thêm key: lò xo giảm chấn trên xoay THẾ GIỚI bám pose đã diễn, từng khớp dọc chuỗi; kẹp trạng thái; 6F cuối hoà về.
  **Khớp lớn cần lò xo MỀM hơn cổ tay.** Bộ số đã duyệt (rig boss chùy):

| Khớp | k | giảm chấn | giới hạn |
|---|---|---|---|
| Vai | 0,28 | 0,32 | 14° |
| Khuỷu (chỉ bản lề) | 0,24 | 0,30 | 15° |
| Bả vai | 0,30 | – | 5° |
| Cổ tay | 0,32 | 0,38 | 12° |
| Khuỷu của tay bị ghim vào prop (đu quanh trục vai→cổ tay) | 0,28 (phải) / 0,24 (trái) | 0,32 / 0,30 | 15° |

- Tay cầm prop: độ mềm "cổ tay" CHÍNH LÀ lò xo của prop. Prop nặng: xem `#prop-overlap-weight`.
- Luôn dựng lớp lò xo từ pose TRƯỚC lớp, không chồng lò xo lên lò xo.
- Prop tựa vai: quán tính không được kéo nó gần hơn khe của pose / khe nghỉ. Bả vai trễ cũng đưa vai tới gần prop (F2 khe 7,8 so 8,5 cm) → kẹp
  phần trễ bả vai theo frame; đo khe tới cả đoạn vai→khuỷu, không chỉ điểm khớp vai.

## prop-path-smoothing
User (Hit polish_v6): "Chùy đang khá là giật, nhất là đoạn cuối".
- Đo tốc độ góc thế giới của prop mỗi frame trước. Nguyên nhân: (1) 29/32 frame là key nên spline không làm mượt gì; (2) nửa bước chân xóc ngực
  (2,9 rồi 0,6 cm/F) và prop là con của ngực chép mọi cú xóc.
- Sửa: làm mượt đường THẾ GIỚI của prop (điểm cầm + quaternion) bằng Laplacian giữ hai đầu (λ 0,5; 14 lượt), giữ nguyên frame trúng đòn và frame
  cuối, IK tay lại. Điểm cầm dời ≤ 8 cm.
- Khe hở: đừng kẹp từng frame về pose cũ (tỉ lệ kẹp đổi mỗi frame → xóc mới). **Chiếu**: đẩy prop quanh điểm cầm ra xa vai góc nhỏ nhất đủ khe, làm mượt
  nhẹ 3 lượt, lặp 5 vòng.

## prop-overlap-weight
Hit polish_v7 (đã duyệt), user: "chùy tôi nghĩ cần overlap nhiều hơn. để thể hiện được trọng lượng".
- Đường mượt không phải overlap. Overlap cần đích có cú DỪNG rõ của thân: bám đường chùy do thân kéo (mượt nhẹ 3 lượt; điểm cầm và hướng lấy
  CÙNG một nguồn).
- Bám bậc 2 thiếu giảm chấn trong thế giới, 8 bước con/frame: chu kỳ 15F, zeta 0,28 cho chùy 3,4 m (10F / 0,45 quá nhẹ). Kết quả: trễ 14° lúc trúng, vượt
  16° sau khi thân dừng, nhịp hai 7°, nằm yên trên vai từ F28; 8F cuối smoothstep về pose.
- Va vai nằm TRONG mô phỏng, đệm mềm (biên 2,5 cm; 0,08 rad/F² mỗi cm; hãm tốc độ đi vào). Chiếu cứng bật 25° trong 1F. Lớp an toàn sau mô
  phỏng chỉ can thiệp khi lấn > 1 cm; nới khe tối thiểu thêm 1,5 cm làm bả vai mất hết độ trễ.

## secondary-cloth
- **Con lắc giảm chấn, trục ở điểm đính** (mép trên tấm vải, lấy từ vùng skin; khớp xương có thể nằm giữa tấm → nửa trên/dưới ngược chiều). Mỗi
  chi tiết một chu kỳ riêng; gió = tổng vài sóng có chu kỳ chia hết loop. Biên độ rõ (vạt khố ~25°, không phải 10°; user: "vải dao động nhiều
  hơn, kiểu bay trong gió"). Vải / phụ kiện có xương đều phải có anim ("làm thêm anim cho các chi tiết phụ").
- **Bím tóc / dây trên clip ngắn (nhân vật nỏ Shoot s1→s6, 2026-10-29)**, sáu vòng, rút ra:
  - Nội suy góc blocking cho mọi đốt = que. Lò xo chu kỳ 4,5F = "cứng như lò xo": chu kỳ phải theo chiều dài thật (bím ~50 cm → ~42F, trong clip
    ngắn chỉ trễ một nhịp rồi trôi về).
  - Chia một góc cho các đốt + trễ cố định = không có follow-through. Dồn 17° vào khớp gốc = "chỉ có một khớp". Người xem đọc GÓC LOCAL từng khớp:
    mỗi khớp tự gập 7–12° (gốc ~3°), đỉnh lần lượt trễ ~0,75F.
  - **Cách chốt** (user: "hãy nhớ đến bài tập anim quả bóng nảy có đuôi"): đuôi đi theo đường của đầu: điểm j = dáng nghỉ + G·(độ dời gốc lúc t − 0,8F·j
    − độ dời gốc lúc t); xoay khớp j cho hướng đoạn HIỆN TẠI (sau khi cha xoay) khớp hướng mô phỏng. G 2–3 cho đoạn 10–14 cm (4–8 lệch 70–130°);
    mượt 1-2-1 một lượt; cửa sổ về 0 ở 2–3 frame cuối. Verlet kéo về dáng nghỉ cho đoạn ngắn quay lung tung.
  - Đo bảng gập local từng khớp mỗi frame trước khi gửi; chỉ skin vào khớp có đỉnh mesh.
- **Khăn mỏng (chibi kunai Attack polish_v15):** hướng THẾ GIỚI mỗi đốt đuổi theo hướng "cứng" (cha thật × local đích) qua 2 tầng lọc slerp, τ tăng ra đuôi
  (0,7 / 1,2 / 1,5 / 1,8F). Cộng trễ vào góc local thì khăn vẫn quay cứng theo ngực. Đầu khăn 79 → 28 cm/F, trễ tay 1–2F.
- **Áo choàng (chibi pháp sư 2026-11-14):** lò xo theo góc và Verlet kéo về dáng cứng đều bị trả ("cứng đờ 1 cục", "bị đè mesh"). Showcase v20: mô phỏng
  chuỗi điểm trong KHUNG NGỰC chỉ với trọng lực + quán tính khung ×3, lấy phần lệch so cân bằng tĩnh cộng lên dáng treo (mép áo lệch 10–50 cm). Attack
  v13: lấy góc từng đốt của áo choàng có sẵn trong anim mẫu: sóng xuống trễ 1,5–2F mỗi đốt, cong chữ S lúc quật, lắc ngang đốt dưới trễ ~6F.
  Gỡ đè mesh bằng xoay cả tấm / xoay quanh trục dọc, trải ±6F, không làm phẳng sóng.
- **Vải "cứng như gỗ" khi thân chỉ nhún nhỏ** (nhân vật lơ lửng, 2026-11-30): lò xo chu kỳ riêng 26–30F, ζ 0,15, lấy chu kỳ thứ 8. Đo gia tốc đầu vải mỗi frame: ~0,3 cm/F² là mượt, 5–6 là giật.
- **Nhịp thở "mệt"** = giữ đỉnh lâu rồi rơi nhanh. Đổi sang sin đều, biên độ nhỏ, tay trễ ~13F sau hông.
- **Buồm, cờ:** buồm căng theo dây thì chạy dọc dây, không lắc lư; cờ uốn sóng trễ ~110° mỗi đốt, có xoắn, key từng frame. Camera game ở xa thì chuyển động phụ phải đậm hơn khi xem trong Frolvy.

## overlap-prop-flap
Sổ quạt game công nhân Clean Output (2026-11-03):
- Sổ trễ (flap ngược chiều quét) phải NHỎ hơn quãng cẳng tay đi trong BD: −15…−18° ăn hết quãng → sổ đứng 5F rồi bật. Dùng −4…−8°, BD ở 30–65 % cung,
  phẩy qua đỉnh +8…+11° (20° làm cổ tay lệch 30°). Đo yaw nhìn từ top mọi frame: đổi ≥ ~6° mỗi BD, ≤ ~17°/F.
- Dời key cho nhịp vào sớm có thể tạo cú "đập" ở đáy nhịp trước (5 → 8 → 2 cm/F): đặt lại 2 frame trước đáy theo 45 % / 80 % quãng + tiếp tuyến phẳng ở đáy.
- Đầu dừng gắt có thể do thân (lưng / ngực có BD sát nhau), không phải key đầu: đo vận tốc từng control trước khi sửa.

## loop
- Frame cuối = frame 1; bắt đầu loop ở điểm đứng yên (đáy). Sau khi đổi giá trị key luôn kiểm lại chỗ nối.
- Playblast / nút Phát chạy f1..f(N−1): chạy cả fN là một frame khựng mỗi vòng (chibi kunai Idle, user: "loop bị giật"). User báo loop giật: đo nối trước,
  rồi kiểm số frame của video (= frames − 1).
- **Frolvy, mọi clip idle / run / walk** (user 2026-11-05: "ghi lệnh tự động smooth đầu cuối sau khi sửa xong 1 lệnh cho các anim idle run walk"): sau
  MỖI lượt sửa xong, trước khi báo user, chạy `smooth(api)` của `tools/frolvy_plugins/loop_seam/loop_seam.py` (cũng ở menu Plugins: Smooth Loop Seam).
  - Hai nguyên nhân giật: key cuối trôi khỏi key đầu (cổ tay rx −1,3° ở layer; đao 40 cm làm mũi vọt 16 mm/F, thường ~6) và tiếp tuyến tự động ở
    hai key mút tính một phía.
  - Lệnh làm theo từng layer: trừ đường thẳng để key cuối = key đầu, rồi cùng một tiếp tuyến hai mút `s = (v(sau đầu) − v(trước cuối)) / Δt`
    (`set_key_tangent` tính **mỗi giây** = s·fps), `set_infinity cycle`. Chạy lại ra cùng kết quả.
  - Đạt khi `seam_report`: gia tốc chỗ nối / gia tốc lớn nhất giữa vòng ≤ 2, tốc độ vọt ≤ ×2, F cuối trùng F đầu 0,0 mm.
- Cách khác khi xuất: key ngoài khoảng F0 = F(N−1), F(N+1) = F2, F(N+2) = F3 để tiếp tuyến hai đầu khớp (game công nhân).
- Vật tròn xoay liên tục: khép loop theo bội góc đối xứng của nó (đối xứng 2 phía = 180°). Phần dư giấu vào lúc vật đang ẩn.

## end-on-idle
- Clip non-loop cho game (game bắn ngang Attack): user muốn **các frame cuối là pose Idle đứng yên** (F20–F26 = Idle, không nhích quá đà) để dev blend và có đệm
  ngắt clip. Key Idle ở đầu đoạn, giữ tới hết; mọi delay overlap về 0 trước đó; prop hiện lại trong tay cùng lúc. Kiểm từng frame đoạn đó == Idle.
