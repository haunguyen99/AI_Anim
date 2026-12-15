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

## Vòng 10 (2026-12-12): đàn lẹm vào tay / đầu
- Đo bằng lưới mesh (mọi LOD đàn lv2/4/5/6 vs toàn thân + mũ, đầu ≥9 cm, tay/thân ≥5 cm): đàn lẹm tay phải + tay trái ở f9–20 (nâng) và tay phải + cẳng tay ở f67–80 (thu về, vì đàn về idle sớm trong khi tay còn cao 20 cm).
- Sửa: dời CTL_HandSp_R theo vector đẩy ra (giải Jacobian 3x3, ghi bằng move_key), chỉ key chẵn, làm mượt 1-2-1: nâng đàn thêm ~11 cm ở f14–16, ~22 cm ở f72–76 (đàn hạ cùng tay về idle). f0/f82 không đổi.
- Bẫy: key lẻ thêm vào HandSp làm đàn giật (xóa); dùng khoảng cách đỉnh–đỉnh, chưa có test xuyên thật.
- Bản trước: handsp_truoc_tranh_tay.json (giá trị 6 kênh các key chẵn).

## Vòng 11 (2026-12-12): nhịp bay đàn bớt rung
- Đàn rung vì HandSp key chẵn + tay đổi nhịp đột ngột (gia tốc đàn 9 cm/f² ở f38–40, jerk 5–12 nhiều chỗ).
- Làm: lấy pose thế giới đàn (vị trí + 9 số xoay) từng frame, lọc 1-2-1 lặp 6 lần (σ≈1,7 frame, lệch tối đa 5 cm), giải LM 6 bậc CTL_HandSp_R từng frame (key MỌI frame, spline), f0/f82 giữ nguyên. Sau đó đẩy lại f12–18 và f67–78 cho đủ khoảng cách tay/đầu.
- Kết quả: gia tốc max 3,3 cm/f² (f16), tốc độ max 9,3 cm/f, xoay max 0,67°/f; tay/thân >=3,1 cm (f15), đầu >=9,3 cm.
- Bản trước: handsp_truoc_lam_muot_bay.json (giá trị 6 kênh mọi frame).

## Vòng 12 (2026-12-12): sửa pose tay trái nhịp dồn lực (f33)
- Phát hiện: tay trái chỉ còn 7 key thưa (f0,19,26,36,42,55,82), f26–36 là pose "cánh gà" (cổ tay x 36–39, khuỷu x 38, bàn tay cắm vào mũ).
- Làm lại f20–41 (key mỗi frame, spline): f26–36 cổ tay (6,108,58) khuỷu ~(25,99,47) trước ngực, góc cổ tay ~10°; đường f22→26 đi vòng ngoài (9,119,50) tránh mũ; f31–36 giữ góc f30 (tay theo thân khi ngả/chồm); thu f37–41 = lerp góc f36->f42 + IK reg 0,6 (không lật Euler, Δ<=21°/f).
- Mũ (hood) trước mặt tới z 46–58 ở y 124–140; bàn tay thẳng cách mũ >= 6,7 cm (trước: 0 cm).
- Bẫy: set_attr trên channel có key ~0,11 s/lần (solver chậm ~20 s/frame); đo va chạm tay–đầu phải bỏ UL (vai) khỏi tập đầu; headidx cũ (y>122) dính vai.
- Bản trước: tay_trai_truoc_sua_pose_f33.json (góc 9 kênh f19–42).

## Vòng 13 (2026-12-12): tay trái "gãy" ở dồn lực -> duỗi thẳng
- Pose vòng 12 khuỷu gập 106° (nhìn từ trên thấy hình chữ Z: cánh tay trước -> cẳng tay gập vào trong). Anh phản hồi "gãy".
- Làm lại f23–36: cổ tay đích (8,111,67) trước ngực, khuỷu 132°->148° (bé tay thẳng dần), cổ tay gập <=7°, f31–36 giữ góc f30 (theo thân). Thu f37–41 giải lại từ f36 mới (Δ<=25°/f). Hood clr >=5,7 cm.
- Kiểm tra bằng ảnh dây (wireframe) tự vẽ từ mesh_data: top/front/side, tô UL đỏ, FL xanh lá, HL xanh dương -> /tmp/larm_f32c.png (hàm render trong ghi chú vòng này; dựng PNG bằng zlib, không cần PIL).
- Bản trước: tay_trai_truoc_duoi_thang.json.

