# Quy trình làm việc & review (mọi loại anim)
Các bước nhận note, sửa, đăng version: skill `/check_fb`.

## reviewer-prefs
Sở thích của người duyệt (animator lead):
- Góp ý bằng ngôn ngữ nguyên lý (overlap, slow-in, follow-through): áp dụng đúng nguyên lý, không chỉ chỉnh chỗ được khoanh.
- Thích chuyển động có trọng lượng và có "hồn": vật nặng trễ, vải bay, nhịp thở chậm.
- Muốn AI tự xem lại và đo ("bạn hãy tự view lại và đo..."): luôn kèm số đo.
- Thích ít key + đường cong tròn, tự đặt pose. Pose user đã chỉnh hoặc đã duyệt: không đổi, xem `#keep-user-keys`.

- **Góp ý của người order và của chủ dự án trái nhau** (2026-12-25): không tự gộp hai ý vào bản đã chốt. Chủ dự án muốn bay trôi nhiều hơn, người order đã chốt bản êm; chủ dự án nói làm theo ý người order. Lần sau: báo cho cả hai, chờ câu trả lời rồi mới dựng bản khác.

## keep-user-keys
- **Polish / breakdown / refine chỉ thêm** overlap, vải, spacing, key trung gian; không dời / đổi pose chính đã duyệt (chibi kunai Attack polish_v7, user 2026-10-30:
  "sao lại tự ý chỉnh sửa bản polish khác với blocking vậy"; mở rộng cho breakdown + refine 2026-12-03). Thấy pose cần đổi, kể cả khi Director chê: báo frame + bộ
  phận + đề xuất rồi chờ.
- **Key có sẵn của user là chỉ đọc** (user 2026-11-06: "các sửa đổi phải ưu tiên giữ frame gốc đã có sẵn"): ghi danh sách key + giá trị trước khi sửa, thêm chuyển động ở
  frame MỚI giữa các key, so lại sau mỗi vòng, lệch thì hoàn tác. Yêu cầu buộc phải đổi key đó thì nói ra và hỏi.
- **Anim đã "chốt"** (user 2026-12-07): phiên sau không tự sửa; được bảo sửa thì làm trên bản mới, không ghi đè bản chốt.
- Mỗi vòng góp ý = một version mới. Ghi thẳng vào version user đang mở làm mất key của họ (Attack 10 Blocking 2026-10-27, user: "ko cập nhật bản mới sao"). User
  đã tự sửa pose thì không chạy lại script dựng pose đè lên version đó: đọc key hiện có rồi dựng tiếp.

## director
- Subagent `animation-director` (user 2026-10-30: agent "định hướng và feedback anim trong quá trình sản xuất"): gọi trước mọi cổng duyệt anim, trong `/check_fb` (Review Lab và
  ghi chú vẽ Studio), mỗi bước Rig 2–5 của `/rig`, và mốc `key-pose` sau mỗi lần sinh ảnh key (`gdd_stage0.md#đồng-nhất-chuỗi-ảnh` phần 7). Gọi tay: `/director`.
- Kết luận Duyệt / Cần sửa / Chặn; lỗi mức A phải sửa trước khi gửi, tối đa 2 vòng rồi gửi người dùng kèm phần chưa duyệt. Ghi chú nhỏ đã đo rõ được bỏ qua director,
  phải ghi lý do.
- Đưa cho director: brief, ảnh, số đo, quyết định mới của user. KHÔNG đưa kết luận của mình (nó hay xác nhận lại).
- Nhật ký: `work/<dự án>/<clip>/director_log.md`; rig: `work/rig_lab/director/<id>.md`. Sau khi user duyệt / trả: `director_standards.md` mục "Cách học".

## naming-principles
- Mỗi feedback: câu gốc + tên nguyên lý bị vi phạm (`principles.md`), 1 dòng ở mục "Feedback" của file loại anim; có số đo thì thêm 1 dòng ở mục "Lỗi".
- Ghi ngắn, có số đo; sửa / bỏ bài sai hay lỗi thời tại chỗ, không để chồng chéo.

