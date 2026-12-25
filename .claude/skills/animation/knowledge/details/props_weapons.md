# Đạo cụ, vũ khí, tay cầm prop (mọi loại anim)

## heavy-prop-lever
- **Đạo cụ nặng cầm ở một đầu = đòn bẩy tì vai.** Đầu xa đi ngược chiều vai là đúng, nhưng phải trễ sau vai. Độ cao đầu nặng do bả vai / ngực
  quyết định nên trễ key của đạo cụ không có tác dụng → điều khiển trực tiếp đường đi của đầu nặng (Idle_Front: trễ vai 5F đỉnh / 10F đáy).
- Biên độ ×1,8 cho chùy làm đầu chùy lệch pha → chỉ khuếch đại bả vai.

## long-prop-flick
- **Đạo cụ dài khuếch đại xoay của cha** (bả vai 1,45°/F → đầu chùy 4,5 cm/F; "chùy bị giật"). Tìm xương nguồn trước, rồi làm dịu trong không gian
  thế giới trên key đạo cụ (slerp 0,4–0,5); đo tốc độ đầu prop, không đo đầu xương. Làm mượt cả đường: `timing_spline.md#prop-path-smoothing`.

## oversized-prop
- **Đạo cụ quá khổ: kiểm tầm với trước khi đặt tay** (lính súng trống đạn: súng 1,24 m, tay trái cần 0,86 m, tay dài 0,47 m): đổi điểm cầm (ốp nòng ngay trước trống), đưa Scapula ra trước 20°, dời súng. KHÔNG xoay súng lệch hướng ngắm (`#gun-aim`).

