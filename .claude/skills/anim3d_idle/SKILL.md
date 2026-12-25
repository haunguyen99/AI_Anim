---
name: anim3d_idle
description: "Làm anim 3D loại Idle (loop) trong Frolvy: đứng thở, thế thủ (guard), 1-pose ngắm, lơ lửng / bay (hover, pet bay), fidget. Dùng khi dựng hoặc sửa clip Idle 3D cho nhân vật hoặc pet game."
---

# /anim3d_idle: Idle 3D (loop)

Áp dụng cùng quy trình chung `/animation`. Luôn đọc `CORE.md` trước; bài học và thông số chi tiết nằm ở `.claude/skills/animation/knowledge/details/idle.md` và `pet.md`.

## 1. Phạm vi & biến thể
- **Đứng thở / Idle thường:** nhịp thở đều, có độ trễ chuỗi hông → ngực → vai → đầu → tay/prop.
- **Thế thủ (Guard / Combat Idle):** trọng tâm thấp, mở ngực về camera game, vũ khí sẵn sàng (`idle.md#guard-pose`).
- **1-pose ngắm (Aim Idle):** giữ trục ngắm ổn định, chuyển động thở rất nhỏ không làm rung tâm (`idle.md#one-pose-aim`).
- **Lơ lửng / Pet bay (Hover):** nhịp lên xuống mềm, thân/cánh/đuôi lệch pha rõ (`idle.md#hover-lag`, `pet.md#anim`).

## 2. Đầu vào bắt buộc
- Nhân vật + prop cầm tay (tay nào cầm, cầm 1 tay hay 2 tay).
- Góc camera game (top-down, side-scroll, 3/4).
- Độ dài loop & fps (thường 30–60 frame ở 30 fps; `F_cuối = F1`).
- P0 chuẩn của nhân vật (Idle là **pose gốc nối** cho mọi clip khác — chốt P0 rồi không tự ý đổi).

## 3. Công thức pha & timing chuẩn (loop 100%)
| Pha | Tỷ lệ frame | Easing | Mục tiêu diễn xuất |
|---|---|---|---|
| Hít vào (Inhale / Up) | 0% → 45% | ease-in-out | Ngực nở nhẹ, vai nâng rõ đọc được từ cam game, đầu/tay trễ 2–4 frame |
| Đỉnh thở (Peak hold) | 45% → 55% | mềm, không đứng chết | Giữ nhẹ đỉnh, chuỗi con (tay, vũ khí, đầu) tiếp tục đi nốt quán tính |
| Thở ra (Exhale / Down) | 55% → 95% | ease-in-out (dài hơn hít) | Hạ ngực/vai, trọng tâm chìm nhẹ, gối nhún rất khẽ nếu thế thủ |
| Khép vòng (Seam) | 95% → 100% | tiếp tuyến khớp `F1` | Mọi kênh `F_cuối = F1`, tangent mượt không khựng |

## 4. Trình tự dựng trong Frolvy
1. **Chốt P0:** kiểm tra ở cam game + top + side (vai cân, không vai lõm, trọng tâm trên chân đỡ, vũ khí đúng trục, ảnh cận bàn tay 2 góc nếu cầm prop).
2. **Blocking nhịp thở thân chính:** đặt key hông → cột sống/ngực → vai → đầu. Kiểm bằng mắt từ cam game xem có đọc ra "đang thở / đang sống" không (tránh thở nhỏ quá thành tượng).
3. **Tay & Prop:** giữ lực cầm chắc (không lỏng/xuyên cán); nếu hai tay đối xứng thì dùng `/mirror_arm` (chế độ cùng nhịp).
4. **Spline & Khép vòng:** kiểm độ trễ pha giữa ngực – vai – đầu – cổ tay (`timing_spline.md#loop`), chạy `loop_seam` nếu cần.
5. **Vải & phụ kiện:** làm sau cùng bằng `/clothphysics` (Idle vẫn cần khăn/vải sống mềm, không đơ cứng).

## 5. Bẫy hay gặp & Checklist trước khi gọi Director
- [ ] Đọc rõ nhịp thở ở **camera game** (không quá nhỏ cũng không nhún như đang tập thể dục).
- [ ] Bàn chân khóa chặt trên sàn, không trượt/lún (`legs_feet.md#floor`).
- [ ] `F_cuối = F1` trên mọi control, phát loop liên tục không giật seam.
- [ ] Ảnh cận 2 góc bàn tay cầm vũ khí sạch (cán nằm trong lòng tay, không xuyên ngón).
- [ ] Không còn lỗi trong `idle.md#qa-checklist`.

## 6. Tham chiếu sâu
- `idle.md#goals`, `#breath-recipe`, `#params`, `#errors`, `#qa-checklist`, `#guard-pose`, `#hover-lag`
- `pet.md#anim` | `timing_spline.md#loop`
