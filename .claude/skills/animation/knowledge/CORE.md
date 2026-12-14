# CORE - luật cho MỌI clip
Đọc mỗi task cùng `INDEX.md`. `→ file#mục` = chi tiết trong `details/`, chỉ mở khi task đụng tới.

## Phân tích
- Quy trình B: AI auto-rig trên Frolvy (MCP `frolvy`, mở app trước) → user key blocking → AI xuất FBX sang Studio, khớp file, phân tích, breakdown, polish, FBX; team đưa sẵn FBX blocking thì vào thẳng bước khớp file → user_blocking.md. Sửa anim trên Frolvy = mỗi vòng một anim layer mới (`frolvy_layers.py`), không sửa Base → user_blocking.md#sửa-anim-trên-frolvy
- Chỉ có yêu cầu bằng lời → quy trình C: thiết kế + timing, pose 10%, blocking 50%, rồi như B → text_brief.md
- Có GDD → giai đoạn 0: danh sách anim, câu hỏi, phân tích có nguồn, ảnh key pose Codex trên render model thật → gdd_stage0.md
- Bộ ảnh key của một anim là một flipbook 2D: cùng camera, khung, cỡ, đường đất, chân trụ, tạo hình; sinh theo chuỗi (key chủ + key trước, chỉ đổi phần ghi), phát thử cả chuỗi trước khi gửi → gdd_stage0.md#đồng-nhất-chuỗi-ảnh
- Mọi lần tạo ảnh đều gửi concept gốc làm ref + đoạn prompt ORIGINAL CHARACTER CONCEPT; không có concept thì dừng, hỏi người dùng → gdd_stage0.md#concept-gốc-bắt-buộc
- Viết mô tả từng pha/bộ phận (cả vải/tóc/phụ kiện), user duyệt trước khi dựng, kể cả không ref → review_process.md#no-ref-clips
- Ref video phải **cắt thành đoạn cụ thể** (chỉ pha cần làm, bỏ intro / chữ / cảnh thừa), ghi nguồn + mốc giờ; không đưa cả video (người dùng 2026-11-26) → review_process.md#ref-cut
- Intake: hỏi prop treo vào joint nào khi xuất → export.md#reparent-prop
- Clip không ref / ref điện ảnh: thiết kế theo silhouette camera game, đề xuất bản tối giản → review_process.md#no-ref-clips

## Dựng pose (thô → tinh)
- Chốt P0 bằng ảnh tĩnh ở cam game + top + phía tay prop TRƯỚC khi block; đổi P0 sau đó = layer, không dựng lại → review_process.md#p0-lock
- Chân/hông → thân/đầu → prop → tay → bàn tay. Mặc định blocking nhanh toàn thân rồi sửa chi tiết; chờ duyệt từng cấp chỉ khi user yêu cầu (2026-10-21) → review_process.md#coarse-to-fine
- Cột sống không zigzag, mỗi đốt ≤ ~10°, nghiêng tăng dần hông→đầu → torso_head.md#spine-chain
- Sửa một phần: xoay quanh gốc chuỗi + bù ngược, đo phần còn lại không đổi → torso_head.md#partial-fix-hip
- Xoay theo trục local; đổi hướng người thì đo lại vai, đặt lại prop, giải lại tay → torso_head.md#world-axis-roll
- Xoắn thân đọc bằng camera nào thấy ngực/lưng; đo đỉnh đầu trước khi gập thân → torso_head.md#twist-reading
- Đổ người bắt đầu từ hông, không gù lưng → torso_head.md#lean-from-hip
- Game side view: mở ngực ~55°, đầu ~25° ra cam; prop vẫn ngắm mục tiêu → torso_head.md#open-to-camera
- Bàn chân không đứt khỏi ống chân; xem bộ phận thấp nhất trước khi nâng hông; bước chân đo bằng dải tiếp đất → legs_feet.md#foot-detach
- Pole gối theo hướng gối mong muốn; knee_dir sai khi kiễng; hông đo bằng đai lưng → legs_feet.md#knee-dir
- Khớp không đứng một mình: mỗi key chạy `tools/joint_rules.py` (audit → apply) — tay giơ/với thì bả vai theo, thân/cổ chia góc các đốt, cúi người hông góp phần, giới hạn khớp không tệ hơn P0 → qa_anatomy.md#joint-coupling
- Pole KHÔNG tự do: gốc theo ngực/bàn chân, hướng khuỷu/gối ghi trong spec key, `pole_audit.py` mọi key trước khi render → arms_hands.md#pole-spec

