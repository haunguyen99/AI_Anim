# user_blocking: quy trình B (người dùng key blocking) + sửa anim trên Frolvy

Dùng khi người dùng tự key blocking trên Frolvy, khi team đưa **FBX đã có blocking** của chính rig đó, hoặc khi sửa / thêm key trong Frolvy. **File blocking là chuẩn** về pose và
timing. Duyệt 2026-10-23 ("Khi người dùng cũng cấp blocking và AI thêm các pose chuyển tiếp rồi sau đó polish"); clip mẫu boss chùy (blocking của team), script ở
máy của user, không có trong git.

## bản-2026-10-31 — Bản 2026-10-31: AI rig trên Frolvy, người dùng key
User: "Ở quy trình B AI sẽ Rig trên phần mềm Frolvy để cho người dùng keypose. Khi đã key xong AI sẽ Export blocking sang Studio để làm tiếp".

| # | Bước | Ra gì | Cổng |
|---|---|---|---|
| F1 | **Rig trên Frolvy** theo skill `/frolvy_rig` hoặc `/frolvy_auto_rig`: khớp **trùng vị trí khớp xương team**, Build Rig, bind, thử gập. | `.fv` + `bone_map.json` (xương Frolvy → xương team) | **Duyệt rig** (Director trước) |
| F2 | **Người dùng key blocking.** AI mở sẵn scene (fps, khoảng frame, Tool Picker), nói control nào là gì, không động vào scene khi họ đang key. Hỏi có cần control cho prop không. | `<clip>_blocking.fv` | User báo **"key xong"** |
| F3 | **Xuất sang Studio:** lưu scene, đọc **thời gian các key**, xuất FBX, đổi tên xương theo `bone_map.json`, nạp thành version blocking (interp step, chỉ frame có key thật), so thế giới từng xương. | version `b_vN` | **Khớp file** |
| 2… | Tiếp bảng dưới từ bước 2, trong Studio. Team đưa sẵn FBX blocking thì bỏ F1–F2. | | |

- FBX cuối vẫn ghi đè đường cong trong FBX của team, pose chuyển bằng góc thế giới. `Tệp → Nhập FBX` của Studio chỉ đọc mesh / xương / skin; key nạp qua bộ đọc FBX (`tools/fbx/fbxanim.py`, `tools/poselab_model.py`).
- Từ 11/2026 nhiều clip (game công nhân, hero song đao, chibi pháp sư, chibi súng trường, Pet) làm trọn trong Frolvy, không sang Studio: vẫn giữ các cổng duyệt, dùng các mục Frolvy bên dưới.
- **Góp ý cho Frolvy:** gặp lỗi app thì ghi ngắn vào `work/frolvy_feedback.md` (Bug / cách thấy / đề nghị), hỏi người dùng rồi mới gửi qua Help → Send Feedback….

## các-bước — Các bước sau khi có blocking
| # | Bước | Ra gì | Cổng |
|---|---|---|---|
| 1 | **Nạp FBX**: đường cong kèm thời gian key, **RotationOrder của từng xương** (`review_process.md#pose-lab-3d`). | `b50_vN` (keys, step) | **Khớp file** ("Khớp rồi đấy") |
| 2 | **Phân tích nhân vật + đòn** từ blocking: tỉ lệ, prop, pha, tầng key 10/25/50 %, hông, xoắn, đầu, chân chạm đất (đo **mũi chân**), tay trên prop, cung prop, lỗi blocking. | `analysis.md` | **Duyệt phân tích** |
| 3 | **Sửa lỗi blocking**, giữ timing: prop xuyên sàn → xoay quanh tay cho chạm sàn 0 cm; chân trượt → dời key tiếp đất về chỗ cắm; IK giữ tay trên prop. | `b50_v(N+1)` | xem |
| 4 | **Pose chuyển tiếp** → `timing_spline.md#breakdowns`. | `b75_v1` | xem |
| 5 | **Trọng lượng** khi user chê nhẹ → `timing_spline.md#heavy-prop-weight`. | `b75_vN` | **Duyệt 75 %** ("Polish đi") |
| 6 | **Spline + polish, nướng từng frame**, QA → `timing_spline.md#polish-bake`; playblast → Review Lab. | `polish_vN` | **Duyệt polish** |
| 7 | **Xuất FBX** vào chính file của team → `export.md#team-fbx-curve-swap`. | FBX | — |

