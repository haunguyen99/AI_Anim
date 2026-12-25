---
name: anim3d_interact
description: "Làm anim 3D loại Tương tác & Sinh hoạt (thao tác máy / công nhân, nhặt đồ, mở rương, kéo/đẩy, mang vác, Emote / Celebrate / Defeat) trong Frolvy: tiếp xúc tay-vật thể chính xác, trọng lượng vật mang, đọc rõ hành động từ camera game. Dùng khi dựng hoặc sửa clip Interact, Work, Carry hoặc Emote 3D."
---

# /anim3d_interact: Tương tác, Công việc & Emote 3D

Áp dụng cùng quy trình chung `/animation`. Luôn đọc `CORE.md` trước; bài học chi tiết ở `.claude/skills/animation/knowledge/details/other_types.md#other` và `props_weapons.md`.

## 1. Phạm vi & biến thể
- **Thao tác máy / Công nhân (Work loop hoặc one-shot):** gạt cần, bấm nút, vặn van, sửa chữa, đào/chặt — thường nhìn từ góc **trên cao nhìn lưng / isometric** nên biên độ vai, khuỷu và thân phải đủ rõ để đọc được hành động.
- **Nhặt / Đặt / Mang vác (Pickup / Carry):** cúi người giữ trọng tâm trên chân, cảm nhận rõ sức nặng vật khi nhấc lên (nén hông → kéo lên → giữ gần trọng tâm).
- **Kéo / Đẩy (Push / Pull):** thân nghiêng ngược lực, chân đạp trụ rõ ràng, tay khóa chặt vào điểm tiếp xúc.
- **Emote / Celebrate / Defeat:** diễn xuất cảm xúc rõ nét, đọc được hình thể ngay trong 1 giây không cần cận mặt.

## 2. Đầu vào bắt buộc
- Vật thể tương tác (kích thước, chiều cao so với sàn, điểm đặt tay, nặng hay nhẹ).
- Góc camera game (đặc biệt lưu ý nếu nhìn từ phía lưng nhân vật — cần mở góc vai/khuỷu để không bị lưng che mất tay).
- Loop hay one-shot; có nối với Idle P0 không.

## 3. Công thức pha & timing chuẩn (ví dụ Nhặt / Thao tác)
| Pha | Tỷ lệ frame | Easing | Mục tiêu diễn xuất |
|---|---|---|---|
| Tiếp cận / Với tay (Reach) | 0% → 25% | ease-in-out | Đầu nhìn mục tiêu trước 2–3F → thân nghiêng/cúi → tay vươn tới điểm chạm |
| Tiếp xúc & Tạo lực (Contact / Effort) | 25% → 55% | nén rồi dứt khoát | Tay khóa đúng điểm vật; nếu vật nặng thì hông hạ thêm, vai căng rõ trước khi vật nhúc nhích |
| Thực hiện / Kéo lên (Action) | 55% → 80% | theo trọng lượng | Nâng/gạt/thao tác đọc rõ ở cam game, thân phối hợp theo chứ không chỉ cử động cánh tay |
| Hoàn tất / Về thế (Settle) | 80% → 100% | ease-out | Lắng nhịp về Idle P0 (one-shot) hoặc khép vòng về `F1` (work loop) |

## 4. Trình tự dựng trong Frolvy
1. **Đặt vật thể mốc (prop / proxy):** luôn đặt đúng chiều cao và vị trí vật tương tác trong scene trước khi key tay, không ước lượng bằng mắt.
2. **Đầu & Ánh nhìn dẫn trước:** cho đầu/ngực quay hướng về vật tương tác trước tay 2–4 frame để có ý định sống động (`torso_head.md#head`).
3. **Khóa tay IK tại điểm tiếp xúc** trong suốt pha đẩy/kéo/nâng để tay không trượt khỏi vật.
4. **Kiểm từ camera game:** nếu cam nhìn sau lưng, tăng biên độ nghiêng vai/thân và tách khuỷu ra ngoài silhouette để người chơi thấy rõ nhân vật đang làm gì.
5. **Vải & phụ kiện:** làm sau cùng bằng `/clothphysics`.

## 5. Bẫy hay gặp & Checklist trước khi gọi Director
- [ ] Ở **camera game** (kể cả góc sau lưng), nhìn ra ngay nhân vật đang làm gì (không bị thân che mất thao tác tay).
- [ ] Tay không trượt khỏi tay cầm / bề mặt vật thể và không xuyên vào vật.
- [ ] Vật nặng có cảm giác trọng lượng thật (nén hông, tốc độ nhấc chậm hơn vật nhẹ).
- [ ] Bàn chân khóa chắc sàn, trọng tâm không đổ mất thăng bằng khi cúi/với.
- [ ] Ảnh cận 2 góc bàn tay tại điểm tiếp xúc vật sạch sẽ.

## 6. Tham chiếu sâu
- `other_types.md#other` | `props_weapons.md#prop-penetration`, `#heavy-prop-lever`
- `torso_head.md#head`, `#open-to-camera` | `legs_feet.md#weight-shift`