## Tay, bàn tay, prop
- Không ép hướng bàn tay bằng bẻ khớp: khuỷu bản lề, xoắn chia vai/cổ tay, dời gốc chuỗi trước → arms_hands.md#no-overbend
- Kiểm tầm với vai→điểm cầm ≤ dài tay trước khi đặt tay; thiếu thì dời scapula/vai → arms_hands.md#reach
- Chọn hướng lòng bàn tay trước; cổ tay lệch ≤ ~25° → arms_hands.md#palm-dir
- Da vai ≥ 0,30 (vai lõm/xoắn); dò pole quanh trục vai→tay; mốc căng da = pose tự nhiên của mesh → arms_hands.md#shoulder-compression
- Giải tay bằng `hand_on_limited` (legacy/blender/arm_limits.py + <clip>/joint_limits.json): góc giải phẫu đo từ vị trí khớp, xoay pole tới khi hợp lệ, cổ tay vượt thì nắn hướng bàn tay; pole theo bàn tay, gối theo bàn chân → arms_hands.md#joint-limits-in-solver
- Tay tự do khuỷu luôn gập > 40°; khuỷu thấp hơn vai 12–20 cm; cầm vật bên hông thì khuỷu ra ngoài → arms_hands.md#elbow-pole
- Cần tay trái = tay phải (run, walk, idle; người dùng 2026-11-26): copy **theo đường cong, cùng frame, không lệch nhịp** — tx đổi dấu, ty/tz giữ, rx giữ, ry/rz đổi dấu; cổ tay đi cùng quỹ đạo trong thế giới. Đọc switch FK/IK của tay nguồn trước (anim thật nằm ở IKWrist/PoleArm nếu đang IK, FK control chỉ là số cũ). Không lật theo mặt phẳng ngực (thân xoắn khi chạy làm tay kia lệch 20 cm). Lệnh: `tools/frolvy_plugins/mirror_limb` `mirror_arm(api,'L')`
- Tay di chuyển prop: FK giữa key; review + playblast thêm góc phía tay đó → arms_hands.md#prop-hand-side-fk
- Prop dày: áp lòng bàn tay lên mặt, cổ tay ngoài bán kính, không chìm trong cán → props_weapons.md#grip-big-shaft
- Prop xuyên thân = 0 ở mọi key, không đổi bằng tay căng (khuỷu ≥ ~50°) → props_weapons.md#prop-penetration
- Prop dẹt xoay theo thân / mặt về camera; súng thẳng mục tiêu ở góc top → props_weapons.md#flat-prop-orient
- Đo prop bằng số (2 view; độ cao ở view bên), không tin IoU hay crop nhỏ → props_weapons.md#prop-measure
- Prop nặng/dài: điều khiển đường đi đầu nặng; giảm vẩy theo world → props_weapons.md#heavy-prop-lever

## Timing / spline
- Một đường cong chung + trễ theo chuỗi dẫn; overlap chỉ đổi thời điểm → timing_spline.md#overlap
- Ease sine, pha về dài hơn, không key sát đáy → timing_spline.md#easing
- Spline tay IK: kiểm roll từng key, IK 2 đoạn giải tích, slerp đường ngắn → arms_hands.md#spline-ik-arms
- Đo spacing cm/F tay/prop; ~70 cm cần ≥ 5F → timing_spline.md#spacing
- User xem frame hiển thị: delay overlap = 0 ở frame then chốt → timing_spline.md#overlap
- Vải/phụ kiện: con lắc, trục ở điểm đính, biên độ rõ (~25°) → timing_spline.md#secondary-cloth
- Loop: F cuối = F1, phát f1..f(N-1), bắt đầu ở đáy; idle/run/walk trên Frolvy: sau MỖI lượt sửa chạy `loop_seam.smooth(api)` (đóng key cuối = key đầu từng layer + cùng tiếp tuyến chỗ nối); clip game non-loop kết thúc bằng Idle đứng yên → timing_spline.md#loop

## Sửa anim: giữ pose idle gốc (người dùng, 2026-12-14)
- Khi được yêu cầu chỉnh sửa anim, **không tự ý đổi pose idle gốc đã có trong file** (key / pose idle, thường F0 và F-cuối, và mọi key người dùng đã có). Pose đầu / cuối của clip luôn khớp idle gốc. Muốn đổi thì hỏi người dùng trước; sửa chỉ ở frame mới / layer mới, đúng yêu cầu → xem thêm memory `polish-keeps-blocking-poses`, `keep-existing-keys-when-editing`.

## Review & ghi chú
- Mắt trước: REF|ANIM có shading mọi view, gọi tên lỗi; IoU mù trước/sau → review_process.md#eye-vs-iou
- Tự đo trước khi gửi, báo số + tác dụng phụ → review_process.md#self-measure
- Trước mỗi cổng duyệt gọi subagent `animation-director`; còn lỗi mức A thì sửa trước khi gửi (≤ 2 vòng) → review_process.md#director
- Note khoanh: vẽ nét lên frame; khoanh ở hold = thêm key; note 1 frame trong hold = sửa cả đoạn → review_process.md#circled-notes
- Mỗi feedback: câu gốc + tên nguyên lý bị vi phạm → review_process.md#naming-principles
- Một hướng sửa hỏng 2 lần → 2–3 ảnh tĩnh cho user chọn hoặc mời chỉnh trong Pose Lab; giữ bản đã duyệt → review_process.md#still-options
- User muốn có trọng lượng, có hồn, luôn kèm số đo → review_process.md#reviewer-prefs

## Render / playblast / file
- Chụp màn hình trình duyệt chỉ khi user yêu cầu; kiểm trang bằng JS/read_page, báo bằng chữ. Render tự kiểm pose vẫn làm → CLAUDE.md (gốc)

## QA / anatomy
- Trước khi gửi: joint_limits = 0, anatomy_check mọi key, close-up 2 góc, strain ≤ P0, prop xuyên 0, scale 1 → qa_anatomy.md#pre-send-checklist
- Ngưỡng da so min(bind, P0); low-poly xem close-up → qa_anatomy.md#anatomy-check

## Xuất
- "oki rồi" trên version mới nhất = xuất `export_clip.py`; take = tên scene; importer lệch 1F là bình thường → export.md#export-clip
- Dev đã có model → anim-only; prop ném → xuất cả 2 biến thể → export.md#anim-only