Vải và phụ kiện làm giữa bước 6 và 7, khi polish thân đã chốt; nhiều clip và đưa bản chốt lên SyncSketch: `docs/pipeline_v2.md` mục 2D.

Sau mỗi cổng: ghi kết quả + câu của user, cập nhật `clips.json` (note có chữ "chờ" khi đợi) và MAP. Thời gian máy (68F): dựng / sửa key < 1 phút; QA ~20 giây; playblast 3 góc ~3 phút; FBX < 30 giây.

**Luật rút ra:**
- Phép kiểm "so với chính bộ đọc của mình" không bắt được lỗi RotationOrder (b50_v1 bị trả: "nhiều pose lỗi, sai so với file blocking"): kiểm bằng thứ độc lập, vd tay trong không gian prop phải mượt qua các key.
- **Đo tiếp đất bằng mũi chân, không bằng cổ chân.** File đã ghim mũi chân, cổ chân chỉ xoay quanh nó; khoá theo cổ chân làm gối gập thêm 32–60°.
- Prop nằm yên qua hai key phải cùng pose thế giới (user: "lỗi ở f21").
- Không ghi đè key user, mỗi vòng một version → `review_process.md#keep-user-keys`.

## sửa-anim-trên-frolvy — Sửa anim trên Frolvy: layer hay Base
Mở đầu bằng `tools/frolvy/frolvy_port.py scene` (file đang mở, `*` = chưa lưu, layer, key). Người dùng có thể mở lại / dọn file giữa hai lượt: đọc lại key hiện có, không dùng số cũ.

| Dự án | Cách sửa |
|---|---|
| **hero song đao** (user 2026-11-10: "không được tạo thêm anim layer trong quá trình sửa file") | Sửa trên **Base**, thêm key ở frame MỚI, không đổi key có sẵn; kể cả khi brief phiên con ghi "layer additive" |
| Dự án khác | Quyết định 2026-11-04 ("sử dụng layer khi được yêu cầu chỉnh sửa") = mỗi vòng một layer; từ sau 2026-11-10 **hỏi một câu** trước khi tạo layer nếu chưa biết |

Khi dùng layer: bộ hàm `.claude/skills/frolvy_rig/scripts/frolvy_layers.py` (đọc docstring đầu file).
1. Mỗi vòng sửa một layer additive `FL.start_fix(api, "fix_r<N>_<nội dung>")`, weight 1; vòng sau layer mới.
2. Key bằng `FL.key` (giá trị tổng muốn thấy) hoặc `FL.offset`, luôn kèm `hold=(a, b)`; thiếu `hold` thì một key làm lệch **cả clip**.
3. Lưu bản mới `<clip>_r<N>.fv`, báo tên layer để user mute / solo so sánh.
4. Sửa tay cầm prop thì giải lại IK tay và đo độ trượt (lính súng trống đạn: layer kéo tay lệch 34 cm).
5. Xuất: trên bản SAO, `FL.bake_for_export(api, đầu, cuối)` rồi mới chạy đường xuất.
- **Bẫy layer cộng:** `get_attr` trả Base + layer nhưng ở bản Frolvy cũ (đo 0.9.36; đã sửa sau 0.9.79) `set_attr` / `set_key` ghi TỔNG vào layer (cộng đôi mỗi lần key); `flatten_layers`, `bake_keys`, `merge_layer_down`, `export_scene` cũng cộng đôi.
  `api.move_key(path, f, f, value)` mới là giá trị riêng của layer. Góc xoay lớn không cộng theo kênh (rz ~60° lệch 5–8°; `api.rotate` nhiều lần không tới đích): key ĐỦ kênh của node ở mọi frame đoạn sửa, đọc lại rồi hiệu chỉnh lặp tới < 0,3°, so layer tắt / bật.
- `delete_layer` trên layer đã có key có thể làm Frolvy sập, mất phần user chưa lưu: đừng gọi khi user đang mở phiên. Muốn bỏ layer thì mute, hoặc dựng lại trong scene mới.
- **Lệch nhịp hai tay cho idle loop** (hero song đao Idle, duyệt 2026-11-05, trên layer): tay trái = phần DAO ĐỘNG translate của tay phải (tx đổi dấu) trễ 3–5 frame quanh pose gốc của tay trái; biên độ giữ hoặc tăng 10–20 % (×3 bị chê "quá nhiều").
  Hàm `FL.lag_mirror_translate`. Tay giống nhau cùng nhịp / vung ngược nhịp: skill `/mirror_arm`, `/mirror_arm_run_walk`.

