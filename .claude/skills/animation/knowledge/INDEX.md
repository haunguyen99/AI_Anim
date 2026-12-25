# INDEX - mục lục kiến thức chi tiết
Luôn đọc `CORE.md` + file này. Chỉ mở mục `details/<file>#<mục>` khi task đụng tới (Grep `^## <mục>` trong file đó; tiêu đề mục bắt đầu bằng đúng tên anchor).

## Cập nhật sau mỗi task (không đợi nhắc)
- Bài mới → thêm vào đúng mục trong `details/` (chủ đề nếu dùng cho mọi loại; file loại anim nếu riêng loại đó): câu gốc của user, ngày, số đo, nguyên tắc. Bài mới thay bài cũ thì sửa tại chỗ. **Một bài một nơi**, nơi khác chỉ trỏ tới.
- Không ghi nhật ký phiên / trạng thái clip vào `details/` (đã có `work/clips.json`, git), **không ghi tên dự án / nhân vật**: gọi theo loại ("boss cầm chùy nặng", "chibi cầm trượng"); không để bài phụ thuộc vào script trong `work/` (phần lớn không có trong git).
- `CORE.md` chỉ thêm khi luật áp dụng cho mọi clip; giữ < ~8 KB. Mục mới → thêm 1 dòng vào bảng dưới.
- Gọi tên nguyên lý bị vi phạm cho mỗi feedback (`principles.md`).

## Theo loại anim
| Loại | File | Mức kiến thức |
|---|---|---|
| Idle | `idle.md` | Đủ công thức đã duyệt: thở, 1 pose, lơ lửng, chibi thế thủ |
| Attack | `attack.md` | Đã duyệt: chùy nặng, ném dao, song đao, phép, đòn trong walk |
| Shoot / Reload | `shoot_reload.md` | Đã duyệt: nỏ, súng lục, súng trống đạn, súng dài, súng hoả mai |
| Walk / Run | `other_types.md#locomotion` | Có bài, chưa có clip mẫu duyệt trọn; tay: `/mirror_arm`, `/mirror_arm_run_walk` |
| Hit | `other_types.md#hit` | Đã duyệt |
| Death | `other_types.md#death`, `physics.md` | Có quy trình ragdoll, bản polish chưa được duyệt |
| Skill / Cast / Showcase | `other_types.md#skill` | Showcase đã duyệt; Cast còn ít bài |
| Thao tác máy / công nhân | `other_types.md#other` | Đã duyệt |
| Pet bay | `pet.md` | Đã duyệt |
| Jump, chuyển trạng thái | – | Chưa làm: dùng `other_types.md#template` |

## Quy trình
| Mục | Đọc khi … |
|---|---|
| `text_brief.md` | quy trình C, chỉ có yêu cầu bằng lời: `#các-bước` cổng duyệt; `#luật-thiết-kế`; `#bài-kỹ-thuật` dựng pose bằng script, đọc key Pose Lab |
| `gdd_stage0.md` | có GDD hoặc cần ảnh key pose: `#các-bước` `#phân-tích-sát` đọc GDD, phân tích có nguồn; `#body-base` ảnh pose chính + GIF sau khi chốt phân tích, tắt phụ kiện trước khi chụp; `#concept-gốc` trước mọi lần tạo ảnh; `#trình-tự-g4` lệnh + mẫu prompt; `#ảnh-key-pose` Codex vẽ sai; `#đồng-nhất-chuỗi-ảnh` sinh / kiểm chuỗi, director mốc key-pose; `#anim-mới-từ-studio` yêu cầu `anim_req`; `#lệch-thiết-kế` ảnh đẹp mà lệch thiết kế, góc trên |
| `user_blocking.md#bản-2026-10-31` | AI rig trên Frolvy → user key → FBX sang Studio |
| `user_blocking.md#các-bước` | đã có FBX blocking: phân tích → sửa lỗi → breakdown → trọng lượng → polish → FBX |
| `user_blocking.md#sửa-anim-trên-frolvy` | sửa anim đã có trong Frolvy: layer hay Base, bẫy layer cộng |
| `user_blocking.md#frolvy-bẫy-key` | key bằng script trong Frolvy: `set_key` / `get_attr` / tangent / Euler |
| `user_blocking.md#thêm-breakdown-frolvy` | thêm in-between, dời key, hold lấy đà, overshoot sau đòn |
| `user_blocking.md#cổ-tay-bị-xoắn` | control xoay một vòng giữa hai key |
| `user_blocking.md#physics-vải` | khăn / váy / giáp theo thân, vải ăn vào chân (làm mới: skill `/clothphysics`) |
| `user_blocking.md#chép-anim-frolvy` | chép anim giữa hai file / cửa sổ Frolvy |
| `user_blocking.md#dùng-anim-thư-viện` | lấy Mixamo làm bản nền, retarget sang rig team |

