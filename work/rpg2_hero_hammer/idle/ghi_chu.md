# Pose idle búa (F1 đòn phải) - 2026-11-30
- File: Hero_Hammer_Idle_pose.fv (từ Hero_Hammer_Right.fv, rig Hero_Rig_V2). Layer additive "HammerIdle", key ở frame 1.
- Pose: chân rộng (phải lùi, trái trước, mũi chân hướng ra), hạ hông 6 cm, hông/ngực xoay phải (-8 / -6 / -8 độ), đầu quay lại nhìn trước.
- Tay phải: khuỷu gập ~95°, búa một tay, cán chếch 30° ra ngoài, đầu búa cách đất ~20 cm, mặt đập hướng trước-sau. Nắm tay curl 0.8.
- Tay trái: thả lỏng, khuỷu gập, curl 0.25.
- Grip: CTL_HandSp_R xoay -21° (bù tịnh tiến) để cán nghiêng mà cổ tay chỉ gập ~45°.
- Chưa xuất FBX, chưa playblast.

## 2026-11-30 17:40 — v2 (dựng lại sau khi Frolvy sập)
- Hero_Hammer_Idle_pose_v2.fv: mở từ Hero_Hammer_Right.fv gốc, áp lại pose + key của người dùng thẳng lên Base, KHÔNG có anim layer (layer additive làm rotate bị giật).
- 61 control, key ở frame 0 (FK/thân/chân/vải/ngón...) và frame 1 (IK tay cũ, không dùng vì tay đang FK). Đối chiếu 213 joint ở các frame: lệch 0.
- Picker Hero_Simple dựng lại; camera Hero_Rig_V2:camera1 còn nguyên từ file gốc.
- Bản Hero_Hammer_Idle_pose.fv (17:03) là bản cũ có layer, không dùng nữa.

## 2026-12-01 — v3: sửa theo Director (pose idle)
- v2 = pose của người dùng (giữ nguyên để so). v3 = v2 + sửa: ngực bớt cúi 27→18° (đầu bù lại giữ nhìn thẳng), khuỷu phải gập 20°, búa giữ nguyên chỗ (lệch <0.6), đáy đầu búa cách đất 18, tay trái giữ chỗ + nắm lỏng hơn (curl 0.45), gối trái bớt xòe (lệch hướng mũi chân 21°→8°).
- Chưa sửa: tà áo choàng chĩa ngang (để polish), mặt đập búa (kiểm ở Active f9–13). Cận tay phải: ôm cán ổn, không sửa nắm.
- Không dùng anim layer; key vẫn ở frame 0.

## 2026-12-01 — v4: pose idle theo ref Thor (Marvel Rivals, ảnh đứng thẳng cầm búa bên hông)
- Dựng lại từ pose 0: đứng thẳng, chân rộng nhỉnh hơn hông (cổ chân ±22), mũi chân ra 10°, hạ hông 1.5, ngực ưỡn nhẹ (-3°), đầu thẳng.
- Tay phải thả dọc thân hơi xa, búa treo ngang hông: cán chỉ ra trước-ngoài ~18°, đầu búa dựng đứng (trục đầu thẳng đứng) ở độ cao tay, cách chân >19. Nắm tay curl 0.8. Cổ tay xoay ~35° (trong mức rig), HandSp = 0.
- Tay trái thả, nắm lỏng (curl 0.6). Không anim layer, key frame 0.
- v3 (Director) và v2 (pose của người dùng) còn nguyên.
