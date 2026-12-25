# Quy trình diễn hoạt bằng AI (animator-first)

Quy trình A (từ video ref) đầy đủ, và sơ đồ ba quy trình. Công cụ hiện hành: Home / Studio (Mesh → Rig → Pose → Review Lab: `docs/app_shell.md`, `docs/data_flow.md`) và Frolvy. Bản gốc viết cho Blender; Blender và Cascadeur đã ngừng dùng từ 2026-10-27, phần lệnh Blender đã bỏ khỏi tài liệu này
(xem lại trong git nếu cần). Luật và số đo chi tiết: `.claude/skills/animation/knowledge/`.

## 0. Vì sao các hướng trước chưa đạt
| Hướng đã thử | Vấn đề gốc |
|---|---|
| MediaPipe / pose estimation | Chỉ dùng được cho người. Boss gorilla cầm chùy thì không nhận ra. |
| Fit silhouette mỗi frame | Coi ref là mocap. Ref AI / vẽ tay tự nó lệch tỉ lệ và rung, khớp pixel càng sát thì anim càng "máy": rung, mất feel. |
| Tool key không có rig thật | Không có graph editor, constraint tự viết hay vỡ, mỗi lần sửa phải bake lại, người dùng không tự chỉnh được. |

**Kết luận:** AI là **animator dùng công cụ thật**, không phải máy tracking. Ref là *acting reference*: lấy ý đồ, timing và biên độ, không lấy pixel.

## 1. Nguyên tắc
1. **Hiểu trước, key sau.** Mọi clip bắt đầu bằng bản phân tích chi tiết từng bộ phận, có số đo.
2. **Animate trên control rig**, không trên xương deform.
3. **Pose-to-pose như studio:** Blocking (stepped) → duyệt → Spline → Polish → duyệt. Sửa ở blocking rẻ hơn sửa ở polish rất nhiều.
4. **Đo cái đo được, mắt người cho phần còn lại.** QA tự động bắt lỗi kỹ thuật; feel do người dùng duyệt.
5. **Mỗi góp ý thành dữ liệu:** frame, bộ phận, vấn đề, cách sửa. Bài học chung ghi vào skill.
6. Người dùng chỉnh tay bất kỳ lúc nào; Claude đọc lại key và không ghi đè.

## 2. Quy trình A: 8 bước, 4 cổng duyệt
```
 1 Intake ─► 2 Phân tích ref ─►[DUYỆT 1]─► 3 Rig & camera ─► 3b Ảnh pose chính + GIF ─►[DUYỆT GIF]
          ─► 4 P0 + Blocking ─►[DUYỆT 2]
          ─► 5 Spline + Polish ─► 6 QA + Playblast ─►[DUYỆT 3]─► Vải (nếu có, mục 2D) ─► 7 Export
                      ▲                                   │
                      └────── góp ý (frame/bộ phận) ◄─────┘
```

### Bước 1. Intake
- Model + rig, ref các góc, fps; engine đích, camera game, loop hay one-shot, in-place hay root motion; prop treo joint nào.
- Ref AI / vẽ tay chỉ dùng cho timing và ý đồ. Cắt ref đúng đoạn cần làm.
- **Tên góc nghiêng:** xác định bằng hướng mặt nhân vật trong file, không theo tên file. Nhân vật nhìn sang **phải** màn hình = camera thấy **sườn phải** của nó. (Playblast boss chùy: `_left.mov` là camera bên phải nhân vật.)

### Bước 2. Phân tích ref chi tiết từng bộ phận ▸ **DUYỆT 1**
**Cách đọc**
- Contact sheet mọi góc, xem trọn clip, rồi **zoom từng bộ phận** ở 4 góc thành dải theo thời gian, mỗi 2–3F một ô (`tools/legacy_3d/part_strips.py`).
- **Đo song song** bằng optical flow theo vùng (`tools/legacy_3d/ref_timing.py`): extreme, hold, biên độ, độ trễ giữa các vùng. Người nằm sấp thì flow theo hộp cố định cho số vô lý, bỏ.
- Mắt đọc cái thuật toán không đọc được: trục xoay, twist, cách bàn tay nắm, độ căng, ý đồ.
- **Số đo đáng tin trên playblast cùng rig:** đỉnh silhouette theo frame; dải tiếp đất ở 3 góc (chân nào bước, bao xa, frame nào nhấc / đặt); độ rộng từng hàng ở top / bên (prop chĩa đi đâu).
- **Đọc bằng ảnh lớn**, mỗi pose then chốt một ảnh 5 góc; crop nhỏ sai 20–40°. Ghi nhãn mọi số: **[đo]** / **[mắt]** / **[chưa đo]**.

