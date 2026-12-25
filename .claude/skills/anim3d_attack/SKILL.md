---
name: anim3d_attack
description: "Làm anim 3D loại Tấn công cận chiến & Ném (Melee Attack: vũ khí nặng, đại kiếm, chùy, rìu, song đao, kiếm, ném dao/bom, đòn trong lúc đi) trong Frolvy: lấy đà, lực đánh, đường mũi vũ khí 3 góc, hit-stop, trọng lượng và hồi về Idle. Dùng khi dựng hoặc sửa clip Attack 3D."
---

# /anim3d_attack: Tấn công cận chiến & Ném 3D

Áp dụng cùng quy trình chung `/animation`. Luôn đọc `CORE.md` trước; bài học chi tiết ở `.claude/skills/animation/knowledge/details/attack.md` và `props_weapons.md`.

## 1. Phạm vi & biến thể
- **Đòn nặng (chùy, rìu, đại kiếm):** lấy đà sâu (hông & vai xoay mở), vũ khí kéo trễ theo thân, contact có hit-stop/nhún trọng lượng, hồi chậm (`attack.md#heavy-pose-notes`).
- **Đòn nhanh / Combo (song đao, kiếm ngắn):** lấy đà gọn, cung chém sắc (1–3 frame quét qua vùng trúng), điểm dừng dứt khoát trước khi nối đòn tiếp hoặc hồi Idle.
- **Ném (dao, lao, bom):** đổi trạng thái prop (cầm → tách tay tại frame thả), theo đà thân sau khi thả (`attack.md#throw-attack`).
- **Đòn khi đang đi (Walk-Attack):** thân dưới giữ nhịp bước, thân trên tách pha chém (`attack.md#walk-attack`).

## 2. Đầu vào bắt buộc
- Loại vũ khí (nặng/nhẹ, 1 tay/2 tay, vị trí cầm cán), góc camera game, tổng frame & frame trúng đòn mong muốn (nếu GD chỉ định).
- Pose Idle P0 (đầu và cuối clip phải nối sạch về Idle P0, trừ combo nối tiếp).

## 3. Công thức pha & timing chuẩn (1 đòn đánh mẫu)
| Pha | Tỷ lệ frame | Easing | Mục tiêu diễn xuất |
|---|---|---|---|
| Lấy đà (Anticipation) | 0% → 30% | ease-out vào đỉnh đà | Hạ trọng tâm, xoắn hông/ngực ngược chiều đánh, vũ khí kéo trễ, giữ nhẹ 1–2F để mắt người chơi kịp đọc |
| Ra đòn (Action / Swing) | 30% → 42% | cực nhanh (1–4F) | Hông dẫn trước → ngực → vai → tay → mũi vũ khí vung theo cung lớn rõ nét |
| Trúng đòn (Contact / Impact) | 42% → 50% | nén / hit-stop | Pose mạnh nhất ở cam game, đường lực (line of action) đổ trọn vào điểm trúng |
| Theo đà (Follow-through) | 50% → 65% | giảm tốc mạnh | Vũ khí đi quá điểm dừng nhẹ rồi hãm (vũ khí nặng hãm chậm, có độ bật lại) |
| Hồi về Idle (Recover) | 65% → 100% | ease-in-out (dài hơn ra đòn) | Thu vũ khí có trọng lượng, bước chân về đúng P0, settle nhẹ ở cuối |

## 4. Trình tự dựng trong Frolvy
1. **Chốt chuỗi ảnh Key Pose + GIF** (luồng A/C) trước khi dựng 3D.
2. **Blocking 5–6 key chính:** Idle P0 → Đỉnh lấy đà → Breakdown giữa cung chém → Contact → Follow-through → Idle P0.
3. **Kiểm lực & cung chém bắt buộc (`attack.md#force-check`):** chụp **3 góc (cam game, top, side)** vẽ/kiểm line of action và quỹ đạo mũi vũ khí ngay từ bước Blocking — thiếu lấy đà, lực hoặc trọng lượng là **lỗi mức A**.
4. **Bàn tay & cán vũ khí:** kiểm ảnh cận 2 góc ở P0, đỉnh lấy đà, frame Contact và bất kỳ mốc đổi tay cầm nào (`props_weapons.md#grip-mitten`, `#axe-grip`).
5. **Spline & Polish:** cẩn thận bẫy mất lực khi chuyển stepped → spline (`timing_spline.md#blocking-to-spline`); thêm breakdown giữ cung chém không bị cắt thẳng; thêm overshoot và trọng lượng thân.
6. **Vải & phụ kiện:** làm sau cùng bằng `/clothphysics`.

## 5. Bẫy hay gặp & Checklist trước khi gọi Director
- [ ] Có hình kiểm **line of action + đường mũi vũ khí ở 3 góc** (cam game, top, side).
- [ ] Ảnh cận 2 góc bàn tay cầm vũ khí sạch, không xuyên ngón, lưỡi đúng hướng.
- [ ] Pha ra đòn sắc (không bị spline làm mềm mất lực); pha hồi dài và có trọng lượng hơn pha đánh.
- [ ] Prop không xuyên thân/vai/chân ở mọi frame (`props_weapons.md#prop-penetration`).
- [ ] Frame đầu và frame cuối khớp Idle P0.

## 6. Tham chiếu sâu
- `attack.md#goals`, `#recipe`, `#force-check`, `#qa-checklist`, `#heavy-pose-notes`, `#frolvy-attack`
- `props_weapons.md#heavy-prop-lever`, `#prop-penetration`, `#axe-grip` | `timing_spline.md#blocking-to-spline`
