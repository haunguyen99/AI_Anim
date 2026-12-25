# Vải đã duyệt của team: mốc và tham số học được

Đo 2026-12-16 trên 40 file anim gốc hero song đao (chỉ đọc). Thu: `tools/cloth/research/cloth_ref_run.py`. Phân tích: `python3 tools/cloth/research/cloth_ref_analyze.py [__sim]` (`__sim` = cùng thước đo cho file máy làm). Khớp tham số: `tools/cloth/research/cloth_fit.py collect|grid|report`.

## 1. Tính cách vải team

- Key **dày mỗi frame**. Một bộ vải dùng chung, cóp qua các hero.
- **Khăn (ScarfA, ScarfB) rất sống**: đầu khăn lệch 13–60 cm trong khung ngực.
- **Váy điềm tĩnh**: 1–3°/frame (Run 5–6, Death 5–15). Bản máy từng làm ngược: khăn chỉ 0,5–0,75 × biên độ, váy 1,2–1,8 × biên độ và 1,2–2,5 × độ/frame.
- Trễ so với thân 1–3 frame (Hit 3, Stun 1, Run 3, Move 3–6). Đảo chiều mỗi giây: khăn Hit 5, Move 7, Stun 1–2, Idle 0,2; váy Hit 3–4, Stun và Idle ≈ 0. Không quá 7 lần/giây.

## 2. Bảng mốc theo loại clip

a = biên độ (độ), s = độ/frame lớn nhất, e = đầu vải lệch (cm).

| Clip | frame | ScarfA a / s / e | ScarfB a / s / e | Váy a / s |
|---|---|---|---|---|
| Idle (Book idle_v2, loop) | 41 | 31 / 3 / 17 | 22 / 2 / 13 | 9–11 / 1; Front 20 / 2 |
| Hit (Book hit) | 15 | 42 / 19 / 36 | 35 / 9 / 25 | 8–16 / 2–3 |
| Stun (Book stun, loop) | 77 | 33 / 5 / 20 | 38 / 6 / 18 | 6–22 / 1–3 |
| Death (Book dead) | 31 | 58 / 18 / 53 | 58 / 12 / 62 | 42–61 / 5–15 |
| Revive (Book revive_v2) | 29 | 32 / 8 / 31 | 42 / 9 / 49 | 0–30 / ≤ 6 |
| Run (Book run_V2, loop) | 21 | 60 / 17 / 32 | 58 / 17 / 35 | 16–20 / 5–6; Front 48 / 13 |
| Move (Hammer Move_v2, loop) | 31 | 54 / 20 / 38 | 23 / 9 / 18 | 29–40 / 6–10; Front 83 / 31 |
| Attack (Book attack_V2) | 49 | 116 / 68 / 52 | 58 / 30 / 51 | 21–58 / 3–20 |
| Skill (Book skillfv_V2) | 83 | 74 / 28 / 54 | 86 / 23 / 51 | 20–50 / 5–10 |

Ra ngoài khoảng thì chỉnh biên độ (`amp`), không chỉ tần số.

## 3. Lò xo khớp vải team tới đâu

Mô hình: lò xo tự do không va chạm, tần số đốt k = f0 · r^k. 10 clip (Book 7, Hammer 3), so hướng từng đốt. FK dựng lại đầu vải trùng `DEF_*End` 0,00 cm (Euler Rz·Ry·Rx).

| Loại | Tần số theo đốt (Hz) | ζ | gain | Tương quan TB |
|---|---|---|---|---|
| Khăn A (4 đốt) | 10 · 10 · 10 · 10 | 1,0 | 0 | 0,38 |
| Khăn B (3 đốt) | 5 · 6,3 · 7,8 | 0,8 | 0 | 0,36 |
| Váy (2 đốt) | 3 · 6 | 0,3 | 8 | 0,16 (ngang nhiễu) |

- Dùng làm **điểm xuất phát**, không phải chuẩn. So sánh: `PARAMS_LOOP` 0,12 / 0,31 / 0,08; preset `soft` 0,07 / 0,08 / 0,03.
- Vùng 4–10 Hz, ζ 0,6–1,0 cho kết quả gần như nhau: dữ liệu **không xác định được tần số**. Váy gain 8 ăn theo nghiêng thân, không đáng tin.
- Theo loại clip (khăn A / khăn B / váy): idle, stun 0,23 / −0,03 / 0,20; hit, dead, revive, attack 0,54 / 0,37 / 0,00; run, move, Left / Right 0,30 / 0,56 / 0,30. Số clip đạt ≥ 0,5: 3, 4, 2 trên 10. Không có một độ trễ cố định.
- Chọn bộ tốt nhất riêng từng clip cũng chỉ 0,51 / 0,62 / 0,59. Hồi quy tuyến tính từ điểm treo kém hơn lò xo (0,05–0,24).
- Lý do lệch: váy theo chân chứ không theo điểm treo; vải nhẹ có chuyển động vẽ tay; team chỉnh tay tránh xuyên; sim không có xoắn đốt.
- Chỉ đúng cho rig Hero_Rig_V2. Chuỗi dài khác thì tần số co theo ~1/√L (đề xuất vật lý, **chưa đo**).

## 4. Biên độ đích theo năng lượng thân

Biên độ (độ RMS mỗi đốt) = sàn + hệ số × gia tốc điểm treo (cm/s² RMS, chia 1000; hàm `energy()` trong `tools/cloth/research/cloth_fit.py`):

| Loại | Sàn | Hệ số | R² |
|---|---|---|---|
| Khăn A | 13,3 | 2,9 | 0,63 |
| Khăn B | 9,5 | 3,1 | 0,43 |
| Váy | 5,3 | 1,9 | 0,20 |

- Tính biên độ đích của clip mới, chỉnh `amp` tới khi bằng đích. Không có hệ số `amp` cố định (0,05–1,0; khăn A idle / hit cần 1,7–3,7).
- **Sàn** là phần "sống" lò xo không sinh ra: khăn idle của team vẫn lắc 9–13° dù gia tốc chỉ 14–22 cm/s². Idle cần cộng sóng nền (đề xuất, **chưa thử**: sin 0,2–0,5 Hz, lệch pha theo đốt). Váy idle chỉ ~3–4°.