## frolvy-bẫy-key — Bẫy key, tangent, Euler
- `set_key` ở frame MỚI trên curve đã có lưu **giá trị nội suy**, không phải giá trị vừa đặt: lượt 1 `set_key` tạo key, lượt 2 `set_attr` rồi `set_key` lại, hoặc `move_key(path, f, f, giá trị)` (chắc nhất). `set_attr` nhận số nguyên thì
  bỏ qua âm thầm → luôn `float()`. `set_key()` key cả node (sinh kênh thừa, xoá đi).
- `set_attr` không tự key; đổi frame là mất. Auto-key của user có thể đang BẬT: thử nghiệm xong phải quét key lạ.
- Dựng pose bằng `set_attr` mà kênh còn key thì key cũ đè lên khi `set_frame`: xoá key cũ của đoạn trước.
- **`get_attr` trả góc bọc ±180**; ghi lại vào kênh gần ±180 làm key lệch 360° so key kề → tay xoay một vòng. Luôn ghi cùng vòng với key kề, rồi quét bước nhảy > 180.
- Thêm / dời key làm auto tangent của key bên cạnh tính lại → đoạn sau lệch 1–2,5°. Đo vài frame trước / sau rồi trả lại bằng `set_key_tangent(p, f, 0, s, True)`, tìm s tuyến tính (đo ở s = 0 và s = 10). Kênh vắt qua ±180 thì fit trên giá trị unwrap.
- Chuỗi key dựng từ frame nhỏ lên: `move_key` lại cùng giá trị (hai lượt) để auto tangent sạch; chỉ chạm key đã sửa, KHÔNG chạm key có tangent tay của user. Không `euler_filter` sau khi thêm key (lật rz cổ tay 180°).
- Thêm nhiều key liền nhau: đọc giá trị nền từ snapshot trước khi sửa, không đọc curve đã bị key kề kéo đi.
- `frame_range()` là playback range của user, đừng ghi đè (trừ khi kéo dài clip); `set_frame` bị kẹp trong nó. Key stepped hiện giá trị key trước ngay tại frame key. `api.ls('*')` trả rỗng; `list_attrs` không gồm tx..rz.
- `world_matrix` = 16 số theo cột; Euler của control = Rz·Ry·Rx. Rig có thể có namespace.
- Xoá node rồi dựng lại rig để lại bản ma (3 bộ `DEF_Root_M`): dựng một lần; lỡ thì `tools/fbx/fbx_ascii_keep.py` giữ bản cuối của mỗi `--root` trùng tên.

## thêm-breakdown-frolvy — Thêm in-between, giữ nhịp, overshoot
hero song đao Attack_02 (2026-11-11), lệnh một bước `tools/frolvy/frolvy_inbetween.py` (`set_timing(...)`, `run(api)`, `run(api, dry=True)`):
- Không đổi key chính; giá trị frame giữa = đường cong hiện có + lệch nhỏ. **Key hông (Root_M) trước**, rồi chuỗi thân, khuỷu, cổ tay. Hông dẫn 0,3F; Spine1 / Chest / Neck trễ 0,25 / 0,35 / 0,45F; cổ tay trễ 0,2–0,35F, pole khuỷu dẫn 0,3F.
- **Thân đứng / cứng trong đoạn giữ trước đòn:** hông phải có chuyển động (hạ nhanh rồi chậm dần, quá đà nhẹ, −3 cm) thì thân mới có gì để kéo theo; Spine1 → Chest → Neck → vai → tay nhận bump sin nhỏ (1–2°) trễ dần 1/2/3/4F, về 0 đúng ở key chính.
- **Kéo dài anticipation bằng hold:** dời key đoạn sau, chép key đỉnh thành key hold; tay / chân stepped, riêng hông → vai có key "thở" 0,5–0,8° giữa đoạn.
- **Dời key:** `retime_keys` chỉ co giãn quanh pivot và làm tròn frame. Dời bằng `copy_keys` + `paste_keys(…, 'replace')` + `delete_key`, làm từ cuối về đầu.
- **Overshoot sau đòn:** hông lên nhanh (đỉnh ~3F sau) rồi đi tiếp MỘT chiều, phanh êm (5→2→0,6 cm/F); thân quá đà theo chiều đang xoay, đỉnh trễ dần từ hông tới cổ; trần: hông 3°, Spine 2,5°, Chest 4°, cổ 3°, vai 2° (user còn giảm 50 %). Tay: nền
  smoothstep + dao động dọc tắt dần, trái trễ phải 1–2F, xoay cổ tay chỉ ±3°.
