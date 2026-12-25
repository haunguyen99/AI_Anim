# Pet (game thủ thành): rig + anim trong Frolvy
Gom từ pet chó máy, pet tắc kè, pet rùa, đổi mesh v2 (11/2026). Xuất FBX và lỗi Unity: `export.md#frolvy-unity`, `#root-motion-mismatch`, `#pet-chốt`. Rig chi tiết: skill `/frolvy_rig`.

## anim
- **Mọi Pet bay lơ lửng** (người dùng 2026-11-11; GDD ghi "nhún nhảy 4 chân" nhưng user chỉnh lại): không khoá chân, không tiếp đất. Root hover ~0,12 m, nhún nhẹ; IK chân / tay ngay dưới thân, thả lủng lẳng, trễ pha 1–2F. Attack lao tới, không có frame chạm đất.
- User đang làm Pet: `tools/legacy_3d/pet_frolvy_tidy.py --loop 60` chạy nền (đóng bản cũ cùng clip, mở .fv mới nhất, cổng từ 9900, không đóng cửa sổ có `*`). Trạng thái WorkAI: `tools/legacy_3d/workai_pet_sync.py`.
- Lưỡi / má (pet tắc kè): má phồng bằng key scale joint Cheek; lưỡi thụt bằng tz đốt 1 (−0,20), bắn ra +0,25 kèm sz 1,22.
- Nhiều đuôi mà muốn cụp: không xoay tay từng đuôi (chồng chéo). Làm một control quạt khép cả chùm thành một bó, rồi hạ cả bó ra sau, ~15° dưới ngang. Đuôi cuộn: đặt joint theo trọng tâm từng vòng cắt.

## rig
- Mesh không xương: đặt joint tay phải làm `.fvfit` rồi `load_fit_skeleton` (scene có joint từ create_joint thì `build_rig` từ chối). Mesh nằm nghiêng: xoay rồi freeze.
- Chân 4 con thú: mũi bàn chân sau hướng +Z (chỉ ra sau thì IK / roll sai). Skin chia theo vùng z; gần đường giữa ưu tiên thân (không thì bụng bị chân ăn, cạnh giãn ×5–10); vùng mơ hồ loan theo cạnh mesh, làm mịn 2–3 lượt. Mũ, balo = mảnh cứng; tai / đuôi / ăng-ten = chuỗi.
- Trục control: Head / Neck / Spine X = gật (+X cúi), Y = quay ngang; vai Z = vung trước / sau; bên L đảo dấu Y, Z.
- **Control nhỏ gọn** (user: "control to, rối"), pet cao 1,1 m: Root 0,86, Main 0,8, Head 0,72, tay / chân 0,2–0,34, IK 0,16, pole 0,1–0,12.
- Sau `bake_keys` lên DEF_* phải xoá key DEF_*, nếu không Base dính pose frame 0. Bẫy `set_key`, rig ma: `user_blocking.md#frolvy-bẫy-key`.

## đổi-mesh — Thay mesh cho Pet đã có anim
- So mesh cũ / mới bằng số (đỉnh, mảnh rời, bbox, UV) TRƯỚC khi giao việc: bắt được file quay ngược 180°, mesh gộp / tách mảnh.
- Bind trong file rig sạch rồi chép key sang (`save_anim` → `apply_anim`), so từng kênh từng frame; không bind lại trong file có key.
- Tự kiểm: đổi frame xem pose gốc có đứng yên (đường cong chết giữ giá trị lệch), xem texture trên viewport (Frolvy hiện PNG / TGA lật dọc: bản flipV chỉ để xem). Nói rõ phần chưa kiểm trong Unity.
