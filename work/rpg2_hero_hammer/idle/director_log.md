# Director log – anim_hero_hammer_right (idle búa)

## Director – Hero_Hammer_Idle_pose_v2 – mốc p0 – 2026-12-01
**Kết luận: Duyệt (không còn lỗi A; 3 điểm B nên xem trước khi chốt)**
Ý chính: pose kể đúng "một tay cầm búa nặng, kéo thấp phía sau hông phải, thân hơi vặn về phải, chân rộng, sẵn sàng". Gần đúng ref (tay thả, cán chếch xuống sau, đầu búa thấp sau chân). Chỗ chưa chắc nhất: bàn tay/cổ tay cầm búa chưa có ảnh cận, đầu búa có chạm đất hay không chưa đo, và thân cúi hơi nhiều so với chữ "sẵn sàng".
Phạm vi: 6 ảnh (chính diện x2, bên phải, 3/4 trước-phải, 3/4 sau-phải, từ trên xuống) + số đo trong director_input.md. Ref gốc đã mất, chấm theo mô tả bằng lời. Camera game RPG2 chưa rõ. Studio/Frolvy không đụng tới.

### Cần sửa (nặng → nhẹ)
| # | Mức | Ở đâu | Đang thấy | Nên thấy / sửa thế nào |
|---|---|---|---|---|
| 1 | B | Cổ tay + nắm tay phải | Tay thẳng, cổ tay gập ~29° và còn vặn thêm ~29° để cán nghiêng; ảnh không có cận nên không chắc bàn tay có bị vặn quá | Chụp cận 3 góc bàn tay phải. Nếu ngón/lòng bàn tay nhìn gượng thì giảm vặn nắm, nghiêng cán bằng vai/cẳng tay thay vì cổ tay |
| 2 | B | Đầu búa so với đất | Ở ảnh bên, đáy đầu búa gần như ngang mặt đất | Đo độ cao đáy đầu búa. Nên ~10–20 cm; nếu chạm/lún thì nâng nhẹ để lúc idle không "cắm đất" |
| 3 | B | Thân + đầu (nhìn bên) | Ngực cúi tới ~30°, đầu nhô trước hông, nhìn hơi gù / đi rình hơn là sẵn sàng; ý đồ ban đầu ghi "vai thả lỏng" | Giảm cúi một chút (~30° → ~22°) hoặc giữ nhưng ưỡn nhẹ cổ để đầu không vượt quá ngực. Người dùng quyết nếu thích dáng rình |
| 4 | C | Tay phải duỗi | Khuỷu gần thẳng (~12°), tay giống cái que kéo ra sau | Cho gập nhẹ 15–25° để bớt cứng, vai phải sụp thêm chút để thấy búa nặng |
| 5 | C | Tay trái | Thả buông, bàn tay hơi "chết" | Cho vào khoảng tay giữ thăng bằng: ngón nắm lỏng hơn, hoặc cổ tay hơi xoay, để khỏi như bỏ trống |
| 6 | C | Tà áo choàng (nhìn bên) | Mảnh vải nhọn chĩa ngang ra sau, cắt ngang tay | Để vòng polish: cho rũ xuống theo thân đang cúi |
| 7 | C | Hướng mặt đập búa | Mặt đập quay trước-sau | Kiểm lại lúc Active (f9–13) mặt nào đập vào mục tiêu; chưa phải lỗi ở idle |
| 8 | C | Gối trái | Đùi xoè ra ngoài ~30°, gối chếch hơn mũi chân ~20° | Xoay gối vào cho cùng hướng mũi chân |

### Giữ nguyên
- Búa kéo thấp sau hông phải, cán chếch ra ngoài và sau: đọc đúng ref; trọng lượng búa làm vai phải sụp.
- Vai phải lùi hơn hông ~13°, hông chỉ xoay ~8°: đã có "vặn sẵn" mà vẫn còn dư để cuộn thêm.
- Chân rộng ~45 so với vai ~33, chân phải lùi, hai mũi chân đều đặt đất, trọng tâm giữa hai chân hơi dồn sau: vững, đúng đòn phải→trái.
- Đầu quay lại nhìn thẳng trước (đo: hướng đầu thế giới ≈ trước, ngửa/cúi ≈ 0), không gãy cổ.
- Chính diện: búa tách khỏi thân, silhouette bất đối xứng rõ.

### Vòng sau
- Xem ảnh cận bàn tay và số đo đáy búa, rồi chốt pose. Khả năng vào gồng: tốt (xem phần dưới).

### Ghi chú kỹ thuật cho animator
- Chuỗi cúi: Chest 27 + Spine1 4.6 + Neck −6.7 + Head −21.6 ≈ đầu gần ngang; cúi ngực ~32° tổng. Yaw tổng đầu ≈ +0.6° (nhìn thẳng) [đo]. Vai/hông yaw: vai −22°, hông ~−9.5° [đo từ vị trí khớp].
- Cánh tay P: vai→khuỷu→cổ tay thẳng ~12° [đo]; cánh tay duỗi ra sau ~37° theo thế giới, ~65° so thân đang cúi [đo, suy].
- Cổ tay P −29° (ngưỡng QA 25°) + HandSp ry −28.7 [đo, gần ngưỡng]; Lumber Idle Wipe v5: user từng trả vì tay vặn quá đà → xác nhận bằng ảnh cận [mắt].
- Đáy búa so với đất: chưa có số; ảnh bên cho thấy sát đất [mắt]. Cần đo bounding box prop.
- Chân: cổ chân 9.5 / 11.3, mũi 3.9 cả hai [đo]. Trọng tâm: Root x −2.4 vs chân −15.8 / 29.5 → ~70% về chân phải theo x, ~60% về chân trái theo z [đo].
- Top view: mũ trùm che hết vai/ngực, chỉ thấy búa + chân + tay trái. Camera game chưa rõ nên chưa tính lỗi.
- Cần animator render thêm: ảnh cận bàn tay P 3 góc (≥512 px); số đo đáy đầu búa; nếu cam game là top-down thì render từ cam game có mũ.
