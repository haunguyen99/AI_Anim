---
name: anim3d_locomotion
description: "Làm anim 3D loại Di chuyển (Walk, Run, Sprint, Strafe, Jump, Dash, Turn, Start/Stop) trong Frolvy: lịch tiếp xúc chân, khóa chân không trượt, nhịp bob hông, vung tay đối pha (/mirror_arm). Dùng khi dựng hoặc sửa clip di chuyển 3D cho nhân vật game."
---

# /anim3d_locomotion: Di chuyển 3D (Walk / Run / Jump / Dash)

Áp dụng cùng quy trình chung `/animation`. Luôn đọc `CORE.md` trước; bài học chi tiết ở `.claude/skills/animation/knowledge/details/other_types.md#locomotion` và `legs_feet.md`.

## 1. Phạm vi & biến thể
- **Walk / Run / Sprint (loop):** chu kỳ 2 bước (trái + phải), có thể làm tại chỗ (in-place) hoặc root motion theo yêu cầu engine.
- **Strafe (ngang / lùi):** giữ thân trên mở về hướng ngắm/camera, chân bước chéo không va nhau.
- **Jump (Takeoff / Air-Loop / Land):** tách rõ 3 đoạn hoặc 1 clip có điểm nén → bật → đỉnh → rơi → tiếp đất nhún.
- **Dash / Dodge / Turn:** bứt tốc ngắn, line of action nghiêng mạnh theo hướng lao, phanh dứt khoát.

## 2. Đầu vào bắt buộc
- Tốc độ chạy/đi trong game (m/s) hoặc biên độ bước, in-place hay root motion.
- Độ dài chu kỳ (vd Run 15–18F, Walk 24–30F ở 30 fps) và góc camera game.
- Prop đang cầm (tay cầm vũ khí nặng vung ít hơn tay tự do).

## 3. Công thức pha & timing chuẩn (Walk / Run 1 chu kỳ 2 bước)
| Pha | Tỷ lệ chu kỳ | Trọng tâm (Hông) | Chân & Vai |
|---|---|---|---|
| Contact 1 (chân phải chạm) | 0% | Trung bình | Chân phải duỗi trước, chân trái đẩy sau; vai xoắn ngược hông |
| Down (nén trọng lượng) | 12% | Thấp nhất | Gối phải gập đỡ lực, chân trái nhấc gót |
| Passing (lướt qua) | 25% | Đang nâng | Chân phải trụ thẳng, chân trái co lướt qua |
| Up / Push-off (đẩy bật) | 38% | Cao nhất | Mũi chân phải đẩy bật, chân trái vươn ra trước |
| Contact 2 → Up 2 (bước trái) | 50% → 88% | Đối xứng 0% → 38% | Đảo vai trò chân trái ↔ phải, khép vòng ở 100% = 0% |

## 4. Trình tự dựng trong Frolvy
1. **Hông & Chân trước:** đặt lịch tiếp xúc chân (`legs_feet.md#steps-contacts`), khóa bàn chân IK khi chạm sàn để không trượt hoặc lún (`legs_feet.md#floor`, `#foot-lock`). Kiểm hướng đầu gối ở mọi frame (không vặn/gãy).
2. **Thân trên & Xoắn đối nghịch:** hông xoay theo chân trụ, ngực/vai xoắn ngược lại; thân nghiêng về trước theo tốc độ (Walk nhẹ, Run rõ, Sprint mạnh).
3. **Đầu:** giữ ổn định hướng nhìn (giảm xóc so với nhịp bob hông).
4. **Tay:** dựng hoàn chỉnh một tay (thường tay trái) trước; nếu hai tay tự do vung ngược nhau thì dùng `/mirror_arm` **chế độ lệch nửa chu kỳ** (`shift = N / 2`). Nếu một tay cầm vũ khí nặng thì giữ biên độ vung riêng theo trọng lượng vũ khí.
5. **Spline & Khép vòng:** kiểm quỹ đạo mũi chân, cổ tay, hông mượt không khựng ở seam `F_cuối = F1`.
6. **Vải / tóc / phụ kiện:** làm sau cùng bằng `/clothphysics`.

## 5. Bẫy hay gặp & Checklist trước khi gọi Director
- [ ] Chân chạm sàn không trượt, không lún, không đứt khớp cổ chân (`legs_feet.md#foot-detach`).
- [ ] Gối không giật / xoắn 180° ở pha passing (`legs_feet.md#ik-twist-180`).
- [ ] Tay không duỗi quá 100% tầm với ở điểm vung xa nhất; không tự ý lật theo mặt phẳng ngực khi thân đang xoắn.
- [ ] Đường hông có nhịp bob + đẩy ngang (weight shift) rõ, không đi như trượt băng.
- [ ] Seam loop `F_cuối = F1` mượt tuyệt đối.

## 6. Tham chiếu sâu
- `other_types.md#locomotion` | `legs_feet.md#steps-contacts`, `#weight-shift`, `#hip-height`, `#foot-lock`
- Skill đi kèm: `/mirror_arm` (chế độ đối pha `shift = N/2`).
