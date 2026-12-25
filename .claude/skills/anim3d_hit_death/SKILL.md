---
name: anim3d_hit_death
description: "Làm anim 3D loại Trúng đòn (Hit), Choáng (Stun loop), Hất văng (Knockback) và Ngã / Chết (Death) trong Frolvy: phản lực tức thì không lấy đà ở Hit, nhịp lảo đảo loop ở Stun, trọng lượng và tiếp đất sạch ở Death. Dùng khi dựng hoặc sửa clip Hit, Stun, Knockback hoặc Death 3D."
---

# /anim3d_hit_death: Trúng đòn, Choáng & Chết 3D

Áp dụng cùng quy trình chung `/animation`. Luôn đọc `CORE.md` trước; bài học chi tiết ở `.claude/skills/animation/knowledge/details/other_types.md#hit`, `#death` và `physics.md`.

## 1. Phạm vi & biến thể
- **Hit (nhẹ / nặng / theo hướng trước-sau-trái-phải):** phản ứng tức thì khi trúng đòn, ngắn (10–20F ở 30 fps), hồi nhanh về Idle P0 để không khóa điều khiển người chơi lâu.
- **Stun / Dizzy (loop):** lảo đảo, trọng tâm mất ổn định, đầu/vai gục lắc, khép vòng `F_cuối = F1`.
- **Knockback / Knockdown:** bật lùi rõ lực hất, chân rời sàn hoặc trượt lùi rồi gượng đứng/ngã.
- **Death (ngã chết):** mất lực đột ngột → đổ sập theo trọng lực → chạm sàn có nảy nhẹ (bounce) → nằm im hẳn (settle), không xuyên sàn.

## 2. Đầu vào bắt buộc
- Hướng lực đánh (trước mặt, ngang, hất lên) và mức độ nặng/nhẹ.
- Có dùng vật lý/ragdoll hỗ trợ cho Death không (`physics.md#falls`, `#ragdoll-in-clip`) hay key tay hoàn toàn.
- Prop khi chết: giữ trên tay hay rơi xuống sàn (nếu rơi cần kiểm va chạm sàn).

## 3. Công thức pha & timing chuẩn

### Hit (10–20F ở 30 fps)
| Pha | Tỷ lệ frame | Easing | Mục tiêu diễn xuất |
|---|---|---|---|
| Giật trúng đòn (Impact) | F1 → F2–F3 | cực gấp (**KHÔNG lấy đà!**) | Điểm trúng đòn (ngực/đầu) bật giật ngược ngay lập tức theo hướng lực; tay & đầu kéo trễ 1–2F |
| Đỉnh bật (Peak recoil) | 15% → 35% | ease-out | Thân ưỡn/ngả tối đa, vai co, chân trụ gồng (hit nặng có bước lùi nhẹ) |
| Hồi thế (Recover) | 35% → 100% | ease-in-out | Thu trọng tâm, ngẩng đầu lấy lại nhịp, về đúng Idle P0 |

### Death (25–50F ở 30 fps)
| Pha | Tỷ lệ frame | Easing | Mục tiêu diễn xuất |
|---|---|---|---|
| Mất lực / Bật ngửa | 0% → 25% | nhanh | Đầu gối khuỵu hoặc thân bật theo lực kết liễu |
| Rơi tự do (Fall) | 25% → 65% | tăng tốc trọng lực (ease-in) | Trọng tâm rơi nhanh dần về sàn, tay chân kéo trễ phía sau |
| Chạm sàn & Nảy (Impact + Bounce) | 65% → 82% | đập dứt khoát + nảy nhỏ | Phần nặng (hông/lưng/gối) chạm trước, đầu/tay/vũ khí chạm trễ 2–4F rồi nảy rất nhẹ |
| Lắng chết (Settle) | 82% → 100% | giảm tốc về đứng hẳn | Cơ thể nằm thả lỏng, không xuyên mặt sàn Y = 0 |

## 4. Trình tự dựng trong Frolvy
1. **Hit:** tuyệt đối bỏ pha anticipation; đặt pose bật mạnh nhất ngay F2–F4. Đảm bảo phần thân trên giật trước, đầu và tay có độ trễ để nhìn ra cú va chạm thật.
2. **Stun:** giữ trục trọng tâm chao đảo theo hình số 8 hoặc lắc ngang, khép vòng loop `F_cuối = F1` mượt.
3. **Death:** chặn bằng khối trọng tâm rơi tăng tốc (không rơi đều tốc độ như phao); kiểm từng bộ phận (gối, hông, vai, đầu, tay, vũ khí) ở mặt phẳng sàn `Y = 0` để không xuyên đất hoặc lơ lửng.
4. **Vải & phụ kiện:** làm sau cùng bằng `/clothphysics` (đặc biệt với Death cần vải phủ lên sàn gọn, không xuyên sàn/xuyên thân).

## 5. Bẫy hay gặp & Checklist trước khi gọi Director
- [ ] **Hit không có lấy đà** trước khi giật (lỗi phổ biến nhất khiến hit trông giả).
- [ ] Cột sống & cổ không bị bẻ gãy quá giới hạn giải phẫu ở đỉnh giật (`torso_head.md#spine-chain`).
- [ ] **Death rơi có gia tốc trọng lực**, chạm đất có thứ tự bộ phận (hông/gối → vai → đầu/tay), không đập cả người như tấm ván.
- [ ] Ở frame cuối Death, **0 mesh xuyên sàn `Y = 0`** và không lơ lửng; vũ khí nằm hợp lý.
- [ ] Hit nối sạch về Idle P0; Stun khép vòng loop mượt.

## 6. Tham chiếu sâu
- `other_types.md#hit`, `#death` | `physics.md#falls`, `#impacts`, `#ragdoll-in-clip`
- `torso_head.md#spine-chain` | `legs_feet.md#floor`