**Đầu ra A, tổng quan hành động** (`analysis.md`): loại anim, loop, độ dài; nhân vật đang làm gì và vì sao, feel; các **pha** (frame, chuyện gì xảy ra, bộ phận nào dẫn); trọng tâm di chuyển thế nào; những gì **không** chép (rung pixel, lệch tỉ lệ).

**Đầu ra B, từng bộ phận**, từ gốc ra ngọn: thân (khung chậu → bụng → ngực → cổ → đầu); tay (bả vai → cánh tay trên → khuỷu → cổ tay → ngón); chân (hông → gối → cổ chân → ngón); prop / phụ kiện.

**Kiểm kê phụ kiện trước khi phân tích** (góp ý người dùng 2026-10-20): liệt kê mọi xương ngoài thân / tay / chân (tóc, đuôi, tai, áo choàng, vạt vải, đồ treo) và mảnh mesh rời gắn cứng; nhận diện bằng vùng mesh nó điều khiển, không tin tên xương. Ghi số đốt, chuyển động trên ref, độ trễ, chỗ dễ xuyên. Chuyển động
phụ không có trong ref thì ghi là đề xuất.

Mỗi bộ phận ghi theo một mẫu:
1. **Trạng thái ở P0:** hướng, góc gập, căng / thả lỏng, quan hệ với bộ phận khác.
2. **Chuyển động theo từng pha:** trục, hướng, frame bắt đầu / đỉnh / kết thúc, biên độ (đo hay ước).
3. **Vai trò:** chủ động, bị động (follow-through) hay ổn định (bù ngược).
4. **Quan hệ thời gian:** trễ / sớm bao nhiêu frame so với bộ phận dẫn; settle.
5. **Chất lượng:** ease, arc, overshoot, giữ hay trôi.
6. **Ràng buộc:** điểm tiếp xúc cố định, giới hạn khớp, chỗ dễ xuyên.
7. **Ghi chú animator:** giữ gì, bỏ gì so với ref, độ tin cậy.

`analysis.json` là bản số của phần B (`parts.<xương>`: role, lag_of, lag_f, motion[{ch, keys, unit, src: measured|eye}]). Người dùng duyệt **cả hai phần** trước khi đụng vào rig.

### Bước 3. Rig & camera
- **Hiệu chỉnh camera bằng lưới nền của ref, riêng cho từng clip:** khoảng cách lưới = px/m, giao điểm lưới = gốc, đường lưới = sàn. Không suy tỉ lệ từ chiều cao nhân vật (sai 2,5 % và 8 px làm hỏng mọi bước sau). Kiểm chứng: đỉnh silhouette P0 trùng ref, sàn lệch ≤ 3 px, tâm ở 2 góc đối diện trùng nhau.
- Rig: `/rig`, `/frolvy_rig`. Ngay sau khi rig: khai báo **trục và giới hạn khớp theo model** (đề xuất của người dùng), kiểm **chiều gập ở rest** cho từng tay / chân (rig boss chùy gập khuỷu trái ra sau).
- Tự kiểm rig: hạ hông 4 cm thì chân trượt 0; cổ tay trượt trên prop 0; không đỉnh thân nằm trong prop ở pose gốc.

### Bước 3b. Ảnh pose chính + GIF ▸ **DUYỆT GIF** (Hậu 2026-12-23, cho mọi clip AI tự dựng pose, kể cả khi có video ref)
1. **Tắt phụ kiện che người** (áo choàng, khăn, váy, giáp rời) trên bản sao file Rig, rồi chụp **T-pose** làm mẫu vẽ. Giữ body, đầu và vũ khí.
2. **Vẽ các pose chính** của từng anim dựa trên ảnh chụp đó và bản phân tích đã chốt.
3. **Ghép thành một GIF cho mỗi anim**, đúng thứ tự và đúng nhịp trong bảng timing, có tên pose và số frame.
4. Director chấm, rồi gửi người dùng duyệt GIF. Chưa duyệt thì chưa dựng pose 3D.

Cách làm, lệnh và lỗi hay gặp: `gdd_stage0.md#body-base`. Quy trình B (người dùng đã key blocking) không cần bước này.

