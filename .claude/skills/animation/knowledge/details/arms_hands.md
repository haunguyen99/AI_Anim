# Tay, cánh tay, bàn tay (mọi loại anim)

## no-overbend
**KHÔNG bẻ khớp quá đà, phá vỡ giải phẫu** (lỗi nghiêm trọng, người duyệt đã nhắc nhiều lần). Nguyên lý: Solid Drawing.
- **Idle 133F, tay cầm chùy:** "tay bị xoắn vặn quá đà phá cấu trúc Anatomy". Đặt hướng bàn tay theo cán → cẳng tay xoắn **169° ở khuỷu**. Sửa: khuỷu là bản lề thuần (xoắn ±5°), xoắn chia cho vai và cổ tay.
- **Attack f13, hai tay trên cán:** "hai cánh tay bị bẻ quá giới hạn và xoắn vặn hỏng anatomy". Sửa: giải bài toán cầm: điểm cầm trượt quanh / dọc cán, cổ tay chỉ lệch nhỏ quanh tư thế cầm tự nhiên, khuỷu ngoài thân, chấm bằng da thật; tay
  gần thẳng mới với tới thì xoay / nghiêng thân, không bẻ tay.
- **Quy tắc:** không ép hướng / vị trí bàn tay (hay bàn chân) bằng cách bẻ chuỗi khớp: dời gốc chuỗi (vai, hông, thân) hoặc điểm tiếp xúc trước. Giải phẫu hơn khớp silhouette / ref.
- Ngay khi rig xong khai báo trục + giới hạn khớp theo model (đề xuất của người duyệt), mọi key qua `tools/joint_rules.py` → `qa_anatomy.md#joint-coupling`.
- **Số góc có thể lừa:** rig boss chùy gập khuỷu trái ngược trong rest → "xoắn" so rest lệch ~180°; Euler YZX gần gập 90° bị gimbal. Tin độ căng da và ảnh cận hơn bảng góc.

## twist-split
- Xoắn chia cho vai và cổ tay, khuỷu bản lề thuần; khiên / giáp cẳng tay theo độ xoắn **cánh tay trên**, không xoay độc lập.
- **Giữ vặn cẳng tay quanh giá trị dáng gốc qua mọi key** (chibi pháp sư Showcase 2026-11-13, "đang bị xoắn tay"): vặn 100 → 0 → 95 → 133 → 42° qua các key, từng key hợp lý mà giữa key cẳng tay quay đi quay lại. Chọn mức đích = vặn của
  dáng mở đầu; tay duỗi (gập < 45°) dồn phần dư lên vai, tay gập xoay bàn tay quanh cẳng tay 50–80 % về đích. Kết quả ≤ 7°/F.
- **Đổi hướng bàn tay lớn** (chibi pháp sư Attack v5–v9, 127°): đòn đẩy thì tay gần thẳng (0,99 chiều dài), CHIA phần xoay ~nửa vai / nửa cẳng tay; dồn hết lên vai (~180°) làm khuỷu lật nhánh. Tay gần thẳng thì hướng khuỷu không xác định → giữ
  đòn bằng cách chép nguyên dáng FK của 1 key, thu về bằng nội suy xoay ngắn nhất từng khớp tới idle.
- Rig không có xương twist: chia roll bàn tay vai 50 % / khuỷu 35 % / cổ tay phần còn lại (nhân vật bay áo rộng, 128°).

## fk-arm-plane
- Tay FK theo **mặt phẳng khuỷu**: trục bản lề = pháp tuyến mặt phẳng (cánh tay trên, cẳng tay), khuỷu gập thuần, chỉ cổ tay xoắn ≤ 40°. Xoay ngắn nhất cho roll vô nghĩa → tìm hướng dao bằng cuộn vai tới −150° = xoắn vắt khăn ở vai.
- **Bắt đầu từ rest**, không từ P0 đã xoắn: P0 xoắn cẳng tay 78° làm trục bản lề lệch, mọi key khuỷu gập 71–76°. IK dựng từ tay gần thẳng cũng không có mặt phẳng gập → căn roll theo bản lề trước.

## ik-flip
Nhiều clip dính (nhân vật nỏ Shoot b2, user: "sao lỗi này gặp nhiều thế"; lính ném dao F8; cao bồi súng lục P0; chibi pháp sư v5):
- `rigpose.ik_arm` dựng lại tay từ đầu và có thể chọn nghiệm **lật 180°** (vai / cổ tay 157–180°, khuỷu −121°) dù cổ tay vẫn tới đích. Prop chỉ dời vài cm quanh pose đã duyệt thì dùng IK **ít đổi nhất**: gập khuỷu quanh CHÍNH trục gập hiện tại,
  vai xoay góc nhỏ nhất, cổ tay lấy hướng đích. Giữ tay sau khi dời gốc chuỗi: `joint_rules.keep_hand`.
