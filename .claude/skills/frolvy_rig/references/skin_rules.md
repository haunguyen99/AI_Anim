# Skin trong Frolvy: luật, số đã duyệt, cách đo

Số đo là của từng nhân vật; đổi model thì đo lại, giữ **luật**. boss giáp nặng = giáp nặng 2 m, thân một mảnh lớn. Hero = hero song đao, 1,9 m, nhiều mảnh rời.

## 1. Bind

- **Bind ở pose 0**: mọi control về 0, đổi frame qua lại (`set_frame(3); set_frame(0)`) rồi mới `bind_skin`. pet dơi 2026-11-12: "cánh dính vào mặt/tai" bốn lần, nguyên nhân là bind lúc một control đang có pose, không phải weight.
- **Sau bind luôn `A.bind_check(api, meshes)`** (mesh thật `mesh_data(o, True)` lệch 0 so với mesh gốc). chibi pháp sư 2026-11-13: mở lại file rồi bind ngay, ma trận bind của DEF là đơn vị, mỗi đỉnh lệch đúng bằng toạ độ joint (Root 70, Head 128 cm). Sửa: `api.rebuild_rig()` + `after_rebuild` rồi bind lại. Tự tính LBS từ `rest_matrix` **không** thấy lỗi này.
- Mesh méo ngay ở tư thế 0: `unbind_skin`, bind lại khi control = 0.
- Skin có thể bị hoàn tác (người dùng Ctrl+Z, đổi file): `A.save_weights` ngay sau khi ghi, lưu scene sau mỗi bước, nạp lại bằng `A.load_weights`. Sửa skin trong file anim xong thì nạp cùng weight vào file rig (id đỉnh giữ nguyên).
- Joint bị xoá khi Rebuild (vd `DEF_Pelvis_M`): skin vẫn trỏ tới nó. Lưu weight trước, map sang joint mới.
- SkinTokens (plugin AI skin): đã thử trên boss giáp nặng, dồn 100% vào một xương phụ, không dùng được.

## 2. Hai cách chia weight

**A. Thân một mảnh lớn (boss giáp nặng, duyệt từng vùng 2026-10-31):** `R.skin_pass(api, "Body", cfg, head_neck_keep=<đỉnh mũ + mặt nạ + cổ thật>, profile=True)`.
- Chép `R.BASTION_SKIN` thành cfg mới, sửa mốc chiều cao (joint, mép đai, gối, cổ giày, mũi giày) và bảng `rigid` (chỉ số shell → joint, xem `Mesh.shells`).
- Hàm chia lại thân và chân theo chiều cao → áp luật đai, nách, đầu–cổ, bên kia → làm cứng shell **cuối cùng**. Chạy lại không đổi gì thêm.
- Smooth / hammer xong chạy lại với `profile=False`: giữ phần smooth, áp lại luật cứng.
- Chia theo chiều cao phải bỏ qua shell cứng, nếu không giáp gối bị bẻ móp.

**B. Nhiều mảnh rời (Hero 2026-11-04):** bind rồi ghi lại mọi đỉnh theo luật từng mảnh: `A.write_skin` + `A.ramp`, `A.chain_w` (vải), `A.bone_w` (tay, chân, ngón: chủ = joint của xương gần nhất, 50% ở khớp).
- Mảnh cứng 100%: giáp cẳng tay → Elbow, đệm vai / dây bắp tay → Shoulder, băng tay → Wrist, khoá thắt lưng → Root.
- Thân Root → Spine1 → Chest theo chiều cao; quần Root → Hip → Knee; giày Knee → Ankle → Toes; mũ Head (mép phủ vai theo thân / Scapula); khăn, váy `chain_w` (váy hoà theo góc ở mép vạt).
- `A._jp` lấy vị trí khớp từ `rest_matrix` để không dính pose đang để. Rig thú chibi thì `rest_matrix` của đuôi, hàm, tai, chân phải lệch 0,1–0,9 m so với `world_matrix` lúc control = 0: **so hai ma trận trước**, lệch thì dùng `world_matrix` ở pose 0.