## Làm việc với người duyệt
| Mục (`review_process.md`) | Đọc khi … |
|---|---|
| `#reviewer-prefs` | trước khi trả lời / gửi bản cho user |
| `#keep-user-keys` | trước khi polish, thêm breakdown, sửa file user đã key, đụng anim đã chốt |
| `#director` | trước mỗi cổng duyệt |
| `#naming-principles` | ghi feedback vào knowledge |
| `#self-measure` | trước khi gửi; sau mỗi lần sửa |
| `#eye-vs-iou` | so ref với anim; IoU cao mà vẫn bị chê |
| `#coarse-to-fine` | bắt đầu blocking; bị chê "chia bộ phận ra làm từng phần" |
| `#per-view-pass` `#self-review-sheet` | sửa từng view; "tự view lại bằng mắt" |
| `#circled-notes` | note chỉ khoanh; note trong đoạn hold |
| `#still-options` | một hướng sửa thất bại; cần user chọn phương án |
| `#no-ref-clips` `#ref-cut` | clip không ref / ref điện ảnh; nhận video ref |
| `#p0-lock` | trước khi block clip đầu của nhân vật; định đổi P0 |
| `#approve-export` | user nói "oki rồi" / "chốt" |
| `#pose-lab-3d` | nạp FBX, key, khớp ref, sửa pose trên Pose Lab / Studio; clip 24 fps |
| `#playblast-encode` | quay playblast, encode WebM, video tua bị lỗi |
| `#home-app` | Home, trạng thái clip hiện trên Home |

`director_standards.md`: trước khi director chấm (`#blockers`, `#severity`); sau MỖI lần user duyệt / trả (`#calibration`).

