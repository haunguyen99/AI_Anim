# Director input: refine cho anim_hero_hammer_right (2026-12-04)

## Việc cần chấm
Mốc: **sau breakdown, trước refine**. Người dùng đã dựng blocking + tự thêm/chỉnh breakdown trong `Hero_Hammer_Right_v2.fv` (Desktop/DataHDD/Ngoc/RPG2, rig Hero_Rig_V2, đang mở trong Frolvy). Cần director phân tích v2 và **đề xuất các pose Refine cần thêm** (key trung gian) để làm sang v3.
- Mọi key trong v2 (blocking + breakdown của người dùng) là **pose đã chốt, bất khả xâm phạm**: chỉ được đề xuất THÊM key ở frame chưa có key; không đề xuất đổi giá trị / frame / nội suy của key có sẵn. Thấy pose chốt gây lỗi thì ghi mục riêng "Báo người dùng", đừng đưa vào danh sách sửa.
- Không tạo anim layer. Key thẳng lên Base. Frolvy (cổng 9877) không phải việc của director, chỉ đọc số liệu dưới đây.

## Đối tượng
- Hero RPG2 (chibi, cao ~180, một tay phải cầm búa dài ~94). Quay mặt +Z; bên phải nhân vật = −X. Game RPG 2 / Assassin Quest, 30 fps, camera game nhìn xuống 3/4 (chưa xác nhận).
- Clip 31 frame (f0..f30; **dùng số frame của file Frolvy, f0 = idle**, f30 = idle). GDD mục 3.2: Startup f1–8, Active f9–13, Recovery f14–30 (co giãn theo Attack Speed 0.8x–1.6x, ~11–21 frame). Hit-stop 1f do code.
- Ý đồ: chém một tay từ phải sang trái 180° (chéo, không ngang). Gồng f1–8 (hạ búa ra sau hông phải, kéo lên qua vai phải, đỉnh gồng f7), quật f9–13 (điểm trúng f11), quá đà + hồi f14–23, về idle f30.
- Ref: video Thor (Marvel Rivals "Mjolnir Bash", cam sau lưng, nhát đầu từ phải sang trái, giây ~1.6–4 của đoạn 40 giây đầu). File ref đã mất trong /tmp (có thể tải lại nếu cần). Không có ảnh chụp pose v2: chấm bằng số liệu; ghi "Cần animator render" nếu cần ảnh.

## Key trong v2 (các control chuyển động; frame file)
- Thân: Root_M [0,3,7,9,11,13,15,18,23,30]; RootX_M, Neck_M, Head_M, Scapula_R/L, Shoulder_R/L, Elbow_L, Wrist_L, HandSp: [0,3,7,9,11,13,18,23,30]
- Người dùng thêm: Spine1_M, Chest_M: +f5; Elbow_R: +f1; Wrist_R: +f1, f2; Root_M: +f15
- Chân: IK (LegSwitch=1). Mũi chân hai bên đứng yên cả clip; chân trái đứng yên; gót chân phải nhấc (mắt cá y 9.7 → 15.6 từ f4 tới f23, về 9.7 ở f30).
- Vải: SkirtSide1_R/L, SkirtFront1_M do người dùng key; khăn A/B và váy sau đứng yên (chưa làm; v3 cũ có refine khăn + váy thử không còn trên đĩa, coi như chưa có).
- Ngón tay: curl/thumbCurl ở ArmSwitch_R/L không đổi trong clip (grip tay phải 0.8, tay trái 0.25).

