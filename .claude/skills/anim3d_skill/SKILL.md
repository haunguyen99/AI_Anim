---
name: anim3d_skill
description: "Làm anim 3D loại Skill / Cast phép / Charge (gồng lực) / Ultimate / Triệu hồi / Showcase trong Frolvy: build-up đọc rõ ở cam game, điểm kích VFX sắc nét, pose đọng (hero pose) và hồi về Idle. Dùng khi dựng hoặc sửa clip Skill, Cast, Ultimate hoặc Showcase 3D."
---

# /anim3d_skill: Skill / Cast / Ultimate / Showcase 3D

Áp dụng cùng quy trình chung `/animation`. Luôn đọc `CORE.md` trước; bài học chi tiết ở `.claude/skills/animation/knowledge/details/other_types.md#skill` và `attack.md`.

## 1. Phạm vi & biến thể
- **Cast phép / Buff / Triệu hồi:** gom năng lượng (build-up) → bung phép tại frame kích VFX rõ ràng → giữ pose phép ngắn → hồi Idle.
- **Charge (Gồng lực — có thể tách loop):** vào thế gồng → loop gồng (rung nhẹ toàn thân + năng lượng dồn) → bung đòn.
- **Ultimate:** biên độ lớn, đường nét cơ thể kịch tính hơn đòn thường, có khoảnh khắc pose đọng (hero hold) để người chơi cảm nhận uy lực.
- **Showcase / Victory:** mở mặt & vũ khí tối đa về phía camera trình diễn, nhịp điệu rõ ràng và kết ở pose đẹp (hoặc loop cuối).

## 2. Đầu vào bắt buộc
- Mô tả kỹ năng & **frame kích VFX** (nếu có VFX đi kèm — đặt điểm release trùng frame VFX).
- Đạo cụ (trượng, sách phép, vũ khí) và vị trí phát sáng/phát chiêu (đầu trượng, lòng bàn tay, ngực).
- Góc camera game (hoặc camera UI/Showcase), tổng số frame, nối về Idle P0 hay dừng ở pose cuối.

## 3. Công thức pha & timing chuẩn
| Pha | Tỷ lệ frame | Easing | Mục tiêu diễn xuất |
|---|---|---|---|
| Gom lực (Build-up / Anticipation) | 0% → 35% | chậm dần vào đỉnh (ease-out) | Thu người hoặc giơ cao trượng/tay gom năng lượng, silhouette nén chặt tạo tương phản |
| Đỉnh nén (Peak Hold) | 35% → 42% | giữ mềm (living hold) | Giữ căng 2–4F, đầu/tay/vũ khí rung hoặc đẩy nhẹ thêm vài độ để người xem kịp "thấy sắp nổ" |
| Bung chiêu (Release / VFX) | 42% → 52% | bùng nổ nhanh (2–4F) | Mở tung ngực/tay/trượng theo đúng hướng chiêu, đặt **frame kích VFX** sắc nét |
| Pose đọng (Hero Hold) | 52% → 70% | giảm tốc mềm | Duy trì dư chấn năng lượng, vai/vũ khí lắng xuống nhẹ theo quán tính |
| Hồi về Idle (Recover) | 70% → 100% | ease-in-out | Thu tay/trượng có trọng lượng, nối êm về Idle P0 |

## 4. Trình tự dựng trong Frolvy
1. **Chốt ảnh Key Pose + GIF** (đặc biệt quan trọng với Skill/Ultimate để chốt silhouette & hướng bung phép trước khi dựng 3D).
2. **Blocking các mốc cảm xúc:** Idle P0 → Đỉnh gom lực → Bung chiêu (Release) → Hero Hold → Idle P0. Đảm bảo độ tương phản hình khối giữa "nén" và "bung" đọc được ngay trong 1 giây ở cam game.
3. **Đồng bộ điểm phát chiêu:** kiểm quỹ đạo đầu trượng / lòng bàn tay phải đi theo cung đẹp, không giật cục ở frame release (`timing_spline.md#prop-path-smoothing`).
4. **Spline & Polish:** tạo nhịp "chậm – giữ căng – bùng nổ – lắng" rõ rệt; tránh chuyển động đều đều mất kịch tính.
5. **Vải & phụ kiện:** làm sau cùng bằng `/clothphysics` (skill bung lực mạnh nên vải có sóng bung rõ ở pha release).

## 5. Bẫy hay gặp & Checklist trước khi gọi Director
- [ ] Silhouette ở đỉnh gom lực và đỉnh bung chiêu tương phản rõ trên **camera game**.
- [ ] Frame kích VFX rõ ràng, không bị trôi do overlap hoặc spline.
- [ ] Trượng / đạo cụ dài không bị giật đầu (`props_weapons.md#long-prop-flick`) và không xuyên thân/mũ.
- [ ] Ảnh cận 2 góc bàn tay cầm đạo cụ sạch ở P0, đỉnh gom lực và frame bung chiêu.
- [ ] Nếu là Ultimate / Cast nối về Idle: `F_cuối = Idle P0` êm, không giật về quá nhanh.

## 6. Tham chiếu sâu
- `other_types.md#skill` | `attack.md` | `props_weapons.md#long-prop-flick`, `#long-staff-mid-grip`
- `timing_spline.md#spacing`, `#inertia-layer`
