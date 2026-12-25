# Các loại chưa có file riêng: Walk/Run, Hit, Death, Skill/Showcase, thao tác máy + mẫu file loại anim
Loại nào đủ bài thì tách thành `details/<loại>.md` theo mẫu, thêm dòng vào `INDEX.md`, xoá mục ở đây.

## template
1. **Đặc trưng & mục tiêu**: anim này cần truyền đạt gì, chuẩn game (loop, độ dài, root motion).
2. **Công thức**: các bước dựng đã chứng minh, theo thứ tự.
3. **Tham số đã duyệt** theo nhân vật / clip.
4. **Feedback**: câu gốc → nguyên tắc.
5. **Lỗi đã gặp & cách sửa**: triệu chứng, nguyên nhân đo được, cách sửa.
6. **Checklist QA riêng** (chung: `qa_anatomy.md#pre-send-checklist`).

## locomotion
Walk / Run. Đã làm: boss chùy Walk 57F (bản b16, chờ góp ý), nhân vật bay áo rộng walk 48F. Loop in-place, chân trụ trượt = 0, nhịp bước, nhún hông, tay đối pha.
- **Nhịp hông:** đáy nhún trùng gót chạm, đỉnh lúc chân vung qua chân trụ; xoay hông cùng pha chân → `legs_feet.md#hip-height`. Gối / đùi lúc nhấc chân → `legs_feet.md#knee-dir`.
- **Phân tích bước từ ref:** dải sát sàn 0–4 / 4–12 cm + điểm thấp nhất mỗi chân ở front / back, đối chiếu đáy nhún của đỉnh silhouette. boss chùy: 2 bước lệch nhau (8,7 cm/14F, 4,7 cm/7F), nhún ~20 cm 2 lần / chu kỳ, đảo ngang 17 cm 1 lần.
- **Mocap từ video không dùng được** cho nhân vật không phải người cầm prop to (MediaPipe / RTMPose, 2026-10-22): chỉ lấy nhịp bước.
- **Walk "cứng nhắc":** quét tầm xoay từng xương trước (đầu, cổ, khố đứng im, khuỷu bị khoá). Thân trễ hông 2F, đầu 50 % trễ 2F, khố trễ 3F + bị đùi đẩy, khuỷu trễ vai 3–5F. Vác vật nặng: vai đi cùng hông; đích = chuyển động cũ dời trễ + ~20 % xoay ngược, không
  bao giờ lấy trung bình làm đích.
- Tay run / walk: `arms_hands.md#mirror-arm`. Loop: `timing_spline.md#loop`.

## hit
Hit / Hurt. Đã duyệt: boss chùy Hit 32F (polish_v7), hero sách bay Hit F0–F14 (chốt 2026-12-07).
- Ngắn, không loop; phản ứng theo hướng đòn, ngực dẫn, đầu / tay / prop trễ (0,15–0,2 quãng BD), hồi về Idle F1.
- Đo độ ngả thân từ hông tới **cổ** (khớp ngực không dời khi ngực xoay quanh nó). Nâng prop "khỏi vai" bằng dời tay không đủ vì vai cũng nhô theo ngực: đặt và đo khoảng hở so với vai (8,5 cm nghỉ → 17 → 14 → 11 → 8,5).
- Tay có khiên đi theo thân: `arms_hands.md#free-arm`. Lắc đầu tỉnh lại: `timing_spline.md#jitter`. Mềm tay + prop: `timing_spline.md#inertia-layer`, `#prop-overlap-weight`.
- **Chép Hit từ nhân vật khác (Book ← Staff):** lấy delta xoay THẾ GIỚI so F0 áp lên Idle của mình (không chép euler local khi rig khác trục), biên độ 60 % (100 % "nghiêng quá"), chân IK giữ chỗ; tay kia = lật gương trễ 1–1,5F theo đường thế giới. Hỏi rõ "14f" là F0–F14
  hay đủ 14 key.

## death
Death. Đã làm: boss chùy Die 72F (polish_v2, chờ góp ý), hero sách bay Dead (đã xuất).
- Không loop; mất trọng lượng có kiểm soát, va sàn, settle; frame cuối giữ yên. Ngã phải mềm như ragdoll, không như tượng đổ (user duyệt 2026-10-26).
- Hỏi gộp: kiểu chết, nguyên nhân, prop buông hay giữ, độ dài. Ragdoll trong clip: `physics.md#ragdoll-in-clip`, `#ragdoll-goal`, `#falls`.
- Nhìn ở cam game trước khi gửi: hông lùi 22 cm, thân ngửa 16° vẫn đọc như dáng khom; phải 28 cm / 24° / đầu ngửa 18° mới ra "mất thăng bằng ra sau".