## Số đo (cm thế giới, góc độ)
Đầu búa (WeaponEnd) theo frame: f0 (−52,76,8); f1 (−66,114,7); f2 (−67,142,13); f3 (−54,149,21); f4 (−50,160,12); f5 (−43,172,−13); f6 (−35,164,−47); f7 (−30,147,−65); f8 (−44,147,−55); f9 (−65,150,−27); f10 (−67,156,38); f11 (−17,105,97); f12 (17,59,86); f13 (45,52,56); f14 (46,49,53); f15 (46,47,50); f16 (45,46,49); f17 (44,46,48); f18 (43,46,49); f19 (43,51,52); f20 (40,63,55); f21 (33,74,54); f22 (23,78,50); f23 (12,79,50); f24 (0,80,51); f25 (−15,81,50); f26 (−30,81,44); f27 (−42,81,33); f28 (−49,79,21); f29 (−52,77,11); f30 (−52,76,8).
Bước đầu búa mỗi frame (cm): f1 40, 29, 17, 15, 28, 35, 26, 18, 35, **66, 93**, 58, 42, **5**, 3, 2, 1, 1, 6, 12, 13, 11, 11, 12, 15, 16, 16, 14, 10, 4 (f30).
Cổ tay phải di chuyển mỗi frame (cm): 20, 29, 17, 14, 24, 26, 18, 16, 27, 61, 67, 32, 19, 1, 1, 1, 1, 1, 3, 6, 10, 12, 12, 12, 14, 15, 15, 13, 9, 3.
Xoay thế giới mỗi frame (độ) vai P / khuỷu P / cổ tay P / ngực / đầu / hông: f9 33/27/27/12/2/13; f10 60/59/55/24/11/7; f11 66/75/77/29/15/5; f12 27/50/56/16/3/5; f13 19/33/42/7/3/3; f14 2/2/6/2/2/0; f15–f18 ≤ 4; f19 4/10/10; f20 8/24/24; f21 12/31/30; f22 15/29/26; f23 14/18/14.
Điểm chính theo frame (đầu, cổ tay phải, gốc/đầu búa, độ nghiêng trục búa so với phương thẳng đứng, yaw đường vai / đường hông, góc khuỷu P / T, cổ tay P tới ngực): 
- f0: head (−2,139,−5) wristR (−40,80,−23) axis 76° shYaw −162 hipYaw −170 elbow 155/146 reach 57
- f1: wristR (−53,90,−12) axis 27° elbow 137/144
- f3: head (−6,124,21) wristR (−59,116,23) axis 23° shYaw −150 elbow 123/133
- f5: head (−4,130,16) wristR (−59,146,2) axis 58° elbow 131/128 reach 66
- f7: head (−5,134,3) wristR (−51,140,−40) axis 101° shYaw −147 hipYaw −168 elbow 143/127 reach 69
- f9: head (−3,134,12) wristR (−69,123,−6) axis 61° shYaw −164 hipYaw 179 elbow 149/127
- f10: head (−2,130,23) wristR (−53,129,52) axis 58° shYaw −178 hipYaw 175 elbow 156/130
- f11: root (0,83,6) head (2,122,34) wristR (−3,89,71) hamBase (4,90,82) axis 61° shYaw 168 hipYaw 171 elbow 161/135 reach 57
- f12: head (4,116,37) wristR (10,66,54) axis 92° shYaw 158 hipYaw 168 elbow 151/139 reach 53
- f13: root (0,79,6) head (5,113,38) wristR (21,65,37) axis 112° shYaw 153 hipYaw 166 elbow 139/143 reach 46
- f15: wristR (20,64,35) axis 119° elbow 139/145; f18: head (7,114,38) wristR (18,64,35) hamEnd (43,46,49) axis 122° shYaw 152 hipYaw 167
- f23: head (−2,128,24) wristR (−21,76,44) hamEnd (12,79,50) axis 64° shYaw 170 hipYaw 177 elbow 127/155
- f30 = f0 (idle).
Ghi chú: trục búa tính từ joint Weapon tới WeaponEnd (có thể không trùng trục cán; kiểm bằng ảnh nếu quan trọng). Đầu búa không có khoảng cách với đầu < 55, với ngực < 62 (f7–f15, đo ở bản trước).
Đã biết: f14–f18 búa gần đứng yên (đầu búa 46,49,53 → 43,46,49: ~12 cm/5 frame), phanh 42 → 5 cm/frame ở f13→f14. Người dùng đã chọn quá đà nhẹ (không phải lỗi).

## Hỏi director
1. Đọc cả clip: nhịp, khoảng cách giữa các key, chỗ nào thiếu pose trung gian để đạt chất lượng refine (đường cung của búa, hông dẫn → vai → tay → búa, anticipation, overlap/follow-through của đầu, tay trái, vải/khăn, ngón tay nắm lúc chạm, hồi về idle).
2. Với mỗi pose refine đề xuất: **frame + bộ phận + vì sao (nguyên lý) + hướng sửa với số đo ước lượng (cm / độ)**, đánh mức A (cần) / B (nên) / C (tùy chọn), nêu rõ [đo] hay [mắt]. Chỉ ở frame chưa có key.
3. Sắp thứ tự nên làm; chỉ ra việc nào là *thêm key mới* và việc nào đụng tới key đã chốt (đưa sang mục "Báo người dùng").
4. Ghi nhận xét theo "thấy gì → nên thấy gì → sửa hướng nào" bằng lời thường (người dùng là animator). Ghi nhật ký vào `work/rpg2_hero_hammer/right/director_log.md`.