## Theo bộ phận
| Mục | Đọc khi … |
|---|---|
| **arms_hands.md** `#no-overbend` | tay bị chê xoắn, bẻ quá; đặt tay lên prop |
| `#twist-split` | chia xoắn vai / cẳng tay / cổ tay; đổi hướng bàn tay lớn; khiên trên cẳng tay |
| `#fk-arm-plane` | dựng tay FK theo mặt phẳng khuỷu |
| `#ik-flip` | giải IK / FK tay bằng script; khớp lật 180°, tay giật giữa các key |
| `#palm-dir` `#wrist-sweep-prop-dir` | cầm dao / prop có lưỡi; góp ý hướng prop bằng nét vẽ |
| `#free-arm` `#raise-overlap` | tay không cầm gì, tay có khiên; giơ tay |
| `#reach` | tay không với tới; tay qua đầu khuỷu khép |
| `#shoulder-compression` | vai lõm, "vai bị xoắn"; ngưỡng căng da |
| `#elbow-pole` `#pole-spec` | "đẩy khuỷu ra", khuỷu chìm vào thân; dựng IK, đặt pole |
| `#joint-limits-in-solver` | đo góc tay, giới hạn khớp trong bộ giải |
| `#spline-ik-arms` `#prop-hand-side-fk` | spline tay đã giải IK; tay thao tác prop ở phía xa camera, chọn FK / IK |
| `#thick-bar-grip` `#two-hand-gun` | nắm thanh dày, ngón xuyên prop; ngắm súng 2 tay |
| `#mirror-arm` | cần hai tay giống nhau / vung ngược nhau |
| **torso_head.md** `#spine-chain` | cột sống gãy khúc, lưng ưỡn ngược |
| `#partial-fix-hip` | sửa hông mà giữ nguyên thân trên |
| `#world-axis-roll` | người đổi hướng, vai bị bẻ xuống |
| `#twist-reading` `#body-height` `#square-body` | đọc xoắn thân, độ gập, thân lăn từ ref |
| `#open-to-camera` | game side-scroll; lấy đà đọc từ camera |
| `#lean-from-hip` `#turn-chain` | đổ người; quay người, bị chê "robot" |
| `#head` `#look-beat` | hướng nhìn, đầu ngửa / chúi; cú nhìn phụ trong loop |
| **legs_feet.md** `#steps-contacts` `#weight-shift` | có bước chân; một chân nhấc |
| `#foot-detach` `#floor` | chân đứt khỏi ống chân; chân lún / hở sàn |
| `#knee-dir` `#ik-twist-180` | gối vặn, đùi giật; váy / đùi bị xé |
| `#hip-height` | nhịp hông so bước chân; gối khựng khi nhún |
| `#foot-lock` | khoá chân, "chân bị rung" |
| **props_weapons.md** `#heavy-prop-lever` `#long-prop-flick` | prop nặng cầm một đầu; đầu prop dài bị giật |
| `#oversized-prop` `#grip-big-shaft` `#grip-drum` | prop quá khổ; cán to, tay chìm trong cán; trống / băng đạn |
| `#grip-mitten` | tay găng liền cầm cán mảnh; "cầm giống hơn"; trước khi chốt P0 có prop trong tay |
| `#prop-measure` `#prop-penetration` | đo prop từ ref; prop xuyên thân |
| `#flat-prop-orient` `#gun-aim` | prop dẹt; súng ngắm |
| `#thrown-prop` `#studio-props` | prop bay / ném; vật thể phụ trong Studio |
| `#prop-rescale-keep-grip` | phóng to prop đã có anim |
| `#back-pods` `#lowered-gun` | hai vật đeo sau lưng bị lệch; dáng đứng nghỉ hạ / chống súng to |
| `#long-staff-mid-grip` `#axe-grip` | trượng cầm giữa cán; rìu, lưỡi bị ngược |
| **qa_anatomy.md** `#pre-send-checklist` | trước mỗi lần gửi review |
| `#anatomy-check` `#elbow-skin` | anatomy pass, ngưỡng da; skin khuỷu xấu |
| `#joint-coupling` | dựng / sửa bất kỳ key nào; chỉnh luật liên động |

## Theo chuyển động
| Mục | Đọc khi … |
|---|---|
| **timing_spline.md** `#shared-curve` `#easing` | chuyển động chu kỳ; "khựng", "đập đáy" |
| `#blocking-to-spline` | trước khi gửi bản spline đầu tiên; "bản nháp có lực, bản mượt mất lực" |
| `#polish-basics` `#polish-bake` | bắt đầu polish; nướng từng frame, QA pops / fold_backs |
| `#overlap` `#lag-measure` | overlap, đo độ trễ |
| `#breakdowns` | thêm pose chuyển tiếp vào blocking |
| `#spacing` `#split-timing` | "nhảy", "về quá nhanh"; giãn một phần |
| `#heavy-prop-weight` | bị chê nhẹ, thiếu trọng lượng |
| `#jitter` `#prop-path-smoothing` | đầu / prop rung, giật |
| `#inertia-layer` `#prop-overlap-weight` | tay / prop cứng, thiếu quán tính |
| `#secondary-cloth` `#overlap-prop-flap` | vải, tóc, bím, áo choàng; sổ / quạt phẩy |
| `#loop` `#all-keyed-loop` | clip loop, nối seam; loop ngắn đã key mọi frame |
| `#idle-rejoin` `#end-on-idle` | nối về idle đang thở; đuôi clip non-loop |
| **physics.md** `#springs` `#body-collision` `#balance` | lớp Vật lý Pose Lab, cờ va chạm / mất thăng bằng |
| `#falls` `#impacts` | chấm cú ngã, lực tác động |
| `#ragdoll-goal` `#ragdoll-in-clip` | ngã / chết bằng ragdoll |
| `#ragdoll-xpbd` `#active-ragdoll` | sửa engine ragdoll |
| **principles.md** | A gọi tên nguyên lý; B nguyên lý theo bước; C theo đối tượng |

