# Ghi chú đòn phải (búa)

## 2026-12-03 - bản v2 + phân tích breakdown
- Người dùng đang mở Hero_Hammer_Right.fv (đã có blocking 9 key: f0, 3, 7, 9, 11, 13, 18, 23, 30). Đã lưu bản sao Hero_Hammer_Right_v2.fv (cùng nội dung 100%, dung lượng bằng file gốc) trong thư mục này. Cửa sổ Frolvy của người dùng hiện đang trỏ file v2.
- Chỉ đọc số liệu (vị trí xương theo frame), không sửa key nào, không đụng layer, không xuất FBX.
- Phân tích + danh sách breakdown: phan_tich.md. Chưa kiểm: chân phải nhấc 6 cm ở f7–f18 (cố ý hay hở đất); cung búa giữa các key (cần xem trong viewport, chưa có breakdown nào).
- Ref Thor đã tải lại ở /tmp/ref_hammer/ref.webm (nhát đầu quanh giây 1.6–4), chưa dùng để đo breakdown.
- Chưa dựng breakdown nào, chờ người dùng duyệt danh sách.

## 2026-12-03 (sau) - thêm 7 pose breakdown vào v2
- File làm việc: /home/ngocvb/Desktop/DataHDD/Ngoc/RPG2/Hero_Hammer_Right_v2.fv (đã lưu). Bản Hero_Hammer_Right_v2.fv trong thư mục này là bản copy cũ (chưa có breakdown), không dùng.
- Frolvy bị khởi động lại giữa chừng (pid đổi), lần thêm đầu mất, đã làm lại. Sau khi mở lại, set_attr không tự key: phải chọn control rồi set_key.
- Key mới (tất cả key thẳng lên Base, 15 control chuyển động, 9 key cũ giữ nguyên): f5, f8, f10, f12, f15, f20, f26.
  - f15: búa vượt quá f13 (~8 cm về trái-sau, đo trên WeaponEnd), f13->f18 không còn đứng yên.
  - f8: hông dẫn, ngực/đầu/vai/búa trễ. f10: hông dẫn nhẹ, búa trễ. f12: tween 65% (búa 58 cm từ f11, 35 cm tới f13).
  - f5: nhún hông thêm 1.5 cm, búa trễ sau tay. f20, f26: búa lắc nhẹ, trễ.
- Chưa làm: f16/f17 (spline f15->f18 đã tự hồi), f1-f2 (tùy chọn).
- Chưa kiểm: nhìn viewport / xoắn tay. Shoulder_R f11->f13 là Euler nhảy 77-91 độ/frame (blocking cũ, ry ~80 gần gimbal): cần xem có xoắn cánh tay không.

## 2026-12-03 - sửa giật đầu f20-f26
- Nguyên nhân: ở f20 và f26 bé cho đầu "trễ" quá tay, nên đầu đứng gần yên (rx -41 -> -39 từ f18 tới f20) rồi lao 38 độ trong 3 frame (f20-f23); f26 cũng chậm rồi tăng tốc.
- Sửa: key lại đầu (CTL_Head_M) ở f20 (tween 30%) và f26 (tween 40%); đầu giờ đổi đều, rx f18-f23 mỗi frame ~5-10 độ giảm dần, ry đều ~3.5-5 độ/frame. Chỉ đụng đầu ở 2 frame này. Đã lưu v2.
- Chưa kiểm bằng mắt trong viewport.

## 2026-12-03 - sửa đường motion búa f7-f13 (giật)
- Đo trước: bước đầu búa mỗi frame 20,33,47,45,86,58,35; cổ tay xoay thế giới 41,88,65,35,57 độ/frame (f10 spike, f12-f13 không đơn điệu); f15 vượt quá chỉ 8 cm.
- Sửa: key lại tay phải (Shoulder_R / Elbow_R / Wrist_R) ở f10, f12, f15; giải số để đầu búa + gốc búa nằm trên đường cong Catmull-Rom xuyên qua f7, f9, f11, f13 (f15 mục tiêu 22 cm qua f13, đạt ~11 cm vì giới hạn tay), rồi cân lại cổ tay f10/f12 cho xoay đều. Key cũ f7, f9, f11, f13 không đổi.
- Sau: búa 20,33,47,62,61,49,38,15,4 cm/frame; cổ tay 41,66,66,45,45,15 độ/frame. Búa cách đầu >= 55 cm, cách ngực >= 62 cm (f7-f15).
- Chưa kiểm bằng mắt / xoắn cánh tay trong viewport. Đã lưu v2.