## Vòng 14 (2026-12-12): nhầm tay -> sửa TAY PHẢI gãy ở dồn lực
- Ảnh anh gửi nhìn từ trên: cánh tay bên cạnh đàn là tay PHẢI (đàn nằm phía -x), vòng 12–13 bé sửa nhầm tay trái. Anh báo "chưa thấy thay đổi".
- Tay phải f26–36: cổ tay gập 55–67° (idle 17°), khuỷu 93° và dang ra 19 cm -> hình chữ Z.
- Làm: tay phải f23–36 cổ tay (-24,106,66) khuỷu 117°->142°, cổ tay gập 18° (cuộn lòng tay rx 55 giữ, yaw ry -20, rz 5); f31–36 giữ góc f30; f37–41 lerp góc f36->f42 + IK reg 0,5 (không lật, Δ<=21°/f).
- Đàn: giải lại LM CTL_HandSp_R f23–41 về đúng pose thế giới cũ (/tmp/lyre_M_final.json), sai <0,1 cm; nâng nhẹ f28–34 (+3,5 cm) cho tay/thân >=5,5 cm.
- Kiểm bằng ảnh dây tự vẽ (/tmp/rarm_f32.png): thẳng từ vai tới ngón.
- Bản trước: tay_phai_truoc_duoi_thang.json (góc tay phải + HandSp f18–45).

## Vòng 15 (2026-12-14): nhịp đàn lúc ra đòn nghiêng về trước theo ref hero_scarf_lyre_shoot.mov
- Ref là video Maya nhìn từ trên (59f, 30 fps), chỉ có vị trí đàn trên mặt đất; không đo được độ cao/nghiêng/xoay người (anh chọn "chỉ dùng video", không cho đọc .ma).
- Theo dõi đàn từng frame (ref/lyre_sel.json): idle f0–5 -> vòng sau f5–23 -> bay ra trước f24–30 (ease-out: 0,27/0,52/0,73/0,86/0,92/0,95) -> giữ f30–44 trôi thêm ~10% -> thu về f44–51 (1,09→0). Bảng trọng số w ở ref/ref_w_table.json (khóa = frame Skill = ref+12).
- Ghép ref f24–47 -> Skill f36–59 (+12). Áp lên pose đàn hiện có: dời thêm w*(3,-4,26) cm và chúi trước w*40° (quay quanh trục x thế giới, đỉnh đàn về +z), giải lại CTL_HandSp_R f37–63 (LM, sai <0,02 cm). f0–36 và f64–82 giữ nguyên; f82 lệch idle 0,04 cm.
- Số đo: chúi 38° ở f42, giữ 39–42° f44–56, về 0° ở f63; tốc độ bay ra 12,3 cm/f (f37) rồi tắt dần, thu về max 13,3 cm/f (f59); đàn–thân >=4,9 cm, đầu >=9 cm.
- KHÔNG copy: nhân vật xoay người của ref, nhịp đàn f0–35 của ref (đàn bay vòng sau lưng) — Skill giữ nhịp nâng/gồng/dồn lực do anh duyệt.
- Góc 40° và dời 26 cm về trước là ước lượng (video trên xuống không đo được) -> cần anh duyệt bằng mắt.
- Bản trước: handsp_truoc_ref_nghieng.json.

