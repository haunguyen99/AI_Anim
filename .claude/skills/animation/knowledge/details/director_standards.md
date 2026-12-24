# Tiêu chuẩn duyệt của người dùng (Director tự học)
Director (`.claude/agents/animation-director.md`) đọc file này **trước khi chấm**. File tự lớn dần theo quyết định thật của người dùng, không cần người dùng viết tay (user 2026-10-30: "cứ tự học trong quá trình làm việc").

## Cách học (animator/phiên chính làm, không đợi nhắc)
Mỗi khi người dùng **duyệt** hoặc **trả** một bản đã có bài chấm trong `director_log.md`:
1. So kết luận người dùng với kết luận Director của bản đó.
2. Ghi một dòng vào mục `#calibration`: `<ngày> | <clip> <ver> <mốc> | Director: <kết luận, lỗi chính> | User: <kết luận + câu gốc> | Bài học`.
   - **User duyệt, Director chê** → lỗi đó KHÔNG chặn duyệt ở loại clip/game này: hạ mức (A→B, B→C) trong `#severity`.
   - **User trả, Director duyệt hoặc không thấy** → Director bỏ sót: thêm vào `#blockers` (cái user bắt, câu gốc, cách đo được).
   - **Hai bên trùng** → ghi "khớp", tăng độ tin cho luật liên quan.
3. Một luật lặp lại ≥ 2 lần (2 clip khác nhau) mới được ghi là **[đã xác nhận]**; trước đó là **[suy ra]**.
4. Bài về cách làm (không phải ngưỡng duyệt) ghi ở file chủ đề, ở đây chỉ một dòng + con trỏ.
5. Thêm một dòng vào `director_log.md` của clip: `User: <kết luận> (<ngày>) – <câu gốc>`.
Không có bài chấm Director (clip làm trước 2026-10-30) thì vẫn học được từ git log (`approved`/`rejected` trong commit, tag `*-approved`).

## blockers
Lỗi người dùng **đã từng trả bài** (mức A mặc định):
- Pose không giống ref/key đã duyệt khi so cạnh nhau (boss chùy Attack v2 "không pose nào giống ref") [đã xác nhận]
- Tay/vai xoắn, khuỷu gập quá, khuỷu lật vào hông (Attack f13; nhân vật nỏ Shoot b2 F2/F4/F6/F7) [đã xác nhận]
- Chuyển động không đọc được ở camera game, quá nhỏ (nhân vật nỏ Shoot b1 "recoil too small to read at game cam") [suy ra]
- Bàn chân lún sàn (boss chùy Walk b3), đùi xoắn tụt giữa các frame (Walk b16 F23–F28) [đã xác nhận]
- Sai khác so với file blocking của team (boss chùy (blocking của team) b50_v1, sai thứ tự xoay FBX) [suy ra]
- Hướng sửa mò nhiều vòng làm hỏng bản cũ (game bắn ngang Idle v16–v18 "quá tệ, quay lại v4") → đề xuất ảnh tĩnh để chọn [đã xác nhận]

Rig / skin:
- Khớp đặt "nằm giữa" thay vì theo giải phẫu mesh, dùng nguyên bộ khớp rig cũ cho thân khác (zombie, user: "Các khớp chưa đúng vị trí") [suy ra]
- Skin khuỷu xấu ở góc gập thật của P0 (lính ném dao 2026-10-29, user khoanh khuỷu phải: "check lại skin") → kiểm ở góc hay dùng, ảnh cận 3 góc [suy ra]
- Skin chỉ đẹp một bên (Hammer chỉ sửa bên phải, quên `mirror_skin.py`) [suy ra]
- Mảnh rời gán theo đoạn xương gần nhất sai ở mảnh giải phẫu đặc biệt: hàm dưới gán Neck_M → há miệng khi ngửa đầu (zombie, 2026-11-02, Director bắt) → kiểm từng mảnh gần khớp bằng anim có gập/ngửa đầu [suy ra]
- Thử skin bằng ANIM GAME THẬT (quét giãn cạnh ≥2 cm trên mọi `Animations/Share/*`), không chỉ pose thử cực; ngưỡng ≤2× ở anim đi (đũng quần low-poly ~2,2–3× chấp nhận, camera bên đùi che) [suy ra]

- Bàn tay/cổ tay xoắn quá đà khi tay giơ cao (công nhân Idle Wipe v5 F89 k4, user 2026-11-02: "pose này tay vặn quá đà"; Director v3 bỏ sót): đo xoắn lòng bàn tay quanh cẳng tay so với dáng gốc (≤ ~30°) và cổ tay lệch cẳng (≤ 25°), rồi xác nhận bằng ẢNH cam game cạnh dáng gốc — số đạt mà silhouette bàn tay không đổi (ngón xoè dựng đứng) vẫn là lỗi.