### Bước 4. P0 + Blocking (stepped) ▸ **DUYỆT 2**
- **Dựng theo ảnh pose đã duyệt**, tầm với và chiều dài vũ khí lấy theo rig. So ảnh với model ở cùng góc, rồi chụp góc ngang, trên, chính diện từ model để kiểm chiều sâu. Bật lại phụ kiện để soi chạm trước khi gửi.
- **P0 dựng từ dưới lên: thế đứng trước.** Đo vị trí từng bàn chân, hướng hông và ngực ở góc top và góc nghiêng, rồi mới tới sống, đầu, tay, prop. Không mặc định đứng chính diện (Idle: bản gốc xoay hông 20°, chân so le 50 cm; P0 chính diện làm mọi sửa sau đó chỉ là bù sai).
- **Kiểm P0 trước tiên**, cả prop: prop lệch 15–17 cm ở P0 thì mọi key kế thừa. Đặt REF cạnh ANIM ở **cả góc top và góc game**; front và bên che lỗi chiều sâu.
- Key extreme và breakdown theo `analysis.json`, stepped. Thứ tự mỗi pose: chân + hông → prop (đo trục) → thân + đầu (đo đỉnh đầu; xoắn đọc bằng mắt) → tay (giải, không ép) → nhìn cận. Chi tiết: `review_process.md#coarse-to-fine`, `arms_hands.md`.
- **Đòn đánh, ở cả ba quy trình (Hậu 2026-12-23):** trước khi gửi key pose 3D hoặc blocking, vẽ line of action và đường mũi vũ khí ở 3 góc (ngang, trên, chính diện), soi lấy đà và lực trước lỗi kỹ thuật. Chưa có hình thì chưa gọi director, chưa gửi duyệt. Cách soi: `attack.md#force-check`.
- Playblast stepped cạnh ref → người dùng duyệt pose và timing.

### Bước 5. Spline + Polish
Overlap theo chuỗi, ease, arc, trọng lượng của thân, tay, prop: `timing_spline.md`. Không đổi pose đã duyệt: `review_process.md#keep-user-keys`. Vải và phụ kiện để sau khi thân đã chốt (mục 2D).

### Bước 6. QA + Playblast ▸ **DUYỆT 3**
| Kiểm tra | Ngưỡng |
|---|---|
| Trượt chân (mọi frame) | < 0,3 cm |
| Tay rời prop | < 0,3 cm |
| Xuyên mesh: thân ↔ prop, tay ↔ đầu | 0 đỉnh sâu > 1 cm |
| Nối loop: vị trí và vận tốc frame N → 1 | Δv < 5 % |
| Rung / pops / gập ngược | không có (`timing_spline.md#polish-bake`, `#jitter`) |
| Timing, biên độ so `analysis.json` | đỉnh lệch ≤ 2F, biên độ 70–130 % (ý đồ, không phải pixel) |
| Arc của đầu, tay, đầu prop | không gãy góc |
| Độ giãn da vai / khuỷu / cổ tay + nhìn cận | không vượt P0 đã duyệt quá 10 %; không véo / vặn |
| Dữ liệu pose | scale = 1; không quaternion 0; không curve rỗng |

- Playblast lên Review Lab; người dùng ghi note theo frame, bấm **Gửi feedback cho AI**, gõ `/check_fb` (không polling, người dùng bỏ 2026-10-22). Ghi chú vẽ trong Studio: bộ canh `tools/notes_watch.py`.
- Trước khi gửi bản sửa, xem lại tác dụng phụ và báo tốc độ tối đa từng bộ phận trước / sau.

### Bước 7. Xuất Unity
`export.md` trong knowledge: Base + anim-only, kiểm đọc lại, `.meta`.

## 2B. Quy trình B: từ blocking của người dùng (duyệt 2026-10-23, cập nhật 2026-10-31)
```
 F1 AI rig trên Frolvy ─►[DUYỆT RIG]─► F2 Người dùng key ─►["KEY XONG"]─► F3 FBX → Studio ─►[KHỚP FILE]
   ─► 2 Phân tích ─►[DUYỆT PHÂN TÍCH]─► 3 Sửa lỗi ─► 4 Pose chuyển tiếp ─► 5 Trọng lượng ─►[DUYỆT 75%]
   ─► 6 Spline + polish ─►[DUYỆT POLISH]─► Vải (nếu có, mục 2D) ─► 7 FBX
```
Team đưa sẵn FBX blocking thì vào thẳng [KHỚP FILE]. File blocking là chuẩn về pose và timing. Chi tiết: `.claude/skills/animation/knowledge/details/user_blocking.md`.

