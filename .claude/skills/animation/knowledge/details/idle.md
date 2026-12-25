# Idle (riêng cho loại đứng chờ)

## goals
- Đứng chờ tại chỗ, loop, không root motion, chân cắm đất (trượt chân = 0).
- Hai dạng: **idle thở** (chỉ nhịp thở + chuyển động thứ cấp) và **idle có diễn xuất** (liếc, đổi trọng tâm... theo ref).
- Truyền đạt tính cách qua nhịp thở: boss nặng -> thở chậm, vai nhún rõ, đạo cụ nặng trễ.

## breath-recipe
Công thức idle thở (đã duyệt: boss chùy Idle_Front v14):
1. Loop 60F (2 s), **một** nhịp thở; F1 = đáy hơi thở (chỗ nối đứng yên).
2. Đường cong chung sine: hít vào ~26F, thở ra ~33F (thở ra dài hơn, ~45/55).
3. Tư thế đáy/đỉnh mỗi xương lấy từ ref (đáy = ref f29, đỉnh = tư thế hít đầy nhất của xương đó trong ref f5..21).
4. Overlap: hông 0, Spine1 +2, ngực +4, bả vai/cổ +6, vai phải +7, khuỷu +9, cổ tay +11, ngón +12, chùy +9 (đầu nặng trễ
   thêm 12F).
5. Lưng uốn hai chiều: Spine1 -1..+2°, ngực -2..+3.5°, cổ -0.5..+1° (gù ở đáy, ưỡn ở đỉnh); đầu bù +3..-4° (trễ 3F) để vẫn
   nhìn thẳng, gật ~3.6°, trễ sau cổ ~6F.
6. Tay tự do IK: tay nhấc 4 cm + 3 cm nền (khuỷu gập 41-54°), trễ vai 5F.
7. Vai nhún 6-9 cm (như ref); đầu nặng chùy trễ vai 5F (đỉnh) / 10F (đáy).
8. Vạt khố: con lắc + gió (trước 26.7°, sau 25.3°; chu kỳ 20F/24F; gió 7°/6°, lắc ngang 6°/5°).
Biến thể từ clip đã duyệt: `timing_spline.md#polish-basics`.

## params
- **boss chùy Idle 133F** (idle có diễn xuất, theo 100% ref, polish v5, duyệt 2026-10-20): sai số khớp TB ~7 cm so với FBX gốc.
- **boss chùy Idle_Front 60F v14** (duyệt 2026-10-20): giá trị ở `#breath-recipe`.
- **game bắn ngang Idle 1 pose**: `#one-pose-aim`.

