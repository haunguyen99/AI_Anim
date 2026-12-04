# Director log – anim_hero_hammer_right

## Director – anim_hero_hammer_right v2 – mốc sau breakdown / trước refine – 2026-12-04
**Kết luận: Duyệt hướng làm (không thấy key chốt nào sai chặn được; còn 3 nhóm pose mức A cần THÊM sang v3).**
Nguồn: chỉ số đo trong director_input.md, không có ảnh pose (Frolvy chưa render cho director). Mọi chỗ [mắt] cần animator render thêm (xem cuối).
Ý chính: nhịp lớn đã đúng (gồng 8f, quật 5f đỉnh tốc độ 93 cm/f đúng lúc trúng f11, hồi 12f). Chỗ yếu: (1) đường cung búa quanh f10 gập khúc ~55° đúng đoạn nhanh nhất, (2) tay phải ở f12 chưa có pose riêng và chưa kiểm xoắn, (3) sau f13 cả thân đứng gần như chết 5 frame (f14–f18), (4) vải/ngón/tay trái chưa sống.

### Pose refine đề xuất (chỉ ở frame chưa có key; theo thứ tự nên làm)
| # | Mức | Frame | Bộ phận | Đang thấy | Nên thấy / sửa |
|---|---|---|---|---|---|
| 1 | A [đo] | f10 | búa, cổ tay P, tay trái | Đầu búa đi f9->f10 gần như thẳng ra trước (z +65, y +6) rồi f10->f11 bẻ chéo xuống: góc gấp ~55° ở đoạn nhanh nhất (66 cm/f). Búa không "trễ" sau tay | Hạ búa ở f10 ~6–8 cm, kéo vào trong ~5 cm cho cung tròn hơn (góc <~40°); cổ tay P trễ ~+6–8° (búa chậm sau tay); tay trái ném ra sau/bên ~8–10°. Giữ hông dẫn nhẹ (+2–3°) |
| 2 | A [đo+mắt] | f12 | vai/khuỷu/cổ tay P | Không có key tay ở f12; vai P Euler từng nhảy 77–91°/frame quanh f11–f13 (ry ~80, gần gimbal) -> nguy cơ xoắn cánh tay giữa f11–f13 (lỗi người dùng hay trả) | Đo xoắn cẳng tay/lòng bàn tay f11->f13 (<=30°). Nếu xoắn: key f12 giải theo tay (vai/khuỷu/cổ tay) giữ đầu búa trên đường cũ. Dù không xoắn vẫn thêm cổ tay trễ ~+6–8° để búa quất sau tay |
| 3 | A [đo] | f14, f16 (f15 cho các control chưa key f15) | ngực, cột sống, đầu, vai T / khuỷu T | f14–f18: ngực/hông/vai/đầu <=4°/f, búa 5->1 cm/f: 5 frame đứng chết (đầu f13 (5,113,38) ≈ f18 (7,114,38)) | "Giữ có hồn": thân trôi tiếp theo hướng quật rồi hồi, ngực quá đà ~3–4° đỉnh f15, đầu ~6–9° đỉnh f16 (trễ hơn ngực 1f), cột sống ~2°, tay trái 2–4° đỉnh f16; búa chỉ trôi thêm ~3–5 cm rồi sệ xuống ~2 cm, về f18. Khuyên làm 2 ảnh tĩnh f16 cho người dùng chọn (hướng này đã bị trả/hoàn tác 2 lần trước đây) |
| 4 | B [đo] | f8 | hông, ngực, vai P, búa | f7 hông -168°, f9 -181°; hông chỉ bắt đầu quay ở f9 (13°/f) cùng lúc ngực (12°/f): chưa thấy "hông dẫn -> vai -> tay -> búa" | f8: hông đã dẫn trước ~3–4° so với nội suy, ngực/vai trễ ~3°, búa trễ ~4 cm sau tay (thân căng như dây cung). Không đổi đỉnh gồng f7 |
| 5 | B [mắt] | f10, f16 | ngón tay P/T (curl) | Ngón nắm 0.8 / 0.25 không đổi cả clip, lúc chạm không siết | Tay P siết 0.95–1.0 ở f10–f11, nới 0.75–0.8 ở f15–f17 (búa sệ); tay T mở ~0.15 ở f10–f12. Trước hết key f0 và f30 = giá trị cũ để giữ idle |
| 6 | B [mắt] | f4, f8, f10, f12, f14, f16, f19, f22, f26 | khăn A/B, váy sau | Đứng yên cả clip dù thân xoay ~60° và đầu lao 38 cm | Mỗi đốt trễ 1–4 frame so đốt trước, tối đa ~30°/đốt, đầu khăn <=15 cm/f; vọt lên/ra sau ở f11–f12, quá đà ra trước f14–f16, tắt dần f19–f26, f0 = f30 = idle. Không dùng jiggle tự động (đã thử, lệch 35–90 cm) |
| 7 | B [mắt] | f26 (và f29) | búa, cổ tay P | f20–f28 búa lướt ngang eo y 79–81 với 11–16 cm/f, đều, như trượt; về idle không có lắng | f26/f27: cổ tay trễ ~5 cm sau, búa nhấc ~3 cm trên đường; f29: búa lún ~2 cm dưới idle rồi f30 về (giữ f30) |
| 8 | C [đo cần thêm] | f9–f12 | gót chân P | Mắt cá P nhấc 9.7 -> 15.6 từ f4 tới f23 (19 frame) nhưng chưa biết đỉnh rơi ở đâu | Cần số y từng frame; mong đỉnh ở f9–f11 (đạp mũi chân lúc quật). Nếu nhấc tuyến tính thì thêm key gót f10 |
| 9 | C [mắt] | f4, f6 | búa so với đầu | Búa y 160->172->164 qua đầu (đầu 130-134), z 12->-47 | Chỉ xem render; đo khoảng cách búa-đầu >= 55 cm |

