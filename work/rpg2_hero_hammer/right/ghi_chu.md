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