## self-measure
- **Tự đo trước khi gửi review**: chuỗi đỉnh từng bộ phận, tỉ lệ thời lượng / tốc độ hai pha, tốc độ tối đa, trượt chân, tay trôi trên cán, giới hạn khớp, nối loop.
- **Mỗi lần sửa soát tác dụng phụ:** làm chậm pha này có thể làm nhanh pha khác; báo tốc độ tối đa trước / sau.
- **Sau mỗi lượt sửa trong Frolvy** (user 2026-11-11): đo góc xoay thế giới giữa hai frame liền nhau của mọi control đã đụng; ≥ ~90°/F là xoắn, tự sửa luôn, không đợi user báo
  → `user_blocking.md#cổ-tay-bị-xoắn`.

## eye-vs-iou
- "Không pose nào giống ref" / "Tệ quá" (boss chùy Attack v2, 2026-10-19): ước hướng bằng mắt từ crop nhỏ sai 20–40°. Dựng từng pose với ảnh lớn 5 góc; không kết luận
  "khớp" từ ảnh chồng.
- **IoU silhouette không thấy thứ tự trước / sau và chi tiết** (view left bị chê khi IoU đã 0,69): so ảnh CÓ SHADING REF | ANIM để riêng, theo từng cấp (chân / hông → thân / đầu → prop
  → tay → bàn tay). Sửa đúng chi tiết có thể làm IoU giảm nhẹ mà vẫn đúng hơn.
- Ảnh chồng 2 màu (`tools/legacy_3d/eye_diff.py`: đỏ = ref có, xanh = anim thừa) chỉ để biết HƯỚNG sai khi tự kiểm. Muốn biết sai bao nhiêu: đo mép trước / sau theo từng độ cao ở mọi góc
  (P0 bị chê ở 2 góc nghiêng dù đầu / chân khớp: đuôi chùy thấp 17 cm, đầu thấp 6 cm).
- Ref có nhiều vật tròn chồng nhau (nắm đấm, gối): xác nhận bằng góc thứ 2/3 trước khi dùng số đo. View ngang giấu chiều sâu: xác nhận bằng top.
- Lỗi tự soi: đối chiếu bên trái / phải với bản phân tích [đo] trước khi sửa (đã ghi sai BÊN ở 2 key, và nhầm "chân co" trong khi ref co gối thật).

## coarse-to-fine
- Gốc: Attack f13 v1, "Frame này chưa được... chia các bộ phận ra làm từng phần, phần chính làm trước, sau đó đi dần đến các bộ phận con". Thứ tự: (1) hông + chân → (2) thân / cổ /
  đầu (hướng + độ cao đầu đo bằng số) → (3) prop → (4) hai tay → (5) bàn tay nhìn cận. Đo từng cấp bằng điểm mesh của bộ phận chiếu lên ref (`tools/legacy_3d/part_overlay.py`).
- **Cập nhật 2026-10-21:** "Làm cách này lâu quá... lên blocking nhanh toàn thân, sửa chi tiết sau". Mặc định dựng nguyên một key trong một lượt (vẫn theo thứ tự trên), render 1 lần,
  chỉnh 1–2 lượt. **Chờ duyệt mỗi cấp** chỉ khi người dùng yêu cầu.
- Blocking phải đọc được ở thumbnail cam game: các key khác nhau rõ bằng mắt; số trong bản phân tích là sàn, không phải trần (`shoot_reload.md#crossbow`, b1).

## per-view-pass
- "view lại và sửa từng view một. bắt đầu với view left": mỗi vòng một view, đo đường viền trên / dưới theo từng cột (mỗi 20–25 cm) ref so anim, sửa đúng vùng lệch.

## self-review-sheet
- "chưa được, tự view lại bằng mắt" (Attack v7): bảng REF | ANIM 4 view mỗi key, crop theo người, lộ lỗi KHỐI LỚN mà IoU không thấy (`torso_head.md#square-body`). Render nhanh ghép
  một ảnh: `tools/quick_sheet.py`.

## circled-notes
- Note chỉ khoanh, không chữ: vẽ nét lên frame để biết khoanh gì. Khoanh vào frame HOLD = ref đã đổi pose → thêm key ở đó. Khoanh prop / tay = vị trí prop và điểm nắm sai →
  `props_weapons.md#prop-measure`.