## Vòng 16 (2026-12-14): clone anim ref hero_scarf_lyre_shoot (ước lượng từ video)
- Anh chọn "ước lượng từ video". Ref = Maya, camera trên xuống, 59 frame. Hiểu từ video: f0–5 idle -> f5–10 xoay trái ~90° nâng tay đưa đàn ra trước -> f10–18 giữ -> f18–27 xoay phải (CW) ~215° quất đàn -> f27–44 giữ ra đòn, nhìn theo hướng đàn (~-120°) -> f44–51 xoay về idle -> f51–58 idle (đàn đứng yên đúng chỗ idle).
- Làm: lấy anim Skill hiện có (440 kênh CTL) làm thư viện pose, ép lại 59 frame theo mốc: n0–5 = src0–6, n5–10 = src6–16, n10–18 = src16–22, n18–27 = src22–40 (nâng->phóng), n27–44 = src40–54 (giữ), n44–51 = src54–82 (thu), n51–58 = idle; lọc 1-2-1 x2 mốc thời gian. Mọi kênh key từng frame 0–58, xóa key 59–82, frame range 0–58.
- Thêm xoay cả người bằng CTL_Main.ry: 0 -> +90 (n10) -> +94 (n18) -> -122 (n27) -> -116..-120 (n44) -> 0 (n51). (+ry = quay sang trái nhân vật; đàn xoay theo vì HandSp con của tay.)
- Chỗ KHÔNG giống 100%: tư thế thân/tay từng frame vẫn là pose của Skill cũ (không đo được độ cao/gập từ video trên xuống); đàn của RPG2 to và cao hơn đàn nhỏ trong ref; không có cúi người ra trước như ref; hướng xoay f18–27 suy ra từ vị trí đàn.
- Kiểm: tay không nhảy >40°/frame, đàn–thân >=3,8 cm, đàn–đầu >=8 cm, f0=f58 = idle. Dựng ảnh so ref|bản mình bằng phép chiếu ước lượng (cell 100 cm, scale rig 1,6) -> /tmp/lyre_ref2/cmp2_*.png.
- File: Dan/anim_hero_lyre_skill_ref.fv (mới). Bản trước clone: Dan/Hero_Lyre_Skill_v3_truoc_clone_ref.fv (= anim_hero_lyre_skill.fv cũ). Giá trị gốc: gia_tri_skill_truoc_clone_ref.json.

## Vòng 17 (2026-12-14): clone từ file Maya ref (Hero_Scarf_Lyre_Shoot.ma) — anh gửi file
- Parse key (ref/parse_ma.py, sample_ma.py -> ma_sampled.json, 59 frame). Rig ref = AdvancedSkeleton FK tay/xương sống, IK chân, weapon_CTL.
- Đàn: weapon_CTL là khung CỐ ĐỊNH trong thế giới (hồi quy tuyến tính với đường đàn trong video: sai 1 px), trục (X, Z, -Y) so với thế giới Maya => đàn thế giới = idle + (dX, -dZ, dY); hướng đàn cố định (ref không xoay đàn). Giải CTL_HandSp_R dạng đóng (Fp = W·L^-1) -> sai 0.
- Thân/tay: delta từ idle ref áp lên idle của anh (không đổi idle): xoay delta qua Q (cuộn quanh trục X cho khuỷu: R 270°, L 90°; xương sống/đầu Q = hoán trục X->Y, phi=270°), RootX trực tiếp, chân IKLeg->CTL_IKAnkle, pole, ngón (middleCurl).
- Camera video hiệu chuẩn: world X = lên-trái, Z = lên-phải, ô lưới 175 cm; proj(x,y,z)=(447-0.389x+0.36z, 312-0.297x-0.343z-0.272y).
- CHƯA chắc: trục xoay của vai/cổ tay/xương sống (đoán, điểm so video mơ hồ); PoleLeg ref lệch rất lớn (162 cm) chưa kiểm chân kỹ.
- File: Dan/anim_hero_lyre_skill_clone_ref.fv (59 frame). Bản trước: anim_hero_lyre_skill_ref.fv, anim_hero_lyre_skill.fv.

## Vòng 18 (2026-12-14): check anatomy bản clone ref
- Lỗi tìm thấy: (1) gối duỗi thẳng 179–180° f6–18, f26–37 + chân phải nhón lên 16 cm f8–18 (hông ref cao +7 cm, lùi 24 cm, chân IK với không tới); (2) tay phải f10–19 chui vào mũ (0,3 cm); (3) cẳng tay trái dính thân 0,1–0,9 cm f1–6, f24–54.
- Sửa: hạ CTL_RootX_M.ty tối đa 9 cm (làm mượt) -> gối <=168°, mắt cá đúng đất; dạng tay phải f8–21 (Scapula rz -25, Shoulder rz -10); dạng tay trái f1–6, f22–57, f44–49 (rz -15/-12 + bump); giải lại CTL_HandSp_R dạng đóng để đàn giữ đúng đường ref.
- Sau sửa: cẳng tay–mũ >=3,4 cm, cẳng tay trái–thân >=4,0 cm, đàn–đầu/thân không chạm, nhảy khớp max 46°/f ở f20 (cú quất), gối <=168°.
- File: Dan/anim_hero_lyre_skill_clone_ref_v2.fv.

