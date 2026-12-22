---
name: mirror_arm
description: "Đối xứng tay trái ↔ tay phải trong Frolvy bằng cách copy theo đường cong, cùng frame, cùng quỹ đạo cổ tay trong thế giới (run, walk, idle). Tự đọc tay nguồn đang FK hay IK. Dùng khi người dùng gõ /mirror_arm, hoặc nói \"đối xứng tay\", \"copy tay trái sang tay phải\", \"copy tay phải sang tay trái\", \"mirror tay\", \"hai tay giống nhau\"."
---

# /mirror_arm: đối xứng tay trái ↔ phải trong Frolvy

Người dùng chốt 2026-11-26: khi cần đối xứng (run, walk, idle) thì **luôn làm theo cách này**. Không thêm độ lệch nhịp nếu người dùng không nói. Cần hai tay vung ngược nhau: skill `mirror_arm_run_walk`.

## Bước làm

1. **Tìm cửa sổ Frolvy:** `wmctrl -l | grep -iE 'frolvy|fovy'`, lấy cổng `[MCP 98xx]` của file người dùng nói (nhiều cửa sổ thì đọc tiêu đề, không đoán 9877). Kiểm scene: `python3 -I tools/frolvy_call.py <cổng> - --tool get_scene_info`.
2. **Kiểm trước (không ghi):**
   `echo "exec(open('<repo>/tools/frolvy_plugins/mirror_limb/mirror_limb.py', encoding='utf-8').read()); mirror_arm(api, 'L', dry=True)" | python3 -I tools/frolvy_call.py <cổng> - --timeout 280`
   Trả "REFUSED" thì dừng và báo lý do bằng lời (rig trái / phải không phải gương, hoặc tay nguồn không có key).
3. **Làm:** cùng lệnh, bỏ `dry=True`. `'L'` = trái → phải, `'R'` = phải → trái. Lệnh tự in kiểm.
4. **Báo bằng lời:** tay nguồn IK hay FK, đường cong lệch bao nhiêu (phải 0), cổ tay trong thế giới lệch bao nhiêu (phải 0), góc khuỷu hai tay lệch tối đa bao nhiêu độ. Khuỷu lệch > 15° thì nói thẳng: thân xoắn làm vai bất đối xứng, đề nghị hạ pole tay đích nếu xấu.
5. **Không lưu file.** Người dùng bấm play xem rồi nói "lưu" thì lưu thành **bản mới**. Nói xấu thì hoàn tác: mỗi lần chạy tốn nhiều bước undo (thường 3–4), undo từng bước rồi **đo lại bằng số**, không đếm bước.

## Luật cốt lõi

- Hai tay **cùng đường cong, cùng frame**; cổ tay đi cùng quỹ đạo trong thế giới. Quy tắc kênh: tx ×-1, ty / tz giữ, rx giữ, ry / rz ×-1.
- **Đọc switch FK/IK của tay nguồn trước** (`CTL_ArmSwitch_<L|R>.fkIk`). Đang IK thì anim thật ở `CTL_IKWrist` + `CTL_PoleArm` (+ `Scapula` vẫn FK); control FK chỉ là số cũ. Lệnh tự làm việc này và chuyển tay đích sang cùng chế độ (không snap).
- **Không lật theo mặt phẳng ngực:** thân xoắn khi chạy làm tay kia lệch hơn 20 cm trong thế giới.
- Chỉ đụng tay. Ngón, `handPose`, vũ khí, thân, chân giữ nguyên. Chân chưa có lệnh.

## Tuỳ chọn khi người dùng nói rõ

- **Lệch vài độ** (2026-11-26: "tay phải lệch tầm 5–8 độ so với tay trái", chọn "mở ra ngoài"): chạy `mirror_arm` xong chạy MỘT lần `spread_arm(api,'R',6.5)`. Xoay cả quỹ đạo tay + pole quanh vai, giữ nhịp / biên độ. Làm lại thì chạy `mirror_arm` trước. Chỉ tay IK. Hướng khác thì hỏi, lệnh chưa có.
- **Lệch nhịp**: `shift=<số frame>`. Nửa chu kỳ thì theo skill `mirror_arm_run_walk`.
- **Giảm biên độ vung N%**: nhân (1−N) độ lệch quanh trung bình của mọi kênh IKWrist + PoleArm, hai tay cùng hệ số; hoàn tác bằng chia ngược.

## Bẫy Frolvy đã gặp

- `set_attr` trên kênh chưa có key không dính (lệnh đã tạo key mọi frame trước).
- `delete_key` cần frame số nguyên. `set_frame` với số lẻ (7.5) làm script treo.
- Đặt `fkIk` khi auto-key bật có thể rải key lên switch: lệnh dọn sẵn, vẫn kiểm `CTL_ArmSwitch_*.fkIk`.
- Kiểm gương của Scapula lấy nhóm cha `CTL_Chest_M_follow` (lệch `CTL_Chest_M` ~1,5° khi cột sống uốn). "REFUSED" với độ lệch nhỏ (~0,03) thì xem lại điểm này.
- Frolvy có thể khởi động lại / đổi file giữa hai lượt, bận thì trả chậm hàng phút: kiểm scene trước khi sửa, không chạy lệnh thứ hai chồng lên.

Ba lần làm sai trước đó (2026-11-26): chép control FK trong khi tay nguồn đang IK; lật theo mặt phẳng ngực (thân xoắn 3–16° làm cổ tay lệch 24 cm); tự thêm lệch nửa nhịp khi không ai yêu cầu.
