---
name: anim3d_shoot_reload
description: "Làm anim 3D loại Bắn & Nạp đạn (Shoot, Reload: súng lục, súng trường 2 tay, súng trống đạn, súng dài/hỏa mai, nỏ, cung) trong Frolvy: chung P0 giữa Shoot và Reload, recoil sắc + hồi tâm, khóa trục nòng, thao tác nạp đạn mượt không xuyên. Dùng khi dựng hoặc sửa clip Shoot / Reload 3D."
---

# /anim3d_shoot_reload: Bắn & Nạp đạn 3D (Shoot / Reload)

Áp dụng cùng quy trình chung `/animation`. Luôn đọc `CORE.md` trước; bài học chi tiết ở `.claude/skills/animation/knowledge/details/shoot_reload.md` và `props_weapons.md`.

## 1. Phạm vi & biến thể
- **Shoot (đơn / liên thanh):** chung P0 với Aim Idle & Reload (`shoot_reload.md#shared-p0`); giật tức thì 1–2 frame → hồi tâm nhanh, giữ trục nòng đọc rõ ở cam game.
- **Reload (băng đạn, trống đạn, nạp từng viên, lên dây nỏ):** tháo → bỏ/lấy đạn mới → lắp → lên đạn/khóa nòng → về đúng P0 ngắm (`shoot_reload.md#reload-minimal`, `#reload-barrel-locked`).
- **Cầm súng 2 tay:** tay cò ổn định, tay đỡ bám đúng ốp lót tay không rời/xuyên (`arms_hands.md#two-hand-gun`).

## 2. Đầu vào bắt buộc
- Loại vũ khí & cơ chế nạp đạn (băng rời, trống xoay, thông nòng, kéo dây), xương phụ trên súng (cò, băng đạn, khóa nòng, trống).
- Góc camera game (side-scroll, top-down, 3/4) và hướng ngắm chuẩn.
- P0 ngắm chuẩn (dùng chung cho cả Idle ngắm, Shoot và Reload).

## 3. Công thức pha & timing chuẩn

### Shoot (ngắn, 8–18 frame ở 30 fps)
| Pha | Tỷ lệ | Easing | Mục tiêu diễn xuất |
|---|---|---|---|
| Phát bắn / Giật (Recoil) | F1 → F2–F3 | cực gấp (linear / ease-out) | Nòng giật ngược + hếch lên theo lực súng, vai/ngực đẩy nhẹ ra sau (**không lấy đà trước khi bắn**) |
| Hấp thụ lực (Settle) | 20% → 45% | ease-out | Cổ tay & vai hãm lực giật, đầu giữ vững ánh nhìn vào mục tiêu |
| Hồi tâm (Recover) | 45% → 100% | ease-in-out | Đưa nòng về đúng trục ngắm P0, hơi vượt nhẹ 1–2° rồi khóa chết tại P0 |

### Reload (30–75 frame ở 30 fps)
| Pha | Tỷ lệ | Mục tiêu diễn xuất |
|---|---|---|
| Nghiêng súng / Mở khóa | 0% → 20% | Nghiêng súng vừa đủ để cam game nhìn thấy rõ thao tác nạp |
| Tháo / Bỏ đạn cũ | 20% → 40% | Tay phụ tháo băng/mở trống rõ ràng, súng có phản lực nhẹ khi rút |
| Lắp đạn mới | 40% → 70% | Đưa băng/đạn vào dứt khoát, có cú nhấn nhẹ ("tách") làm súng nhúc nhích theo |
| Lên đạn & Về P0 | 70% → 100% | Kéo khóa nòng / đóng trống → trả súng về đúng P0 ngắm |

## 4. Trình tự dựng trong Frolvy
1. **Chốt P0 ngắm dùng chung** cho cả Shoot và Reload (kiểm góc Top xem nòng có ngắm thẳng mục tiêu không: `props_weapons.md#gun-aim`).
2. **Shoot:** key recoil ngay F2–F3 (không anticipate), kiểm độ giật theo loại súng (súng lục giật cổ tay, súng dài/shotgun giật cả vai & thân).
3. **Reload:** blocking từng mốc thao tác tay phụ ở chế độ **stepped trước rồi mới sang spline** (`shoot_reload.md#stepped-to-spline`) để kiểm soát đường đi tay không xuyên nòng/thân súng.
4. **Kiểm ảnh cận 2 góc** ở P0, frame chạm băng đạn, frame kéo khóa nòng (`shoot_reload.md#trigger-hand`).
5. **Vải & phụ kiện:** làm sau cùng bằng `/clothphysics`.

## 5. Bẫy hay gặp & Checklist trước khi gọi Director
- [ ] Shoot và Reload dùng **cùng 1 P0** (đầu & cuối khớp khít nhau).
- [ ] Shoot **không có pha lấy đà** trước phát bắn; hướng nòng ở góc Top đúng trục ngắm.
- [ ] Tay cò đúng vị trí, ngón tay & tay phụ không xuyên thân súng/băng đạn (có ảnh cận 2 góc).
- [ ] Scale xương băng đạn/đạn không bị lỗi khi ẩn/hiện (`shoot_reload.md#gun-bone-scale`).
- [ ] Ở cam game nhìn thấy rõ thao tác nạp đạn (không bị lưng hoặc vai che kín).

## 6. Tham chiếu sâu
- `shoot_reload.md#shared-p0`, `#trigger-hand`, `#reload-minimal`, `#stepped-to-spline`, `#reload-barrel-locked`
- `arms_hands.md#two-hand-gun` | `props_weapons.md#gun-aim`, `#grip-drum`
