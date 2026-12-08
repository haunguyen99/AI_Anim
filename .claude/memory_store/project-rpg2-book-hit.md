---
name: project-rpg2-book-hit
description: "RPG2 Hero_Book Hit chốt 2026-12-07: 15 key (F0-F14), file anim_hero_book_hit.fv, chưa xuất FBX; cách chuyển body từ Staff Hit và bài học tay"
metadata:
  type: project
---

Hero_Book (rig Hero_Rig_V3_Anim, sách bay lơ lửng không gắn tay) Hit **đã chốt 2026-12-07**, file `/home/ngocvb/Desktop/DataHDD/Ngoc/RPG2/Book/anim_hero_book_hit.fv` (timeline 0–14, F0 = F14 = Idle). **Chưa xuất FBX** (user: "chưa xuất vội"). File gốc trước khi ghi đè (chỉ key F0) backup ở /tmp/anim_hero_book_hit_ORIGINAL_before_final.fv.

Ref: `rpg-game/Assets/_Game/Animation/Hero_RPG2/Hero_Staff/hero_staff_hit.fbx` (16 key, 30 fps, chân bám sàn).

**Cách làm (dùng lại cho Stun/Death… của Book):**
- Đọc FBX bằng tools/fbxanim.py (cần numpy: venv tạm /tmp/rpgvenv), tính xoay thế giới từng joint, lấy delta so với F0; áp lên pose Idle của Book theo thế giới (rig Staff và Book khác trục joint nên KHÔNG chép euler cục bộ). Control xoay nhập `Rz*Ry*Rx`; ma trận `api.world_matrix` là hàng 16 số, chuyển vị mới ra dạng cột.
- Body: Root/Spine1/Chest/Neck/Head, chân IK giữ nguyên chỗ. Biên độ xoay 60% (100% bị "nghiêng quá").
- Tay trái đổi sang FK (fkIk=0, ghép FK về đúng pose IK), chép tay trái Staff **tương đối so với ngực**; khuỷu khớp đường gập của Staff.
- Tay phải = tay trái lật gương, trễ 1–1,5 frame, dùng đường **thế giới** của tay trái (dịch Rel so với ngực làm lệch bù trừ nhịp khựng F2–F3 của ngực → giật).
- Co 16→15 key: lấy mẫu lại Catmull-Rom trên mọi control có key, xoá key F15.

**Why:** user duyệt từng bước bằng mắt trong Frolvy; quy tắc RPG2 Hero: không tạo anim layer, không đụng key anh có sẵn, backup bản cũ trước mỗi lần sửa lớn.
**How to apply:** anim mới của Book (Stun…) làm cùng cách; hỏi số frame "14f" = F0–F14 hay đủ 14 key; `api.save_scene` không ghi đè file đang tồn tại (xoá bản cũ sau khi backup rồi lưu); mỗi `execute_code` kể cả chỉ `set_frame` là một bước undo — kiểm lại trạng thái sau mỗi lần Undo.