- **Quét trước khi gửi:** góc xoay local Shoulder / Elbow / Wrist mỗi key so P0; > 45° ở key dời nhỏ là lật. Trên mọi frame: khớp quay ~180° giữa 2 frame mà vị trí gần như không đổi = lật. Chỉ đo vị trí cổ tay thì không thấy.
- Tay gần thẳng (với ≥ 0,98): nghiệm khuỷu duỗi quá (−12°), mũi khuỷu chĩa lên, cổ tay / cẳng tay xoắn 110–150°. Đo khuỷu so BIND (gập > 0, xoắn ≈ 0); đặt khuỷu gập N°, cổ tay thẳng, xoay CẢ cánh tay quanh trục vai→cổ tay cho prop đúng, rồi xoay quanh vai để nhắm.
- **Giải FK từng key bị nhảy nhánh** ("tay bị giật quá"): giải nối tiếp từ vai / khuỷu của key trước, chỉ bám cổ tay (bám khuỷu của IK vẫn nhảy), kéo nhẹ về giá trị key trước, nhắm thẳng đích của đường cong. Hai tay cùng độ với (96 %). Tốc độ cổ tay
  mỗi frame phải đều.
- Rig mirror: hệ trục khớp tay trái có thể là âm của tay phải; đo từng bên, đừng chép số.
- **Giải tay cầm kiếm theo cả chuỗi pose, không từng pose** (hero người que, kiếm 221 cm, 2026-12-23): chọn riêng từng pose thì pose nào cũng đẹp nhưng kiếm tự xoay 135–176° trong tay giữa hai key. Cách hết: liệt kê ứng viên cho mỗi key, chọn chuỗi rẻ nhất (phạt đổi cách nắm > 13°/F, bắp tay xoay > 26°/F), khóa một cách nắm suốt đòn, chỉ đổi dần lúc rời vai và lúc về vai. Phạt thêm đuôi chuôi cách cẳng tay < 6 cm.

## palm-dir
- **Kiểm hướng lòng bàn tay** ở mọi pose cầm đạo cụ, không chỉ hướng lưỡi (game bắn ngang Idle v10: "mặt này là lòng bàn tay, phải hướng vào trong"). Chọn hướng lòng bàn tay trước (dao ném: lòng tay vào thái dương), sấp / ngửa chia đôi cẳng tay + cổ tay (155° = 78
  + 78, da sạch; dồn hết vào cổ tay da nén ×0,27), hướng lưỡi tự ra từ cách cầm búa; nghiêng lưỡi bằng lệch cổ tay về ngón út / cái ≤ ~25°. Lưỡi cầm kiểu búa luôn ⟂ bàn tay.

## wrist-sweep-prop-dir
- Góp ý hướng prop bằng nét vẽ ("bẻ ra sau ít hơn"): đổi nét thành vector đích rồi **quét góc cổ tay** trong mặt phẳng cẳng tay, chọn góc khớp nhất, giữ cổ tay ≤ 25°.

## free-arm
- Tay tự do dùng IK để khuỷu gập theo nhịp (tay nhấc hơn vai → khuỷu đẩy ra sau ~15°); khuỷu luôn gập > 40°, duỗi thẳng trông chết ("ở F26 tay duỗi thẳng quá").
- Nắm đấm, khuỷu hướng ra ngoài, gập vừa phải đẹp hơn khớp ref máy móc ("khuỷu co vào thêm chút là đẹp").
- **Tay "bị thương, luôn buông thõng, lắc theo quán tính"** (hero cầm đại kiếm một tay, 2026-12-22/23): người dùng chê bản tay buông cố định là "như bị liệt", rồi chốt "design muốn tay trái luôn buông thõng và lắc theo quán tính". Buông ≠ đứng yên: tay không dùng lực nhưng mọi chuyển động của thân phải truyền vào nó (trễ, văng ly tâm khi xoay, quật xuống + nảy khi dừng gấp, lắc tắt dần).
  Idle duyệt ở khuỷu 34–43° + trễ vai 3F / khuỷu 6F / cổ tay 9F (13–20° + không key riêng = "liệt"). Trong đòn: chạy con lắc hai đốt theo chuyển động thân (cách làm chưa được người dùng duyệt). Gặp câu design kiểu này thì xác nhận hướng bằng 1 clip trước khi làm cả bộ: đổi hướng giữa chừng mất trọn một bản 4 đòn.
