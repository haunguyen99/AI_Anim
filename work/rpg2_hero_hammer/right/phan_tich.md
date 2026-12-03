# Đòn chém búa phải (Hero RPG2) - phân tích blocking hiện có + breakdown cần thêm
Ngày 2026-12-03. Nguồn: đo từ Hero_Hammer_Right.fv người dùng đang mở (đã có blocking), copy thành Hero_Hammer_Right_v2.fv.
Số frame theo đúng khung Frolvy (f0 = idle, f30 = về idle). Búa = đầu búa (WeaponEnd), cm thế giới, nhân vật quay mặt về +Z, tay phải ở phía -X.

## 1. Blocking người dùng đã key (9 key, không đụng)
| Key | Làm gì (đo được) | Búa (x, y, z) | Tốc độ tới key này |
|---|---|---|---|
| f0 | idle v4, búa thấp bên hông phải | (-52, 76, 8) | |
| f3 | búa giơ cao trên vai phải, vai xoay ra sau 15° | (-50, 156, 2) | 27 cm/f |
| f7 | đỉnh gồng: búa ra sau đầu (z -65), thân hơi ngả | (-30, 147, -65) | 17 cm/f |
| f9 | bắt đầu quật: búa dựng đứng bên phải, hông đã xoay ~24° | (-70, 155, 0) | 38 cm/f |
| f11 | điểm trúng: búa phía trước (z 97), đầu cúi lao tới 34 cm | (-17, 105, 97) | 60 cm/f |
| f13 | búa quật sang trái thấp, vai xoay hết (155°) | (41, 54, 61) | 43 cm/f |
| f18 | **giống hệt f13** | (41, 54, 61) | 0 |
| f23 | búa về giữa thân | (9, 66, 51) | 7 cm/f |
| f30 | = f0 (idle) | (-52, 76, 8) | 11 cm/f |

Nhóm đang chuyển động: hông, cột sống, ngực, cổ, đầu, vai/bả vai, khuỷu, cổ tay, nắm tay phải. Chân và bàn chân không có key đổi. Vải (khăn, váy, áo choàng) chưa có chuyển động.

## 2. Chỗ hở thấy được (đây là lý do cần breakdown)
1. **f13 → f18 đứng yên 5f, hai pose giống hệt.** Không có búa vượt quá (brief: f14–17 vượt quá), búa dừng cứng từ 43 cm/f xuống 0. Recovery lại co giãn theo Attack Speed nên đoạn chết này bị kéo dãn thêm.
2. **f9 → f11: búa chạy 120 cm trong 2f** (60 cm/f), chỉ có 2 điểm đầu cuối. Không biết búa đi cung nào (qua trên đầu hay cắt ngang thân), không có frame mờ chuyển động.
3. **f7 → f9: 77 cm trong 2f.** Thân phải xoay trước (hông dẫn) rồi vai, tay, búa mới theo; hiện hông + vai + búa đổi cùng lúc, mất độ căng.
4. **f11 → f13: 85 cm trong 2f**, búa và tay đi cùng nhịp, chưa có búa trễ so với tay (búa nặng).
5. f3 → f7 (4f) và f18 → f23 (5f) đi thẳng giữa hai key: cần kiểm cung của búa so với đầu / vai.
6. Chân phải: mắt cá nâng ~6 cm ở f7–f18 (y 10 → 16), chân trái không đổi. Cần xem có phải cố ý (gót nhấc) hay chân bị hở đất.

## 3. Breakdown đề xuất (chỉ thêm ở frame mới, giữ nguyên 9 key cũ)
| Ưu tiên | Frame | Việc của pose này | Vì sao |
|---|---|---|---|
| Cao | **f10** | Giữa đòn quật: búa đang vòng qua trên cao phải, thân xoay giữa chừng, búa nghiêng chéo; đây là frame "mờ" nếu cần smear | Chốt cung chém 180° (qua trên đầu, không cắt thân), đoạn nhanh nhất 60 cm/f |
| Cao | **f8** | Hông đã xoay hết nhưng vai còn ở lại, búa vẫn ở sau đầu, thân căng như dây cung | Hông dẫn → vai → tay → búa theo thứ tự, tạo lực |
| Cao | **f15** | Vượt quá: búa trôi tiếp qua f13 (thấp và xa hơn ~10–15 cm), vai xoay thêm vài độ, đầu theo sau | Phá đoạn chết f13→f18, có quán tính búa nặng |
| Cao | **f16 hoặc f17** | Búa hồi nhẹ từ đỉnh vượt quá về pose f18 hiện có | Đón vào f18 mà không dừng cứng; f18 giữ nguyên |
| Vừa | **f12** | Búa đã quá điểm trúng, tay dẫn, đầu búa còn trễ phía sau cổ tay | Búa trễ so với tay, nhìn ra nặng |
| Vừa | **f5** | Kéo búa lên ra sau: cung qua sau vai phải, gối nhún nhẹ | Kiểm búa không xuyên đầu / vai; nhịp gồng |
| Vừa | **f20 và f26** | Hồi về: búa lắc nhẹ rồi nặng dần; f26 sắp chạm idle | Recovery co giãn nên chỉ thêm tối thiểu; chủ yếu ease giữa f18 / f23 / f30 |
| Tùy chọn | **f1–f2** | Lấy đà ngắn: nhún nhẹ, búa kéo sát thân rồi mới giơ lên | Đỡ cảm giác nhảy thẳng từ idle lên f3 (27 cm/f); startup chỉ 8f, đừng làm thừa |

Thứ tự đề nghị làm: f10 → f15 → f16/17 → f8 → f12 → f5 → f20/f26. 7 pose đầu là đủ cho bản breakdown đầu; f1–f2 chỉ làm nếu người dùng thấy bắt đầu cụt.

## 4. Để polish sau (không phải breakdown)
- Vải: khăn, váy, áo choàng chưa chuyển động; làm lớp phụ sau khi khóa breakdown.
- Hit-stop 1f do code, không làm trong anim.
- Chân: sau khi chốt thân, thêm trọng tâm dồn chân (chân sau xoay, chân trước ghìm) nếu cần.

## 5. Cần người dùng quyết
- Đồng ý danh sách breakdown ở mục 3 chưa; bớt / thêm frame nào?
- f13 là điểm cuối của Active (GDD f13), vậy **vượt quá f15–f17 nằm trong Recovery** và sẽ co giãn theo Attack Speed. Chấp nhận búa vượt quá cũng bị nén (còn ~10 frame khi 1.6x)?
- Có muốn một frame smear / mờ cho búa ở f10 (mesh kéo dài) không, hay chỉ vòng cung pose?