## grip-big-shaft
- **Tay chìm trong cán:** cổ tay phải ở NGOÀI bề mặt cán (cách trục ≈ bán kính + 5 cm), không phải chỗ các ngón nằm. Điểm đỡ ngoài tầm với thì dời về mép cán phía thân và đẩy bả vai ra, không kéo tay vào trong cán.
- **Áp lòng bàn tay lên prop dày** (Attack v8, "Tay tương tác với vũ khí chưa được tốt"): prop dày hơn nắm đấm thì ref ÁP LÒNG BÀN TAY, ngón mở ôm theo; bản cũ là nắm đấm chìm 50–90 % mesh. Quy trình: mở ngón → đặt tâm lòng bàn tay cách mặt ~6 cm theo pháp tuyến lòng bàn tay (không dùng "điểm gần
  nhất", thường là cổ tay) → quặp ngón tới khi phần xuyên tăng > 3 % → kéo về phía vai nếu cẳng tay rách. Xoay cổ tay theo trục cán làm tệ hơn. Thanh dày: `arms_hands.md#thick-bar-grip`.
- Giải cầm: điểm nắm trượt quanh / dọc cán, khuỷu bản lề, cổ tay lệch nhỏ so P0, chấm trên da. Quy ước góc quanh cán phụ thuộc hướng cán: tính lại cho từng key trước khi chọn phía nắm. Mọi điểm nắm ngoài tầm thì mở dải nắm về phía vai.

## prop-measure
- Note khoanh prop / tay = vị trí prop và điểm nắm sai; IoU vẫn "thắng" khi prop sai chỗ + tay sai phía. Đo prop bằng mắt từ 2 view ref có lưới, khoá prop, rồi mới fit thân và đặt tay.
- Độ cao đo ở view bên, không ở front (lẫn độ sâu). Tam giác hoá 2 view chỉ đúng khi chọn đúng điểm tương ứng: kiểm lại bằng bề rộng cột ở view bên (lần đầu lệch 0,2 m).
- Đọc hướng prop từ ảnh nhỏ dễ sai chiều (đọc "ngả trước", thật là ngả sau): đo tâm prop theo từng độ cao trên mask. Bóng không phân biệt đầu / đuôi: ràng buộc thời gian hoặc hướng theo bản phân tích.

## prop-penetration
- **Đo prop xuyên thân ở MỌI key** ("mesh súng bị chìm vào mesh body"): đổi P0 thì các key sau thừa hưởng độ lệch. Đếm đỉnh prop nằm trong da thân / đầu (bỏ bàn tay và cẳng tay đang cầm). Gửi review chỉ khi = 0.
- **Tránh xuyên đừng đánh đổi bằng tay căng** (review Reload b7 F30: "đưa súng ra xa quá khiến tay bị căng"). Khi tìm vị trí
  prop, ràng buộc cả hai thứ cùng lúc: số đỉnh xuyên ≈ 0 và khuỷu ≥ ~50°. Muốn tạo khe hở thì mở khuỷu ra ngoài (pole) và xoay
  thân; khi cầm vật tròn đi ngang qua cánh tay thì đổi điểm cầm (xách mép trên), đừng đẩy prop ra xa.
- **Vác kiếm to trên vai, chắn tay đâm bắp tay** (hero người que, chắn tay 44 cm, 2026-12-23): đổi thế tay không hết; lăn kiếm quanh chuôi cho chắn tay nằm gần ngang (lưỡi dẹt trên vai) thì hở 2 → 7,5 cm. Đo mọi đỉnh kiếm tới trục bắp tay, không chỉ tới đầu / thân.

## grip-drum
- **Cầm trống/băng đạn tròn: áp lòng tay vào cạnh, khuỷu ra ngoài** (review Reload b20 F11: "Chỉnh lại vị trí tay cầm vào băng
  đạn", "Để ý đẩy khuỷu tay ra"). Đỡ dưới đáy trống làm khuỷu kẹp sát sườn (lệch ra ngoài vai ~0 cm), và tay còn không với tới
  (lệch 7–19 cm). Hãy áp lòng tay vào mặt bên trống, ngay giữa, ngón ôm ra trước, đặt pole sang ngang (khuỷu ra ngoài vai ≥ ~10 cm,
  gập ~90°). Kiểm tra bằng số: khuỷu cách vai bao nhiêu theo phương ngang, và wrist_err = 0.

## flat-prop-orient
- **Prop đưa sát người phải xoay theo thân** (review Reload b21 F16: "Trống đạn bị chèn vào quần áo. hãy xoay trống đạn khi di
  chuyển"). Prop dẹt (trống, khiên) giữ hướng của súng khi mang ra hông sẽ cắm cạnh vào vạt áo. Hãy xoay cho mặt phẳng áp dọc thân
  (pháp tuyến theo trục hông trái–phải), rồi tìm vị trí (đẩy ra, lùi, góc xoay) cho số đỉnh nằm trong áo thấp nhất và di chuyển ít
  nhất. Đừng tin trục local theo ghi chú: đo pháp tuyến bằng PCA mesh. Áo khoác loe ở đùi, nên đo xuyên riêng các đỉnh của prop đó.
- Prop dẹt (dao) phải quay **mặt phẳng lưỡi** về camera ingame, không quay cạnh (game bắn ngang Attack v3). Góc lăn để lộ mặt lưỡi khác nhau
  giữa lúc cầm (P0 cần lăn 90°) và lúc bay (lăn 0) → kiểm bằng ảnh cận từng trạng thái, đừng suy từ trục rest.

## gun-aim
- **Súng ngắm phải thẳng hướng mục tiêu ở góc top** (review Shoot b2 F8: "súng cần hướng thẳng về phía trước"). Dù aim do code
  làm và góc side không thấy độ yaw, người duyệt vẫn xem góc top: đừng xoay súng để giải tầm với. Hãy giải tầm với bằng thân,
  xương scapula và vị trí súng.
- Tay ngắm phải **song song mặt đất** (game bắn ngang Attack v3: code aim lấy hướng này làm gốc).
- Đổi hướng người thì đặt lại prop theo hông mới và giải lại mọi key cầm prop (lính súng trống đạn Shoot b3).

## thrown-prop
- Prop bay chỉ LINEAR ở đoạn bay, mọi đoạn khác giữ bậc thang (nếu không dao bay ngược từ bia về tay). Chuyển tay ↔ thế giới là cắt cứng. Chỉ chép vị trí + xoay, không chép scale (xương 0,01 làm dao to 100 lần).
- Sau overlap phải **đặt lại điểm thả** theo bàn tay thật ở frame thả (ngực trễ làm tay dời ~12 cm).
- Bia demo: mặt bia cách tâm cán = độ dài lưỡi trừ phần mũi cắm vào. Rung khi cắm: xoay quanh điểm mũi +6/−4/+2/0°.
- Xuất cả 2 bản: `export.md#variants`.

## studio-props — Dao bay xem trước bằng vật thể phụ Studio (lính ném dao Shoot, 2026-10-29)
- `obj add <tên> --mesh <mesh dao> --bone <xương dao> --f 1` (phải đứng ở F1) → bản sao bám tay, dao gốc tự ẩn; `obj parent <tên> world <F thả>`
  rồi `obj key <tên> <F trúng> --at x,y,z --interp linear` (Z lên). Dao mới hiện lại: bản sao thứ hai, `--hide` F1, `--show` F cuối, interp step.
- Bia: `obj add target --box RỘNG,CAO,DÀY --at x,y,z_đáy` (hộp đặt theo đáy). Khung playblast cam game chỉ ôm nhân vật: bia ≤ 2 m, `--dist 2`.
- Đo mũi dao trước gốc xương (lính ném dao: dao 56 cm, mũi trước gốc 31 cm) để đặt độ cắm vào bia. Vật thể phụ lưu theo phiên bản: bản mới phải chép `work/store/<ns>/props/<clip>-<ver cũ>.json` sang tên mới.
- **Dao dài chĩa ngược lúc ném dễ xuyên mũ** (lính ném dao Shoot b7→b8): đặt tay ra NGOÀI đầu phía camera và nghiêng lưỡi ra ngoài; đo
  (đỉnh dao/găng trong hộp đầu và < 2 cm = chìm), yêu cầu hở ≥ 8 cm ở frame tay gần mặt.
- **Đạo cụ xuyên lòng bàn tay (bút team `accessory`, game công nhân Clean Output 2026-11-03):** nắm tay áp mũi/miệng thì bút (−10..+21 cm qua lòng tay) luôn chéo trước mặt ở góc front; vặn cổ tay 60–75° không cứu được mà làm cẳng tay lệch Idle1 50–76°. Cam game nhìn lưng → đưa user chọn ảnh tĩnh (A giữ / C hạ nắm tay xuống miệng / B mu cổ tay) thay vì sửa mò vòng 4. User chọn A (vặn ~38°). Tìm góc bút: lọc theo cổ tay ≤ 25° và vặn ≤ ngưỡng user rồi mới chọn khe hở.
- **Sổ quạt (team `pCube1` 33×37 cm, mép trên kẹp giữa tay):** dựng tay theo hướng sổ: sổ chĩa dọc cẳng tay, mặt sổ đứng, pháp tuyến ngang ⊥ cẳng tay → quét ngang là đẩy gió. Từ cam game sau lưng, cung quạt phải nằm lệch trái thân + ngang ngực, và tay phải VƯƠN XA thân (user: "tay cầm quạt cho với về trước nhiều hơn": cổ tay cách ngực 26 → 34 cm, khuỷu 96 → 65°).

## prop-rescale-keep-grip
- **Phóng to prop đã có anim mà không sửa anim** (nỏ map3 ×1,25, 2026-11-03, duyệt lượt 2): anim bake FK, prop con của một cổ tay, tay kia cầm chỗ khác → scale đều quanh một điểm làm tay kia lệch 8–11 cm. Cách đã duyệt: đo hai điểm cầm trong khung xương prop, giữ nguyên đoạn giữa hai tay (cả mặt cắt), chỉ giãn phần ngoài (z ngoài hai tay, x/y tăng dần trong 6 cm), phần to rõ (cánh, mũi) scale đều quanh gốc nối thân; dây/chi tiết nối hai phần: đỉnh bám xương động giữ, đỉnh đầu kia theo phần to.
- Mesh prop có thể được prefab khác dùng lại (mũi tên bay `Projectile Arrow` dùng mesh mũi tên trong rig, đặt lệch theo vị trí đỉnh): làm dày quanh trục để tâm không dời; nếu kéo dài thì báo dev đầu mũi tên bay đi trước thêm (Δ × scale prefab).
- "Mũi tên dày 30 %" chưa đủ: user muốn mũi tên **dài hẳn ra**, đầu nhọn nằm trọn trước mũi nỏ (+12 cm). Khi nỏ to lên, kiểm phần mũi tên nhô ra phía trước còn đọc được không.

## long-staff-mid-grip
Trượng dài cầm giữa cán (chibi trượng, game thủ thành, phân tích 2026-11-04, director 2 vòng). Trượng 215 cm, đầu 110 cm trước tay, đuôi 105 cm sau tay.
- **Đuôi dài như đầu**: mọi thế "chĩa trượng về trước" thì đuôi chạy ngược qua nách/sườn → đặt tay lệch ra ngoài thân (~35 cm) và chúc đuôi xuống-sau; trượng thẳng nên đuôi chúc 20° thì đầu ngóc 20° (ghi rõ độ cao điểm sinh projectile).
- **Dựng đứng chạm đất**: điểm cầm cao đúng bằng chiều dài đuôi (105 cm) ±1 cm; tay sát hông thì khuỷu gập > 110° → đưa điểm cầm ra trước-ngoài (cách vai ~40 cm).
- **Xoay quanh tay** (bán kính ~110 cm): tâm ≥ 130 cm mới không chạm đất; mặt phẳng xoay nên chứa hướng mục tiêu để dừng là chĩa luôn; tâm xoay chỉ 30–35 cm trước vai (xa hơn tay duỗi thẳng). Vạt áo không bay vào đĩa xoay.
- **Quay người cầm trượng ngang**: đặt trượng tiếp tuyến (vuông góc tay), không hướng tâm (đuôi xuyên người).
- **Prop rời tay (joint con của root)**: key theo người khi bay; trước frame nắm lại phải "hút về" trong tầm tay (vai → điểm cầm ≤ tầm với − 5 cm).
- Luôn tính tầm với vai → điểm cầm cho mọi key trong bản phân tích, trước khi gửi.
- **Đưa trượng một vòng trước thân** (hero chibi nữ, trượng 2,23 m, đầu trăng cách tay 1,18 m; blocking chốt 2026-12-24): quay đều = "chong chóng", không có trọng lượng. Đầu nặng rơi nhanh dần, qua đáy nhanh nhất, lên chậm lại (39 / 63 / 74 / 55 / 43 cm/F); hông lún 2F sau khi bắt và lúc qua đáy; thân ngả ngược phía đầu nặng. Trượng bay thì xoay nhanh nhất ngay sau khi thả rồi chỉ chậm dần.
- **Tay nắm cứng đi trọn vòng thì cẳng tay xoắn ~160°**: chỗ khó nhất nới ngón, cho cán trượt xoay trong lòng tay ~8F (khớp trượng tách khỏi cổ tay, mặt đầu trượng quay theo đường riêng). Spline chưa qua người duyệt.
- **Lấy đà quét ngang làm cẳng tay xoắn > 100°**: quét xuống phía TRƯỚC bên tay cầm, đuôi vòng ra sau hông, rồi vung lên qua đầu.

## axe-grip — Rìu / vũ khí cầm tay khi đặt pose bằng script (chibi rìu Walk_Atk, 2026-11-10, user trả v2: "2 tay rìu bị ngược, ném xuống cũng ngược, xoắn lỗi mesh", "cẳng và cổ tay đều bị xoáy quá đà")
- Đo trục vũ khí từ HÌNH (đầu rìu = phía rộng dọc cán, lưỡi lớn = phía có bề rộng dọc cán lớn nhất), ở **tư thế bind trong toạ độ thế giới**, cho TỪNG tay. Rig AdvancedSkeleton lật trục khớp bên trái: trục trong khung khớp của tay trái khác tay phải; trục bind-thế-giới thì đối xứng (Axe: đầu +Z cả hai, lưỡi R −X / L +X, đều quay ra ngoài). Dùng với phép xoay F·bind⁻¹, không trộn khung khớp.
- Không xoay cổ tay để "đúng hướng lưỡi": cầm vũ khí giữ như pose gốc (cán ⟂ cẳng tay, lưỡi theo cẳng tay). Khuỷu chỉ gập quanh bản lề cố định trong cẳng tay; cẳng tay + cổ tay KHÔNG vặn; động tác bổ/chém ở cổ tay = nghiêng về phía ngón út (trục ⟂ cẳng tay và cán), gập/ngửa nhỏ ±30°. Phần xoay cần thêm lấy ở vai (xoay ngoài ~90–110° khi giơ qua đầu là bình thường).
- Lưỡi đi trước theo chiều vung: lưỡi ≈ trục quay × hướng cán (lấy đà sau đầu: lưỡi hướng lên; lúc bổ: lưỡi hướng xuống).
- Kiểm trước khi gửi: độ xoắn từng khớp so với pose gốc (khuỷu 0°, cổ tay ≤ ~20°), khoảng hở vũ khí với đầu/thân/chân bỏ tay đang cầm (đuôi cán dài cũng phải tính), ảnh cận cánh tay. Hai tay phải ra lời giải đối xứng; lệch là dấu hiệu sai trục.
- Bản lề "bắp tay × cẳng tay" không ổn định khi tay gần thẳng (lúc bổ): dùng bản lề cố định trong khung cẳng tay.
- Góp ý user cùng clip (spline, 2026-11-10): đỉnh giơ vũ khí qua đầu = tay giơ cạnh đầu, nắm tay ở trên-sau đầu (KHÔNG vòng sâu ra sau gáy, KHÔNG dang rộng ra hai bên), cổ tay giữ thẳng như walk (không bẻ về phía đầu), hai tay đối xứng; cổ tay xoay đều cùng lúc tay đưa lên (không có pose cổ tay riêng ở key giữa). Hai tay bổ cùng lúc (không trễ tay trái ở đoạn bổ); trễ cổ tay tăng/giảm nhanh gây giật tốc độ. Cổ tay thẳng ⇒ hướng cán do cách xoay cánh tay quyết định: chọn độ xoay vai nhỏ nhất so với pose gốc rồi nhận hướng cán, đừng ép.

## grip-mitten
Tay chibi găng liền (một khối ngón 2 khớp + ngón cái 1 khớp) cầm cán mảnh. Người order 2026-12-24: "gắn tay vào với vũ khí sao cho cầm giống hơn"; sửa một lượt là được chốt.
- **Hỏng vì:** gậy đặt theo khớp vũ khí của hero cũ (điểm giữa bàn tay), chỉ gập ngón 42 / 48°: cán đâm xuyên qua khối ngón. Số đo cổ tay, khuỷu đều sạch nên không ai bắt, kể cả director. Phải **nhìn cận bàn tay ở 2 góc** (phía lòng, phía mu) ngay lúc chốt P0.
- **Đúng:** dời cán vào sâu trong lòng bàn tay (6 cm về phía cổ tay, 1,7 cm lên phía lòng), nghiêng cán 13° so với bàn tay, ngón gập 50 / 84°, ngón cái áp dọc cán. Tìm bằng cách chấm **độ che phủ quanh cán** (mặt ngoài bàn tay phải nằm ngoài cán ở mọi hướng), không chấm khoảng cách gần nhất: chấm khoảng cách ra tay chụm hờ bên cạnh cán.
- Đổi cách cầm là đổi tầm với: điểm chống xuống đất phải dời gần người 9–11 cm, giải lại mọi key. Làm đúng ngay ở P0 thì khỏi làm lại cả bộ blocking.

## back-pods — Hai vật đeo sau lưng (hộp phóng, cánh, bình)
- **Hai bên phải cân qua trục người khi nhìn từ camera game** (chibi đeo hai hộp phóng, 2026-12-25; người dùng: "hai vk này nên đối xứng nhau, nó đang làm mất cân bằng của cả nhân vật"). Ngực xoay 44° để ôm súng kéo hai hộp theo: hộp phải thấp hơn 34,5 cm trên màn hình. Chữa: đặt vị trí hộp theo trục người (tâm giữa ngực và đầu), bỏ phần xoay / nghiêng của dáng gốc, chỉ cho hộp nhận một phần rung của ngực (ngang 50 %, nghiêng 20 %); tay đỡ xoay bù, khớp cuối phải dời được. Còn lệch 0–2,7 cm. Đo bằng camera game, đừng nhìn góc trước.
- Vật nặng sau lưng cùng chiều với ngực, tới sau 5–10F; đi trước thân thì đọc ra vật kéo người.

## lowered-gun — Dáng hạ súng to, tay ngắn
- Người dùng chê "chưa pose nào ổn cả" với dáng: chân sát và thẳng, vai ngang, thân thẳng đứng, tay kia lơ lửng cạnh hông (2026-12-25). Trước khi gửi dáng đứng, soi đủ: hông lệch, vai nghiêng ngược hông, chân có một bên thả, tay chống hông **tì thật** (đo khoảng hở nắm tay với thân, dưới 5 mm), cổ tay thẳng theo cẳng tay.
- Hỏi người duyệt chọn dáng bằng ảnh tĩnh rồi mới làm chuyển động; làm trước chuyển động theo phương án tự đề xuất đã phải bỏ hai bản. Hai người duyệt khác ý thì dựng cả hai thành ảnh cạnh nhau, cùng góc.