## 2026-12-03 - đối chiếu key blocking đã chốt (người dùng báo bé sửa pose + nhịp)
- Luật mới trong brief (mục 4): pose blocking đã chốt bất khả xâm phạm ở breakdown/refine; chỉ thêm key mới; ghi danh sách key đã chốt, so lại sau mỗi vòng, lệch thì hoàn tác; thấy lỗi thì dừng + báo.
- Bản chuẩn key đã chốt: Hero_Hammer_Right_blocking_LOCKED.fv (copy nguyên blocking trước khi thêm breakdown, chỉ đọc). Key chốt: f0, 3, 7, 9, 11, 13, 18, 23, 30.
- So 15 control chuyển động x 9 key với giá trị gốc: 1 lỗi thật = Head_M f23 bị mất key (giá trị lệch 13 độ). Đã khôi phục đúng giá trị gốc [-0.73, -15.42, -4.39] và key lại. Sau đó lệch = 0 mọi key chốt. (Chưa rõ vì sao mất, nghi lệnh tween đầu ở f20/f26; key f26 của đầu cũng không còn, đường đầu vẫn đều.)
- Vấn đề còn lại, chờ người dùng quyết: breakdown f10, f12, f15 do bé giải số (đổi nội suy quanh f9/f11/f13 và làm f13->f18 hết đứng yên), f20/f5/f8/f26 có độ trễ do bé tự đặt. Là thêm key mới nhưng đổi nhịp người dùng key.

## 2026-12-03 - hướng C: xóa hết breakdown của bé, về đúng blocking
- Xóa 624 key ở f5, f8, f10, f12, f15, f20, f26 (mọi kênh của các control). Còn đúng 9 key chốt: f0, 3, 7, 9, 11, 13, 18, 23, 30.
- Đối chiếu 15 control chuyển động x 9 key = giá trị gốc, lệch 0; đầu búa f13=f15=f18 = (41, 54, 61) như blocking. Đã lưu Hero_Hammer_Right_v2.fv (Desktop/DataHDD/Ngoc/RPG2).
- Từ giờ: mỗi breakdown bé chỉ ĐỀ XUẤT bằng lời + số, người dùng duyệt từng pose rồi mới key. Sau mỗi pose so lại key chốt với Hero_Hammer_Right_blocking_LOCKED.fv.

## 2026-12-03 - thêm f15 quá đà (người dùng: "từ 13 sang 18 anh muốn làm quá đà")
- Chỉ thêm 1 key mới ở f15 (15 control chuyển động); 9 key chốt không đụng (list_keys = 9 key cũ + f15). f13 và f18 giữ nguyên.
- Pose f15: đầu búa (54, 50, 47), vượt f13 (41, 54, 61) 19 cm theo hướng đang chém; thân xoay thêm: RootX +6, Chest +5.3, Spine1 +4.6 độ (trục Y), vai/khuỷu/cổ tay giải số để búa tới đó. Đầu, cổ, tay trái giữ như f13.
- Búa mỗi frame f12->f19: 51, 42, 13, 8, 5, 9, 7, 7 cm; cổ tay xoay 52, 43, 10, 12, 5, 8, 7 độ. Phanh gấp ở f13->f14 (42 -> 13) là cố ý (búa nặng bị hãm), đỉnh quá đà khoảng f15-f16, về f18 nhẹ.
- Chưa xem viewport. Đã lưu v2.

## 2026-12-03 - thêm f10, f12 theo đề xuất đã duyệt ("ok bé pose cho anh check")
- Key = đúng giá trị đường cong hiện tại (không đổi nhịp), rồi chỉ thêm: f10: hông (RootX ry) +3, Spine1 -1.5, Chest -1.5 (vai ròng không đổi, hông dẫn trước 3 độ), đầu ry +5 (trễ). f12: cổ tay phải rx +8 (đầu búa trễ sau tay).
- Đầu búa lệch so với đường cong cũ: f10 ~2 cm, f12 ~4.5 cm. Key chốt không đụng (key list = 9 cũ + f10, f12, f15). Bước búa f10->f13: 58, 75, 51, 45 cm/frame.
- Chưa làm: f5, f8, f20, f26 (chưa đề xuất / chưa duyệt). Chưa xem viewport. Đã lưu v2.