## feedback
| Câu gốc | Nguyên tắc |
|---|---|
| "tay bị xoắn vặn quá đà phá cấu trúc Anatomy" (Idle 133F, tay trái cầm chùy) | Không ép hướng bàn tay; khuỷu bản lề thuần → `arms_hands.md#no-overbend` |
| "cần thêm bước giới hạn góc xoay, trục xoay của các khớp theo từng model" | Ngay sau rig: khai báo giới hạn khớp, mọi pose = 0 vi phạm → `arms_hands.md#no-overbend` |
| "theo ref tay nắm đấm, khuỷu cong ra ngoài hơn" / "khuỷu co vào thêm chút là đẹp" | → `arms_hands.md#free-arm` |
| "bắp tay phải nằm ngoài cán, khuỷu chĩa xuống trước" | Đọc tay so với đạo cụ ở góc top → `arms_hands.md#prop-hand-side-fk` |
| "chỉ nhìn phía trước, không ngó nghiêng" (GD) | Biến thể idle: bỏ đoạn liếc, khóa yaw đầu theo hướng đã duyệt. |
| "133F dài quá, làm nhịp trong 60F" | Idle game thường 2 s; dài hơn thì nhiều nhịp phải khác nhau rõ (12% trông như copy). |
| "cánh tay dùng IK... khuỷu đẩy ra sau" | Tay tự do IK, tay nhấc hơn vai khi hít vào. |
| "ở F26 tay duỗi thẳng quá" | Giữ độ gập nền cho khuỷu (>40°). |
| "đầu bị giật ở F22, F53" | Key giữa pha thở ra sát đáy -> "đập đáy"; để pha thở ra là một đường S. |
| "chùy bị giật" | Đạo cụ dài khuếch đại xoay của bả vai; giảm vẩy theo world → `props_weapons.md#long-prop-flick` |
| "vai nhấc nhanh hạ nhanh, nhịp gấp" | 1 nhịp thở chậm / 60F thay vì 2 nhịp. |
| "Spine đang tĩnh" | Uốn lưng theo nhịp thở, trễ dần lên ngực. |
| "thở ra ở cuối đang nhanh" | Loop bắt đầu ở đáy, thở ra dài hơn hít vào. |
| "tay buông thõng xuống nhanh" | Tay trễ sau vai, giãn cả pha hít vào để không thành nhấc nhanh. |
| "tự view lại và đo nhịp hít/thở có đều không" | Một đường cong chung; báo bảng số đo từng bộ phận. |
| "áp dụng Overlap... bộ phận chính và bị kéo theo" | Chuỗi trễ dẫn -> bị kéo; đầu trễ sau cổ. |
| "cột sống cứng, cho cúi và ngẩng" | Uốn lưng hai chiều, biên độ ngực ~6°. |
| "hông lên tới đây thì đứng luôn... SlowIN" | Ease sine thay smootherstep. |
| "cầm chùy sát một đầu... overlap theo vai" | Đầu nặng trễ sau vai → `props_weapons.md#heavy-prop-lever` |
| "làm thêm anim cho các chi tiết phụ" | Vải/phụ kiện có xương phải được animate. |
| Idle công nhân: thêm nhún / cúi / vai để "đọc rõ" bị user bỏ hết (công nhân Idle Wipe 2026-11-02) | Giữ thân + đầu như dáng gốc, chỉ diễn phần GDD ghi → `director_standards.md#blockers` |
| "vải dao động nhiều hơn, kiểu bay trong gió" | Biên độ lớn + gió (đợt gió, lắc ngang) → `timing_spline.md#secondary-cloth` |
| "2 tay và body chưa có độ trễ với nhịp thở, thở mạnh là tốt nhưng quá gượng ép" (chibi trượng Idle 40F, Frolvy, 2026-11-05) | Kiểm tay FK hay IK trước: tay FK + bả vai nhún 10° = cả cánh tay đu cứng như khúc gỗ (khuỷu không đổi góc); tay IK ghim + vai nhún = tay bị kéo căng. Sửa: hông nhún nhẹ dẫn nhịp, ngực +2, đầu trễ theo **hướng đầu ngoài thế giới** +4 (chỉ trễ góc local thì đầu vẫn cúi cùng lúc ngực), tay tự do treo: vai bù ngược rồi đu theo 65 %, cánh tay +6, cẳng tay +9, bàn tay +12 so với bả vai. Ref Frog Wizard Idle (Pinterest pin 1089097122419081799): 1 nhịp ~38F, bụng → ngực +3 → đầu +4..6 → tay tự do +6, tay đi ~3× thân. |
| "cái áo choàng lẫn 2 cái vạt cho bay đánh sang trái phải cùng nhau rồi gắn overlap" (chibi trượng Idle, 2026-11-05) | Các mảnh vải sau lưng lắc ngang **cùng chiều, cùng nhịp** (Base cũ: áo sang trái, vạt sang phải = rối). Đo trục ngang từng control (đầu ngọn dời theo đường hai vai), thay hẳn kênh ngang (lớp = muốn − Base), giữ kênh bay lên xuống. 1 lần lắc / loop, gốc +2F, mỗi đốt +4F, 3→6° gốc→ngọn, ngọn ±16 cm. |
| "t vừa chỉnh lại trục chính, m overlap lại đi" (chibi trượng Idle, user key lại đốt gốc vải, 2026-11-05) | Không đụng key của user; đốt con trên lớp mới theo sóng truyền: đốt i chỉ hướng đốt gốc cách đó 2F×i, biên quanh trung bình tăng dần ra ngọn, local = world_i − world_(i−1). **Đo trục đốt con song song với trục xoay đốt gốc ngoài thế giới**: đốt gốc bị nghiêng (rx 49°) thì ry đốt con không còn cùng mặt phẳng (áo choàng phải dùng −rz). Kiểm: đỉnh lệch ngang từng đốt phải trễ dần ra ngọn. |
| "nhịp nhún nhẹ hơn chút, đầu gối chân trước đang hơi giật" (chibi trượng Idle, 2026-11-05) | Chibi chân ngắn: hông lên 1,5 cm làm gối IK đi 152→175,5°, chạm duỗi thẳng thì khựng (gia tốc góc gối 1,25°/F²). Giảm nhún còn 60 % quanh đáy (hông 0,9 cm) → gối ≤ 162°, gia tốc 0,22. Luật: đo góc gối mỗi frame, gối IK giữ ≤ ~165° trong idle; "giật" = đỉnh gia tốc góc gối. |
| "thở mạnh hơn, nhịp overlapped của 2 tay và nhịp nhấp nhô thở của cơ thể cần tự nhiên khác nhau hơn, hiện tại đang lên xuống đồng thời" (chibi pháp sư IdleShop, Frolvy, 2026-11-13) | Kiểm công tắc thân trước khi key: SpineSwitch fkIk 1 (IK) thì key FK Spine1/Chest KHÔNG ăn → v1 thân chỉ nhún theo hông, mọi thứ cùng nhịp. Thở qua CTL_IKChest_M (ty +1 cm, ưỡn −4°) + IKMid (½). Ba "đồng hồ" khác nhau nhưng đều chia hết vòng 120F: thở 60F (hít 26/thở 34), tay phải 60F trễ 18F, tay trái 40F (3 nhịp, 70 %), dồn trọng tâm 120F; đo đỉnh độ cao từng bộ phận để chứng minh lệch nhịp (hông F27, đầu F28, cổ tay phải F45, đầu ngón F50). |

