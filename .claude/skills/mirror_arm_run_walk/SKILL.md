---
name: mirror_arm_run_walk
description: "Copy tay trái sang tay phải cho clip chạy / đi (run, walk) với tay phải lệch nửa chu kỳ, để hai tay vung ngược nhau (tay này ra trước thì tay kia ra sau): lật theo trục riêng của khớp phải, copy cả Scapula + IKWrist + PoleArm, nội suy mượt, giữ biên độ và nhịp. Dùng khi người dùng gõ /mirror_arm_run_walk, hoặc nói \"copy tay trái sang phải lệch nửa chu kỳ\", \"hai tay vung ngược nhau\", \"tay phải đối pha với tay trái\", \"alternate arms\" cho run / walk."
---

# /mirror_arm_run_walk: đối xứng tay trái → phải, lệch nửa chu kỳ

Người dùng chốt 2026-11-26 (clip chạy). Cùng lệnh với skill `mirror_arm`, thêm `shift`. **Đọc `mirror_arm/SKILL.md` trước**: tìm cửa sổ, quy tắc kênh, tuỳ chọn, bẫy. Dưới đây chỉ là phần khác.

## Nguồn

- Tay trái là bản **đã hoàn chỉnh**. Người dùng có thể vừa chỉnh một pose: lấy bản hiện tại, không dựa vào số cũ. Không sửa tay trái, thân, hông, chân.
- Tay trái nên đang IK. Tay FK lệnh vẫn chạy nhưng **chưa dùng thử với `shift`**: kiểm kỹ và báo.

## Bước làm

1. Tìm cửa sổ và kiểm scene như `mirror_arm` bước 1.
2. **Độ lệch:** chu kỳ N = frame cuối − frame đầu (F15 = F0 → N = 15). `shift = N / 2` (15 → 7.5; walk 30 → 15). Số lẻ được: lệnh nội suy Catmull-Rom tuần hoàn.
3. **Kiểm khô:** `mirror_arm(api, 'L', dry=True, shift=7.5)`. "REFUSED" thì dừng và báo.
4. **Sao lưu tay phải cũ:** đọc `CTL_IKWrist_R`, `CTL_PoleArm_R`, `CTL_Scapula_R`, `CTL_ArmSwitch_R.fkIk` mọi frame, lưu `/tmp`. Lệnh không tự làm việc này.
5. **Làm:** bỏ `dry=True`. IKWrist + PoleArm + Scapula cùng một độ lệch. Lệnh in biên độ và frame đỉnh / đáy (không có kiểm "đường cong trùng" khi có shift).
6. **Đo và báo bằng lời:**
   - biên độ trước–sau hai tay (bàn tay so với vai) lệch ≤ ~3%;
   - đỉnh và đáy cách nhau khoảng nửa chu kỳ (tay trái ra trước F1 thì tay phải ~F8);
   - tay duỗi tối đa < 100% tầm với (Hero 29,4 + 23,4 cm);
   - frame cuối nối frame đầu;
   - lên–xuống so với vai của tay phải có thể khác trái vì nhịp bob thân không dời theo (độ cao trong thế giới thì bằng nhau). Báo thẳng.
7. **Không lưu file.** Người dùng nói "lưu" → bản mới. Nói xấu → hoàn tác bằng bản sao lưu ở bước 4 rồi đo lại.

## Việc đi kèm (khi người dùng nói)

- **Làm mượt quanh một pose vừa chỉnh** (vd F8): giữ nguyên frame đó, lấy phần lệch của nó so với đường mượt (nội suy bậc ba từ 2 frame mỗi bên), chia cho 2 frame kề (50%) và 2 frame xa hơn (15%). Sửa tay trái xong thì chạy lại bước 5.