## Vòng 19 (2026-12-14): giật nhịp clone ref
- So tốc độ/gia tốc xoay từng khớp: bản clone = ref (vai/khuỷu/cổ tay/cột sống y hệt); đàn bay 95–99 cm/f ở f21–23 cũng y hệt ref (quất nhanh, giữ f0–18 rồi bật f19). => cú quất f19–23 là nhịp gốc của ref.
- Nghi giật thêm do key còn kiểu stepped sót từ blocking cũ (key f40+ của file Skill cũ) lẫn key spline mới => đặt lại toàn bộ 25.301 key (440 kênh x 59 frame) về spline.
- File: Dan/anim_hero_lyre_skill_clone_ref_v3.fv.

## Vòng 20 (2026-12-14): làm mềm f25–48 (clone ref)
- Trước: dừng đột ngột sau cú quất (gia tốc xoay tổng 68–91 ở f24–26, đàn 59 cm/f² ở f24), hold f30–44 đứng chết.
- Làm: lọc 1-2-1 x4 trên mọi kênh f23–52 (trọng số mờ dần hai đầu); thêm lọc x5 riêng cho đoạn dừng f20–34; thêm thở rất nhẹ ở hold f29–48 (ngực/đầu/vai ±0,6–0,9°, đàn bồng ±1 cm); giải lại CTL_HandSp_R dạng đóng cho đường đàn đã lọc.
- Sau: gia tốc xoay tổng f25–52 tối đa 36 (cao nhất ở f26), đàn <=16 cm/f² sau f24, f0/f58 vẫn đúng idle, gối <=161°, chân chạm đất.
- File: Dan/anim_hero_lyre_skill_clone_ref_v4.fv. Bản trước v3 giữ nguyên.

## Vòng 21 (2026-12-14): đàn cuối clip (f48–58) cứng đứng yên
- Ref cho đàn về idle ở f51 rồi đứng yên tuyệt đối f51–58 (tốc độ 0) -> nhìn cứng.
- Làm: f48–58 thêm dao động tắt dần quanh idle (bồng lên +3 cm rồi lắng, nghiêng ±7°, chu kỳ 12 frame, tắt dần về 0 ở f58, f58 lệch idle 0,06 cm); giải lại CTL_HandSp_R dạng đóng.
- File: Dan/anim_hero_lyre_skill_clone_ref_v5.fv (v4 giữ nguyên).

## Vòng 22 (2026-12-14): tay phải f4–18 giật
- Nguyên nhân: (1) bump dạng tay phải của vòng 18 lên rất gắt (scapula rz đổi 20° trong 2 frame f8–10 -> gia tốc cổ tay 13 ở f9, 10 ở f11); (2) hãm đột ngột sau cú vung f2–4 (cổ tay 38 -> 8 cm/f, gia tốc 22–27 ở f4–5).
- Sửa: đổi bump thành ramp f4–10 (dài 6 frame) và nhả f19–21; lọc 1-2-1 x3 kênh tay phải f1–19, thêm x4 cho f1–15 (mờ dần); giải lại CTL_HandSp_R dạng đóng f1–24.
- Sau: cổ tay phải gia tốc f9–18 <=2,5 (trước 13), f4–5 còn 11–12 (trước 22–27); tốc độ cổ tay giảm trơn 31->5 cm/f; cẳng tay–mũ >=4,3 cm. f19–21 là cú quất gốc ref.
- File: Dan/anim_hero_lyre_skill_clone_ref_v6.fv.

## Vòng 23 (2026-12-14): hồi về f53–58 giật
- Nguyên nhân: sau lọc vòng 20 (trọng số hết ở f52) còn gãy dốc ở f51–53 (cổ tay phải 22->14->8 cm/f), rồi tay phải/chân trái lại trôi đều 7°/f tới f58 và dừng đột ngột (gia tốc f58 =16).
- Sửa: lọc 1-2-1 x5 mọi kênh f44–58 (đệm 8 frame idle phía sau để về êm), rồi trộn dần về idle f51–58 (sst, 7 frame) -> tốc độ về 0 ở f58; giải lại HandSp dạng đóng (đường đàn lọc x3 + dao động tắt dần cũ).
- Sau: cổ tay phải 19 -> 0,5°/f (f58), khuỷu phải 16 -> 0,1°/f, chân trái 5 -> 0; gia tốc tổng đều ~15/frame, không còn đỉnh; f58 = idle chính xác.
- File: Dan/anim_hero_lyre_skill_clone_ref_v7.fv.