- **Nắm đấm buông bị ngửa** ("bàn tay đang bị ngửa ra quá"): cẳng tay úp (lòng bàn tay quay sau-trong), cổ tay gập 15–25° về phía lòng bàn tay. Kiểm bằng pháp tuyến lòng bàn tay của mesh.
- **Chi nặng có giáp / khiên đi THEO THÂN**, không vung "giữ thăng bằng" (boss chùy Hit b75, "bàn tay bên có khiên đang dao động hơi mạnh, không thực tế"): chuyển động riêng trong không gian ngực ≤ ~10 cm, một chiều. Ngực lùi mà giữ tay bằng IK thì khuỷu duỗi 178° → xoay
  cả tay ở vai. Quá cứng thì thêm lớp quán tính: `timing_spline.md#inertia-layer`.
- Tay đối trọng lúc ném: `attack.md#throw-attack`. Chuyển động tay idle trễ theo thân: `idle.md#hover-lag`.

## raise-overlap
- **Giơ tay có overlap** (chibi pháp sư Showcase, user tự key 2026-11-13: "tay vai giơ cao nhưng hướng cẳng tay bàn tay xuống dưới… cẳng tay theo sau, đạt đỉnh rồi nhưng tay vẫn giơ cao chậm thêm"): lấy đà = vai / khuỷu lên trước, cẳng tay + bàn tay buông;
  cẳng tay theo hướng cánh tay trên của 6F trước, bàn tay theo cẳng tay 3F; tới đỉnh tiếp tục lên rất chậm cùng ngực ưỡn.
- BD vai slerp đường ngắn nhất làm tay văng ngang → đặt đích cổ tay có chủ ý. Tay trượt trên đầu: điểm giữa đẩy ra theo bán kính từ khớp đầu (dây cung cắt vào đầu).

## reach
- Kiểm vai → điểm nắm ≤ dài tay TRƯỚC khi đặt tay, cho mọi key, bằng số đo trên rig. Kiểm cổ tay đứt bằng độ dài cẳng tay (từng "giãn" 22 %).
- Không tới thì dời vai: xoay / nghiêng ngực (đầu bù), đưa Scapula ra trước ~20°, đổi điểm cầm về phía vai. Tay kia đang ngắm thì dùng Scapula, không xoay thân.
- Tay qua đầu mà khuỷu khép vào trong: vai thấp → nhún Scapula ~20°.

## shoulder-compression
- **Vai gấp lõm = da vai bị nén < ~0,3** (tỉ lệ cạnh). Nếp gấp người duyệt khoanh là 0,14–0,20. Hướng khuỷu (pole) và hướng bàn tay quyết định độ nén: xoay pole quanh trục vai→tay, chấm **da vai ≥ 0,30** trước, rồi mới tới khuỷu ra ngoài. Xem ảnh cận xám đặc,
  đúng góc người duyệt nhìn.
- Rig không có xương twist: pole tuỳ ý khi tay gần duỗi làm roll vai lệch P0 tới ±150° ("Vai bị xoắn").
- Ôm vật trước ngực mà khuỷu ra ngang > 5 cm thì vai gập: báo đánh đổi, đừng cố cả hai.
- **Ngưỡng căng da phụ thuộc mesh:** áo khoác low-poly đo 1,9–2,2 ngay khi tay buông tự nhiên. Mốc = pose tự nhiên của chính mesh đó, không dùng cứng 1,6.

## elbow-pole
- Đẩy khuỷu "ra một chút" = đổi pole theo trục ngang, mỗi 0,5 ≈ 3 cm; theo dõi da vai. Ràng buộc cả độ thấp: khuỷu thấp hơn vai 12–20 cm (tay tự do / cầm vật bên hông).
- Cầm vật bên hông / trống tròn: khuỷu ra ngoài vai ≥ ~10 cm. Ôm vật trước ngực: ưu tiên da vai.
- **Khuỷu chìm vào thân** ("Khuỷu tay đang bị chìm vào trong cơ thể"): đo khe ngang da khuỷu ↔ da thân cùng độ cao (P0 7+ cm, tối thiểu 6 cm). Thử "điểm trong mesh" không bắt được với áo một lớp. Luôn xem góc TRÊN.

