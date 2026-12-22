# Skin, constraint, IK, clipping, draw order, bẫy JSON 4.2

Mục: [Bẫy JSON](#bẫy-json-spine-42) · [Nhiều skin](#nhiều-skin-trong-một-skeleton) · [IK](#ik) · [Inherit](#inherit) · [Ẩn hiện, draw order](#ẩn-hiện-draw-order-clipping)

## Bẫy JSON Spine 4.2

- **Curve ghi thời gian (giây) và giá trị TUYỆT ĐỐI**, không phải tỉ lệ 0–1. Mỗi kênh 4 số `[cx1, cy1, cx2, cy2]`; translate / scale có 2 kênh nên 8 số; `"stepped"` giữ nguyên. Curve đặt ở key **đầu** của đoạn.
- Key xoay dùng `value`, không phải `angle`. (bóng nảy `_v1` sai cả hai chỗ.)
- Nhân khoảng dời theo tỉ lệ thì nhân cả tay cầm curve, chỉ các **giá trị** (vị trí lẻ 1, 3 trong mỗi nhóm 4 số), không nhân thời gian.
- **Thời gian key làm tròn XUỐNG**: `math.floor(f / fps * 1e5 - 0.5) / 1e5` (`anim_kit.ktime`). `round(t, 4)` cho 2/30 → 0.0667, muộn hơn frame → đổi ảnh / stepped trễ 1 frame.
- **Mesh có weight lưu theo SỐ THỨ TỰ xương.** Chèn xương giữa danh sách: cộng 1 mọi chỉ số ≥ chỗ chèn trong `vertices` của MỌI mesh có weight; xoá thì trừ 1. Quên là thân / tay / chân méo nát (2026-11-03). An toàn nhất: thêm ở cuối danh sách.
- Kênh tách `translatex` / `translatey`, `scalex` / `scaley`, `shearx` / `sheary` dùng key `{time, value, curve}`. Xoá / sửa phải xét cả hai dạng.
- Khoảng nghỉ cuối loop: `cleanUp` khi export **xoá key giữ ở cuối** → anim ngắn lại. Đặt **event** cuối (`loop_end`), không dùng key giữ. `export_spine.py` tự thêm.
- Một đoạn bezier dài bị runtime chia 9 đoạn thẳng → giật trên đường bay dài. Lấy mẫu theo frame rồi `key_reduce`.
- Multiply + PNG không PMA: xem `psd-asset.md#tách-psd`.
- Import báo "Multiple attachments have the same name": default và skin có attachment trùng tên. Để default chỉ chứa phần dùng chung.

## Nhiều skin trong một skeleton

Đã dùng cho hộp quà 7 mẫu và rương 3 mẫu.
- Nhiều mẫu cùng bố cục → **1 skeleton + N skin**; attachment cùng tên trong mọi skin (`path: gift3/nap`). Weight mesh tính riêng theo hình từng mẫu.
- Mẫu có phần lệch vị trí lớn (nơ cao / thấp ~125 px) hoặc nhịp riêng → **skin bone**: `bones[].skin: true`, liệt kê trong `skins[].bones`.
- **Chép anim sang skin bone**: transform constraint của skin (`skins[].transform`), `local` + `relative`, offset = −setup xương nguồn, mix 1. Animator chỉ key bộ chính.
- Skin bone không làm được slot bone: slot gắn xương chính, ảnh thành **mesh 4 điểm weight 100 %** vào skin bone.
- Skin default trống: player báo "Animation bounds are invalid" nếu chưa chọn skin; bản xuất KHÔNG có skin `default` → trong Unity phải đặt `initialSkinName`.
- Sửa xương dùng chung thì mọi skin đổi theo; xương riêng phải chép từng skin. Chép xong đo lại khớp nối ở **từng** skin.
- Lệnh xem: `snap / pose / measure --skin <tên>`, `render_spine.py --skin <tên>`.

## IK

- IK luôn giải lại góc: xương trong chuỗi IK không key xoay được, key tay cầm IK. IK chỉ có timeline mix / bend nên bấm vào không thấy key.
- Cần curve xoay cho cánh tay: đo góc thế giới mỗi frame qua `pose`, ghi key xoay (`key_reduce` 0.05°), đặt mix IK = 0.
- Tay theo mốc **góc** (FK) khi có phần khuất sau áo: IK theo điểm cổ tay từng bắt bắp tay xoay 54° .

## Inherit

- `noScale`: con không ăn scale của cha (cổ, vai, mũi). `onlyTranslation` làm mũi không xoay theo đầu.
- `noRotationOrReflection` (giỏ treo): trong anim phải key xoay = góc thế giới tay đã xoay thêm, không thì trôi khỏi tay.
- Scale + xoay chuỗi spine / chest đẩy con ở xa: bù bằng dời, hoặc bỏ xoay thân.

## Ẩn hiện, draw order, clipping

- Đổi thứ tự vẽ giữa anim: timeline `drawOrder`, đổi lúc hai vật còn ở xa nhau. Kiểm bằng `snap`.
- Đổi mặt / mắt: key `attachment` kèm scale `stepped` ở frame trước, kẻo ảnh mới bị bóp dở khi nội suy.
- Người dùng không muốn thêm slot / timeline attachment (rương): giấu nắp trong bằng scale 0.05 sau nắp ngoài rồi scale lên.
- Clipping con ngươi: `rig-mesh-weight.md#mắt-mày-miệng`.
- Vật rơi khỏi màn: mờ rồi chặn thời gian mô phỏng (t ≤ 0,75 s), kẻo khung `snap` phình vài nghìn px.
