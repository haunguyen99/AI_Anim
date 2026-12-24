# CORE - luật cho MỌI clip
Đọc mỗi task cùng `INDEX.md`. `→ file#mục` = chi tiết trong `details/`, chỉ mở khi task đụng tới.

## Chọn đường làm
- Có video ref → A; user / team có blocking → B (user_blocking.md); chỉ có lời → C (text_brief.md); có GDD → giai đoạn 0 trước (gdd_stage0.md)
- Viết mô tả từng pha / bộ phận (cả vải, tóc, phụ kiện), user duyệt trước khi dựng, kể cả không ref; bản tối giản đọc được ở cam game → review_process.md#no-ref-clips
- Ref video cắt đúng đoạn cần làm, ghi nguồn + mốc giờ (người dùng 2026-11-26) → review_process.md#ref-cut
- Intake hỏi: prop treo joint nào, cầm gì trong tay, camera game, loop, số frame → export.md#reparent-prop
- AI tự dựng pose (có ref hay không): phân tích chốt → ảnh pose chính vẽ từ model đã tắt phụ kiện → GIF mỗi anim → duyệt → mới dựng 3D → gdd_stage0.md#body-base
- Ảnh key pose: luôn gửi concept gốc, sinh theo chuỗi như flipbook 2D → gdd_stage0.md#concept-gốc, #đồng-nhất-chuỗi-ảnh

## Quyền của user trên anim
- Pose đã duyệt, key user tự đặt, anim đã "chốt": không đổi; chỉ thêm key ở frame mới, cần đổi thì hỏi; mỗi vòng sửa một version → review_process.md#keep-user-keys
- Frolvy: hero song đao sửa trên Base, KHÔNG tạo layer; dự án khác hỏi trước khi tạo layer → user_blocking.md#sửa-anim-trên-frolvy

## Dựng pose (thô → tinh)
- Chốt P0 bằng ảnh tĩnh ở cam game + top + phía tay prop TRƯỚC khi block; đổi sau đó = layer → review_process.md#p0-lock
- Thứ tự chân/hông → thân/đầu → prop → tay → bàn tay; mặc định dựng nhanh cả key rồi sửa, chờ duyệt từng cấp chỉ khi user yêu cầu → review_process.md#coarse-to-fine
- Cột sống không zigzag, mỗi đốt ≤ ~10°, nghiêng tăng dần hông→đầu → torso_head.md#spine-chain
- Đổ người, quay người đều bắt đầu từ hông, chia góc dọc chuỗi → torso_head.md#lean-from-hip, #turn-chain
- Sửa một phần: xoay quanh gốc chuỗi + bù ngược, đo phần còn lại không đổi → torso_head.md#partial-fix-hip
- Xoay theo trục local; đổi hướng người thì đo lại vai, đặt lại prop, giải lại tay → torso_head.md#world-axis-roll
- Xoắn thân đọc bằng camera nào thấy ngực/lưng; game side view mở ngực ~55°, đầu ~25° ra cam → torso_head.md#twist-reading, #open-to-camera
- Bàn chân không đứt khỏi ống chân; tiếp đất đo bằng mũi chân + đỉnh mesh thấp nhất → legs_feet.md#foot-detach, #floor
- Khớp không đứng một mình: mỗi key chạy `tools/joint_rules.py` (audit → apply) → qa_anatomy.md#joint-coupling
- Pole KHÔNG tự do: gốc theo ngực / bàn chân, hướng khuỷu / gối là spec của key → arms_hands.md#pole-spec

## Tay, bàn tay, prop
- Không ép hướng bàn tay bằng bẻ khớp: khuỷu bản lề, xoắn chia vai / cổ tay, dời gốc chuỗi trước → arms_hands.md#no-overbend
- Đo tầm với vai→điểm cầm trên rig thật cho mọi key, ngay từ bản phân tích → arms_hands.md#reach
- Chọn hướng lòng bàn tay trước; cổ tay lệch ≤ ~25° → arms_hands.md#palm-dir
- Quét lật 180° ở Shoulder/Elbow/Wrist mọi frame, không chỉ đo vị trí cổ tay → arms_hands.md#ik-flip
- Da vai ≥ 0,30; mốc căng da = pose tự nhiên của mesh → arms_hands.md#shoulder-compression
- Tay tự do khuỷu luôn gập > 40°, thấp hơn vai 12–20 cm → arms_hands.md#free-arm, #elbow-pole
- Tay di chuyển prop: FK giữa key; xem thêm góc phía tay đó → arms_hands.md#prop-hand-side-fk
- Prop dày: áp lòng bàn tay, cổ tay ngoài bề mặt → props_weapons.md#grip-big-shaft
- Prop xuyên thân = 0 ở mọi key, không đổi bằng tay căng (khuỷu ≥ ~50°) → props_weapons.md#prop-penetration
- Prop dẹt quay mặt về camera; súng thẳng mục tiêu ở góc top → props_weapons.md#flat-prop-orient, #gun-aim
- Đo prop bằng số (2 view), không tin IoU hay crop nhỏ → props_weapons.md#prop-measure
- Prop nặng: điều khiển đường đi đầu nặng; lấy sức, ì, lún sau va chạm → props_weapons.md#heavy-prop-lever, timing_spline.md#heavy-prop-weight

## Timing / spline
- Một đường cong chung + trễ theo chuỗi dẫn; overlap chỉ đổi thời điểm, = 0 ở frame then chốt → timing_spline.md#overlap
- Ease sine, pha về dài hơn, không key sát đáy → timing_spline.md#easing
- Đo cm/F tay / prop; ~70 cm cần ≥ 5F → timing_spline.md#spacing
- Spline tay IK: kiểm roll từng key, slerp đường ngắn → arms_hands.md#spline-ik-arms
- Vải / phụ kiện có xương đều phải có anim, làm sau cùng khi thân đã chốt: con lắc, trục ở điểm đính, đốt trễ dần → timing_spline.md#secondary-cloth
- Loop: F cuối = F1, phát f1..f(N-1), bắt đầu ở đáy; Frolvy idle/run/walk chạy `loop_seam.smooth(api)` sau mỗi lượt sửa → timing_spline.md#loop
- Clip game non-loop kết thúc bằng Idle đứng yên → timing_spline.md#end-on-idle

## Review & QA
- Mắt trước: REF | ANIM để riêng, có shading, từng view; gọi tên lỗi rồi mới đo → review_process.md#eye-vs-iou
- Tự đo trước khi gửi, báo số + tác dụng phụ → review_process.md#self-measure, qa_anatomy.md#pre-send-checklist
- Đòn đánh: vẽ line of action + đường mũi vũ khí ở 3 góc trước khi gửi key pose / blocking; soi lấy đà và lực trước lỗi kỹ thuật → attack.md#force-check
- Trước mỗi cổng duyệt gọi `animation-director`; lỗi mức A sửa trước khi gửi (≤ 2 vòng) → review_process.md#director
- Note khoanh ở hold = thêm key; note 1 frame trong hold = sửa cả đoạn → review_process.md#circled-notes
- Một hướng sửa hỏng 2 lần → 2–3 ảnh tĩnh cho user chọn hoặc mời user tự chỉnh → review_process.md#still-options

## Xuất
- Base (xương + mesh, T-pose) và file anim (chỉ xương + clip) tách riêng, mọi dự án → export.md#chung
- "oki rồi" ở bản polish = xuất; Pet và hero song đao chỉ xuất khi user bảo "chốt" / bảo xuất → review_process.md#approve-export
- Prop ném → xuất cả 2 biến thể → export.md#variants