## errors
- Nắn key ref -> đỉnh rải F22..F40, cổ thở ra nhanh hơn hít vào -> đường cong chung.
- Đổi frame bắt đầu loop -> đầu lệch 5° (ref f29 đang chuẩn bị liếc) -> khóa yaw theo Idle f1 đã duyệt.
- Uốn lưng quá tay (ngực -4..+6) -> đầu gật 18°, vai mất nhún -> giảm còn -2..+3.5.

## qa-checklist
- Mỗi bộ phận: đáy/đỉnh (frame), hít vào/thở ra (F), tốc độ lên/xuống; thở ra chậm hơn (tỉ lệ ~0.75-0.85).
- Chuỗi đỉnh tăng dần theo overlap (đo góc xoay cho phần xoay).
- Hướng đầu (yaw) không đổi nếu brief yêu cầu nhìn thẳng; gật ≤ ~4°.
- Khuỷu tay tự do không duỗi thẳng; tay không trôi trên cán; chân trượt 0; nối loop < 0.3 cm/F.
- Đạo cụ nặng: đầu nặng đạt đỉnh SAU vai; vải không xuyên đùi ở các frame cực trị.

## one-pose-aim
Idle 1 pose (game bắn ngang - lính La Mã ném dao, camera ingame = góc right, không ref, theo concept 2D).
- "concept như này mà" (v1 thân mới xoay -57°, tay dao sát mũ): đặt concept cạnh render CÙNG góc camera ingame và gọi tên từng
  sai lệch trước khi chỉnh. Thân phải vuông với camera, tay dao ra ngang sau, bàn tay ngang đầu nhưng cách đầu.