## skill
Skill / Cast / Showcase. Đã duyệt: chibi pháp sư Showcase v21 (150F); đã xuất: chibi pháp sư Attack v19, Cast v6.
- Anticipation rõ, khoảnh khắc tung chiêu đọc được từ camera game, khớp timing hiệu ứng.
- **Tóm tắt hành động bằng 1 câu cho user xác nhận trước khi dựng** (Showcase v1 + v2 bị trả vì giữ pha của ref mà user không cần: "bỏ giai đoạn đẩy xuống: chỉ bước chân phải lên rồi dang rộng 2 tay ưỡn thẳng người và cười rồi về idle"). Ref chỉ là gợi ý diễn xuất. Lặp lại 2026-12-24 (hero cầm đại kiếm, skill nhảy cắm kiếm): bê đủ pha nén sát đất của ref, GD hỏi "ném xuống sát đất để làm gì thế", rồi "có phải làm 100% y như ref đâu, tối giản lại các hành động anim chứ đang bị thừa thãi chả để làm gì". Mỗi pha phải trả lời được "bỏ đi thì mất gì"; không trả lời được thì bỏ. Gửi danh sách 4–6 pose chính cho GD chọn trước khi dựng.
  Ref nhìn chính diện: trái màn hình = PHẢI nhân vật.
- **Nhịp cười phản diện:** mỗi "ha" 6–7F ở 30 fps, một tràng 5–7 "ha" rồi hít sâu, nhịp hơi lệch, ngực xẹp dần; chỉ ngực + bả vai + đầu nhích nhẹ (±0,6 cm / 1,6°), hông không nhún. Giật cười CÙNG LÚC tay leo lên ("chứ không phải đưa lên xong mới giật").
- **Bước có lực:** dồn trọng tâm sang chân trụ + nhún → nhấc gót → rời mũi → qua giữa → chạm gót → cả bàn + nhún đỡ → đẩy lên. Về idle: lún quá idle rồi nảy nhẹ rồi về F0, không nội suy thẳng.
- **Ref là anim game trên modelviewer.lol:** xuất .glb (hỏi trước khi tải), đọc vị trí + xoay khớp mỗi frame. Video góc trước làm đọc nhầm "bước chân ra sau" thành "co gối" suốt v1–v7. Retarget: thân lấy đường cong có hệ số co, tay lấy hướng cánh tay / cẳng tay / mặt bàn
  tay rồi giải FK nối tiếp; tránh đầu chibi.
- Giơ tay có overlap: `arms_hands.md#raise-overlap`. Áo choàng: `timing_spline.md#secondary-cloth`. Frolvy IK foot `roll`: + nhấc gót, − xoay quanh gót.
- **Đoạn giữ thế tụ khí:** chỉ rung tay cầm vũ khí, thân đứng yên (hero cầm kiếm giơ trời, 2026-12-23; thân nhún 9 cm mỗi nhịp bị chê "mạnh quá", giảm còn 2,5 cm vẫn bị trả: "chỉ cần tay cầm kiếm rung là được, không cần cả người phải giật").

## other
Thao tác máy / idle công nhân (game công nhân; Idle Wipe, Clean Output, Ropeway Crank đã xuất 2026-11):
- **Đo prop từ FBX team trước khi viết:** prop có thể là con của `root`, team key bám tay → rig mới phải thêm đúng khớp + control theo cổ tay, nướng khi xuất. Tay nào cầm gì đo bằng khoảng cách mọi frame. Model máy chưa có trong scene thì tỉ lệ là "chờ dữ liệu", không đoán.
- **Hỏi "cầm gì" cho từng clip** (worker cầm sổ ở máy thường nhưng ở Ropeway thì KHÔNG), ghi vào bảng pha.
- **Chibi tay ngắn:** đo vai→điểm chạm (trán, miệng) trước khi viết pha; đầu cúi / nghiêng đón tay. Găng to che mắt ở front → cổ tay cao sát vành mũ, lệch về thái dương.
- **Camera trên cao:** chuyển động trong mặt phẳng đứng chỉ còn một vạch; chọn mặt phẳng ngang hoặc dồn phần đọc vào ngả thân, vai, hông, đầu (góc đầu ≥ 30–40°, giữ ≥ 20F).
- **Tay khoá vào bộ phận máy quay đều:** bàn tay đi đều, sức đặt vào thân (dẫn trước tay ~2F).
- **Idle biến thể:** hai đầu chép đúng Idle gốc để khớp pha thở; giữ thân + đầu như dáng gốc, chỉ diễn phần GDD ghi. Nối về: `timing_spline.md#idle-rejoin`.
- Kiểm xuyên bằng mesh skin đủ trọng số + pháp tuyến gốc; định hướng "ra xa khớp đầu" báo giả ở mặt dưới vành mũ.
- **Hoe (cán dài, 2026-11-10):** cầm SÁT ĐUÔI cán, cán chéo để khỏi xuyên bụng; lưỡi lệch phải ≥ 25 cm mới lộ ở cam game nhìn lưng. Loop có va chạm: đặt frame chạm GIỮA clip, F1 = dáng trung tính, giữ tấn = Idle.
- **Cưỡi thú (game cưỡi thú):** giữ thân + chân theo key cưỡi của team, chỉ lắp / retarget tay và thân trên.
