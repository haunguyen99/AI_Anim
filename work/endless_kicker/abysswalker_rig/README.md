# Hero Abysswalker rig = rig Windy (2026-12-16)
- Nguồn: MC_Abysswalker.fbx (body + Abysswalker_Sword, không xương) + Hero_Windy.fbx (57 xương) + Hero_Windy_rig.fv (rig điều khiển).
- Body shell 0 (656 đỉnh, thân + đầu + tay + chân) TRÙNG HẲN thân Windy (body3 shell 0) -> bộ xương Windy khớp nguyên, không dời xương nào.
- File rig: Ngoc/EndlessKicker/Hero_Abysswalker/Rig/Hero_Abysswalker_rig.fv (bản sao rig Windy, đổi mesh, skin lại).
- Skin xương team (tên Windy, không DEF_): shell 0 chép weight theo vị trí từ body3 (windy_body3_weights.json);
  shell khác theo luật: 1 áo choàng = chuỗi clo1..4 theo độ cao + Chest ở đỉnh + Shoulder ở hai mép trên; 2/3 đệm vai = Scapula->Shoulder theo |x| (10..25);
  4-7 giáp bắp tay = Shoulder 100%; 8/9 cổ áo = Chest->Neck theo y (126..134); 10 dây ngực = Root->Spine1->Chest theo y.
- Kiếm: xoay y->z, rồi xoay 90 độ quanh trục lưỡi (bản rộng thẳng đứng), tâm cán đặt tại joint112 (tay phải); 100% joint112.
- joint117, joint124..129 (cánh áo) giữ nguyên trong cây xương nhưng không có mesh ăn.
- Xương Windy không ăn skin: root, joint117, ToesEnd_L... (như Windy).