- Muốn ngực quay về camera: **xoắn eo/ngực** (Spine1 -25, Chest -30), hông vẫn gần hướng mục tiêu (-35°) để chân là
  lunge dọc. Xoay hông -60..-80° làm đùi dạng ngang = dáng ếch/sumo, váy bè phẳng (v2-v5).
- Pole gối theo hướng gối mong muốn, không theo mũi chân xoay ngoài (gối sau bị đẩy về camera).
- Hướng lòng bàn tay cầm dao (v10): `arms_hands.md#palm-dir`.
- Tấn ngắm 1 pose phải **đứng được lâu**: game bắn ngang v12 (hông hạ 13 cm, bước chân 0,72 m) bị góp ý "đẩy hông cao hơn, thu hai chân gần
  nhau để đứng thoải mái hơn" → v13 hạ hông 6 cm, bước 0,50 m, gối gập ~40°. Tấn sâu đẹp ở ảnh tĩnh nhưng nhìn mỏi khi giữ suốt
  game; tiếp tục bị góp ý "gối cong quá" → v14 hạ hông chỉ 2 cm, gối trước 22°, gối sau gần thẳng 8°. Với Idle 1 pose ưu tiên tấn
  cao, thả lỏng: gối trước ≤ 25°, chân sau gần thẳng, bước ≈ 0,5 m.
- Tư thế ngắm/ném phải **đổ về phía mục tiêu**: game bắn ngang v15 thân hơi ngả sau (đầu nằm sau thắt lưng ở góc right) → user gửi ref "toàn
  cơ thể đổ về trước". v16: hông dồn trước 5 cm, Spine1 +11°, Chest +9° (tổng ~20°), cổ/đầu bù ngược để mặt vẫn nhìn ngang. Kiểm
  nhanh: ở góc nhìn ngang, **mặt phải nằm trước khóa thắt lưng**. Khi thân đổ trước, đường tay ném ngang mặt (F6) bị hạ thấp hơn để
  không che mắt.
- **Đổ người phải bắt đầu từ hông**, không phải từ cột sống: v16 nghiêng Spine1/Chest +20° → user: "gù lưng, không mạnh mẽ".
  v17 nghiêng chậu hông 16° + lưng thẳng → "chổng mông, ngực vẫn đổ nhiều". v18: chậu hông 9°, Spine −2°, Chest −5° (ngực ưỡn), tổng
  thân đổ ~2–5° ra trước, gối 34°/32°. Dù layer Attack không key hông, pose mặc định của hông vẫn được chỉnh.
- **v16–v18 đều bị bác** (user: "quá tệ, quay lại bản v4"): gù, chổng mông, pha trộn — cả 3 đều xấu hơn tư thế đứng thẳng v15.
  Bài học quy trình (dừng sau 2 lần thất bại, đưa ảnh tĩnh): `review_process.md#still-options`.
- **game bắn ngang chốt (v19 / Attack blocking_v7, thay v18):** chỉ chỉnh hông từ v4 — chậu hông xoay đổ trước 7,5°, đẩy trước 3 cm, hạ 1,2 cm
  (giữ chân sau không duỗi quá khớp), thân trên đổ theo. User chọn "50% của A" sau khi xem ảnh tĩnh v4 | A (15°, 6 cm) | B (thân
  giữ nguyên).

## guard-pose
chibi kunai Idle F1 (chibi, kunai cầm ngược tay trái), user tự chỉnh pose AI dựng rồi bảo "bạn học theo nhé" (2026-10-29).
Những gì user sửa so với bản AI (đo bằng mesh đã pose, cm):
- **Tấn so le trước–sau, không trung bình tấn:** chân sau lùi thêm 12 cm (so le ~30, rộng ~40), chậu hạ 2. Trước đó user đã chê
  tấn rộng sâu: "nâng trọng tâm lên, khép chân lại". Chibi chân ngắn: tấn rộng trông như ngồi xổm.