## 2026-12-03 - pose quá đà dời sang f18 (người dùng: "pose quá đà ở pose 18")
- Theo lệnh trực tiếp của người dùng, key f18 (trước giống f13) giờ là pose quá đà: đầu búa (55, 51, 48), vượt f13 (41, 54, 61) 19 cm; hông / cột sống / ngực xoay thêm +6 độ (trục Y); vai/khuỷu/cổ tay giải số. Key f15 cũ đã xóa. f18 là key chốt duy nhất bị đổi, theo lệnh người dùng; muốn về như cũ: lấy f18 từ Hero_Hammer_Right_blocking_LOCKED.fv.
- Thêm key f14 (tween 55% giữa f13 và f18) để búa giảm tốc từ từ: bước búa f13->f19: 45, 10, 6, 4, 1, 1, 7 cm/frame; đỉnh quá đà ở f16-f18, rồi hồi về f23 theo key của người dùng.
- Cảnh báo: key đầu (CTL_Head_M) f23 mất 2 lần khi bé chạy tween/xóa key; đã khôi phục đúng [-0.73, -15.42, -4.39]. Sau mỗi lệnh sửa key phải kiểm lại key đầu f23.
- Key hiện có: 9 key chốt (f18 đã đổi) + f10, f12, f14. Đã lưu v2.

## 2026-12-03 - người dùng: "thôi back lại đi để anh tự sửa"
- Đã xóa f10, f12, f14; trả f18 về đúng blocking (= f13). Còn đúng 9 key chốt (f0, 3, 7, 9, 11, 13, 18, 23, 30); 15 control chuyển động x 9 key khớp giá trị gốc, lệch 0; key đầu f23 có đủ. Đầu búa f13 = f18 = (41, 54, 61), f23 = (9, 66, 51). Đã lưu Hero_Hammer_Right_v2.fv (Desktop/DataHDD/Ngoc/RPG2).
- Người dùng tự sửa tiếp, bé không key thêm nữa trừ khi được gọi.

## 2026-12-03 17:26 - người dùng tự thêm breakdown, lưu v2, sang v3 để refine
- Người dùng đã sửa + thêm breakdown trong v2 (key thêm ở f1, f2, f5, f15 trên một số control; 9 key blocking cũ vẫn còn). Bé lưu v2 đúng như người dùng làm: Desktop/DataHDD/Ngoc/RPG2/Hero_Hammer_Right_v2.fv (5.7 MB). Bản chuẩn chỉ đọc để đối chiếu: work/rpg2_hero_hammer/right/Hero_Hammer_Right_v2_LOCKED.fv (copy y nguyên).
- Từ giờ làm refine trên Hero_Hammer_Right_v3.fv (cùng thư mục RPG2). Cửa sổ Frolvy trỏ v3. Luật: tất cả key trong v2 (blocking + breakdown của người dùng) là pose đã chốt, chỉ thêm key mới ở frame trung gian, không đổi giá trị / frame / nội suy; thấy lỗi thì báo rồi chờ.
- Chưa làm gì ở v3.

## 2026-12-03 - refine v3: khăn + váy sau trễ theo
- Thử jiggle của Frolvy trên khăn A: đầu khăn lệch 35-90 cm khỏi đường người dùng, bay vọt lên / quật ra trước -> gỡ (delete_jiggle), không dùng.
- Làm tay có kiểm soát (người dùng đồng ý "ok"): mỗi đốt khăn / váy sau xoay trễ theo hướng của chính nó ở frame trước (đốt 1 trễ 1 frame, đốt 2 trễ 2, ... đốt 4 trễ 4), trộn 70%, tối đa 30 độ so với bản gốc, hiệu ứng tắt dần từ f24 về 0 ở f30 (f0 và f30 giữ đúng idle). Giải từng frame f1-f29 trên control: ScarfA1-A4_R, ScarfB1-B3_R, SkirtBack1/2_M (key mỗi frame, chỉ xoay). Số đo: đầu khăn A lệch tối đa 31 cm (f3, f11), bước đầu khăn <= 15 cm/frame; khăn B <= 8 cm; váy sau <= 8 cm.
- Không đụng: control thân, tay, búa (key list giữ nguyên, đầu búa f11 (-17,105,97), f13 (45,52,56), f18 (43,46,49), f23 (12,79,50) không đổi), 3 control váy người dùng key (SkirtSide1_R/L, SkirtFront1_M).
- Chưa kiểm viewport. Baseline quỹ đạo cũ lưu ở /tmp/cloth_base.json (tạm). Đã lưu v3.
- Để lại cho người dùng: búa f13->f14 phanh 42 -> 5 cm/frame rồi gần đứng yên f14-f18 (quá đà ~12 cm).

