# Chân, bàn chân, hông (trọng tâm), sàn (mọi loại anim)

## steps-contacts
- Không giả định "in-place" hay tấn chính diện: root không trôi nhưng một chân có thể bước tới rồi lùi. Đo dải tiếp đất ở từng view; P0 dựng từ chân lên.
- Đo tiếp đất bằng **mũi chân**, không bằng cổ chân (`user_blocking.md#các-bước`).

## weight-shift
- Chân kia nhấc thì thân phải dời về chân trụ (Attack f25: 0,2 m). Chỉ lộ ra trên ảnh chồng 2 màu (front / back / top cùng "thừa một phía, thiếu phía kia"), IoU không chỉ ra.

## foot-detach
- Fit theo hình bóng làm BÀN CHÂN ĐỨT khỏi ống chân mà IoU không thấy. Chân đang tựa: dời hông về bàn chân; chân nhấc: kéo bàn chân về tầm. Kiểm độ dài ống chân sau mỗi lần dời hông / dời bàn chân.
- "Dưới đất": xem bộ phận nào thấp nhất trước khi nâng hông (có khi là mũi chân, nâng hông là sai).
- Bước xa mà không nghiêng bàn chân = ống chân giãn, gối lệch 83° so mũi chân: bước ngắn hơn.

## knee-dir
- Hướng gối so mũi chân không áp dụng khi bàn chân chúc dốc (chân nhấc, kiễng): nhìn cận.
- Pole gối theo hướng gối mong muốn, là con của IK bàn chân (`arms_hands.md#pole-spec`), không theo mũi chân xoay ngoài.
- Chân sau duỗi thẳng nhìn "căng" → gối sau 20–30°; riêng Idle 1 pose đứng lâu thì gối sau gần thẳng 8° (`idle.md#one-pose-aim`).
- **Gối vặn lúc nhấc chân** (boss chùy Walk b13, user: "chân trái bước lên khớp đầu gối đang xoay vặn khá nhiều"): gối xoay ra ngoài so hông 29° → 50° cùng lúc bàn chân xoắn ngược 17° quanh ống chân. Đo `knee_yaw` (gối so hông) và `foot_tw` (bàn chân so mặt phẳng gối, quanh ống chân), không đo
  "gối so mũi chân"; khi nhấc `foot_tw` lệch không quá vài độ so lúc trụ (~15°). Sửa, cổ chân giữ chỗ: (1) xoay đùi quanh đường hông → cổ chân, chặn mềm ~35°; (2) xoắn cổ chân cho `foot_tw` đi thẳng giữa hai giá trị lúc trụ; (3) gập cổ chân trả mũi chân về đúng độ cao (xoắn làm chìm 3–4 cm).
- **Đùi giật sau một đoạn chỉnh tay ngắn** (Walk b16, user: "check lại rotate của đùi phải"): user xoay gối F23–F28 mà F22 / F29 giữ giá trị cũ → xoắn tụt 30° trong 4F. Giữ ý của user nhưng trải ra cả pha vung (làm mượt, hoà hai đầu cửa sổ), xoay đùi quanh trục hông → cổ chân. Sau mỗi lần user chỉnh
  tay một đoạn, quét bước / gia tốc ở hai mép đoạn đó.

## hip-height
- **Nhịp hông so với bước chân** (Walk b15, user: "anim chủ hông đang lệch nhịp so với bước chân"), đo bằng tương quan chéo giữa hông và độ mở hai chân:
  - Nhún: đáy trùng lúc gót chạm đất, đỉnh lúc chân vung qua chân trụ (bản cũ trễ 3–6F).
  - Xoay hông cùng pha với chân: chân ra trước thì hông bên đó ra trước, đỉnh ở lúc gót chạm (bản cũ ngược pha dù biên độ và độ mượt đều "đẹp").
  - Sửa: dời chiều cao root, đặt lại xoay hông theo độ mở chân, giữ hướng thế giới của Spine1, IK chân lại về cổ chân cũ và hướng gối cũ. Đo lại dấu sau khi sửa (xoay quanh −Z ngược dấu atan2, lần đầu ra 68°).
- Đo độ cao hông từ ref bằng **đai lưng** (trước + sau), không bằng khe đùi hay vạt khố.
- Hông xoay quá nhiều làm đùi dạng ngang = dáng ếch / sumo (`idle.md#one-pose-aim`).
- **Chibi chân ngắn:** hông lên 1,5 cm làm gối IK chạm duỗi thẳng rồi khựng. Trong idle giữ gối IK ≤ ~165°; "gối giật" = đỉnh gia tốc góc gối (chibi trượng: 1,25 → 0,22°/F² khi giảm nhún còn 60 %). Duỗi < ~12° là IK kẹt thẳng.

## floor
- Sai số sàn cộng dồn khi key sau dựng trên ĐÍCH của key trước: ghim chân theo lịch tiếp xúc.
- Kiểm bằng **đỉnh mesh thấp nhất** của bàn chân, không bằng khớp. Đặt bàn chân phẳng bằng cách lăn (roll) làm mũi chân xuyên sàn 8–9 cm: lấy hướng bàn chân P0, chỉ xoay yaw theo thân, cổ chân ở độ cao P0.
- Gót có thể skin một phần theo gối (dép map2 ~44 % `Knee_R`): chân ngả sau làm gót lún 1,1 cm dù cổ chân đúng → nhấc gót ~5° + nâng cổ chân tới mức sàn rest.

## ik-twist-180
- IK 2 đoạn dò góc xoắn đùi / cánh tay: hai cách xoắn cách nhau 180° cho **cùng vị trí gối và cổ chân** → váy / đùi bị xé ở góc trước / 3/4 mà cam game ngang không thấy. Luôn chọn xoắn nhỏ nhất trong các lời giải đúng, xem góc trước trước khi gửi.

## foot-lock
- **Khoá bàn chân khi hông xoay / dời: đừng chặt hơn Idle** (lính ném dao Shoot b7, user thấy "chân bị rung"): ngưỡng độ duỗi ≥ độ duỗi chân của chính Idle, cực gối = hướng gối của Idle. Ngưỡng cố định 96 % làm hông các key giữa thấp 2,2 cm và gối sau đổi 11–13°. Đo gập + hướng gối mọi key.
- **Pet game thủ thành và nhân vật bay:** không khoá chân, không tiếp đất (`pet.md`).
