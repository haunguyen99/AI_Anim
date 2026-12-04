# Đòn chém búa TRÁI (Hero RPG2) - phân tích blocking đã chốt + breakdown đề xuất
Ngày 2026-12-04. Nguồn: Hero_Hammer_Left.fv người dùng đang mở (cổng 9878, đã lưu, không dấu *). Bản chuẩn chỉ đọc: Hero_Hammer_Left_blocking_LOCKED.fv (copy y nguyên).
Hệ toạ độ: cm thế giới, nhân vật quay mặt +Z, tay phải ở phía -X. "Đầu búa" = tâm 192 đỉnh đầu búa (mesh Vk_t1_Hammer_lv2, đã posed), không dùng WeaponEnd.

## 1. Key blocking đã chốt (9 key, 64 control đều có key ở cả 9 frame)
f0, f4, f7, f9, f11, f13, f16, f22, f30.
| Key | Đầu búa (x,y,z) | Ghi chú |
|---|---|---|
| f0 | (-57, 77, 15) | idle, búa thấp bên hông phải |
| f4 | (18, 144, -41) | đỉnh gồng: búa cao sau lưng bên TRÁI, vai xoay -66°, hông -29° so idle, gót phải nhấc 9 cm |
| f7 | = f4 | giống hệt f4 |
| f9 | (36, 102, 61) | búa đã ra trước mặt, bên trái |
| f11 | (-31, 72, 83) | búa trước mặt, lệch phải, thấp |
| f13 | (-76, 70, -15) | kết thúc quét: bên phải, hơi sau; hông về 0°, vai -4° |
| f16 | = f13 | giống hệt f13 |
| f22 | (-64, 84, 16) | búa hồi về |
| f30 | = f0 | idle |

## 2. Số đo từng frame (đầu búa)
Bước đầu búa (cm/frame): f1 45, f2 77, f3 51, f4 12, **f5-f7 0**, f8 49, f9 69, f10 40, f11 41, f12 68, f13 53, **f14-f16 0**, f17 2, f18 5, f19 7, f20 9, f21 9, f22 6, f23 4, f24 2, f25 1, f26 2, f27 3, f28 3, f29 2, f30 1.
Trục búa xoay (độ/frame): f8->f9 66, f9->f10 28, f10->f11 26, f11->f12 52, f12->f13 38. Cả cú quét f9->f13 = 144°.
Hông xoay: -29° (f4-f7) -> 0° (f13). Vai: -66° -> -4°. Tiến độ xoay: f9 hông 17% / vai 26%; f10 31% / 52%; f11 48% / 73%. Vai đi trước hông.
Root: không dời ngang (x -2 cố định), hạ 7 cm (y 90 -> 83) ở f11-f16, z +6 cm. Chân trái cố định; chân phải chỉ nhấc gót 9 cm (f4-f11), không bước, không dồn trọng tâm.
Tay trái (không cầm búa): cổ tay z 11 -> -34 (f4) -> +25 (f13), bước <= 29 cm/frame, đứng yên f4-f7 và f13-f16.
Khoảng cách ngắn nhất từ đầu búa tới thân/mũ (chỉ khoảng cách, không biết xuyên hay không): f1 1.2 cm (đùi phải), f2 1.5 cm (hông trái-trước), f4-f7 2.3 cm (vai trái), f8 1.9 cm. Từ f9 trở đi >= 12 cm.

## 3. Chỗ hở
1. **f4-f7 đứng yên hoàn toàn 3f** (mọi control giống hệt). Brief: giữ 1-2f đỉnh gồng.
2. **f13-f16 đứng yên 3f**, búa phanh từ 53 cm/f xuống 0, không quá đà. Recovery co giãn nên đoạn chết này bị kéo dài.
3. **Nhịp búa răng cưa f8-f13: 49, 69, 40, 41, 68, 53.** Búa chậm nhất (40 cm/f) đúng lúc ở trước mặt f10-f11 (điểm trúng), nhanh hơn ở hai bên. Nguyên nhân nằm ở khoảng cách key: f7->f9 112 cm, f9->f11 77 cm, f11->f13 108 cm.
4. Vai đi trước hông (mục 2): ngược "hông dẫn -> vai -> tay -> búa".
5. Búa sát thân ở f1, f2 (và f4-f8 theo key đã chốt).
6. Root gần như không chuyển trọng tâm cho cú quét 180° (chỉ hạ 7 cm).
7. f16-f22 cổ tay đi thẳng đều 2-3 cm/frame (không ease).