- **Hông xoay ~12° về phía tay cầm vũ khí** (vai trái dẫn). AI từng bỏ xoay hông vì gối chụm; user vẫn xoay, gối theo IK vẫn ổn.
- **Đổ người dồn ở lưng dưới** (Spine1 13°), ngực ít; **đầu bù ngược ~15°** để vẫn nhìn thẳng → đầu chúi ra trước 5 cm, dáng rình.
- **Tay vũ khí:** nắm tay ở giữa bụng (đường giữa thân), khuỷu khép sát; lưỡi kunai chĩa **xuống** và hơi ra ngoài, không chĩa ra trước.
- **Tay tự do:** kéo hẳn ra sau hông (lùi 28 cm so với bản AI). Concept/ghi chú trước đó đã nói "tay chưa đánh ra sau".
- **Khăn:** rủ ra sau ~45° ở gốc, không bay ngang sang một bên.
Khăn rời quay quanh gốc dễ lún vào lưng —
gốc khăn gập trong mặt phẳng dải khăn, dời gốc ra sau khi thân đổ / tay kéo sau.
- **Idle tĩnh 1 pose (nhân vật nỏ, 2026-10-29):** "Idle 10F chỉ là 1 pose" = giữ nguyên pose sẵn sàng của clip anh em (Shoot p3 F1 =
  Reload p2 F30) cho cả 10 F, lặp, không thở/không overlap — để Idle ↔ Shoot ↔ Reload nối liền không giật. Làm đủ cả hai đầu:
  FBX **và** clip Studio (`clip_registry.py new` / `pose-version --loop`, keys 1,10); lần đầu chỉ xuất FBX nên user không thấy anim trong Studio và phải nhờ lại.
**chibi kunai polish v2 (2026-10-29):** key mọi frame bằng chính công thức blocking (không nội suy giữa 9 key) → nối loop 0°,
gia tốc ≤ 0,4°/F². Khăn: user "tắt gió, cho khăn lắc đều nhau và lắc sang trái phải thôi" → gốc ±15°/40F, hai dây cùng pha; overlap
xuống 4 đốt kiểu đuôi theo đường gốc (đốt j = hướng gốc lúc t − 3j F, local = hiệu hai đốt, đuôi ×1,3). Blocking thưa phải có key ở
cực trị lắc (F13/F33), nếu không khăn khựng. Kiểm bằng `anim read` so quaternion (Euler lệch 27° có thể vẫn cùng một góc xoay).
**chibi kunai polish v3→v4 (2026-10-29):** user "phần cánh tay chưa thấy có anim" (v2: bàn tay ~3 cm/vòng) → thêm lớp tay
(vai/khuỷu/cổ tay/ngón trễ dần). Tăng tới bàn tay 5,5 cm thì user: "giảm biên độ lên xuống của 2 tay, thêm overlap nhẹ vào body…
body đang thở hơi cứng" → tay về ~3–4 cm, cột sống trễ 2/4/5/6/8F (hông F17 → lưng F19 → ngực F21 → cổ F23 → đầu F25), tay trễ
sau bả vai (vai 6, khuỷu 8, cổ tay 10, ngón 11–12F). Chibi nhẹ: tay động vừa phải, thân phải có sóng trễ dọc cột sống mới hết "cứng".
Trục rig chibi kunai: khuỷu L +Y = duỗi, khuỷu R +Y = gập.