- Không ép tangent vào key đón đòn về 0 (dừng rồi bật); chọn để gia tốc 2 frame trước đó ≈ 0.
- Kênh thân phẳng 13 frame rồi bật 11° trong 5F = dead stop: trải đều bằng smoothstep, trễ dần theo chuỗi, quá đà ~0,3°.

## cổ-tay-bị-xoắn — Cổ tay bị xoắn: dò và sửa
- **Dò:** góc giữa hai frame liền nhau từ `world_matrix` = acos((trace(R0ᵀR1)−1)/2). Thường ≤ 5–30°/F; 100–180°/F = xoay một vòng giữa hai key. Đi đường vòng: tổng góc từng frame lớn hơn hẳn góc thẳng giữa hai key (232° so 133°).
- **Sửa nhánh Euler:** thử (rx,ry,rz)+k·360 và (rx+180, 180−ry, rz+180), giữ cái cho ma trận thế giới không đổi (< 1°) và GẦN NHẤT giá trị thô của key trước; làm lần lượt theo thời gian. Gần gimbal (ry ≈ ±90) phải ghi lại cả ba kênh cùng một nhánh.
- **Sửa đường vòng:** slerp ma trận thế giới giữa hai key đầu / cuối rồi dò Euler cho key giữa.
- Đổi nhánh xong tangent tự tính có thể vọt: đặt in = out = (giá trị sau − trước) / khoảng frame, đo lại cả đoạn.
- Vai / khuỷu nhảy ~100°/F mà cổ tay mượt = pole khuỷu quét quanh trục vai–cổ tay; pole là key của user thì báo.
- Luật (user 2026-11-11): sau mỗi lượt sửa tự đo, ≥ ~90°/F thì tự sửa, không đợi báo.

## physics-vải — Physics vải / giáp theo thân
Làm vải mới: skill `/clothphysics` (kho vải đã duyệt + công cụ mô phỏng). Bài học từ hero song đao (2026-11-12/13):
- **Đo xuyên trên MESH, không đo bằng trục xương đùi** (user: "giáp phải vẫn ăn vào chân F18-42" sau khi báo đã kiểm): `api.mesh_data(body, posed=True)`; `vertex_weights` tra theo chỉ số trong `vertices`, không theo thứ tự j. Dáng nghỉ có thể đã chạm 2 cm → lấy F0 làm mốc.
- **Giáp là vật nặng** (user: "giáp phải giựt quá, nó là giáp nên cho rotate vừa phải"): đốt con trễ gain 0,5, lò xo 3,0 / 2,8 Hz ζ 0,7; đốt 2 ≤ 18°, đốt 3 ≤ 12°, < 7°/F; né ≤ ~8°/F. Chấp nhận chạm thêm 1–2 cm tại key user hơn là giật.
- Né đùi: dò lưới góc mỗi frame xấu → quy hoạch động chọn đường ít đổi nhất → làm mượt σ ≈ 1,6; lấy thẳng lời giải từng frame thì đổi hướng 10–20°/F. Đẩy lại từ bản GỐC, không đẩy chồng.
- Con trễ theo chuyển động hông / cha TRƯỚC khi né, phần né truyền thẳng xuống (nếu không vải dưới lại ăn đùi). Cha có key của user thì chỉ thêm key ở frame giữa, phần né về 0 tại key user; cha tự xuyên thì báo user.
- Khăn nhiều đốt: trễ thuần 2,5–4F mỗi đốt TRƯỚC lò xo (T 7–10F, ζ 0,4–0,55, gain 0,85→0,7). Trục rx của con có thể ngược dấu cha (user: "rotate X bị ngược"): xoay thử trước khi key, chiều mơ hồ thì hỏi 1 câu ("ngược cha" = ngược dấu trên graph).
- Loop: mô phỏng ≥ 3 chu kỳ, lấy chu kỳ cuối; làm mượt va chạm cũng quấn vòng. User sửa hông thì dựng lại vải từ hông mới, không vá key cũ.
- Kiểm `api.layers()` trước: một layer override chỉ có một control làm `set_attr` trên Base vô hiệu.

