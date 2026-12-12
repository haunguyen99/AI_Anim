# Stick — spinning_sweep_right: phân tích từ ref (nháp, chờ anh duyệt)

Ref: `scythe_anim_game_20260714_011823.mov` (48F, 30 fps, cam game nhìn xuống 3/4, nhân vật cầm lưỡi hái bằng tay phải, tay trái buông). Ảnh cắt: `ref/sheet_crop_every2.png`, `ref/sheet_fast.png`.
Chỉ lấy chuyển động cán + thân; lưỡi hái thay bằng gậy Stick (đầu rồng). Pose đầu = pose cuối = idle hiện tại (giữ nguyên).

Hướng (nhìn từ cam game, nhân vật idle quay mặt về phía cam): tay phải nhân vật = bên TRÁI màn hình.

| Frame ref | Pha | Cán / đầu gậy | Thân |
|---|---|---|---|
| 0 | Idle | cán chúc xuống trước, đầu gậy thấp, hơi lệch phải màn hình | idle |
| 0–14 | Gom lực (anticipation) | đầu gậy hạ thấp và kéo dần sang bên tay phải nhân vật (trái màn hình) | hông / ngực xoay dần sang phải, trọng tâm hạ nhẹ |
| 15–19 | Xoay lên (whip-up) | cán vòng nhanh ra sau đầu: f16 cán sau đầu hướng phải màn hình, f18 đầu gậy bên phải màn hình, f19 đầu gậy qua đỉnh đầu | thân quay nhanh (spin-up), tay phải kéo cán lên cao |
| 20–28 | Đỉnh / giữ | cán nâng chéo, đầu gậy cao phía sau-phải nhân vật (góc trên-trái màn hình), trôi chậm | thân vặn hết cỡ về bên phải, nặng chân |
| 29–31 | Bắt đầu quét | đầu gậy lướt qua sau đầu (trên-trái → trên → phải) | hông dẫn, ngực theo sau trễ vài frame |
| 32–35 | QUÉT (active) | cán nằm ngang, đầu gậy sang bên TRÁI nhân vật (phải màn hình), vung hết tầm | thân xoay mở sang trái, cánh tay phải duỗi |
| 36–40 | Quét xuống / dừng | đầu gậy hạ xuống trước-trái, giảm tốc | thân xoay về, trọng tâm hạ |
| 41–47 | Hồi về | cán về chúc xuống trước như idle | ổn định về idle (f47 ≈ f0) |

Overlap: hông → ngực → vai → cánh tay → cán; vải (khăn, váy) trễ sau thân.

## Đề xuất key blocking (stepped), khung 0–48
f0 (idle, giữ) · f10 gom lực · f16 xoay lên · f22 đỉnh (giữ tới f28) · f32 quét ngang · f36 quét xuống · f41 hồi · f48 (= idle, vòng lại pose f0)

## Chưa chắc / cần anh quyết
- "Quét sang phải" = quét ngang qua phía sau đầu như ref (đầu gậy đi từ phải nhân vật sang trái), đúng không?
- Số frame giữ 48F như ref, hay gọn / dài hơn?
- Một lượt xoay thân (quay đầu hướng về sau) hay chỉ vặn thân ~90–120° như ref?

## Blocking thử v1 (2026-12-12)
File: Stick/anim_hero_stick_spinning_sweep_right.fv, 0–48F, stepped, key: 0 (idle giữ), 10, 16, 19, 22 (giữ tới 28), 28, 32, 36, 41, 48 (= idle).
Cách dựng: mỗi key đặt hông/ngực (root, spine, chest, neck) rồi dò tay phải FK (vai/khuỷu/cổ tay) cho cán gậy đúng hướng + cao thấp theo ref; tay giữ gần hông. Camera `camera2` = cam game nhìn xuống 40° (tạo thêm trong scene).
Hướng đầu gậy theo ref (độ, 0 = về phía cam, + = sang trái nhân vật): 10:-45, 16:-30, 19:125, 22:232, 28:225, 32:90, 36:50, 41:8.
Chưa kiểm: giải phẫu tay/cổ tay từng key, chân khi xoay, góc top, tóc/khăn/váy. Chưa làm spline.

## Chỉnh nhịp v1.1 (2026-12-12)
Bản trước chỉnh nhịp: `Stick/..._bak_truoc_sua_nhip.fv` (pose tay do anh sửa, key 0/10/16/19/22/28/32/36/41/48, nội suy spline).
Nhịp theo ref: gom lực đỉnh ~f14-15; xoay nhanh f15→f20 (5F); giữ f20–28 (8F); quét f29–35, mạnh nhất f30→32; dừng ~f36–40; về idle f47.
Đổi: key f16→15, f19→18, f22→20, f41→40 (pose giữ nguyên). Tất cả key về stepped. Key mới: 0,10,15,18,20,28,32,36,40,48.
Chưa làm: key chuyển f30 (đầu gậy lướt sau đầu), key f17.

## Chỉnh nhịp v2 — đo từ ref (2026-12-12)
Đo năng lượng chuyển động từng frame của ref (ffmpeg + so khung, cắt quanh nhân vật):
- f0–6: gom lực nhanh (đỉnh tốc độ f3), f6–15 trôi chậm (~1/3 tốc độ). Tới ~62% đường đi ở f2, 81% ở f6, 92% ở f10.
- f16–20: xoay nhanh (tốc độ gấp 2–3 lần các pha khác), tới đỉnh ở f20–21.
- f21–29: giữ, trôi nhẹ (đầu gậy 277° → 262°).
- f30–32: bứt phá (262° → 107° trong 3F), f32–38 quét đều (~12°/F), f39 tới điểm vượt đà (-31°), f40–41 giữ.
- f42–47: về idle, xong ở f45–47.
Key sau chỉnh: 0, 5, 15, 18, 20, 29, 31*, 32, 34*, 36, 39, 44*, 48 (*= key trung gian mới, nội suy giữa hai pose kề). Bản trước: ..._bak_truoc_sua_nhip.fv (key 0/10/16/19/22/28/32/36/41/48).
Chưa làm: pose riêng cho f17 (giữa cú xoay), f30 (lướt sau đầu), f40–41 (giữ vượt đà).
