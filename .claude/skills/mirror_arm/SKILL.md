---
name: mirror_arm
description: "Đối xứng tay trái ↔ tay phải trong Frolvy bằng copy đường cong theo quỹ đạo cổ tay trong thế giới, hỗ trợ 2 chế độ: (1) Cùng nhịp / cùng frame (idle, walk, run hai tay giống nhau) và (2) Lệch nửa chu kỳ / đối pha (run, walk hai tay vung ngược nhau, shift = N/2). Tự đọc tay nguồn FK hay IK. Dùng khi người dùng gõ /mirror_arm, nói đối xứng tay, copy tay trái sang phải, hai tay giống nhau, hoặc hai tay vung ngược nhau / đối pha / alternate arms."
---

# /mirror_arm: đối xứng tay trái ↔ phải trong Frolvy (2 chế độ)

Tự đọc tay nguồn đang FK hay IK, copy qua plugin `tools/frolvy/plugins/mirror_limb/mirror_limb.py`.
- **Chế độ 1 — Cùng nhịp (mặc định):** `shift=0` (hai tay cùng đường cong, cùng frame). Không tự thêm lệch nhịp nếu người dùng không yêu cầu.
- **Chế độ 2 — Lệch nửa chu kỳ (đối pha cho run / walk):** `shift = N / 2` với `N = frame_cuối − frame_đầu` (vd F0..F15 → `shift=7.5`; walk 30 → `shift=15`). Số lẻ được, lệnh tự nội suy Catmull-Rom tuần hoàn.

## Bước làm

1. **Tìm cửa sổ & kiểm scene:** lấy cổng `[MCP 98xx]` của đúng file người dùng nói (không đoán 9877). Kiểm scene bằng `tools/frolvy/cli.py <cổng> --tool get_scene_info`.
2. **Sao lưu nếu dùng chế độ đối pha (`shift > 0`):** đọc `CTL_IKWrist_R`, `CTL_PoleArm_R`, `CTL_Scapula_R`, `CTL_ArmSwitch_R.fkIk` mọi frame ra file tạm trước khi ghi.
3. **Kiểm khô (không ghi):**
   ```
   exec(open('<repo>/tools/frolvy/plugins/mirror_limb/mirror_limb.py', encoding='utf-8').read()); mirror_arm(api, 'L', dry=True)
   ```
   (Chế độ đối pha thêm `, shift=7.5`). Trả `"REFUSED"` thì dừng và báo lý do bằng lời (rig không đối xứng gương, hoặc tay nguồn không có key).
4. **Chạy thật:** bỏ `dry=True`. `'L'` = trái → phải, `'R'` = phải → trái.
5. **Đo & báo bằng lời:**
   - **Cùng nhịp:** tay nguồn IK/FK, đường cong lệch (phải 0), cổ tay world lệch (phải 0), góc khuỷu hai tay lệch tối đa bao nhiêu độ (> 15° thì báo thân xoắn làm vai bất đối xứng, gợi ý hạ pole).
   - **Đối pha (`shift = N/2`):** biên độ trước–sau hai tay so với vai lệch ≤ ~3%; đỉnh/đáy cách nhau ~N/2; tay duỗi tối đa < 100% tầm với; frame cuối nối frame đầu; nói rõ nếu nhịp bob thân làm độ cao so với vai khác nhau.
6. **Không tự lưu file.** Người dùng bấm play duyệt rồi mới lưu **bản mới**. Hoàn tác thì undo từng bước rồi **đo lại bằng số** (không đếm bước).

## Luật cốt lõi

- Quy tắc kênh: `tx × -1`, `ty / tz` giữ, `rx` giữ, `ry / rz × -1`.
- **Đọc switch FK/IK tay nguồn trước** (`CTL_ArmSwitch_<L|R>.fkIk`). Đang IK thì anim nằm ở `CTL_IKWrist` + `CTL_PoleArm` (+ `Scapula` FK). Lệnh tự chuyển tay đích sang cùng chế độ (không snap).
- **Không lật theo mặt phẳng ngực:** thân xoắn khi chạy làm tay kia lệch > 20 cm trong thế giới.
- Chỉ đụng tay; giữ nguyên ngón, `handPose`, vũ khí, thân, chân. Tay FK chưa thử nhiều với `shift > 0`: kiểm kỹ và báo.

## Tuỳ chọn khi người dùng nói rõ

- **Mở lệch vài độ ra ngoài** (vd 5–8°): chạy `mirror_arm` xong chạy MỘT lần `spread_arm(api, 'R', 6.5)` (chỉ tay IK).
- **Giảm biên độ vung N%:** nhân `(1 - N)` độ lệch quanh trung bình mọi kênh `IKWrist` + `PoleArm`, hai tay cùng hệ số.
- **Làm mượt quanh 1 pose vừa chỉnh** (vd F8): giữ nguyên frame đó, chia phần lệch so với đường mượt bậc ba cho 2 frame kề (50%) và 2 frame xa hơn (15%), rồi chạy lại `mirror_arm`.

## Bẫy Frolvy
- `set_attr` trên kênh chưa có key không dính; `delete_key` cần frame nguyên; `set_frame` số lẻ (7.5) làm script treo.
- Kiểm `CTL_ArmSwitch_*.fkIk` không bị auto-key rải key rác.
- Scapula lấy cha `CTL_Chest_M_follow`: nếu `REFUSED` với độ lệch nhỏ (~0,03) thì kiểm lại độ uốn cột sống.