- Note 1 frame trong đoạn giữ dáng (f38 "Sai pose") = cả đoạn sai: sửa mọi key trong đoạn.
- Note có ảnh vẽ: xem ảnh trước khi sửa; `cam` cho biết góc nhìn. User chụp khung nghiêng: xác định camera ở bên nào trước khi gọi "tay phải / trái".

## still-options
- **Một hướng sửa hỏng 2 lần thì dừng** (game bắn ngang Idle v16–v18, user: "quá tệ, quay lại bản v4"): đưa 2–3 phương án ảnh tĩnh cạnh nhau cho user chọn (họ chọn được cả tỉ lệ: "50% của A"),
  giữ được bản đã duyệt để quay lại. Thử bằng ảnh tĩnh trước / sau rồi mới dựng cả clip.
- **Một bộ phận hỏng ≥ 2 vòng thì mời người duyệt tự chỉnh pose** trong Studio / Pose Lab (lính súng trống đạn tay trái Reload: solver ~20 bản, user tự chỉnh 4 vòng là duyệt, 2026-10-22).
- GD nói "giữ hướng X" / chỉ hướng xoay: hỏi lại phạm vi (bộ phận nào, cả clip hay một pha) bằng 1 câu + ảnh A/B; nói hướng theo NHÂN VẬT và đo dấu bằng số trước khi báo.

## no-ref-clips
- Viết bản mô tả trước ([concept] / [đối thủ] / [quyết định] / [thiết kế]) → duyệt → blocking. Quy trình đủ: `text_brief.md`.
- Thiết kế theo silhouette của camera game, không theo giải phẫu / hành động thật (game bắn ngang Attack: follow-through chui ra sau thân ở góc right → vung xuống trước thân).
- "concept như này mà" (game bắn ngang Idle v1): đặt concept cạnh render CÙNG góc camera ingame, gọi tên từng sai lệch trước khi chỉnh.
- game bắn ngang Attack mất ~17 vòng, phần lớn ở pose Idle / tấn đứng (F1) và nhịp recover: chốt pose Idle + nhịp tổng bằng ảnh tĩnh và timing chart sớm.
- Ref điện ảnh cho game: đề xuất bản tối giản đọc được ở cam game trước khi chép động tác; ít đổi tư thế = ít lỗi xuyên (`shoot_reload.md#reload-minimal`).

## ref-cut
- **Cắt ref thành đoạn cụ thể** (người dùng 2026-11-26: "lưu ý cắt thành video đoạn cụ thể, không đưa video có thông tin thừa"): cắt bằng ffmpeg đúng pha cần làm (link thì tải bằng yt-dlp), bỏ
  intro / chữ / cảnh khác; ghi link gốc + mốc giờ + lý do chọn; ref phải hợp concept nhân vật.
- Ref là anim game có trên modelviewer.lol: xuất .glb (hỏi trước khi tải) rồi đọc số khớp, chắc hơn đoán từ video (`other_types.md#skill`).

## approve-export
- "oki rồi" / "Duyệt" trên bản polish mới nhất = sang bước xuất FBX (`export.md`). Đây là mặc định.
- **Pet game thủ thành và hero song đao: chỉ xuất khi user bảo "chốt" / bảo xuất** (user 2026-11-13; user 2026-12-07 "chưa xuất vội"). Vòng sửa chỉ lưu .fv.
- hero song đao: playblast cũng chỉ khi có lệnh (user 2026-11-05).

## p0-lock
**Chốt P0 ở góc camera game trước khi blocking** (lính súng trống đạn: P0 đổi 6 lần SAU khi đã block, mỗi lần dựng lại cả 2 clip). Nguyên lý: Staging.
- Duyệt P0 bằng ảnh tĩnh ở camera ingame + top + phía tay cầm prop, kiểm cùng lúc: hướng ngực / đầu so camera (`torso_head.md#open-to-camera`), prop ngắm thẳng ở top, vai cân, không vai lõm
  (`arms_hands.md#shoulder-compression`), hướng khuỷu / gối (`arms_hands.md#pole-spec`). Có demo của team thì so với nó ngay từ đầu.