**Bind mặc định sai chỗ nào** (để biết phải dọn gì): Root 40% ở bụng và 89% sát Chest ở sườn (xoay thân xé ×25, chia lại còn ×1,9); Hip xuống ống chân, Knee xuống bàn chân, Ankle / Toes lên bắp chân; model ít poly thì Shoulder / Scapula lên tận đầu (hạ vai méo đầu 5,5 cm), Hip lên bụng và sang chân kia (nhấc đùi kéo bụng 9,8 cm).

## 3. Luật chung

- Mỗi đỉnh thuộc đoạn xương gần nhất **cùng bên**, chỉ ăn xương đó + cha + con kề.
- **Soát weight ở mọi mức > 0, không chỉ ≥ 5%** (chibi trượng 2026-11-04: "Joint ở chân đang ảnh hưởng đến skin bàn tay"): lọc ≥ 5% sót 8 đỉnh ngón cái ăn 1,3–4,4% mũi chân, nhấc chân kéo ngón cái 3,9 cm.
- **Mảnh rời lồng vào nhau** (bắp tay trong ống giáp, tay áo trong găng, ống quần trong giày): **chỉ đoạn nằm trong** theo 100% joint của mảnh ngoài, chuyển trong một vòng đỉnh ở miệng ống.
- Mảnh ghép liền một khối (tai nối cánh bằng mặt dài, pet dơi): weight không tách nổi. Cách đã duyệt: `extract_faces` tách thành mesh riêng, gốc pha dần sang joint cha.
- Dải chuyển phải phủ ≥ 2 vòng đỉnh. Dải hẹp (4–8 cm) dồn nếp gập vào một vòng, người dùng chê "không mượt".
- Mesh đối xứng: sửa một bên rồi chép theo cặp đỉnh. **Đỉnh đường giữa (x = 0) hay bị vòng chép bỏ qua**, luôn xử lý riêng.

## 4. Luật từng vùng

### Đầu, cổ
- Mũ + mặt nạ (kể cả tấm chắn mặt, góc dưới, mép sau) 100% Head; cổ thật Neck; **cổ áo 100% thân (Chest)**, không đỉnh nào ăn Head / Neck, kể cả khi mũ hàn liền cổ áo (chấp nhận dải nối giãn).
- Đừng hammer / smooth cổ áo với Neck để bớt giãn: boss giáp nặng ngửa cổ mạnh là mảng ngực bị kéo theo, người dùng bắt bỏ.
- Kiểm: chọn các đỉnh có Head rồi chụp. Thành trong cổ áo sát mũ (boss giáp nặng |x| 0,09–0,12) lọt bộ lọc bán kính: đưa ảnh cho người dùng chọn tiếp. Xoay Neck / Head: không đỉnh nào ngoài vùng Head dời.
- Cổ chia **theo bán kính tới trục cổ** (Hero): cột cổ r ≤ 11,5 cm Chest → Neck → Head theo chiều cao; cổ áo r ≥ 13 cm 100% Chest. Co ×0,14 → ×0,47.
- Phần dưới chỗ cổ hẹp nhất của mesh đầu theo Chest (chibi pháp sư: "phần dưới cổ của mesh body cần được skin vào với chest").
- Chibi đầu to: **trên chỗ cổ hẹp nhất, mọi đỉnh là đầu**, kể cả vành mũ rộng hơn vai. Lọc theo |x| đã cho vành mũ ăn Shoulder (×4,4).

### Thân, đai
- Chuyển mượt theo chiều cao. boss giáp nặng: Root→Spine1 dồn trong đai trên 1,115–1,20; Spine1 1,14–1,26; Spine1→Chest 1,26–1,40.
- **Đai phụ thuộc khớp Spine1 ở đâu:**
  - Spine1 **trên** đai (boss giáp nặng): đai dưới gần như Root; Spine1 15% ở mép trên, giảm về 0 ở 1,0 m (người dùng hai lần chê Spine1 làm đai "ăn vào trong").
  - Spine1 **giữa** đai (Hero: "skin phần đai khi xoay spine1 cứng quá"): đai Root → Spine1 15% → 75% từ mép dưới lên mép trên, khoá theo weight đai tại tâm khoá, thân nối từ mép dưới đai. Đai dời 3 mm → 4,1 cm, giãn ×1,57 → ×1,36.