## 2026-12-03 - refine v3: pose thân sau f13 (follow-through f14-f17)
- Người dùng hỏi bé có thêm refine cho pose thân không. Đo: chân IK ổn (mũi chân cố định, gót phải nhấc theo key của người dùng), thân/vai/búa mượt, chỉ còn đoạn f13->f18 gần đứng yên (búa phanh 42 -> 5 cm/frame).
- Thêm key f14, f15, f16, f17 (chưa có key) cho Spine1, Chest, Head, Shoulder_L, Elbow_L = giá trị đường cong hiện tại + quá đà theo hướng f11->f13: Spine1 0.45x, Chest 0.5x (đỉnh f15), Head 0.4x (đỉnh f16, trễ hơn ngực 1 frame), tay trái 0.5x (đỉnh f16). Biên độ: ngực ~4 độ, đầu ~9 độ, cột sống ~2 độ, tay trái ~2-4 độ. Key f13 và f18 của người dùng không đổi.
- Hệ quả: búa quá đà thêm ~6 cm theo thân (đỉnh f15 (51, 47, 42)); bước búa f13->f18: 10, 7, 4, 3, 2 cm/frame (trước 5, 3, 2, 1, 1).
- Chưa kiểm viewport. Đã lưu v3.

## 2026-12-04 - kiểm lại danh sách refine của Director (bỏ khăn + váy), chỉ đo, không key
- Phát hiện: điểm "WeaponEnd" mà bé và Director dùng làm "đầu búa" nằm ở chân đầu búa (t=61/96 trên trục mesh), không phải tâm đầu búa. Mesh búa Vk_t1_Hammer_lv2: dài 96, cán (thanh) t 0-48, đầu búa t 48-100 (192 đỉnh, bán kính bao ~34). Tay nắm ở t=34. Số liệu mới dùng tâm 192 đỉnh đầu búa (mesh_data posed).
- Đường tâm đầu búa: f9 (-64,152,-31); f10 (-72,161,40); f11 (-14,100,108); f12 (27,43,85); f13 (55,40,39); f14 (54,38,34) ... f18 (50,36,29). Bước (cm/frame): f1.. 45,27,18,16,30,37,27,18,36,71,108,74,54,6,4,2,1,1,6,13,14,13,13,14,17,18,18,15,11,4. Góc rẽ đường búa f10 60, f11 58, f12 53, f13 46 độ (cung đều, không gập khúc). Phanh f13->f14: 54 -> 6 cm/frame; sau f13 đầu búa lùi về thân ~10 cm (không quá đà), hướng đang đi f12->f13 là (+28, -3, -46).
- Không xuyên thân: khoảng cách ngắn nhất đỉnh đầu búa tới đỉnh mesh thân >= 5.0 cm (f13-f18), 7.7 ở f10.
- Xoắn tay phải: cẳng tay xoay f11->f13 -10, -26, -19 độ/frame (tổng 56 độ), cánh tay trên +9/frame; không có nhảy > 30 độ/frame, không lật. Gót phải: y 9.7 -> 15.6 (f4-f7), giữ tới f23, về 9.7 ở f30.

## 2026-12-04 09:2x - v3: refine theo danh sách Director đã kiểm (bỏ khăn + váy)
- Lưu v3 từ v2 đang mở (Desktop/DataHDD/Ngoc/RPG2/Hero_Hammer_Right_v3.fv). v2 không đụng. Baseline key chốt (141 giá trị 15 control) ghi ở /tmp/hammer_v2_locked.json; sau refine so lại: 0 key mất, 0 key đổi (kể cả Head f23).
- Key mới (chỉ frame chưa có key): f14, f15, f16, f17 (ngực 0.5x, cột sống 0.45x, đầu 0.4x trễ 1 frame, tay trái 0.5x theo hướng f11->f13; f14-f16 giải lại vai/khuỷu/cổ tay phải để đầu búa quá đà); f8 (hông dẫn, ngực/vai/búa trễ); f10 (hông +3, cột sống/ngực -1.5, đầu +5, cổ tay P +7, tay trái trễ); f12 (cổ tay P +8); f26 (cổ tay/vai/khuỷu P trễ nhẹ). Không làm: nắm tay (cần đổi key f11 đã chốt), khăn/váy (người dùng bỏ).
- Đo tâm đầu búa: quá đà thực tế chỉ ~5-7 cm (đỉnh f15 (60,40,28) so f13 (55,40,39)) vì tay với tới hạn; phanh f13->f14 vẫn 56 -> 8 cm/frame (cần sửa f13/f18 mới mềm hơn, người dùng quyết). Bước đầu búa f6..f13 sau: 37,27,24,31,71,109,72,58; f24..f30: 14,15,14,17,19,16,7. Xoay tối đa/frame: vai P 66, khuỷu 75, cổ tay 76 (f11), ngực 29, đầu 18. Khoảng cách đầu búa-thân >= 5 cm.
- Chưa xem viewport.

