# Hero Lyre Skill — ghi chú (2026-12-11)

## Việc đã làm
1. Thay pose f0 + f82 bằng pose idle của Hero_Lyre_Attack.fv (tay phải: copy giá trị FK của Attack; tay trái: giữ, lệch 0.4–0.7 cm). Cầm đàn: copy `CTL_HandSp_R` (không có key, áp cả clip).
2. Dựng lại f6–36 theo mô tả của anh (blocking stepped, chưa spline):

| Frame | Giai đoạn | Ý |
|---|---|---|
| 0 | Idle | pose idle Attack |
| 6 | Hít xuống | giữ key cũ |
| 16 | Nâng tay | cả hai tay nâng, đàn ra phía trước ngực (cổ tay phải -22,114,34; trái 8,112,26) |
| 22 | Gồng lên | giữ pose đàn, hông -3 cm |
| 26 | Dồn lực bắt đầu | ép thấp bước chân trái ra trước (thân/chân lấy từ f30 cũ), tay trái tiến vào đàn |
| 30 | Dồn lực | tay trái sát góc dưới trái đàn (-6,126,50) |
| 36 | Dồn lực cuối | đàn kéo về ngực ~7 cm (anticipation cho cú phóng) |
| 37–82 | Phóng chiêu + thu về | giữ key cũ |

## File / bản lưu
- Bản .fv trước khi thay idle: `Hero_Lyre_Skill_backup_truoc_thay_idle.fv`
- Giá trị mọi control mọi frame trước khi dựng lại: `skill_state_backup_truoc_dung_lai.json` (gồm đã thay idle + HandSp)
- `skill_block.py`: hàm dựng (set_body, arms_to = IK số trên tay FK, stepped_here). Dùng: `exec(open(path).read())` trong execute_code; cần `/tmp/skill_state_backup.json` (sao từ file json trên).

## Bài học Frolvy
- `snap_fk_to_ik` / `snap_ik_to_fk` chỉ ghi lên channel đã có key ở frame hiện tại; ở frame trống không ghi gì mà vẫn trả True.
- Script AI chỉ được ghi /tmp và ~/.frolvy; muốn lưu file vào work/ thì ghi từ ngoài (Bash/Write).
- set_attr ở frame chưa có key: giá trị chỉ "chờ", đổi frame là mất. Phải `select` + `set_key()`.
- Tay 3 khớp FK chỉ dài 52 cm: đưa mục tiêu cổ tay xa hơn → solver kẹt.
- Skirt/Scarf là bản bake cũ, chưa khớp với chuyển động mới (chưa xử lý).

## Pose đàn (2026-12-11, vòng 2)
Đàn xoay theo cổ tay phải (IK số có ép hướng cổ tay): nghiêng ra trước (pitch) / nghiêng vào giữa (roll): f16 7°/-5°, f22 4°/-8°, f26 16°/-10°, f30 21°/-12°, f36 7°/-5° (kéo về, chuẩn bị phóng).
Bẫy: world_matrix = 4 cột x 4 số; 3 cột trục là m[0:3], m[4:7], m[8:11] (m[:9] sai). Tay trái tính lại: khuỷu chỉ gập quanh ry, cổ tay trái giữ góc idle.

## Làm mượt body (2026-12-11, vòng 3)
- Mọi key f0–37 của body + tay trái chuyển stepped -> spline. Tay phải + đàn (Shoulder/Elbow/Wrist/Scapula/Weapon/HandSp/ngón phải) GIỮ stepped, tính sau.
- Thêm key f24 nhấc chân trái (IKAnkle_L ty +8) để bước không trượt đất.
- f37 tay trái tính lại (điểm giữa từ chỗ đàn tới f38), góc liên tục từ f36.
- Kiểm: khuỷu 55–176°, gối >45°, chân không xuống đất, root y 64–90. Xoay >30°/frame chỉ ở cú phóng f36–38 (vai trái 68° và 111°).

## Sửa body vòng 4 (2026-12-11)
- f16 hạ hông (89,3 -> 87,8 cm): chân phải với tới đất (trước đó nổi 1 cm). f60–76 chân phải "nổi" 2 cm là gót nhấc (roll 0–1,4), mũi chân vẫn trên đất 3,9 -> tự nhiên, KHÔNG sửa; f70 hông giữ key gốc.
- Thêm key f34 ngả người ra sau lấy đà (hông rx -6, ngực -5, cột sống -4, hông +3 cm), rồi f36 chồm tới -> f37–38 phóng.
- Bẫy: jac_move trên IKAnkle (đơn vị khác) làm giá trị bay tới -14817; chỉ dùng cho control tịnh tiến thật, luôn kiểm giá trị sau; khôi phục từ VAL (skill_state_backup).