## Vòng 24 (2026-12-15): tay phải gãy f38–48, tay trái cần mềm hơn
- Tay phải: cánh tay buông thẳng xuống nhưng cẳng tay lệch ra sau, cổ tay gập 41° -> hình gãy ở khuỷu/cổ tay. Sửa bằng giải số FK (ref/armfix.py): cổ tay đích = vai + (-7,-47,-8), khuỷu gập nhẹ về trước (pole (0.2,0.1,1)), góc cổ tay hướng về idle (107,-13,1); thêm dạng tay rz -9/-6 f33–52. Kết quả: khuỷu ~128°, cổ tay gập 5–8°.
- Tay trái: khuỷu 103° kẹp sát đai, cổ tay gần chạm thân -> đưa cổ tay ra trước/xuống thêm 7 cm theo hướng vai->cổ tay (giảm dần f44–48), pole ra ngoài/ra sau, góc cổ tay về idle trái (-19,-1,-1): khuỷu 116–131°, cổ tay gập 9–17°.
- Chuyển tiếp: trộn trọng số f35–38 và f48–51; lọc nhẹ 1-2-1 x2 (và x3 cho tay phải f31–45).
- Đàn: giải lại CTL_HandSp_R dạng đóng để giữ đúng đường ref (bản đầu bị hỏng vì set_attr không ăn -> dựng lại đích từ đường ref đã lọc + bồng thở, dev <=7 cm so với ref, gia tốc <=7).
- Còn: cẳng tay phải sát thân/váy 0,3–1 cm f37–48 (tay buông cạnh hông).
- File: Dan/anim_hero_lyre_skill_clone_ref_v8.fv (v7 giữ nguyên).

## Vòng 25 (2026-12-15): đặt tay theo hình anh vẽ (f38–48)
- Anh vẽ đường mong muốn: tay phải buông thẳng xuống, hơi chếch trước, nắm đấm cạnh đùi; tay trái cánh tay xuống-ra ngoài, cẳng tay xuống-vào trong, nắm đấm cạnh đai.
- Đặt đích trực tiếp (giải số FK): R cổ tay = vai+(-2,-50,+7), khuỷu = vai+(-1,-26,+4); L khuỷu = vai+(14,-22,2), cổ tay = khuỷu+(-5,-20,+4); góc cổ tay về idle. Trộn f35–38 / f48–51, lọc nhẹ 1-2-1 (x2, thêm x4 cho f32–44).
- Số: khuỷu phải 168–172° (gần thẳng, chưa khoá), cổ tay phải gập 5–8°; khuỷu trái 117–118°, cổ tay trái gập 10–16°. Nhảy khớp max 20°/f ở f35–37. Đàn giải lại dạng đóng, gia tốc <=7.
- Bản trước pose anh vẽ: tay_f30_56_truoc_ve_pose_anh.json (giá trị v8).
- File: Dan/anim_hero_lyre_skill_clone_ref_v9.fv.

## Vòng 26 (2026-12-15): check anatomy v9 -> nguyên nhân thật của "gãy" = xoắn skin
- Đo xoắn quanh trục xương giữa các khớp liên tiếp (swing-twist, so với idle): tay phải upper-arm xoắn -56° và forearm xoắn -90…-97° ở f22–36; hold f38–48 upper -56°, forearm ~0 -> skin ống tay (game rig không có twist joint) bị bóp như kẹo => đó là chỗ "gãy" anh khoanh, không phải đường tay.
- Sửa: cân bằng xoắn giữa Elbow.rx và Wrist.rx (Elbow += (f-u)/2, Wrist -= cùng giá trị) theo trọng số độ thẳng khuỷu (>135°), f16–53. Hold f37–49: upper/forearm còn -28°/-28° (từ -56°/0). Hướng bàn tay giữ nguyên. Đàn giải lại dạng đóng (giữ đúng đường cũ).
- CHƯA giải: f19–36 xoắn tay phải còn lớn (upper -59…-70°, forearm -80…-97°) vì ref xoay lòng tay (Wrist rx 126 -> 12) -> cần twist joint hoặc giảm xoay lòng tay nếu anh muốn hết bóp skin.
- Khuỷu phải 172° ở hold, khuỷu trái 173–176° ở f19–22 (gần duỗi cứng).
- File: Dan/anim_hero_lyre_skill_clone_ref_v10.fv.