## 2026-12-04 - v3: sửa đầu lắc f13-f18
- Nguyên nhân: key đầu quá đà bé thêm ở f14-f17 (đỉnh f16) làm đầu quay ra rồi quay lại trong 3 frame (ry -31 -> -40 -> -31, rx -43 -> -47 -> -40), nhịp xoay thế giới 3.4, 3.8, 3.2, 4.8, 1.7, 3.2 độ/frame (dao động).
- Sửa: xóa key đầu f14, f15, f16, f17 (chỉ key bé thêm). Đầu giờ giữa f13 (-43.1, -31.3, 6.0) và f18 (-39.7, -31.3, 6.1) đi theo đường cong của key người dùng; xoay thế giới 3.4, 5.8, 4.0, 2.9, 3.1, 2.2 độ/frame. Vẫn còn bob nhẹ do ngực quá đà (đầu cao y 113.5 -> 111.2 -> 113.5). Key f13, f18, f23 của đầu không đổi. Đã lưu v3.

## 2026-12-04 - v3: trả key control đầu (CTL_Head_M) về bản chưa refine
- Theo yêu cầu người dùng: chỉ đầu. Xóa 24 key đầu bé thêm (f8, f10, f12, f26; 4 frame x 6 kênh). Đầu còn đúng 9 key của v2: f0, 3, 7, 9, 11, 13, 18, 23, 30, giá trị lệch 0 so với baseline. Các control khác (ngực, cột sống, tay, v.v.) giữ nguyên refine. Đã lưu v3.
- Lưu ý: ngực/cột sống/tay phải đã đổi theo refine nên đầu (con của ngực) vẫn có thể chuyển động khác v2 dù key đầu như cũ.

## 2026-12-04 - overlap khăn + váy (Hero_Hammer_Right_Ov.fv, từ Right_Rf của người dùng)
- Chỉ key 11 control khăn/váy (ScarfA2-4_R, ScarfB1-3_R, SkirtBack1/2_M, SkirtFront2_M, SkirtSide2_R/L) ở f1–f29, f0 và f30 giữ idle. Control người dùng đã key (ScarfA1_R, SkirtFront1_M, SkirtSide1_R/L) không đụng. Đối chiếu mọi control khác trước/sau: 0 channel-frame đổi, 0 key đổi.
- Cách: mỗi đốt giữ hướng thế giới của chính nó ở frame trước (khăn trễ 1/2/3 frame, váy 1/2), trộn 70% khăn / 60% váy, tối đa 30° khăn / 20° váy lệch so với bản người dùng, tắt dần từ f24 về 0 ở f30. Đo: đầu khăn A tối đa 26 cm/frame, khăn B 5, váy 8–9 cm/frame.
- Bản _Rf người dùng giữ nguyên. Chưa xuất FBX. Chưa xem viewport.

## 2026-12-04 (sau) - overlap chạy lại trực tiếp trên Hero_Hammer_Right_Rf.fv đang mở (chưa lưu)
- Cùng thuật toán và thông số như bản _Ov; không lưu file phiên bản mới (người dùng: "k lưu thành file ver mới"). Thay đổi nằm trong cửa sổ Frolvy, file trên đĩa chưa đổi, người dùng tự Ctrl+S. Đối chiếu control khác: 0 đổi. Hero_Hammer_Right_Ov.fv (làm lúc trước) vẫn còn trong thư mục RPG2.