## Tay trái mềm (2026-12-11, vòng 5)
Tay trái cứng vì mọi khớp cùng đến key một lúc rồi đứng. Làm lại f1–35 (key mỗi frame, spline): đường Hermite qua pose blocking (f0, f6 giữ, f16, f22, f26, f30, f36) + trễ theo khớp (vai +1, khuỷu +2, cổ tay +3 frame) + lò xo (w 0.75–0.9, zeta 0.5–0.7) cho dư chấn + thở nhẹ ±1–2° ở cổ tay/khuỷu/vai lúc giữ f16–36. Bản trước làm mềm: /tmp/leftarm_before_spring.json (mất khi khởi động lại) -> các key blocking đã ghi đè.

## Vòng 6: tay phải + đàn hết giật, tay trái cú phóng (2026-12-11)
- Giật là do tay phải vẫn stepped: pop 52 cm ở f15->16, 13 cm ở f5->6. Làm lại tay phải f1–81 dày key spline: Hermite qua key blocking + trễ khớp (vai 0, khuỷu +1, cổ tay +2) + lò xo gần tới hạn (zeta 0.8–1.0, tránh bật nảy); f31–35 dựng bằng IK số (cổ tay đi thẳng f30->f36, nghiêng đàn 21°->7°) vì nội suy góc làm tay bồng lên 14 cm; f70–81 trộn về đường không trễ + tiếp tuyến 0 ở f82 để dừng êm.
- Tay trái f37–41 dựng bằng IK theo đường thẳng + giảm tốc; f41–52 thở nhẹ; f53–82 trễ + dư chấn.
- Còn gia tốc cao đúng ở lúc bật phóng f36–37 (tay trái 33 cm/frame, đàn 27) -> cố ý.
- Bản sao lưu (mất khi khởi động lại máy): /tmp/rightarm_before_smooth.json, /tmp/leftarm_before_spring.json, /tmp/leftarm_before_tail.json

## Vòng 7: nhịp cú phóng (2026-12-11)
- Giật còn lại dồn ở cú phóng f36–38 (2 frame, mọi bộ phận cùng bật; ngực 32°/frame, tay trái 59–76°/frame). Dãn thành 4 frame: body (trừ 2 tay) xóa key f37–39, đặt key f40 = pose f41, spline f36->f40; chân trái thêm key f38 nhấc 7 cm.
- Tay trái f37–40: nội suy góc từ f36 sang pose f41 (ease-out) rồi IK nhẹ (reg 0.45) kéo cổ tay về đường thẳng; f41 trở đi dùng nhánh góc "mô phỏng" (Shoulder rx≈-28) -> không còn lật 94° ở f41->42.
- Mốc trúng đòn dời f38 -> f40 (VFX nếu có: f40).
- Sao lưu (mất khi khởi động lại): /tmp/thrust_before_retime.json, /tmp/leftarm_before_branchfix.json

## Vòng 8 (2026-12-11): tay phải xoay lòng tay, ngón tay, chống đơ
- Nâng tay phải rõ (cổ tay 103 -> 145 cm), xoay vào trong 35°, rồi vặn cổ tay (Wrist_R.rx) -60° để lòng tay hướng vào trong (pháp tuyến lòng tay x 0.25 -> 0.88). Đàn giữ nguyên bằng cách key CTL_HandSp_R (giải LM 6 bậc mỗi frame f6–60, trả về gốc ở f60). Bẫy: phải đọc pose đàn gốc cho mọi frame TRƯỚC khi key HandSp, nếu không mục tiêu trôi.
- Lỗi "đơ": ngón tay đứng yên cả clip (mọi control ngón = 0). Ngón tay nay chạy bằng thuộc tính CTL_ArmSwitch_L/R: curl, thumbCurl, middleCurl (1.0 ≈ co 10–14 cm đầu ngón). Trái: mở khi nâng, nắm dần khi dồn lực (0.62), bung ra khi phóng (-0.28). Phải: nắm đàn 0.36–0.5. Thở ±0.03–0.04 lúc giữ.
- Thêm chuyển động nhỏ cho hai tay ở các đoạn giữ (trái f26–36, f41–56; phải f41–56).

## Vòng 9 (2026-12-11): đàn bay mềm
- Bẫy Frolvy: set_attr đôi khi KHÔNG ăn (đọc lại ra giá trị cũ) -> giải LM trên CTL_HandSp_R hỏng (dư 20–50 cm) và ghi nhầm vào key lân cận. Ghi bằng api.move_key(path, f, f, value) (chắc chắn), set_attr phải đọc lại + thử lại tới 5 lần.
- Bù đàn khi vặn lòng tay: bảng phi (độ vặn cổ tay) -> HandSp (6 số) lấy từ các nghiệm cũ, nội suy tuyến tính; sai lệch so với đàn gốc <= 4 cm.
- Đàn bay: cộng vào HandSp dao động chậm (xoay ±3.5–4.5°, dịch ±2–2.5 cm, chu kỳ 23–37 frame, vào dần f8–16, ra dần f66–78) + xung có tắt dần: f24 (hông hạ, đàn trôi lên +5), f37 (phóng, đàn quất +9°). Lệch tối đa 5.8 cm so với đàn cứng; f0/f82 = 0.