## chép-anim-frolvy — Chép anim giữa hai cửa sổ Frolvy
Hai cửa sổ là hai tiến trình: `copy_keys` → `paste_keys` giữa chúng trả False. Cách chạy được:
- `api.save_anim(tên, đầu, cuối, nodes)` / `api.apply_anim(tên, frame, 'merge', nodes)` (Pose Library dùng chung, giữ key thưa; cần cùng namespace), dùng 2026-11-30.
- Hoặc ghi giá trị ở frame key ra JSON rồi dựng lại theo frame tăng dần (`set_key` + `move_key` + spline), `euler_filter` một lần, chạm lại key cho auto tangent sạch. Kiểm mọi kênh mỗi frame + joint DEF (ngưỡng 1 mm); đầu kiếm lộ lệch cổ tay sớm nhất.
- File mới của hero song đao chưa có texture: `hero_textures.apply(api, force=True)`.

## dùng-anim-thư-viện — Dùng anim thư viện (Mixamo) làm bản nền
`tools/retarget/retarget.py` + `compare.py` (thử công nhân 2026-11-10: thân / tay / đầu trùng bản team, chân lệch TB ~12°).
- Cả hai T-pose thì KHÔNG nắn bind theo hướng xương (tạo lệch 4–14°). Hông dời theo tỉ lệ chiều cao hông. Chân phải IK: cổ chân bám nguồn × tỉ lệ dài chân, **độ cao tính từ sàn** (theo hông → lún 3 cm). Xem đốt sống nào của team nối đốt nào của nguồn.
- **Tải Mixamo:** dùng Chrome của user đã đăng nhập (khung trình duyệt của app không giữ đăng nhập Adobe); tìm qua API trong trang `/api/v1/products?type=Motion&query=…` (header Bearer token của trang + `X-Api-Key: mixamo2`), xuất `/api/v1/animations/export` (fbx7_2019, skin false, 30 fps), chờ `/characters/<id>/monitor`; bản "Without Skin" không có BindPose, lấy T-pose từ giá trị tĩnh của xương. Chrome có thể để file `.tmp` chờ "Giữ lại".
- **Chọn clip:** "With Axe" của Mixamo là thế CHIẾN ĐẤU, không dùng cho idle game. Dáng = Idle của team + chuyển động thư viện × hệ số RIÊNG từng xương theo biên độ clip team (một hệ số chung ra ~1/5 biên độ → Director: "đứng chết").
- **Tìm clip / video ref cho một động tác lạ** (skill nhảy rồi cắm đại kiếm, 2026-12-24): đưa 5 clip Mixamo "gần giống" (nhảy bổ rìu, quỳ chúc kiếm…) → người dùng: "ko có cái phù hợp cả". Cách làm: viết 3 mốc bắt buộc của động tác trước (lấy đà thế nào, vũ khí hướng nào lúc rơi, kết là bổ hay cắm), trải khung từng clip và chỉ đưa cái đủ cả 3 mốc; cái đúng một phần thì nói rõ thiếu mốc nào, không có thì nói không có. Pinterest: trang tìm kiếm cần người dùng tự đăng nhập; tên ghim không nói lên động tác, phải xem khung.
- Đọc code game xem prop nào hiện ở state đó trước khi đặt tay cầm prop (Logger idle tay không, rìu sau lưng); xương `accessory` dùng chung cho nhiều prop, cách cầm bút không dùng cho rìu.
- Thư viện chỉ là bản nền, đi tiếp như FBX blocking của team. Kiểm giấy phép trước khi đưa vào game (Mixamo: dùng trong game được, không phát tán file gốc).
- **Retarget anim có sẵn sang rig mình (rút từ 3 lần làm, 11/2026):** tìm chu kỳ lặp thật trước (clip 200F hoá ra lặp mỗi 48F). Bàn tay căn bằng HAI hướng (dọc tay + phía ngón cái); căn một hướng làm bàn tay xoắn ~85°. FBX nguồn không có BindPose thì giá trị tĩnh = pose frame 1. Vải không retarget, để tự rũ rồi mô phỏng.
- Thu tay về sau đòn bị chê "morph dần, giật": bỏ key từng frame, chỉ giữ vài key mốc cho spline tự chạy.