### Vai, bả vai, nách, ống tay
- **Mesh nằm trên xương Scapula theo Scapula 100%** (Hero, người dùng nhắc lần hai: "hãy cho mesh nằm trên phần scapula đi theo scapula luôn"). Lõi |x| 0,11 → khớp vai, y 1,22–1,37. Dải chuyển ngắn: cột sống |x| 0,06–0,11, nách y 1,12–1,22, đầu 1,37–1,40. Áp cho cả giáp ngực, mép mũ trùm phủ vai, đầu khăn vắt vai. Xoay 20°: lõi dời 3,3–4,9 cm, vùng khác 0. Nách co ×0,14 khi xoay xuống 20° là bình thường.
- **Ống tay trên (kể cả vòng sát nách) chỉ bám Shoulder**, + Elbow gần khuỷu, không Chest / Spine1 / Neck / Scapula (chibi súng trường 2026-11-13: "các vertex phần tay sẽ không bị ảnh hưởng bởi các joint thân").
- Ngực cạnh nách (`R.skin_armpit`, boss giáp nặng): Shoulder không ăn tấm ngực phía trong khớp vai (trần 0→50% từ 29→36 cm tính từ tâm), Scapula mặt trước ngực trần 35%, về 0 phía xương ức. Giáp ngực khi hạ tay ×3,1 → ×1,1.
- Smooth vai: hammer 0,5 × 3 vùng Scapula / Shoulder / Chest, bỏ giáp vai, chép trái → phải, rồi áp luật nách.
- Tay chỉ xét theo độ cao khi **gần thân**; xa thân không giới hạn (ngón cái thõng, tay áo rộng rủ dưới cổ tay phải theo tay, nếu không giãn ×7).

### Khuỷu, cổ tay, bàn tay
- **Khuỷu hở khi gập** (Hero 57°): bắp tay lồng trong ống giáp cẳng tay, đầu bắp tay chỉ có Elbow 35–50% nên trượt ra 4,1 cm. Phần trong ống = 100% Elbow, trước miệng ống Elbow ≤ 50% trong một vòng đỉnh. Kéo dải dài (0,38–0,515) thì cả bắp tay móp: "chỉ gắn cứng phần mesh ở đầu thôi, giờ xoay lại bị móp tay".
- **Khuỷu ít vòng lưới: cả vòng cùng một weight** (hero chibi nữ 2026-12-24): chép skin từ hero cùng thân làm hai đỉnh cạnh nhau trong một vòng lệch 0,94 / 0,41, gập 90° rách khe tối. Hai vòng quanh khớp: Shoulder / Elbow 0,70 / 0,30 và 0,30 / 0,70; vòng cổ tay áo bỏ hết Shoulder. Viền nổi quanh khuỷu là một vòng riêng (0,60 / 0,40), nếu không chồi gai.
- Cổ tay có giáp (chibi rìu: "phần giáp gần cổ tay chưa được skin theo"): giáp và phần tay bên trong dùng **cùng một luật** Elbow → Wrist, |x| 0,70 → 0,82. Dải ngắn 0,80 → 0,88 thì bóp ×0,08.
- Bàn tay: đỉnh ăn joint xa hơn joint gần nhất > 1,5 cm (không phải cha / con) là sai → hammer, phần còn lại gỡ về joint gần nhất.
- Ngón cái liền găng: chỉ đỉnh ngón cái thật (đo vùng, tính từ cổ tay ra) theo xương ngón cái, không theo "xương gần nhất" (×4,8 → ×3,4).