## 2026-12-04 (sau) - tăng sóng khăn trái-phải (trực tiếp trên file _Rf đang mở, chưa lưu)
- Chỉ làm lại 6 đốt khăn (ScarfA2-4_R, ScarfB1-3_R): xóa overlap cũ về 0 rồi tính lại. Váy và control khác không đụng (đối chiếu 0 đổi).
- Thông số mới: trễ khăn A 2/4/6 frame, khăn B 1/3/5 frame; trộn 85%; lệch tối đa 45°; phần xoay theo trục ngang (trái-phải, vuông góc trục khăn và trục X thế giới) nhân 2.2, tắt dần f24→f30. f30 = f0.
- Chưa xem viewport; chưa có ref SyncSketch (không truy cập được).

## 2026-12-04 (sau) - người dùng sửa lại key ScarfA1_R (f0,4,9,14,22,30) -> chạy lại overlap khăn như file Left (chưa lưu)
- Cùng thuật toán + thông số như Left (trễ A 2/4/6, B 1/3/5 frame; 85%; max 45°; trục ngang x2.2; tắt dần f24-f30). Chỉ ghi lại 6 đốt khăn (A2-4, B1-3); ScarfA1_R, váy và control khác không đụng (0 đổi). Đo: khăn A lệch sóng max 46 cm, max 32 cm/frame; khăn B 14 cm, 5 cm/frame; f30=f0.

## 2026-12-04 (sau) - tăng dao động sóng trái-phải khăn cho bằng file Left (trực tiếp trên Right_Rf, chưa lưu)
- Lý do: key ScarfA1 của file phải ít dao động hơn file trái, overlap chỉ-trễ cho sóng nhỏ (đốt A2-A4 ry ±15-20° so với Left ±40°).
- Làm lại 6 đốt khăn (A2-4, B1-3) từ về-0: trễ A 2/4/6, B 1/3/5 frame; trộn 90%; phần xoay trái-phải nhân 1.5 lúc gồng (f≤7) rồi tăng lên 5.5 từ f10, tắt dần f24→f30; thêm 1 nhịp sóng dội ngược (hump sin 10 frame từ f18, biên độ khăn A 25/30/35°, khăn B 15/20/25°, trễ pha 1.5 frame/đốt); chỉ lấy phần vẫy, bỏ xoắn quanh trục khăn; giới hạn xoay 60° và 60° giữa hai đốt kề nhau (hết giật rz 99°). Euler nối liền (không lật).
- Đo đầu khăn A: X -10 → +12 (f7) → -85 (f18) → +32 (f27) → -10 (f30), max 43 cm/frame (Left: -86 → +36 → -47, 49 cm/frame). Khăn B: -6 → -64 (f18) → -19 (f27) → -32. Control khác: 0 đổi. File Left không đụng.

## 2026-12-04 (sau) - người dùng sửa lại key ScarfA1_R (f0,9,14,22,30) -> chạy lại overlap khăn theo công thức Left (êm), trực tiếp trên Right_Rf (chưa lưu)
- Bản "gain 5.5" trước đó bị bỏ vì giật (xoắn rz tới 99°/frame, đầu khăn 43 cm/frame). Dùng lại công thức Left: trễ A 2/4/6, B 1/3/5 frame, trộn 85%, trục ngang x2.2, tắt dần f24->f30; thêm 1 nhịp dội nhẹ sau cú chém dạng sin^2 (vào/ra êm, f17->f27, biên độ khăn A 42/48/54°, B 22/28/34°); giới hạn 60° tổng và 60° giữa hai đốt kề; Euler nối liền.
- Đo: xoay giữa hai frame tối đa 30°, đầu khăn A tối đa 25 cm/frame, X đầu khăn A: -10 -> -84 (f17) -> +12 (f26) -> -10 (f30). Dội ngược nhỏ hơn Left (+36). Control khác 0 đổi; f30 = f0.

## 2026-12-04 (sau nữa) - người dùng sửa lại ScarfA1_R (f0,6,13,18,25,30) -> chạy lại đúng công thức êm (trễ A 2/4/6, B 1/3/5; 85%; x2.2; dội sin^2 f17-27) trực tiếp trên Right_Rf, chưa lưu
- Đo: xoay giữa hai frame tối đa 42°, đầu khăn A tối đa 27 cm/frame; X đầu khăn A: -10 -> -82 (f16) -> +13 (f23) -> -24 (f27) -> -10 (f30). Control khác 0 đổi; f30 = f0.
