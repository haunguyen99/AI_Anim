# QA & anatomy pass (mọi loại anim)

## pre-send-checklist
- Xuyên lưới đo trên **lưới da**, không đo khoảng cách tới xương (2026-12-22: hở 17 cm tới xương mà ngón vẫn cắm đùi 5 cm). Đo đủ: vũ khí với đầu, giáp, sàn; tay với đùi.
**Kiểm bắt buộc trước khi gửi:**
- **Có vũ khí hoặc bàn tay nhìn rõ: ảnh cận từng bàn tay, 2 góc (phía lòng, phía mu) ở mọi mốc cầm**, làm từ P0 và gửi kèm cho director; thiếu thì director không Duyệt (Hậu 2026-12-24, vì cán xuyên ngón lọt 4 lượt chấm khi số đo đều sạch) → `props_weapons.md#grip-mitten`.
- `tools/joint_rules.py audit` mọi key: không lỗi mới so P0 (`#joint-coupling`). Ảnh cận từng tay / chân ở 2 góc; độ căng da vai / khuỷu / cổ tay không vượt P0 đã duyệt; khiên / giáp theo xoắn cánh tay trên; khuỷu / gối không gập ngược, không duỗi quá thẳng; khuỷu ngoài thân.
- Quét MỌI frame, không chỉ key: xoắn / lật (`arms_hands.md#ik-flip`), pops, fold_backs, jitter (`timing_spline.md#polish-bake`, `#jitter`).
- Prop xuyên thân = 0 ở mọi key có prop (`props_weapons.md#prop-penetration`).
- Dữ liệu: scale = 1 (trừ xương prop team đặt sẵn), không quaternion 0, không curve rỗng.
- Chân trụ trượt 0, đế ≥ sàn; loop F cuối = F đầu; tự đo nhịp / tốc độ: `review_process.md#self-measure`.
- **Kiểm cả frame giữa hai key ngay ở blocking** (2026-12-23): nội suy góc khớp rồi đo kiếm–đầu, kiếm–thân, đầu–đất. Bắt được thứ nhìn từng pose không thấy: lộn người quay ngược (296° về 0° thay vì tới 360°), chắn tay quệt đầu khi vòng sau gáy, clip không về đúng pose đầu vì góc tương đương (rig có bả vai tự theo đọc số thô).

## anatomy-check
- "check lại Anatomy toàn thân của từng key chính đã key": sau mỗi đợt key đo hình học so P0 trên mọi key: độ dài đùi / ống chân / cẳng tay (khớp còn liền), gập gối / khuỷu, hướng gối so mũi chân, xoắn / gập thân–đầu–cổ tay, căng da, xuyên mesh, dưới đất; rồi nhìn cận chỗ bị đánh dấu.
- Căng da: so cạnh với **min(bind, P0)** (rig boss chùy P0 đã giãn 3× ở hông). Ngưỡng phụ thuộc mesh → `arms_hands.md#shoulder-compression`; da vai ≥ 0,30.
- Cột sống không zigzag, nghiêng tăng dần → `torso_head.md#spine-chain`.
- Low-poly: da váy giữa hai đùi giãn ×4–6 ở lunge là bình thường, xem ảnh cận thay vì tin ngưỡng.

## elbow-skin — Skin khuỷu lệch trên rig team
lính ném dao (2026-10-29): khuỷu gập ~110°, mặt trong thắt, mặt ngoài nhô góc vì cẳng tay 0–10 cm sau khuỷu còn 18–54 % Shoulder. Đo trước khi đổ cho pose. Sửa: chia lại Shoulder + Elbow theo smoothstep ±6 cm quanh tâm khớp, chỉ ghi các cluster đó. Chọn dải bằng ảnh cận 3 góc; đếm
tam giác lật không phân biệt được. Skin trong Frolvy: skill `/frolvy_rig`.

## joint-coupling
**Giới hạn + liên động khớp** (2026-10-31, user: "khi muốn giơ tay lên đầu thì cầu vai cũng phải đi theo... AI cần phân tích và phán đoán để tạo sự liên kết giữa các bộ phận"). Nguyên lý: Solid Drawing + Overlap.
- Công cụ: `tools/joint_rules.py` + luật `tools/joint_rules/biped.json` (ghi đè theo job bằng `joint_rules.json`, luật theo `id`, `"off": true` để tắt). Mọi số đo so với **P0 đã duyệt**, không so T-pose.
- Trong script: `JR.audit(rig, P, R, ref=P0)` rồi `JR.apply(rig, P, R, ref=P0, keep=...)` trước khi ghi key. `keep="hand"` (mặc định): bàn tay / prop giữ world; `"dir"`: giữ hướng cánh tay; `"fk"`: tay quay theo bả vai.
- Cả clip: `python -I tools/joint_rules.py audit --rig RIG.fbx --anim ANIM.fbx --tex TEX [--fix --render F --view front --out dir]`.
- Luật v1: `scap_elev` (tay giơ → xương đòn nhún, 0° ở 30°, +6° ở 90°, +20° ở 180°), `scap_prot` (ra trước tới +14°, ra sau −14°, nhân trọng số theo độ giơ), `spine_share` (Spine1 / Chest 50/50, lỗi khi một đốt < 25 % hoặc > 75 %, tổng ≥ 10°), `neck_share` (Neck / Head 40/60, tổng ≥ 12°),
  `hip_lead` (ngực ngả ≥ 35° thì hông ≥ 30 %, chỉ báo), `elbow_twist` (≤ 20° so P0, chỉ báo), giới hạn hộp gập / dạng / xoắn quanh rest. **Giới hạn tự nới tới giá trị của P0 đã duyệt.**
- Bằng chứng: lính ném dao Shoot (làm trước khi có luật) Scapula đứng yên mọi frame dù tay ném ra trước 100–110°, quay đầu 13–52° chỉ bằng Head.
- **Báo nhầm đã biết:** rig map5 khuỷu gập sẵn ~94° ở rest → cờ "Elbow gập âm ngoài giới hạn"; kiểm bằng góc hình học.
- **Studio:** nút **Liên động** cạnh Khóa chân; kéo khớp hoặc `anim rot/pos` → bả vai / sống / cổ tự theo, đo theo phần thay đổi của lần sửa đó. Cầu nối `studio_cmd.py anim rules [on|off|status]`, `anim rules audit [keys|all|5,9]`, `anim rules apply [f]`. Studio chưa kiểm giới hạn khớp (chỉ bản
  Python). `apply` ghi key: sao lưu trước khi thử trên clip thật.
- User chê / duyệt một bản có số đo khác thì chỉnh `curve` trong `biped.json` hoặc `joint_rules.json` của job, ghi ngày + câu gốc ở đây.