### Hông, háng, mông
- **Không trộn weight chân bên kia để chữa giãn** (chibi trượng: "Check skin hai bên đùi, đang ảnh hưởng lẫn nhau"). Đỉnh lệch khỏi đường giữa chỉ ăn chân cùng bên; đường giữa + mặt trong đùi sát háng chuyển một phần sang `Root_M`, giảm dần. Nhấc một chân: đùi kia dời ≈ 0.
- Đỉnh đường giữa đáy quần: chia đôi Hip_L / Hip_R + Root. Hero Root 70% (×3,8 → ×2,6); chibi kunai Root 50% + 25% + 25%.
- chibi kunai: đỉnh sát giữa (|x| 1–2 cm) trần Hip 0,45, dư sang Root. Gãy 72→59° (nhấc), 61→43° (khép), 80→66° (xoạc).
- **Mông vỡ khi nhấc / dạng chân** (chibi kunai: "paint vỡ cái đít rồi"): mặt sau cần dải Root→Hip rộng hơn mặt trước, hoà theo z (trước −7/+20 cm, mông −5/+40 cm quanh Hip). Giãn diện tích ×2,73 → ×1,75.
- Chibi quần liền (chibi rìu): |x| < 8 cm dưới khớp hông = Root 50% + hai Hip chia mượt qua giữa; gấu ngang gối chuyển Hip→Knee trong 8 cm.

### Đùi, gối, cổ chân
- **Chia theo xương như tay, bám vị trí khớp, không theo dải chiều cao tự đặt** (Hero: "sao skin tay không bị móp khi xoay, phần chân lại bị móp? nhiều vertex ở chân bị ảnh hưởng sai joint"). Dải tự đặt làm 74/545 đỉnh sai joint. Sửa: `A.bone_w` cho quần + giày (blend 0,15); Root chỉ cho chậu **trên** khớp hông (−0,10 → +0,12 quanh khớp, bớt 70% ở hông ngoài); đo chỗ quần tách hai ống, đùi trong dưới đó chỉ theo Hip. Kiểm bằng số đỉnh có joint chính khác xương gần nhất.
- Model một mảnh dùng `skin_legs` (boss giáp nặng, đã duyệt): Hip trên gối +5 cm, Hip→Knee ±4 cm quanh gối, Knee cả ống, Knee→Ankle 3–9 cm trên cổ chân, Toes trước khớp ngón.
- **Sau gối gọn, trước gối rộng** (Hero, kéo IK chân lên 17 cm và ra trước 28 cm: "phần chân bị móp khi di chuyển IKAnkle_L"): sau gối 0,41–0,48, trước 0,35–0,53. Sau gối ×0,38 → ×0,74.
- Dải chọn bằng lưới độ gãy + độ dày (pháp sư chibi, mốc cm quanh khớp dọc chi): gối −24/+12, khuỷu ngoài −19/+12, trong −14/+9, cổ tay và cổ chân −14/+9. chibi kunai: dải cũ (gãy 50° / 48° ở 90°) đã tốt hơn mọi dải thử.
- Khớp gãy gắt: kiểm **vị trí joint** trước (`joints.md`).

### Quần, váy, ủng, giáp hông, vải
- **Quần khác váy** (chibi pháp sư, ảnh hở giữa quần và ủng): cắt dọc x để biết là hai ống hay một ống. Quần: mỗi ống theo chân của nó, Hip → Knee dài 13 cm (dải ~3 cm giãn ×2 trước gối), gấu trong ống ủng = Knee 100% như ủng, đáy quần chia Root + hai đùi, cạp vào Root. Kiểm khoảng tâm gấu ↔ miệng ủng khi nhấc chân (giữ 1,2 cm như lúc đứng).
- Khố / váy ngắn không có xương riêng: phần trên theo thân, phần dưới Root_M + Hip tăng dần tới 55 %, chia trái / phải mượt quanh trục. Chép skin từ khố cũ làm xoắn tua (zombie).
- Váy một ống: trên theo Root, dưới chia hai đùi mượt qua giữa, chút gối ở gấu.
- Váy trước đùi lõm khi bước: quần (100% Hip) chọc qua váy (Hip 42%). Váy nằm trước đùi theo đùi tới 95%, mép trên quần trước đùi thêm 25% Root, **lớp lót lấy weight của điểm gần nhất trên mặt váy** (nội suy tam giác; lấy 3 đỉnh gần nhất vẫn hở 0,2 cm).
- Tay áo rộng qua cổ tay: chủ yếu theo joint cẳng tay (30% Wrist), nếu không bóp ×0,18.
- **Mảnh phụ nhỏ (khóa đai, đai chéo) lấy weight của điểm gần nhất**: chỉ lấy từ mảnh thân, loại giáp vai và cổ áo khỏi nguồn; khóa gán cứng cả khối theo ngực. Sai thì khóa kéo thành mũi nhọn ngay khi hạ tay (2026-12-24).
- Giáp vai cứng phủ quá vai: 75% Shoulder + 25% Scapula, 100% Shoulder thì hạ tay hở mép trong như cái cốc (2026-12-24).
- Khăn choàng vai: Shoulder (đoạn gần) + Scapula; không gì trên đỉnh vai theo tay.
- **Giáp hông theo pelvis** (100% HipPad, con của Root; hàng mép trên mảnh trên theo Root như bản lề), không ăn Hip. Bản "50% HipPad + 50% Hip" đã thử rồi bỏ. Giáp gối cứng theo Knee.