## Theo loại anim
| Mục | Đọc khi … |
|---|---|
| **idle.md** `#goals` `#breath-recipe` `#params` | làm idle thở |
| `#feedback` `#errors` `#qa-checklist` | sửa feedback idle; QA |
| `#one-pose-aim` `#guard-pose` `#hover-lag` | idle 1 pose, tấn đứng; thế thủ chibi; tay trễ theo thân, idle lơ lửng, giữ nhịp lên xuống trong mọi clip lơ lửng |
| **attack.md** `#goals` `#recipe` `#feedback` `#qa-checklist` | làm attack |
| `#force-check` | **mọi đòn đánh, trước khi gửi key pose / blocking**: vẽ line of action + đường mũi vũ khí ở 3 góc |
| `#heavy-pose-notes` `#throw-attack` `#walk-attack` `#frolvy-attack` `#one-hand-greatsword` | đòn chùy nặng; ném dao; đòn trong walk; attack trong Frolvy; đại kiếm một tay, AI tự dựng attack từ design (ca không đạt) |
| **shoot_reload.md** `#crossbow` | nỏ / súng vác vai, giật, reload nỏ |
| `#trigger-hand` `#reload-minimal` `#reload-barrel-locked` | tay cầm cò; reload gọn; nòng không đổi hướng |
| `#reload-revolver-side-cam` | reload súng ngắn, tay chibi ngắn |
| `#shared-p0` `#stepped-to-spline` | Shoot và Reload chung P0; spline tay thay đạn |
| `#gun-bone-scale` `#new-gun-fbx` | xương súng scale 0,01; đổi súng |
| **other_types.md** `#template` `#locomotion` `#hit` `#death` `#skill` `#other` | loại mới; walk / run; hit; chết; skill, showcase; thao tác máy, idle công nhân |
| **pet.md** `#anim` `#rig` `#đổi-mesh` | Pet game thủ thành |

## Xuất và công cụ khác
| Mục | Đọc khi … |
|---|---|
| **export.md** `#chung` | trước mọi lần xuất |
| `#anim-only` `#root-motion-mismatch` | file anim + .meta Unity, Humanoid; lỗi avatar mis-match |
| `#frolvy-unity` `#pet-chốt` | FBX Frolvy vỡ mesh / mất súng trong Unity; chốt Pet |
| `#team-fbx-curve-swap` `#pose-lab-fbx` | ghi vào FBX của team; "File is corrupted"; xuất từ Pose Lab |
| `#variants` `#loop-and-hold` `#reparent-prop` | prop ném; clip loop / 1 pose; đổi cha prop |
| `#maya-ghi-ngược` | phải trả anim vào file .ma của team |
| `#rebind` `#rig-tĩnh` | thay mesh vào rig có sẵn; rig từ model tĩnh |
| **asset_split.md** `#luồng-làm` `#nguyên-lý` `#phân-vùng` `#bù-khuất` `#lama` `#xoá-nền` `#giao-diện` `#sửa-code` `#cả-cảnh` `#chưa-làm` | tách asset 2D, tách + idle cả một tranh phẳng (key art, màn hình loading, thanh loading), bù phần khuất, xuất PSD; sửa tool |