- Chưa có chữ "duyệt P0" thì chưa block. Sau đó vẫn phải đổi P0 thì đổi bằng layer: P0 + delta, trọng số smoothstep 1 ở F1 → 0 ở key đầu của hành động → 1 lại ở đoạn cuối; layer góc local kéo tay khỏi
  prop (trượt 3–34 cm) nên phải IK lại tay theo điểm cầm F1.

## pose-lab-3d
Pose Lab (nguồn `work/pose_lab/`; Studio dùng chung engine qua `tools/studio/port_pose.py`). Mỗi anim một trang + một db; `split_pages.py` dựng trang từ POSES trong `work/pose_lab/index.html`.
- **Dữ liệu:** key ở db `keys` (`<clip>-<version>-F<f>` = pose{xương: [qx,qy,qz,qw,px,py,pz] three.js LOCAL}), thiết lập ở `anims/<clip>-<version>` {interp, lock, contacts}. `local.q` thứ tự
  [x,y,z,w]; `bones.dq` là [w,x,y,z]. Chưa có key thì lấy từ glb theo POSES `keys` / `seedFrom`.
- **Nội suy:** Hermite từng kênh, tiếp tuyến tự kẹp phẳng ở đỉnh (không vượt), quaternion đồng dấu. Bậc thang giữ NGUYÊN pose, tắt khoá chân và trộn prop (user: "Phần chân đang chưa để Step by
  Step"). `loop: true` = key frame cuối lưu ở F1.
- **Bám sàn:** dải tiếp đất (vẽ tay hoặc "Dò chạm đất" = chân trong 3 cm so với điểm thấp nhất) → cổ chân đi thẳng giữa các mốc, IK hai đốt. Nút "Chân lên sàn": đỉnh mesh thấp nhất của bàn chân = 0.
- **Phím:** Q chọn / W dời / E xoay; Alt + chuột xoay / kéo / zoom; F, A; `,` `.` key trước / sau; S key, Delete xoá, Shift-kéo hình thoi = dời key; Ctrl+C / V dán pose (Ctrl+Shift+V dán tới trước key sau).
- **Hiển thị khớp** (user "điểm khớp chồng lên nhau rối mắt"): que mảnh, mờ 50 %, chấm 3,5 px cỡ cố định; không ẩn khớp khác khi chọn.
- **Nạp FBX của team** không cần Blender: đọc đường cong kèm thời gian key (KeyAttrFlags 2 = stepped) và **RotationOrder từng xương** (0 XYZ, 1 XZY, 2 YZX, 3 YXZ, 4 ZXY, 5 ZYX; "XYZ" = Rz·Ry·Rx;
  Pre/PostRotation luôn XYZ), local = PreRotation · Euler + T. Kiểm bằng thứ độc lập với bộ đọc (tay trong không gian prop phải trượt mượt qua các key). glTF world có Armature 0,01: toạ độ trong prop đã là cm.
- **`tools/poselab_model.py`:** thời gian frame = f/`FPS` (mặc định 30). Clip 24 fps phải đặt `PM.FPS = 24` trước `PM.build`, nếu không Studio chiếu nhanh 1,25x và cuối clip đứng (2026-11-06). Đỉnh mesh tính bằng MÉT.
- **Khớp ref ngay trên trang** (nút "Khớp ref"): camera ortho hiệu chỉnh theo từng view, chân trước rồi thân. IoU một mình nhấc nhầm chân: phải thêm hàng thấp nhất của từng bàn chân, dải sàn 0–6 cm, đích mũi chân mỗi
  key; hạ gót = tham số ghép (cổ chân xuống + bàn chân xoay). Phạt dời hông ngang / xoay hông / dạng chân, nếu không người vặn về camera. Đo trong cm thế giới.
- **Xoay bàn chân quanh trục dài** (roll 18–24° ở mọi key, user: "chân trái ... đang lỗi"): đo so với bàn chân kia lật gương, không đo so P0. Kiểm chân bằng ĐỈNH MESH thấp nhất, không bằng khớp.
- **Tay ghim vào prop bị xoắn ở inbetween** (user: "áp dụng Euler Filter cho vai và cánh tay"): bắt đầu IK từ tay của pose đang giữ, không từ tay đang đu; rồi đồng dấu quaternion. Khuỷu xoắn gần rest, ≤ ~10°/F.
- Bẫy trang: tab ẩn thì timer chậm (fit 25 s/key thay vì 3 s); dữ liệu version cũ còn trong cảnh khi đổi nhanh gây "hai cây chùy"; thêm version vào `index.html` xong chạy `split_pages.py` và mở lại clip; nhiều tab
  Studio thì dùng `--cid`; đăng ~4 MB ảnh một lần bị lỗi, đăng từng ảnh.
- **Auto key của Studio bật: chỉ một tiến trình được ghi.** Trang đổi frame giữa chừng (người dùng bấm, lệnh trễ, hai script) thì pose vào sai frame, sinh key thừa (chibi kunai Attack 2026-10-30, user: "timing đang bị loạn"). Kiểm frame +
  version trước mỗi lần key; ghi xong đọc lại MỌI frame, lệch thì ghi lại. Chụp `snap` xong trả viewport `view 1 persp all az=30 el=15`.
- Sửa cần giữ lại phải làm trên trang có db (Studio / artifact); bản xem trước chỉ "Tải file điều chỉnh" ra .json.
- **AI tự xem lại** (2026-10-27): công tắc + "Số vòng" cạnh Gửi cho AI; ghi chú `kind: "ai"` phải **kiểm lại bằng số đo trước khi sửa** (AI nhìn ảnh có thể sai), hết vòng thì dừng chờ user.

## playblast-encode
- **Playblast từ trang** (nút 🎞 / `anim playblast`): tab Studio ẩn thì ghi theo thời gian thực (30 frame ra 915 frame). Sau mỗi playblast `ffprobe -count_frames` = số frame anim; Home tự lấy lại frame (`_retime_playblast`).
- Script chụp canvas riêng: tô kín canvas 2D mỗi frame (WebGL clear trong suốt, frame chồng lên nhau); chụp theo đợt ~17 frame; vật trợ giúp dựng lại sau mỗi `goto()` nên ẩn lại; khung lấy từ bao của clip (prop dài bị cắt).
  Trước MỖI ô đặt lại `setPixelRatio(1)`, `setSize`, tỉ lệ camera (trang tự đổi cỡ canvas làm hình bị cắt góc, Walk b10).
  Thử frame đầu, giữa, cuối trước khi quay cả clip và trước ffmpeg (từng quay 32 frame trống).
- **JPEG → WebM** (user "Không tải được video WebM"): JPEG là dải màu full, Chrome phát được nhưng tua báo `PIPELINE_ERROR_DECODE`. Luôn ép: `-vf "scale=out_range=tv:out_color_matrix=bt709,format=yuv420p" -colorspace bt709
  -color_primaries bt709 -color_trc bt709 -color_range tv`; `ffprobe` phải thấy `color_range=tv`.

- **Playblast trong Frolvy (chưa thống nhất, thử lại trước khi tin):** hero song đao trên Windows giấu control bằng isolate thì được; Pet trên Linux thì playblast bỏ qua isolate, phải `hide` curve / group và tay cầm IK vẫn hiện. Luôn xem một frame của MP4.

## home-app
**Home là cửa vào (2026-10-23, user: "người dùng sẽ bắt đầu làm việc từ đây").** Chạy trên máy (`tools/home/start.bat`, http://127.0.0.1:8780), một người dùng, dữ liệu trên máy đó.
- Dự án = game. Khoá `projects` trong `work/clips.json` gom nhân vật; clip thuộc dự án qua nhân vật.
- Home đọc bản mới nhất từ CLIPS (`work/review_page/index.html`) và POSES (`work/pose_lab/index.html`), hoạt động từ git log. Giữ sổ đúng: đổi giai đoạn bằng `clip_registry.py stage`, `note` có chữ "chờ" khi đợi góp ý
  (export = xong, "tạm dừng" = tạm dừng; user chọn tay thì ghi khoá `status`: working / waiting / done / paused).
- Đổi tên anim ghi khoá `title` (id, thư mục, trang Lab giữ nguyên); dự án: "Sửa dự án". Tên nhân vật chưa đổi được trên Home. Cổng: `HOME_PORT`, rồi `PORT`.
- "+ Animation mới" đã đăng ký clip và viết `work/<dự án>/<id>/brief.md`; user gõ `/new_clip <id>` thì đọc brief đó, đừng hỏi lại những gì đã có.