## 5. Đo và thử

- **Quét hết dải góc từng khớp, mọi trục, hai chiều; nhìn bằng wireframe**: skin tốt thì cạnh giãn đều, không dồn vào một hàng.
- Đo **chỉ phần nhìn thấy**, đếm số cạnh co < 0,6–0,7 / giãn > 1,4–1,6 với cạnh > 1,2 cm. Không nhìn một cạnh tệ nhất. Hero khuỷu: đếm cả cạnh bị che thì cách sai trông tốt hơn (37 so với 43), chỉ đếm phần thấy thì ra đúng (71 so với 12).
- Số đẹp mà mắt thấy móp thì số đo đo sai chỗ, **mắt và người dùng thắng**. chibi súng trường: độ giãn cạnh đẹp nhưng ống tay thót hình nêm. Xem ảnh camera cận ở frame người dùng chỉ. Phép chiếu z đo xuyên váy cũng đã bỏ sót lỗi.
- Gối / khuỷu: so theo **độ gãy** (góc nhị diện tăng, trung bình 8 cạnh lớn nhất ở 60° / 90°) và **độ dày** (khoảng cách nhỏ nhất tới joint lúc gập / lúc nghỉ), không theo tổng độ giãn cạnh (nó thích dồn gập vào cạnh dài).
- Đo **toàn bộ** đỉnh, kể cả đỉnh đứng yên sai. Nhấc / xoay từng chi, đỉnh vùng khác phải dời 0 (`mesh_data(obj, True)`).
- `R.pose_stretch` cho pose thật (rest = đưa control đó về 0). `R.edge_stretch` và `R.skin_report` lấy pose hiện tại làm gốc: chỉ dùng khi control = 0.
- **Bọc mọi phép thử trong `A.keep_pose(api, fn)`**: `fk_rest` đưa control về 0, đã xoá mất pose người dùng hai lần. Đọc lại pose trước khi báo.
- Skin của team (joint tên team): `skin_report` / `deform_test` không dùng được, tự quét theo cây `root`. Rig chạy IK handle không có switch: `set_ik_enabled(h, False)` + `set_frame`, xong bật lại.
- Thử nhiều phương án nhanh: xuất `mul34(M34(j), inv_rigid(rest))` của mọi DEF + `vertex_weights` ra JSON, tính LBS bằng numpy ngoài Frolvy, ghi `set_skin_weights` một lần. Kết quả cuối vẫn phải kiểm trên mesh thật.
- `A.smooth_pairs` để mịn khớp: chỉ san phần chia giữa hai joint của khớp; bỏ qua mảnh cứng, đường may đáy quần, sau gối. Hero: 2 lượt × 0,35 (3 lượt × 0,5 làm sau gối co ×0,29).

Giới hạn, không cố sửa: lưới quần chỉ 2 hàng đỉnh qua nếp bẹn vẫn gập khi nhấc đùi rất cao; đùi ≥ 60° hoặc cúi 40° bằng một khớp là giới hạn của LBS, anim nên chia góc cho Spine1 / Chest / Neck. Mesh một khối (thú chibi): luật theo vùng + làm mịn weight theo cạnh 5 vòng, dải thân rộng 0,24–0,42 / 0,36–0,56 (3 khớp cùng gập: cạnh xấu 87 → 49).
