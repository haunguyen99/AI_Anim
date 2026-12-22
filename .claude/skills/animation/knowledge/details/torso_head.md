# Thân, cột sống, đầu (mọi loại anim)

## spine-chain
- **Cột sống gãy khúc** (người duyệt khoanh, boss chùy P0): dời riêng Chest làm chuỗi Root→Spine1→Chest→Neck zigzag (3→1→15→7). Dời thân trên phải chia đều theo chuỗi; góc gập ngang và dọc giữa các đốt không đổi dấu xen kẽ, mỗi đốt ≤ ~10°.
- Nhìn nghiêng: góc ngả trước tăng dần từ hông lên đầu (P0 boss chùy 10→9→21→43°); đốt ngực–cổ đứng thẳng giữa hai đốt nghiêng = lưng ưỡn ngược. Dời Chest thì dời cả vai / bả vai, chỉ ghim cổ tay.

## partial-fix-hip
- **Sửa một phần, giữ nguyên phần còn lại** ("Hip nghiêng về trước nhiều quá… giữ nguyên thân trên"): xoay Root quanh **gốc cột sống** (đầu Spine1), không quanh khớp Root, bù ngược ở Spine1; tâm xoay bàn chân lấy trước khi nghiêng; đạo cụ neo vào hông thì dời theo. Kiểm số: gốc sống, 2 vai, tay cầm prop,
  khuỷu, mắt cá trùng bản cũ (xoay quanh khớp Root làm thân lùi 2,4 cm, khuỷu 55→37°).

## world-axis-roll
- **Xoay theo trục world sẽ lệch khi hướng người đổi** ("vai đang bị bẻ xuống quá đà"): chest_roll quanh Y world vốn hạ vai phải, người xoay thêm 30° thì kéo vai TRÁI xuống 2,8 cm. Xoay theo trục local; đổi hướng người thì đo lại chênh 2 vai và xem góc 3/4.

## twist-reading
- Silhouette mù với xoắn thân khi prop và chân chiếm viền (18 thử đều IoU 0,64–0,67): đọc bằng việc camera nào thấy ngực / lưng, ghi lại suy luận. Đọc không chắc thì để người duyệt xem.

## body-height
- Đo đỉnh đầu trước khi quyết độ gập: f13 gập quá (đầu thấp 25 cm) trong khi ref chỉ thấp hơn lúc đứng ~10 cm.

## square-body
- Lỗi KHỐI LỚN mà IoU không thấy: thân lăn / xoắn ở pose ref đứng vuông (hông lăn 13°, vai xoay 40–50°). Đo đường hông / vai (yaw, roll), sửa về đích đọc từ ref (vuông = 0°, KHÔNG lấy P0), rồi giải lại tay. Fit hàng loạt thì khoá twist / roll khi ref đối xứng.

## open-to-camera
- **Game cuộn ngang: mở người về phía camera** ("cho body xoay hướng ra góc cam khoảng 30 độ nữa"): ngực mở ~55° ra cam, prop vẫn ngắm thẳng mục tiêu. Đặt P0 side view bắt đầu ở tư thế mở này. Đổi hướng người thì đặt lại prop theo hông mới và giải lại mọi key cầm prop.
- Muốn ngực quay về camera: **xoắn eo / ngực** (Spine1 −25, Chest −30), hông vẫn gần hướng mục tiêu (`idle.md#one-pose-aim`).
- Lấy đà phải đọc được **từ góc camera**: xoắn ngực gần như vô hình ở góc nghiêng → ngả thân ra sau (14°) + kéo khuỷu thấp ra sau.

## lean-from-hip
- Đổ người về mục tiêu bắt đầu từ hông, không từ cột sống (chốt game bắn ngang Idle v19: chậu hông 7,5°). Các bản bị bác: `idle.md#one-pose-aim`.

## head
- **Giữ hướng nhìn:** khoá yaw theo hướng đã duyệt; bù pitch sớm để đầu vẫn trễ sau cổ.
- **Đầu cũng mở ra cam** ("đầu cũng nên xoay ra khoảng 20-30 độ"): ~25°, không khoá thẳng mục tiêu. **Mặt nhìn thẳng, không cúi gằm** (nhân vật nỏ: "Cho nhân vật ngẩng đầu lên, để mặt nhìn thẳng về phía trước"), sửa cả các clip nối nhau.
- **Đầu không ngửa khi súng giật** (GD, cao bồi súng lục): khoá hướng đầu thế giới đúng P0 mọi frame, phần bù chia đôi cổ / đầu.
- Đầu ngửa / chúi: đo hướng đầu (az/el) và mép đầu bằng số so ref. Đầu / cổ chúi trước → cổ ngả sau 8°.
- Đầu nhìn theo mục tiêu: giải cả rx + ry + rz, giữ pitch / roll của dáng gốc; xoay riêng ry làm gãy cổ.

## turn-chain
- Quay người / quay đầu (Idle Wipe, user 2026-11-02: "chỉ xoay mỗi ngực nên cảm giác cơ thể bị robot"): bắt đầu từ HÔNG, chia dọc chuỗi (35° = hông 8 / eo 6 / ngực 8 / cổ 5 / đầu 8; 20° = 4 / – / 4 / 4 / 8). Chân IK giữ chỗ (trượt ≤ 0,02 cm). Idle "giữ thân yên" vẫn cần hông góp vào cú quay.

## look-beat
Cú nhìn phụ trong anim lặp (Ropeway Crank p4, 2026-11-03):
- Nhìn lên vật cao mà chỉ ngẩng thì từ cam trên cao gần như không thấy: thêm quay đầu ~25° về phía vật.
- Pitch + yaw theo MỘT đường cong (lên → giữ → về), đừng ghép từ nhiều key (đầu khựng giữa pha). Thân (3–5°) quay cùng chiều, dẫn trước đầu ~2F.
- Thân chồm / ngửa kéo pitch thế giới của đầu: đo mỗi frame rồi bù ở cổ / đầu. Lúc giữ cho trôi nhẹ ~0,4°/F.