## 4. Breakdown đề xuất (chỉ frame chưa có key; chờ người dùng duyệt TỪNG pose rồi mới key)
| Ưu tiên | Frame | Việc | Số |
|---|---|---|---|
| Cao | f14, f15 | Quá đà: búa trôi tiếp theo hướng đang quét (về -Z, hơi thấp), ngực/hông xoay thêm, đầu trễ 1f, tay trái theo | f14 +12 cm, f15 +9 cm, f16 = key (0); ngực/hông +4°; bước 12 -> 3 -> 9. Tay với tới hạn nên có thể chỉ đạt ~6-8 cm |
| Cao | f10 | Điểm trúng: búa trễ sau tay, hông dẫn thêm | cổ tay +8°, hông +3° trước vai, đầu trễ; chưa sửa được nhịp răng cưa |
| Cao | f8 | Hông dẫn: hông mở trước, vai/ngực còn ở lại, búa trễ | hông +4° (so đường cong), vai giữ, búa trễ ~8 cm |
| Vừa | f12 | Sau điểm trúng: đầu búa trễ sau cổ tay | cổ tay +8° |
| Vừa | f5, f6 | Phá đứng yên: nhún gồng sâu hơn rồi f7 (key) nhả | f6 đỉnh: búa +6 cm ra sau/lên, hông/vai +4°, root hạ 1.5 cm; f5 một nửa |
| Vừa | f2 | Búa lách xa thân (hiện 1.5 cm) | búa ra ngoài/lên ~8-10 cm |
| Tùy chọn | f19-f20, f26 | Búa lắc nhẹ, nặng dần, f26 sắp về idle | 2-3 cm |

## 5. Cần người dùng quyết
- Điểm trúng ở f10 hay f11 hay f12? Búa đang chậm nhất ở f10-f11 (mục 3.3). Muốn nhanh qua điểm trúng thì phải đổi khoảng cách key f9/f11 (key đã chốt, không tự đổi).
- f4-f7 búa sát vai trái 2.3 cm: người dùng xem đã chạm chưa.
- Có làm nhún gồng f5-f6 không (hay giữ cứng đúng blocking)?

---
## 6. CẬP NHẬT 2026-12-04: f16 đã thành quá đà (theo lệnh trực tiếp của người dùng) + danh sách breakdown tổng hợp
File làm việc: Desktop/DataHDD/Ngoc/RPG2/Hero_Hammer_Left_v2.fv (cửa sổ Frolvy cổng 9878 trỏ file này). Hero_Hammer_Left.fv gốc không đụng. Bản chuẩn: Hero_Hammer_Left_blocking_LOCKED.fv.

### f16 đã sửa (key chốt duy nhất bị đổi, theo lệnh người dùng)
- Chỉ đổi 3 kênh xoay trục Y của thân ở f16: hông (RootX) 0.2 -> -4.8; cột sống (Spine1) 0.3 -> -2.2; ngực (Chest) 3.3 -> 0.8 (cùng chiều đang quét f9->f13). Tay, đầu, tay trái không đụng, tự theo thân.
- Kết quả: đầu búa f16 (-72, 72, -28), vượt f13 (-76, 70, -15) **13 cm** về sau-phải; hông +5°, vai +10° so với f13; búa cách thân >= 23 cm; đầu không lắc (xoay 0.5° so với f13).
- Đối chiếu 8 key chốt còn lại (f0, 4, 7, 9, 11, 13, 22, 30) x 64 control: lệch 0.
- Bước đầu búa f13 -> f22 sau sửa: 54, 5, 4, 3, 1, 7, 10, 12, 11, 7 cm/frame. f16 -> f22 búa hồi lại 36 cm.

