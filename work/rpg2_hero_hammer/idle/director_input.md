# Director input: pose idle búa Hero RPG2 (2026-12-01)

## Đối tượng
- Clip: `anim_hero_hammer_right` (đòn chém búa từ phải sang trái 180°), 30 fps, 30f: Startup f1–8, Active f9–13, Recovery f14–30 (GDD Notion "[RPG 2] Thiết kế vũ khí: Búa" mục 3.2).
- Cái cần chấm: **một pose idle búa (1 frame, key ở frame 0, không có anim layer)**, làm pose bắt đầu f1 của đòn phải. Mốc: `p0` (pose key đầu tiên).
- File: `work/rpg2_hero_hammer/idle/Hero_Hammer_Idle_pose_v2.fv` (Frolvy, rig Hero_Rig_V2, hai tay FK). Người dùng tự chỉnh lại pose sau bản AI ban đầu: pose dưới đây là bản người dùng sửa.
- Nhân vật: hero chibi (cao ~180 đơn vị, đầu to + mũ trùm), một tay phải cầm búa (búa dài ~94 đơn vị, đầu búa có hai mặt đập, mặt đập quay theo trục đầu búa). Quay mặt về +z; bên phải nhân vật = −x.
- Ref của người dùng (2 ảnh, đã mất file, mô tả lại): (1) người cầm rìu nhìn từ sau lưng: tay phải thả bên hông, cán rìu chếch xuống sau, đầu rìu thấp sát đất phía sau chân; (2) phác thảo người cầm búa lớn: chân đứng rộng, tay phải thả bên hông, cán búa chếch ra ngoài, đầu búa gần/chạm đất. Video ref Thor (Marvel Rivals) "Mjolnir Bash", cam sau lưng, một tay phải.
- Ý đồ đã nói với người dùng: cầm một tay phải, đường chém chéo, búa idle thấp bên hông phải, thân hơi xoay sẵn sàng, trọng tâm hai chân, vai thả lỏng; từ idle có thể vào gồng đòn phải (hạ búa ra sau hông phải, kéo lên qua vai).
- Camera game RPG2: chưa biết rõ (cần director xét từ nhiều góc); camera1 trong file nhìn từ trên xuống.

## Ảnh (thư mục `/home/ngocvb/.claude/projects/-home-ngocvb-Projects-AI-animation/20c05aa4-d3ac-48e4-b798-eeda2affb298/tool-results/`)
- `mcp-frolvy-blob-1796091429076-semed7.png`: nhìn chính diện (view của người dùng)
- `mcp-frolvy-blob-1796091436631-9b8gvb.png`: chính diện, camera cách 330
- `mcp-frolvy-blob-1796091437197-xxjcks.png`: bên phải nhân vật (nhìn từ −x), mặt nhân vật quay sang phải ảnh
- `mcp-frolvy-blob-1796091437816-y63e4v.png`: 3/4 trước-phải (tay cầm búa ở trái ảnh)
- `mcp-frolvy-blob-1796091438365-pfy0va.png`: 3/4 sau-phải
- `mcp-frolvy-blob-1796091438897-2kbrod.png`: camera1 (từ trên xuống)

## Số đo (đơn vị scene, y lên; góc độ)
Vị trí joint thế giới:
- Root_M (−2.4, 87.6, −4.5); Chest_M (−0.6, 115.1, −5.1); Head_M (−4.8, 131.2, 9.4); HeadEnd (−4.6, 170.2, 14.9)
- Vai phải (−18.1, 123.4, −7.5), khuỷu phải (−26.8, 101.1, −24.6), cổ tay phải (−36.1, 83.7, −37.2)
- Vai trái (14.7, 120.6, 5.6), khuỷu trái (31.0, 96.1, 6.0), cổ tay trái (36.6, 77.7, 19.3)
- Hông P (−16.4, 82.6, −7.9), gối P (−17.8, 44.6, −3.2), cổ chân P (−15.8, 9.5, −16.9), mũi chân P (−21.5, 3.9, −2.2)
- Hông T (11.5, 81.5, −3.2), gối T (19.8, 46.8, 10.9), cổ chân T (29.5, 11.3, 3.1), mũi chân T (32.1, 3.9, 17.9)
- Gốc búa (nơi nắm) (−36.7, 76.7, −46.9)

Control (rx, ry, rz độ, trục thế giới ở T-pose; +ry = xoay sang trái nhân vật; +rx = cúi tới):
- Root_M: tịnh tiến (−2.4, −3.4, −4.9), ry −8.0; RootX_M (4.9, −1.5, −2.2); Spine1_M (4.6, −6.8, −2.6); Chest_M (27.0, −5.5, 1.5); Neck_M (−6.7, 8.0, 0); Head_M (−21.6, 12.9, −7.6)
- Vai P (53.2, 6.2, −64.6), Elbow P (0.1, 1.1, 0.7) (gần như duỗi thẳng), Wrist P (−29.3, 5.4, 3.3), HandSp_R (grip búa) (14.4, −28.7, −2.1) + tịnh tiến (0, 4.8, −0.5)
- Vai T (14.8, −17.2, 52.3), Elbow T (−11.0, −32.2, −1.0), Wrist T (0, −3.7, 0)
- IK chân P: tịnh tiến (1.3, 0, −16.8), ry −19.3; IK chân T: (12.2, 0, 2.4), ry 8.0
- Nắm tay P: curl 0.8, thumbCurl 0.8; tay T: curl 0.25

Ghi chú đo: hệ chân rộng (cổ chân P −15.8 / T 29.5 → rộng ~45 so với vai ~33), chân P lùi sau 20 so với chân T. Đầu búa không đo trực tiếp, xem ảnh.

## Hỏi director
Chấm pose idle này như pose đầu của đòn chém phải→trái: đọc đúng ý "sẵn sàng", trọng tâm, thân/đầu/tay/búa, tư thế búa so với ref, khả năng vào gồng đòn (Startup f1–8), đọc rõ từ camera game (nhìn từ trên xuống) và từ phía trước; lỗi giải phẫu (cổ, vai, cổ tay cầm búa). Ghi nhận xét theo "thấy gì → nên thấy gì → sửa hướng nào" bằng lời thường (người dùng là animator).