### Báo người dùng (không đưa vào danh sách sửa)
- f13 -> f14: búa phanh 42 -> 5 cm/f, cổ tay 19 -> 1 cm/f. Nguyên nhân: f13 ≈ f18 nên f13 thành điểm cực trị phẳng. Nếu muốn mềm hơn chỉ có cách sửa f13/f18 (đã chốt), nếu không thì coi như hit-stop. Đề nghị người dùng quyết.
- f0 -> f1: búa nhảy 40 cm (nhanh nhất cả gồng), không ease-in; sau đó chậm 17/15 ở f3–f4 rồi tăng lại. Nếu cố ý (giật lên) thì bỏ qua.
- Hông xoay thế giới chỉ ~26° (f7->f13) trong khi vai ~60°, mũi chân khóa: đòn dẫn bằng thân trên. Muốn hông dẫn mạnh hơn phải đụng pose hông/chân đã chốt.
- f10->f11 93 cm/f ≈ một chiều dài búa mỗi frame: sẽ nhấp nháy; cần vệt VFX/smear (do code), không thêm frame anim được.
- Đầu búa (WeaponEnd) cách cổ tay chỉ ~30–35 cm trong khi búa dài ~94: kiểm bằng ảnh WeaponEnd là điểm nào; mọi số "cm đầu búa" ở trên tính theo điểm đó.
- Quy ước frame: file f0 = idle (= F1 Studio); GDD ghi Startup f1–8... xem theo file.

### Cần animator render (>=512 px, từng view một, ref và anim để riêng)
- Cam game 3/4 nhìn xuống + sau lưng + trên: f5, f7, f10, f11, f12, f13, f16.
- Cận tay phải f11/f12/f13 (kiểm xoắn), cận khăn f11, f14.

### Ghi chú kỹ thuật
- Tốc độ búa (cm/f): f1..f30 = 40,29,17,15,28,35,26,18,35,66,93,58,42,5,3,2,1,1,6,12,13,11,11,12,15,16,16,14,10,4.
- Góc gấp f9->f10 / f10->f11 tính từ các điểm đầu búa trong input: (−2,6,65) và (50,−51,59), cos≈0.58.
- Hông yaw: f0 -170, f7 -168, f9 179, f11 171, f13 166; vai: -162, -147, -164, 168, 153 (đã unwrap).
- Key mới phải là THÊM, không đổi key chốt; sau mỗi vòng so với Hero_Hammer_Right_v2_LOCKED.fv. Nhớ kiểm key Head_M f23 (từng mất 2 lần khi chạy tween).