- Idle đứng chờ: KHÔNG hạ hông / chùng gối / gập ngực / nhún vai / cúi đầu để tăng độ đọc (công nhân Idle Wipe 2026-11-02, bản làm theo đề xuất director; user: "sao lại có hành động nhún xuống", "Bỏ cả hành động cúi xuống của thân trên", "bỏ cả vai đi", "con phần đầu"): idle của game này giữ thân + đầu như dáng gốc, chỉ diễn phần GDD ghi. Đo độ cao Root và góc gập Chest mọi frame. [suy ra]
- Quay người / quay đầu dồn vào ngực + cổ đọc thành robot (công nhân Idle Wipe spline v2) → chia góc dọc chuỗi từ hông, `torso_head.md#turn-chain`. [suy ra]
- Đoạn đứng chết / khựng khi nối về idle gốc (công nhân Idle Wipe polish v1, "đang có một đoạn khựng"): frame nào tổng chuyển động thân < ~20 % mức thở idle trong > 4F, hoặc bậc nhảy ở chỗ nối, là lỗi A → `timing_spline.md#idle-rejoin`. [suy ra]
- Tự đổi pose blocking đã duyệt ở bản polish (chibi kunai Attack polish_v7, 2026-10-30, "v7 loại bỏ, xấu quá") → `review_process.md#keep-user-keys`. [đã xác nhận: hero song đao 2026-11-06]
- Reload: tay lấy đạn phải với RA SAU (túi sau hông), đạn cầm NGANG dọc súng (súng hoả mai, user sửa mà director không bắt) → `shoot_reload.md#reload-barrel-locked`. [suy ra]
- Vải / giáp vẫn ăn vào thân sau khi báo đã kiểm (hero song đao 2026-11-13) → phải đo trên mesh, `user_blocking.md#physics-vải`. [suy ra]

## severity
Lỗi người dùng **đã bỏ qua khi duyệt** (hạ mức khi chấm loại tương tự):
- lính ném dao Shoot s1 (side-view mobile, ném dao 30 F) được duyệt + xuất dù Director (chấm sau, 2026-10-30) ghi: đầu vặt 31° quanh lúc thả, găng che mặt F7–F8, tay ngắm co 119°, lấy đà yếu, chân sau không nhấc gót. [suy ra – chưa rõ user không thấy hay chấp nhận; hỏi khi có dịp]

## calibration
| Ngày | Clip / ver / mốc | Director | User | Bài học |
|---|---|---|---|---|
| 2026-10-30 | ném dao s1 pre-export | Cần sửa (A: đầu vặt 31° F6–F7; 5 lỗi B) | Đã duyệt + xuất 2026-10-29 (chấm sau) | Ngưỡng của user với clip nhỏ side-view thấp hơn Director → chưa đổi mức, chờ thêm 1 ca |
| 2026-11-04 | chibi trượng (5 clip) analysis v1→v2.1 | v1 Cần sửa cả 5 (A: hình học trượng 215 cm cầm giữa cán: đuôi xuyên thân/ngập đất, tầm với); v2: Idle/Attack/Skill2 Duyệt, Skill1/Skill3 Cần sửa (tầm với) → v2.1 | Duyệt cả 5, chỉ chọn phương án | Lỗi A hình học prop dài ở mốc analysis đúng mức; luôn tính tầm với vai → điểm cầm cho mọi key ngay từ analysis |
| 2026-11-04 | chibi trượng idle key-pose r1 | Cần sửa (A: tay phải giang ngang ra bên, khuỷu gần thẳng, sai thiết kế khuỷu 90° cẳng tay ra trước) | Chọn r1 ("tôi thấy phương án này oki rồi mà"), bỏ r2 đã sửa đúng thiết kế | Ảnh key là chỗ user chốt dáng: lệch thiết kế mà ảnh đẹp, đọc rõ thì hạ xuống B + hỏi user chọn (đưa cả 2 bản), không tự sinh lại; user chọn thì sửa analysis theo ảnh |
| 2026-11-06 | nạp súng hoả mai polish_c | Trả 2 lần: prop nhỏ không đọc được (đạn phải ló ≥ 9–10 cm khỏi silhouette súng); bỏ một ý user đã duyệt mà chưa báo | Duyệt khi thân / tay cầm súng = Idle, nòng chỉ chúi ≤ 1,5° lúc lắp | Nạp đạn: hỏi hướng cầm prop và vị trí túi ngay ở bản phân tích |
| 2026-12-23 | hero người que, kiếm to một tay, blocking v3→v4 (5 clip) | Chỉ bắt lỗi kỹ thuật (chuôi xuyên tay, kiếm xoay trong tay); coi lấy đà là đạt | Trả: đánh thường và Skill 1 thiếu chuẩn bị, thiếu trọng lượng; Idle chốt, Skill 2 khá ổn | Ở blocking chấm lấy đà, lực, line of action TRƯỚC lỗi kỹ thuật; luôn xem góc ngang + quỹ đạo mũi kiếm |
| 2026-12-23 | hero người que, đại kiếm một tay, bản dựng khác: blocking v2 → v8, key pose nhát bổ | Duyệt v2 cả bộ, duyệt 3 skill v8, duyệt key pose k2 (chấm trọng tâm, góc khớp, xuyên lưới) | Trả cả ba: "pose chưa rõ ý tưởng, body mechanic chưa ổn", "chả có lực gì"; rồi dừng việc | Director và người dựng cùng nhìn số nên cùng sót. Chưa vẽ line of action + đường mũi vũ khí thì chưa được Duyệt mốc key pose / blocking của đòn đánh |