## pole-spec
**Pole không bao giờ là biến tự do** (user 2026-10-22: "ở dự án game bắn ngang việc để pole vector của IK tự do tốn rất nhiều lần thử hãy rút kinh nghiệm từ đó", ~9 vòng chỉ sửa khuỷu / vai). Nguyên lý: Solid Drawing + Arcs.
1. **Gốc pole đi theo khối nó thuộc về:** khuỷu là con của ngực (hoặc bàn tay khi cầm prop), gối là con của IK bàn chân. Pole trong world bị bỏ lại khi người xoay (gối lệch mũi chân 99–176°).
2. **Hướng khuỷu / gối là một phần spec của key**, đọc từ ref; solver chỉ dò ±30° quanh đó.
3. **Kiểm mọi ràng buộc CÙNG LÚC, mọi key, trước khi render:** gối lệch mũi chân ≤ 30°, khuỷu thấp hơn vai 12–20 cm, roll bắp tay giữa hai key liền ≤ 60°, khe khuỷu–thân ≥ 6 cm, da vai ≥ 0,30. Xung đột thì báo đánh đổi, đừng để mỗi vòng sửa một thứ.

## joint-limits-in-solver
User 2026-10-22: "tạo giới hạn cho các joint để tránh các lỗi bẻ pose quá đà sai Anatomy. AI cũng tránh phải thử quá nhiều lần". Công cụ hiện hành: `tools/joint_rules.py`.
- Đo góc từ VỊ TRÍ KHỚP + lòng bàn tay (gập khuỷu, giơ, xoay vai, sấp / ngửa, gập / lệch cổ tay), không từ Euler local; đuôi xương Wrist có thể không chỉ về ngón.
- Mỗi lần thử reset vai / khuỷu / cổ tay về cùng gốc (quên reset → cổ tay lệch 33 cm). Cổ tay vượt giới hạn thì nắn hướng bàn tay; phải nắn nhiều (~90°) = hướng tay trong spec sai. Khuỷu vẫn vượt = với không tới → sửa spec, không ép tay.
- Giới hạn nới tới giá trị của P0 đã duyệt.

## spline-ik-arms
- "tay thay đạn bị xoay loạn xạ" (lính súng trống đạn Reload spline v1): stepped trông ổn vẫn giấu key có bắp tay xoay 270°. (1) Đo roll bắp tay từng key so lời giải chuẩn; (2) frame giữa dùng IK hai đoạn giải tích, hướng khuỷu nội suy, không dò riêng từng frame; (3) xoắn cẳng tay tính ở key,
  nội suy đường ngắn, đừng cộng dồn unwrap; (4) slerp ép đường ngắn (dot < 0 thì đảo dấu). Đo Δ góc mỗi frame, render cận phía tay đó.

## prop-hand-side-fk
- **Review tay thao tác prop ở góc tay đó đang làm việc**, không chỉ góc game (tay xa camera bị thân che); playblast thêm góc phía tay đó. Đọc tay so với prop ở góc top ("bắp tay phải nằm ngoài cán, khuỷu chĩa xuống trước").
- Tay đang di chuyển prop: diễn **FK** giữa key, prop đi theo tay; IK chỉ khi tay bám vật cố định. Prop xuyên áo thì dang cả cánh tay theo nhịp sin, biên độ tối thiểu đủ thoát.

## thick-bar-grip
Người dùng 2026-11-03 (Ropeway Crank, tay quay dày 9,3 cm): "kiểm tra lại bàn tay, đang bị nắm và nhiều quá".
- Prop dày hơn tầm ôm của ngón → không nắm kín: lòng bàn tay áp thanh, ngón gần mở vắt qua (curl ~0,1). Đo trước bán kính prop, chiều dài bàn tay, đốt ngón. Lỗi chỉ thấy ở ảnh cận.
- Hàng khớp ngón song song trục thanh; xoay bàn tay quanh trục thanh cho cổ tay gập ít nhất (14–27°), lấy lời giải frame trước làm gốc frame sau; xoắn chia nửa khuỷu nửa cổ tay.

## two-hand-gun
- **Ngắm súng 2 tay** (user tự chỉnh P0 2026-11-03, "chỉnh lại khuỷu tay với bả vai"): tay súng duỗi thì **mũi khuỷu chĩa xuống**, cẳng tay sấp ~40° bù. Tay đỡ: khuỷu chĩa xuống–ra ngoài ~35°, cổ tay gập 25° ôm dưới, 2 nắm tay ≤ 6 cm, phải ló ra dưới tay súng ở cam game.

## mirror-arm
- Cần tay trái = tay phải (user 2026-11-26): copy **theo đường cong, cùng frame**: tx đổi dấu, ty/tz giữ, rx giữ, ry/rz đổi dấu; cổ tay cùng quỹ đạo thế giới. Đọc switch FK/IK của tay nguồn trước (đang IK thì anim thật ở IKWrist / PoleArm). Không lật theo mặt phẳng ngực
  (thân xoắn khi chạy làm lệch 20 cm). Skill `/mirror_arm`. Run / walk cần hai tay vung NGƯỢC nhau: `/mirror_arm_run_walk` (lệch nửa chu kỳ).