## hover-lag
chibi súng trường IdleShop / IdleGame (Frolvy, súng 133 cm, user chốt 60F 2026-11-16) và cách làm tay trễ, ~10 vòng mới đúng:
- "Trễ so với thân" = CÙNG chiều, đến chậm. Đảo chiều (hông hạ → tay nhấc) bị đọc là "mất trễ". Dùng bản sao trễ L frame của nhịp hông × G, trừ giá trị F0 để F0 giữ pose gốc.
- **Ít key, đường cong tròn:** key thưa (mỗi 6F) + tiếp tuyến Catmull-Rom vòng tròn hết giật; user tự đặt chân trái chỉ 4 key (đỉnh / đáy) là đúng ý, trong khi lọc / kẹp tự động nhiều lần gây chững. Đề xuất ít key rồi để user chỉnh.
- IK tay (IKWrist, PoleArm) ở không gian THẾ GIỚI: nâng cả người thì phải cộng độ nâng vào tay, nếu không tay duỗi thẳng. IK cổ chân đi cùng hông: muốn trễ phải key riêng.
- Tay kia cầm súng: mỗi key đặt lại từ khung cổ tay cầm súng (quan hệ đo ở F0), lệch < 0,01 cm; biên độ tay ≤ ~41 / 42 cm tầm với.
- Muốn súng ngẩng / cúi thì xoay quanh trục ngang vuông góc nòng, không quanh trục x thế giới; đừng nhân riêng từng kênh Euler.
- Đổi pose idle: cộng delta vào mọi key của Idle; Showcase / clip có hành động thì chỉ cộng đủ ở đoạn idle, mượt về 0 trong đoạn hành động.
- **Thêm bản lơ lửng cho clip đã chốt** (chibi cầm trượng, 2026-12-25; người order chốt): giữ thân trên từng frame, cộng độ nâng vào khớp hông (32 cm + nhấp nhô 7 cm, 90F một nhịp), thay chân bằng góc đùi / gối / mũi chân. Độ trễ đặt ở góc khớp chưa đủ: mũi chân vẫn tới đỉnh trước hông 3F; phải đo mũi chân trong thế giới (dời nhịp co duỗi sớm 25F mới trễ thật). Cú chạm đất của clip gốc (chống gậy) phải đổi thành trôi quá đà rồi lắc về, không thì như cắm vào sàn vô hình. Camera nhìn từ trên: váy che chân, cần bóng dưới đất mới đọc ra là bay. Đoạn giữ dáng dài (gậy xoay trên đầu): mũi chân lắc khoảng 13 cm, đổi chiều nhiều bị trả "chân rung nhiều quá, đung đưa tự nhiên thôi"; một nhịp chậm khoảng 5 cm thì được duyệt. Người xem khác có thể thấy nhấp nhô 7 cm vẫn "giống đứng trên mặt đất": hỏi mức trôi (chỉ lên xuống, hay cả người trôi và nghiêng) ngay lúc chọn dáng.
- **Mọi clip lơ lửng giữ chung một nhịp lên xuống** (chibi cầm súng phóng, 2026-12-25; người dùng: "khi nhân vật lơ lửng. ở tất cả các anim đều nên giữ nhịp lên xuống"): bản đầu Attack / Skill chỉ có động tác đòn, vào đòn là người đứng khựng một độ cao. Cách làm: nền trôi (hông, chân trễ, hộp đồ sau lưng) là một hàm riêng chu kỳ 90F, biên độ 7 cm, **hai nhịp phải bằng nhau**; đòn là phần lệch cộng lên nền. Clip nướng sẵn dài đúng bội số chu kỳ (90F: đòn xong sớm, phần sau trôi) thì đầu cuối đều khớp F1 của Idle, vận tốc 0. Đòn ngắn bắn liên tục (24F) không chứa nổi một nhịp: dùng layer Additive trên Idle trong Unity, mốc so là frame 1; tay trượt khỏi súng tối đa 0,2 cm (đòn thường), 1,2 cm (kỹ năng). Đã chạy trong Unity 2022.3 (layer Additive, mốc frame 1): đúng 0,2 / 1,2 cm. Lấy bản đòn riêng không có nhịp làm lớp cộng, lấy bản 90F thì nhịp gấp đôi. Đo bằng biểu đồ độ cao hông: đường có đòn phải trả về đúng đường chỉ có Idle.
- User chỉnh bằng lệnh ngắn ("giảm 20%", "làm ngược lại", "trễ hơn"): làm đúng một việc được nói, nêu giả định về trục / chiều, lưu bản mới.