## 2C. Quy trình C: chỉ có yêu cầu bằng lời (2026-10-24)
```
 C1 Intake gộp ─► C2 Thiết kế + timing ─►[DUYỆT]─► C2b Ảnh pose chính + GIF ─►[DUYỆT GIF]─► C3 Pose 10% ─►[DUYỆT POSE]
   ─► C4 Blocking 25–50% ─►[DUYỆT BLOCKING]─► nhánh B bước 3–7
```
Chi tiết: `.claude/skills/animation/knowledge/details/text_brief.md`. Có GDD: `.claude/skills/animation/knowledge/details/gdd_stage0.md` chạy trước.

## 2D. Áp dụng cho cả ba quy trình: nhiều clip, vải, SyncSketch (Hậu chốt 2026-12-22 và 2026-12-23)
```
 Blocking TẤT CẢ clip (một Agent) ─►[CHỐT BLOCKING]─► Hỏi: chia polish không? ─► Spline + polish từng clip
   ─► Ghép, kiểm thế nối ─► Director ─►[CHỐT POLISH]─► Vải + phụ kiện ─►[CHỐT VẢI]─► Xuất
 Mỗi lần người dùng CHỐT một bước ─► đưa đúng video đã chốt của bước đó lên SyncSketch
```

**Nhiều clip của một nhân vật**
1. **Một Agent blocking tất cả clip**, để cùng một chất diễn và cùng thế nối. Gửi người dùng chốt ý tưởng cả bộ.
2. Blocking đã chốt thì hỏi một câu: có chia polish cho nhiều Agent không. Chỉ một clip hoặc các clip ngắn thì không chia.
3. Trước khi chia, ghi vào kế hoạch: pose nối (đầu / cuối mỗi clip), mốc frame, điểm trúng đòn. Mỗi Agent một clip, một file riêng, tối đa 2 Agent cùng lúc (`jobs.py split`, cần có thẻ việc; không có thẻ thì làm lần lượt trong một phiên).
4. Agent clip chỉ làm spline + polish phần thân, giữ nguyên pose và frame đã chốt.
5. Agent chính ghép và kiểm: pose chốt không đổi, thế nối khớp nhau, cùng chất diễn. Đủ clip mới gọi director rồi gửi duyệt.

**Vải và phụ kiện làm sau cùng**, kể cả khi chỉ có một clip: tắt vải khi blocking và polish, thân chốt rồi mới làm (`/clothphysics`), một Agent làm cho mọi clip, không đổi key thân. Thân đổi thì chạy lại vải.

**Chốt bước nào, đưa video bước đó lên SyncSketch** (blocking, spline, polish, vải, bản cuối)
- Chỉ khi người dùng chốt rõ cả bước. Khen, hoặc duyệt một phần (vd chỉ tay trái), thì chưa phải chốt: hỏi lại. Bản chưa chốt không đưa lên.
- Đưa đúng file người dùng đã xem, có số frame trên hình, mỗi clip một video, không render lại.
- Dự án SyncSketch = game, review = nhân vật (`Hero_<Tên>`), file `Hero_<Tên>_<Clip>_<bước>`. Không chắc game nào thì hỏi, không đoán.
- Có thẻ việc: `jobs.py chot <id> <bước> --file <video>`. Không có thẻ: `tools/syncsketch/ss_chrome.py upload <dự án> <review> <video>`, tự đặt tên file theo quy ước trên.
- Lỗi hoặc hết đăng nhập thì báo người dùng, không nói "đã lên". Mới kiểm trên Linux.

Chi tiết cho việc nhận qua chat: `docs/quy_trinh_nhan_viec_horuschat.md`.

## 3. Phân vai
| Việc | Ai làm |
|---|---|
| Đo timing, biên độ, độ trễ từ ref | Thuật toán |
| Hiểu ý đồ, phân tích, chọn pose, key, spline | Claude (vai Senior Animator) |
| Bắt lỗi kỹ thuật | Script QA |
| Lọc lỗi trước mỗi cổng duyệt | Subagent `animation-director` |
| Duyệt feel, timing, pose; chỉnh tay bất kỳ lúc nào | **Người dùng** |