### Danh sách breakdown tổng hợp (chưa key pose nào, chờ duyệt từng pose)
| Thứ tự | Frame | Pose | Số |
|---|---|---|---|
| 1 | f2 | Nhún lấy đà (người dùng yêu cầu, chờ duyệt số) | hông hạ ~5 cm (88 -> ~83), gối gập, thân cúi nhẹ, búa kéo thấp / ra xa hông ~10 cm (gỡ chỗ sát thân 1.5 cm), rồi bật lên vào f4 (hông 87) |
| 2 | f14, f15 | Đường vào quá đà: hiện búa phanh 54 -> 5 rồi lết 5, 4, 3 cm/f | f14 +9 cm, f15 +12 cm so với f13 (hiện 5.5 và 9.9), đầu / tay trái trễ 1f; mục tiêu bước 9 -> 4 -> 1 |
| 3 | f10 | Điểm trúng: búa trễ sau tay, hông dẫn | cổ tay +8°, hông +3° trước vai |
| 4 | f8 | Hông mở trước, vai ở lại | hông +4°, vai giữ, búa trễ ~8 cm |
| 5 | f12 | Đầu búa trễ sau cổ tay | cổ tay +8° |
| 6 | f5, f6 | Phá đứng yên f4-f7: gồng sâu rồi f7 nhả | f6: búa +6 cm ra sau/lên, hông/vai +4°, hông hạ 1.5 cm; f5 một nửa |
| tùy chọn | f19-f20, f26 | Búa lắc nhẹ khi hồi về | 2-3 cm |

Câu hỏi còn mở: điểm trúng f10 / f11 / f12 (búa chậm nhất 40 cm/f ở f10-f11); búa sát vai trái 2.3 cm ở f4-f7 (key chốt, chỉ báo).

---
## 7. ĐÃ KEY 2026-12-04 (người dùng "ok thêm vào đi") - file Hero_Hammer_Left_v3.fv
Key mới ở f2, f5, f6, f8, f10, f12, f14, f15 (v2 = blocking + f16 quá đà, giữ nguyên). 8 key chốt (f0, 4, 7, 9, 11, 13, 22, 30) x 64 control: lệch 0; f16 chỉ 3 kênh thân như mục 6.
| Frame | Đã làm | Đo sau key |
|---|---|---|
| f2 | nhún: hông hạ 5 cm (88 -> 83.8 thực đo), thân cúi nhẹ (cột sống + ngực +3°), búa trễ/thấp ~11 cm so với trước | đầu búa (39, 105, 20); bước f0-f4: 47, 64, 52, 27 (trước 45, 77, 51, 12) |
| f5, f6 | gồng sâu rồi f7 nhả: hông/cột sống/ngực xoay thêm 4° (f6), hông hạ 1.5 cm, búa lùi ~6 cm (f5 một nửa ~3 cm) | f4->f7 hết đứng yên: bước 7, 2, 6 cm/f |
| f8 | hông dẫn 4° (vai/ngực giữ), búa trễ ~7 cm (đích 8) | bước f7->f9: 41, 76 |
| f10 | hông dẫn 3° (vai giữ), búa trễ ~6 cm | bước f9->f11: 35, 46 |
| f12 | búa trễ ~5 cm (tay giải số lại nhẹ) | bước f11->f13: 63, 58 |
| f14, f15 | đường vào quá đà: hông/cột sống/ngực theo 68% và 91% đường f13->f16 | búa vượt f13 9 và ~11 cm; bước 9, 3, 1 |
Tay phải giải số lại chỉ ở f2, f5, f6, f8, f10, f12 (vai/khuỷu/cổ tay <= ~10° mỗi kênh). Đầu và tay trái không làm "trễ" (đầu đòn phải từng lắc khi làm vậy).
Còn nguyên: nhịp búa răng cưa f8-f12 (76 -> 35 -> 46 -> 63): do khoảng cách key f9/f11, không sửa được bằng breakdown.
**ĐÍNH CHÍNH mục 2 và 3.5 (khoảng cách tới thân): số "búa sát thân 1-2 cm" ở f1, f2, f4-f8 SAI** vì mesh thân đọc ra là dáng T-pose chưa posed. Đo lại bằng ống xấp xỉ quanh xương (chỉ ước lượng): búa cách thân >= 5 cm từ f1 (f1 9.9, f2 5.7), f3-f7 búa tựa lên vai/lưng (-3 tới +0.5 cm, hợp lý lúc gồng), f8 6.9, từ f9 trở đi >= 21 cm. Cần xem viewport.
