# Rig, lưới, weight

Mục: [Dựng nhanh](#dựng-nhanh-từ-thư-mục-layer) · [Xương](#xương) · [Mắt, mày, miệng](#mắt-mày-miệng) · [Lưới](#lưới) · [Weight](#weight) · [Tay hai mảng](#tay-hai-mảng) · [Vải, dây, tóc](#vải-dây-tóc) · [Vật cầm, vật cứng](#vật-cầm-vật-cứng) · [Kiểm rig](#kiểm-rig)

## Dựng nhanh từ thư mục layer

`tools/spine/rig_kit.py` + mẫu [examples/stand_rig_cfg.py](../examples/stand_rig_cfg.py): khai bảng xương theo toạ độ concept, layer nào cứng, layer nào có lưới + hàm weight; bộ máy tự cắt ảnh, dựng lưới bám viền, tính IK `bendPositive`, giữ anim đang có. Đã kiểm dựng lại giống hệt rig được duyệt 2026-12-23. In "px ngoài lưới" phải ~0.
- Chọn hàm weight: `chain` dọc một chuỗi · `chains` vải nhiều dải · `fan` cánh nhiều nan · `field` cổ + đuôi chung gốc, chuỗi cong mạnh · `path` chân thú liền ảnh · `geo` đuôi / tóc cong chữ S.
- Sau khi rig và sau khi dựng anim: `tools/spine/mesh_check.py <json> --anim <a>` (mọi frame) và `--pose arm_R1=45,…`: 0 lật. Đã so với runtime: lệch < 1 px, có tính IK 2 xương và noScale.
- IK bị runtime bỏ qua khi xương trong IK có `inherit` khác normal; `measure` in góc local nên vẫn báo 0°, xem bằng `pose`.
- Áo choàng rộng: 3 dải × 3 đốt, trộn dải theo nghịch đảo khoảng cách mũ 3 (`Rig.chains`), gốc thuộc chest: 128 đỉnh, bay ±9° không rách.
- Tóc trước một lưới: khoanh vùng từng lọn đuôi, trong vùng weight dọc lọn và tắt dần ở 24–46 px ngang, ngoài vùng 100 % đầu.

## Xương

- **Gốc skeleton** đặt ở điểm game dùng để căn (đầu ngón tay chạm nút, giữa đáy thân…).
- **Xương `dir`** giữa `root` và phần chính: xoay cả cụm quanh gốc. Mọi hướng dùng chung key, chỉ khác góc `dir`. Bản lật lấy đối xứng theo **trục nhìn** (gốc → tâm khối ảnh), không theo trục xương.
- **Thứ tự**: cha đứng trước con. Thứ tự slot = thứ tự vẽ. Hiệu ứng để slot + xương riêng dưới `root`, không nằm dưới `dir`.
- **Tên**: tiếng Anh, chữ thường, rõ vai trò (`hand`, `finger1..3`, `ring`, `dir`). Không đổi tên / xoá xương đang được anim, slot, mesh tham chiếu; thật cần thì sửa đủ mọi chỗ (`skeleton_set`).
- **Ma trận local** = `T · R · S`, độ, ngược chiều kim đồng hồ, y hướng lên; ảnh y hướng xuống nên phải đổi trục.
- **Con của xương xoay 90°** (hip / spine / chest dọc): trục X local = DỌC, trục Y local = −X thế giới. Dời lên xuống ghi vào X; scale dọc là `sx`. Lỗi này làm ngực trượt ngang nhiều vòng . Kiểm bằng `pose` thế giới, không đọc số local.
- **Chuỗi** (ngón tay, đuôi, tóc): 3 đốt, tỷ lệ khoảng 0.35 / 0.30 / 0.35; đốt sau cong nhiều hơn đốt trước.
- Đo khớp từ ảnh: trọng tâm alpha ở dải đầu và cuối mỗi part, hoặc ranh giới màu (da / cổ áo). Vẽ xương đè lên ảnh PSD để tự kiểm trước khi gửi.
- **Vật bám đất**: xương gốc ở đáy để squash bám đất. Vật nổi: vòng sóng / gợn / bóng phản chiếu là con của xương vật.
- Vật lăn: chỗ sáng / bóng tối để slot riêng trên xương không xoay.
- **Rig theo mẫu người dùng gửi**: làm theo cấu trúc của mẫu (số xương, cặp xương, viền dày chỗ nào), rồi mới thêm ctrl tổng.

## Mắt, mày, miệng

- **Trục xương mắt / mày: không đặt tay góc mặt, không để trục thẳng đất** (nhân vật cầm vali 2026-11-04, lỗi lặp lại, lệch ~35°).
  - Đo từ ảnh mắt nhắm / mí nhắm: điểm tối của đường mi → PCA → hướng chính. Trục X xương mắt = vuông góc đường mi, hướng lên. Mày dùng trục mắt cùng bên.
  - Script in góc đo được và `assert` khi không ra đường mảnh (dài / dày > 4, |góc| < 45°).
- Xương mắt / mày / miệng / mũi trên mặt nghiêng: rotation local 0 theo `head`, `head` đi dọc đường giữa mặt. Chi tiết miệng, mũi `noScale`: `skillidle` mục 2.
- **Con ngươi + mask** : attachment `clipping` ở slot ngay trước con ngươi, ngược chiều kim đồng hồ, toạ độ local xương mắt, `end` = slot con ngươi.
  - Vùng mask = **vùng hở mắt**: không phải da (r − b < 60) và không phải đường mi (độ sáng > 135), vùng lớn nhất, lấp lỗ, `approxPolyDP` 0.5 px (36–39 điểm). Chỉ lấy trắng sáng thì hở ở mí.
  - Mask không được trùm ra đường mi: co vào 1 px, không nới.
  - Con ngươi = region, xương ở tâm lòng trắng = nhìn thẳng người chơi. Mask chỉ cho con ngươi, không lên layer mí.
- Có ảnh mí nhắm đè lên mắt mở: slot mí trống ở setup; lúc nhắm bật mí và tắt ảnh mắt mở + con ngươi.
- Không có ảnh mắt nhắm: mắt là region ở xương con của head, trục X dọc mắt (PCA), chớp = scaleX 100 % → 8 % (2F), giữ 1F, mở 3F. Mắt bị vật khác che thì neo xương ở mép che.
- **Miệng nằm trong mesh đầu**: 3 xương (môi dưới + 2 mép), lưới dày quanh môi. Vùng weight mép là **elip lệch lên**, ăn cả chân ria (lõi 30 % bán kính = 100 %, giảm mượt ra viền). Chỉ 5 đỉnh > 50 % thì cười 6 px vẫn không thấy.
- **Mày**: lõi = đường bao mày (100 %), da quanh mày giảm dần ra 30–75 px (tắt trong 12 px thì lưới đè lên nhau khi nhíu 13 px), thêm vòng điểm thứ hai. Nhân (1 − mặt nạ tóc) để không kéo tóc. Gốc xương ở tâm mày thật.

## Lưới

- Người dùng muốn **bám sát viền như Trace nhưng ít điểm** (lính có khăn: lưới đều phủ ảnh và bản 70 đỉnh đều bị trả lại). Bản được duyệt: `approxPolyDP` eps 3.5–4.5 px trên alpha nới 2 px, cạnh ≤ 110–140 px, khoảng 1 điểm trong mỗi đốt (khăn 4 đốt: 24 viền + 4 trong).
- Mép cong nhỏ, dải ruy băng: eps 1.3, cạnh ≤ 30 px, lọc tam giác bằng mask nới 4 px (eps 2.5 / cạnh 60 làm dải răng cưa).
- **Phần không anim = region**; phần anim: điểm viền ở đường cắt ngang khớp + điểm trong chỉ ở xương / điểm ngăn (cờ / thuyền: "phần nào không anim thì mesh vuông ít point… điểm trong không tự tiện thêm dày đặc").
- Lưới không được cắt vào ảnh (đếm điểm ảnh ngoài lưới = 0).
- Delaunay của OpenCV có thể sót cạnh viền ở chỗ lõm: chèn điểm giữa vào cạnh sót rồi chia lại.
- Đỉnh `hull` đi trước, `edges` theo đường bao.
- Giảm lưới giữ weight sơn tay: `spine_edit.remesh` rồi `spine_edit.apply_mesh` (weight nội suy). Còn ~55–60 % điểm vẫn giữ hình, phình < 2 % (người đứng nửa thân: 964 → 566 điểm).
- Đổi số đỉnh thì timeline `deform` cũ của attachment đó bị bỏ: kiểm trước khi đổi lưới mesh đang có deform.
- Đá quý / viên cứng trên vải: một weight cho cả viên (giá trị tại tâm) + vòng 10 điểm quanh viên, không thì viên méo.

## Weight

- Đỉnh = `[số xương, (idx, x, y, w)…]`, x, y trong không gian xương ở setup. Tổng = 1, bỏ w < 0.01.
- Đổi dần bằng smoothstep dọc xương và theo khoảng cách ngang; chặn phần không được kéo theo (đốt ngón bên cạnh).
- Weight tự động của Spine Live: exp(−(d − d_min) / mềm), mềm = 0.05 × cỡ mesh, làm mượt 1 lần, tối đa 4 xương.
- **Weight không lan** : mỗi đỉnh tối đa 2 xương kề, phần cứng gán xương tĩnh. Hai bên ranh giới động / cứng đặt **hàng điểm ngăn** (lùi 4 px, 100 % phần cứng). Đo rò: điểm ảnh phần cứng có weight động nội suy > 3 % phải ~0.
- Vùng theo màu (nơ trên nắp hộp): mặt nạ bằng k-means màu ruy băng, so sắc màu bỏ độ sáng, đóng lỗ, làm mờ mép thành weight. Weight theo độ cao đơn thuần làm góc thân nắp nhô theo.
  - Bao lồi gộp nhầm mặt nắp dưới nơ. Mặt nạ đúng: mỗi cột lấy mọi điểm trên điểm nơ thấp nhất, chỗ trùng màu thì khoanh tay, vòng cạnh ranh giới dọc chân nơ (điểm cách ~38 px, 100 % ctrl nắp).
- **Lấp lỗ mặt nạ phải loang từ viền ảnh đã đệm 1 px.** Loang từ (0, 0) khi góc ảnh thuộc vùng màu thì cả layer thành "lỗ" → sai 100 % weight . Sau bind luôn in tổng weight theo xương.
- Màu giống nhau nhầm vùng: đầu ống quần xanh tối bị coi là giày → bàn chân dính lên đùi . Lấy vùng thấp nhất.
- **Layer nằm SAU thân** (chân, đuôi tách riêng) dùng CÙNG hàm weight với thân, xương riêng tối đa 50 %, không thì hở khe khi thân nghiêng.
- **Thân dưới dính hông**: xương chân mất weight dần khi lên gần hông (`fade`).
- **Phần mềm trong mesh lớn không thấy chuyển động**: đếm đỉnh ăn > 50 % của xương đó. Quá ít thì thêm lưới (tóc người đứng nửa thân: bước 18 px, weight đầy từ 35 % dài xương), rồi mới tăng biên độ.
- Cổ tay: chuyển weight trong ~12 px qua mép da / cổ áo.

## Tay hai mảng

Bắp tay / cẳng tay là layer riêng (người đứng nửa thân 2026-11-18, qua 3 lần sửa):
- Vai đặt ở đầu layer bắp tay (sâu trong áo), không ở mép vai thấy được.
- Mảng bắp tay chỉ ăn chest + bắp tay, không ăn cẳng tay.
- Mảng cẳng tay: chỉ **chỏm khuỷu quanh tâm khớp** theo bắp tay, chuyển **tròn** (100 % trong 12 px, hết ở 55 px). Chuyển dọc trục cẳng tay làm tay áo gãy khúc. Thêm vùng giữ tròn 15 → 45 px ở nếp trong khuỷu nếu mảng phủ khe nền.
- Không dùng "xương gần nhất" khi bắp tay chạy chéo qua mảng cẳng tay.
- Kiểm: xoay riêng từng khớp ±20° cả hai chiều, cắt cận khuỷu.

## Vải, dây, tóc

- Khăn / áo choàng: chuỗi 3–4 đốt, lưới bám viền ít điểm. Weight chuỗi = tent theo vị trí chiếu lên đường gấp khúc.
- Dải băng bị cắt đôi: 2 mesh, hai nửa chồng 4 px, chỗ cắt giấu dưới nơ; kiểm nơ che kín mép bằng alpha > 200. Đầu dây gắn xương neo đứng yên, chỉ gập ở chỗ khuất.
- Nơ phồng: **một ctrl translate** hợp hơn chuỗi quai ("chỉ cần 1 ctrl… kéo translate lên trên là giả được hiệu ứng núng nính"). Số ở `cases.md#giftbox`.
- Cánh / chong chóng quay: xem `cases.md` (trực thăng).

## Vật cầm, vật cứng

- **Vật cứng = ít xương** (vật bị gắp: "cán chỉ cần 1 xương"). Chỉ chia đốt khi vật thật sự uốn. Weight cứng 100 % tới sát chỗ nối rồi chuyển trong ~70 px.
- **Cầm súng**: hai bàn tay là con của xương `gun`, mỗi tay một IK 2 xương, target là bàn tay. Súng thành ctrl kéo cả hai tay. Tư thế gốc khác PSD thì gắn ảnh theo tư thế PSD, giải IK ở tư thế mới.
- Chân: target IK ở cổ chân dưới `root`, bàn chân là con của target.
- **Vật cầm phải dính tay**: hai bàn tay trễ riêng thì cán "bay lên". Thêm xương `pole` = trung bình phần trễ hai bàn tay; mép cuộn cờ 100 % `pole`, chỉ vải mới overlap.
- Đích IK nên là xương riêng (`wrist_*`, con của grip) để bàn tay trễ thêm mà cánh tay không đuổi theo.
- Phụ kiện gắn (lưỡi lê): đầu xương ở chốt gắn thật trên ảnh.

## Kiểm rig

- `rig_demo` + `snap`; bẻ thử từng khớp bằng bản sao `trial.py`. Bẻ thử ±25° cũng để tìm chiều dương / âm của xương.
- Xem ảnh **toàn thân**, không chỉ vùng vừa sửa; phóng to chỗ nối ở frame đỉnh biên độ.
- **Soát lật / đè lưới**: với mọi mesh, mọi frame, so diện tích có dấu từng tam giác với setup. Tỉ lệ < 0 = lật, < 0.2 = sắp đè. In tam giác tệ nhất.
- Sau khi thêm / bớt xương: mỗi đỉnh tính theo từng xương bind ở setup phải ra cùng một điểm (lệch < 1 px).
- **Thêm xương khi người dùng đã sửa lưới**: thêm ở cuối danh sách, hoặc vá file và đánh lại chỉ số; chỉ tính lại weight mesh cần đổi từ đỉnh hiện có.
