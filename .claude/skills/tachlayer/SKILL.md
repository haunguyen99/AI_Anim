---
name: tachlayer
description: Tách nhân vật hoặc vật 2D từ một ảnh concept phẳng thành PSD nhiều layer sẵn sàng rig Spine - lập bảng tách, dựng cơ thể bên dưới, vẽ lại từng phần đủ hình bằng gpt-image, tách trước / sau cho tay cầm vũ khí, giày, đai, tóc, mặt, rồi bẻ thử khớp. Dùng khi người dùng gõ /tachlayer, gửi concept và nói "tách layer", "tách bộ phận", "tách part để rig Spine", "bù phần bị che", "vẽ lại phần khuất", hoặc khoanh đỏ một bộ phận đã tách bị sai anatomy, sai tỷ lệ, viền bẩn.
---

# /tachlayer: từ concept phẳng tới PSD rig được

Người dùng là animator / artist. Trả lời tiếng Việt, gửi ảnh cho họ xem sau mỗi bản.
Đã duyệt hai ca: 2026-12-23, chibi mặc giáp cầm kiếm + khiên (46 layer, 6 bản; bản 1–5 bị trả vì sai thứ tự); 2026-12-24, chibi pháp sư tay không, áo choàng 7 dải (61 layer, qua ở bản đầu gửi; lúc diễn mới lộ lỗi, thành 65 layer). Cùng ngày chạy thử 5 loại khác (thú bốn chân, người tỷ lệ thật, pháp sư lơ lửng, quái to cầm búa hai tay, rồng có cánh): đi hết quy trình với 7–10 ảnh mỗi con, **chưa có người duyệt**. Khác khung chuẩn chỗ nào: [references/loai-nhan-vat.md](references/loai-nhan-vat.md), đọc TRƯỚC khi lập bảng tách.
Thêm 5 ca nhiều lớp (90–112 layer: người cưỡi thú, giáp samurai, pháp sư váy tầng, quỷ có cánh, cáo nhiều đuôi), nhịp idle duyệt ngay, **hình bị trả rồi mới duyệt** (2026-12-24/25, 2–6 bản sửa mỗi con): cổ, bàn tay cầm đồ, thứ tự lớp là ba chỗ tốn vòng nhất, soi chúng trước tiên.

Đọc thêm: [references/bai-hoc.md](references/bai-hoc.md) trước khi viết prompt gen hoặc khi bị trả bài. Trang web tách tay (Asset Split): `animation/knowledge/details/asset_split.md`. Có PSD của họa sĩ sẵn thì không dùng skill này, xem `spine2d/references/psd-asset.md`.

## Nguyên tắc
1. **Hiểu cơ thể trước, vẽ sau.** Mỗi layer là một vật thật, tiếp tục nằm dưới lớp che nó. Không bảo model "vẽ tiếp phần nhìn thấy".
2. **Không giao pixel cắt thẳng từ concept.** Mọi phần đều vẽ lại sạch, đủ hình, viền kín, rồi căn về đúng chỗ và đúng cỡ theo nét gốc.
3. **Chọn màu nền gen theo nhân vật** (`partkit.pick_key`): nền xanh lá ăn 62 % da xanh. Truyền cùng `key` cho `make_sheet` / `layout`, prompt, `cells` / `take`.
4. **Vật mặc quanh người = trước + sau.** Cái gì có thứ khác chui qua (giày, lỗ nách giáp, nắm tay cầm chuôi) thì tách hai lớp.
5. **Hiểu từng chi tiết trước khi động vào** (người dùng 2026-12-24): nó là gì, gắn vào đâu, nằm trên cái nào, nằm dưới cái nào, phần khuất cần vẽ lại là gì. Chưa trả lời được thì chưa gen, chưa vá.
6. **Tự soi trước khi gửi**: từng phần phóng to trên nền hồng, ảnh "chỉ lớp dưới", ảnh bẻ thử góc lớn. Nhìn toàn thân thấy ổn không có nghĩa là từng phần ổn.

## Quy trình

### 0. Kiểm máy (trước mọi việc, vài giây)
`.venv/Scripts/python.exe -I tools/asset_split/check_machine.py` rồi nói với người dùng: máy đang vẽ bù bằng gì, thiếu gì.
- **gpt-image** (đường chính): dùng chung địa chỉ + khoá API của team đã cấu hình cho Claude Code, không cài thêm. Máy đăng nhập Claude bằng tài khoản thường: đặt thêm cặp `GPT_IMAGE_*` theo lời lệnh kiểm in ra, không đổi cách đăng nhập. Khoá do người dùng tự dán vào file, không dán vào chat.
- **Codex**: dự phòng, chậm, từng ảnh một.
- **Chỉ có LaMa** (lấp theo vùng xung quanh, chạy trên máy, tự tải 208 MB): KHÔNG đủ để tách cả nhân vật, nên nối gpt-image trước. Đã biết hình phần khuất thì `tools/asset_split/lama.py fill <phần thấy.png> <hình đủ.png> --out ... --name <tên>`, nó tự xét: "được", "xem kỹ" (phóng to xem), hoặc "không" (không ghi ảnh). Phần "không" để trống, báo người dùng "cần vẽ tay hoặc máy có gpt-image", KHÔNG giao như đã xong. Dùng được tới đâu: `asset_split.md#lama`.
- **Chưa có gì**: dừng ở bước 2 (bảng tách, khung khớp) và nói rõ, đừng giao phần khuất lấp tạm. **Không tự tải mô hình khác** (rembg, BiRefNet, ISNet): một máy đã làm vậy (2026-12), chúng chỉ tách nền, kết quả tách kém.

### 1. Nhận việc (hỏi gộp một lần)
- Danh sách anim, có buông / đổi vũ khí không, có hạ khiên không, cỡ hiển thị trong game. Chưa có thì tạm tính idle + đánh và nói rõ.
- Số ảnh AI sẽ tốn (ước ~10 cho một nhân vật mặc giáp; mỗi ảnh ~1 phút). Ca đầu tốn 24 vì làm lại nhiều.
- Concept gửi tới model ảnh qua proxy của team; không đưa lên web demo ngoài khi chưa được đồng ý.

### 2. Bảng tách + khớp
- Viết bảng phân tích `work/asset_split/<doc>/parts.json` theo [examples/parts.json](examples/parts.json), mỗi chi tiết một dòng, nhìn concept phóng to mà điền (không suy từ tên layer):
  - `la`: vật gì, cấu tạo ra sao; không đọc ra thì ghi "chưa rõ" và hỏi · `gan_vao`: mọc / buộc / khâu / treo vào đâu;
  - `tren`: các lớp ngay dưới nó · `duoi`: các lớp đè lên nó. Suy từ cách vật được mặc thật, rồi đối chiếu nét: chỗ hai vật gặp nhau, viền của vật nào chạy liền thì vật đó ở trên;
  - `khuat`: bị cái gì che, hình thật đi tiếp thế nào (nối về đâu, viền và hoa văn có chạy tiếp). Câu này đưa thẳng vào prompt gen;
  - `cu_dong`, `goc`, `tam`: làm gì trong anim, xoay tối đa bao nhiêu, quanh điểm nào.
- `.venv/Scripts/python.exe -I tools/asset_split/part_table.py <parts.json>`: in thứ tự lớp suy từ bảng; báo "vòng trên-dưới" = vật vừa trên vừa dưới vật khác (dây quấn, tay cầm, lụa vòng người) → tách trước / sau. Tìm cả khe giữa hai lớp vải: cần lớp lót thì thêm dòng ngay ở bước này.
- Tên tiếng Anh, `_R` / `_L` theo **bên của nhân vật**. Khung chuẩn ở mục "Bộ layer".
- Tạo `work/asset_split/<doc>/part.json` theo [examples/part.json](examples/part.json): khớp + bán kính chi + trục xoay + layer gắn xương nào.
- `.venv/Scripts/python.exe -I tools/asset_split/partkit.py guide <part.json> --out <thư mục>` → mở `anat_overlay.png`, khớp phải nằm đúng vai / khuỷu / gối trên concept. Tay khuất: suy từ vai nhìn thấy, dài và dày bằng tay kia.
- Xoá nền concept: `engine.remove_bg(rgba, holes=mask)` xoá luôn lỗ nền kín (kẽ tóc, giữa dây cung và cung); mask = chỗ màu giống nền phải giữ (mắt, răng). Xoá thêm bóng đất. Khói / quầng sáng bị cắt cụt: không dùng ảnh này làm mẫu cho phần mờ. Chia vùng nhìn thấy cho từng phần (`engine.segment_regions` hoặc đa giác + watershed), xem ảnh tô màu rồi mới đi tiếp.

### 3. Cơ thể bên dưới (1 ảnh)
Gửi concept + `anat_guide.png`: cùng pose, cùng khung, bỏ hết giáp / vải / vũ khí / tóc phụ, mặc áo quần trơn sát người. Đè lên concept kiểm khớp. Sai pose thì gen lại, đừng đi tiếp. Bỏ được bước này khi concept đã lộ cơ thể (quái để trần, rồng) hoặc áo kín không chân.

### 4. Vẽ lại mọi phần (2–6 phần / ảnh)
- **Chọn kiểu sheet:** phần vuông vức → `make_sheet` 2×2 (ô 627 px); chi thon, thú nằm ngang, tà áo dài, mặt nhỏ → `layout` 1536×1024 hoặc 1024×1536 với ô tự do, mỗi ô một tỉ lệ (ngược lại là `take`). Phần to nhất một mình một ảnh. Mặt < 200 px trong concept: ô riêng phóng 4–5 lần, vẽ hai đầu cạnh nhau (mắt mở | mắt nhắm) trong một ảnh.
- **Nháp có gì model vẽ theo nấy:** chi bị che chỉ lấy HÌNH từ khung khớp, tô một màu trơn; đừng cắt pixel từ ảnh cơ thể (dính ngực, đùi khác). Bỏ bóng đổ của vũ khí khỏi nháp.
- `partkit.make_sheet` ba lần với **cùng khung**: nháp (phần nhìn thấy đã bào mép, hoặc khối chi cắt từ cơ thể), concept, cơ thể. Gửi cả ba qua `engine.run_gen(prompt, [nháp, concept, cơ thể], out, raw=True, size=...)` (`raw=True` giữ alpha thật của model). Dịch vụ chỉ trả các cỡ 1254×1254, 1536×1024, 1024×1536: phần chiếm cả khung chỉ được ~1× concept.
- Prompt phải có: đúng vị trí / cỡ / góc như nháp, phần nào CÓ, phần nào KHÔNG được vẽ, đầu khớp tròn trơn, viền tối liền, nền xanh lá phẳng. Câu mẫu theo từng loại ở `bai-hoc.md`.
- `partkit.cells` → `partkit.place(..., ref, vis)` (canvas gấp 2 concept). Đọc `after`: < 0,8 thì xem bằng mắt, hình đã khác nét gốc. Phần khuất hết không căn được: so cỡ với bên kia, không có bên kia thì ghi sẵn khung đích. Phần trơn màu (đùi, hông, lọn tóc) đừng đưa `ref`: ECC kéo sai tới 40 px; giữ vị trí ô rồi chỉnh theo mép. Phần dài (cổ, thân) so bề ngang từng đoạn, điểm cao vẫn có thể lệch cục bộ. Mắt nhắm: truyền `T` của đầu mắt mở.
- Mặt: gen đầu trọc, rồi một ảnh "chỉ nhắm mắt" từ chính đầu đó → tách lòng trắng, tròng, mi, mày, miệng, mắt nhắm.

### 5. Ghép + tự kiểm
- `partkit.bleed` mọi layer (khói / quầng sáng: `soft_part=True`), xuất `engine.export_psd` ra bản mới `_vN`, không đè bản người dùng đã xem.
- **Soi từng chi tiết** (người dùng 2026-12-24: "tự kiểm lại từng chi tiết so với concept đã đúng chưa, và chi tiết đó đã đủ để hỗ trợ cho rig và anim sau này hay chưa"):
  1. `part_table.py <parts.json> --layers <_layers>`: hết LỖI (ngược thứ tự, vật treo lơ lửng), xem từng NGHI (lớp dưới dừng ngay mép);
  2. `part_check.py <cut.png> <_layers> <parts.json> --out <thư mục>`: mở từng trang, mỗi hàng concept | ghép | đứng riêng | xoay hết góc hai chiều. Số `lệch` chỉ để xếp cái đáng xem lên đầu; hở ra lớp khác (không phải nền) máy không bắt được, phải nhìn;
  3. điền `dung` (đúng vật, hình, tỉ lệ, màu, viền, trên / dưới) và `du` (đầu khớp ăn sâu và tròn, xoay hết góc không lộ mép cắt, vật treo còn dính, đã tách trước / sau, vật mềm liền dải đủ chia đốt) trong `part_check.json`. Chưa đạt thì sửa, soi lại bằng `--only`. Không sửa được thì báo anim nào bị giới hạn.
- `partkit.py review <part.json> --layers <thư mục _layers> --out <thư mục> --tag vN`. Xem đủ:
  - `edges_*` (nền hồng): viền lem, răng cưa, mảnh thừa, vết cắt;
  - `layers_sheet_*` (cùng tỉ lệ): hai tay, hai chân có bằng nhau không, hình có đọc ra bộ phận thật không;
  - `bend_*`: tay 45°, chân 20–25°, đầu ±10°; bẻ 10° không lộ lỗi;
  - `compare_*` + IoU bóng (ca đã duyệt 0,986–0,99; năm ca thử 0,975–0,992; không chấm được phần khói);
  - **phóng to 5 lần** (bắt buộc, trước mọi ảnh khác): `tools/asset_split/closeup.py <concept> <vN_flat.png> --part part.json --out <thư mục> [--before v_cũ_flat.png] [--at x,y,r]`. Ở cổ, hai bàn tay, khuỷu, giày: viết ra "cái nào đè cái nào" và dáng có khớp không. Người dùng khoanh đúng các chỗ này ở 3 trong 5 nhân vật mà máy và người soi cỡ nhỏ đều báo đạt;
  - **thứ tự lớp**: `tools/asset_split/order_check.py <concept> <_layers> --out <thư mục> --suggest` (vài phút, chạy nền), xem `order_before_after.png` từng chỗ. Nhân vật nhiều lớp luôn có 5–15 cặp sai mà nhìn toàn thân không thấy;
  - ảnh chỉ lớp dưới (ẩn giáp, vải, tóc): người liền từ vai tới tay, hông tới chân.
- Đối chiếu bảng "Lỗi hay bị trả" dưới đây, rồi mới gửi. Gửi: sheet + ảnh ghép đặt cạnh nhau, ảnh bẻ thử, phần nào AI tự nghĩ ra, chỗ nào còn phải sửa tay.

### 6. Người dùng duyệt → rig
Bản duyệt thì không sửa nữa. Rig bằng `tools/spine/rig_kit.py` (mẫu `spine2d/examples/stand_rig_cfg.py`), khớp lấy từ `part.json`. Rig xong chạy `tools/spine/mesh_check.py <json> --anim idle` và `--pose` góc lớn: phải 0 lật (ba trong năm agent bỏ sót lật vì chỉ nhìn ảnh). Idle: `/skillidle`.

### 7. Bị trả hình sau khi đã có anim
Không dựng lại rig. Sửa ra PSD `vN+1`, rồi `tools/spine/swap_layers.py <rig.json> --old <vN>_layers --new <vN+1>_layers [--cfg rig_cfg.py] --like <bản chốt>.bak`: chỉ thay ảnh / lưới của layer đổi, xương và key không đụng tới. Quay lại bằng `tools/spine/live_video.py <rig.json> --own ...` (tự mở trang ẩn rồi tắt), soi lại đúng chỗ bị khoanh ở 3-4 frame. Mỗi lần chỉ chạy một nhân vật nặng: 5 việc cùng lúc làm máy tải gấp 4 lần, con nào cũng chậm.

## Bộ layer (người đứng mặc giáp, sau → trước)
`cape` · `hair_back` · `braid` · `skirt_back` · `arm_L_upper` `arm_L_fore` · `boot_*_back` · `shin_*` · `boot_*` · `waist` · `thigh_*` · `skirt_front` · `tabard` · `torso_back` · `upper_arm_R` · `torso` · `belt` `tasset` `pouch` · `cape_collar` `pauldron_R` `button` · `hand_R_palm` · vũ khí · `grip_shadow` · `hand_R_fingers` · `forearm_R` · `hair_side_L` · `head` · `eye_white_*` `iris_*` `lash_*` `eye_closed_*` (ẩn) · `mouth_*` · `brow_*` · `hair_front` · `shield`

Nhân vật không có món nào thì bỏ món đó. Phần không cử động riêng thì để liền.

## Lỗi hay bị trả
| Người dùng nói / khoanh | Nguyên nhân | Sửa |
|---|---|---|
| "sai tỷ lệ", "viền tách nền chưa sạch" | dùng pixel cắt từ concept; sheet phóng mỗi ô một cỡ | vẽ lại + `place`; `layer_sheet` cùng tỉ lệ |
| "cần hình dung phần bị che… mới đúng Anatomy" (bắp tay như viên kẹo, tay không cổ tay) | gen "vẽ tiếp phần thấy" | bước 2–3 trước khi gen |
| "bàn tay cần tách lớp để có cảm giác cầm vũ khí" | cả nắm tay một layer đè lên chuôi | lòng tay sau, ngón trước, bóng riêng |
| khoanh đai / cổ giày | vẽ như vật rời (vòng rỗng, ống chân nhọn) | vẽ như đang ôm người; miệng giày ra lớp sau |
| "tạo hình ban đầu đã sai" (người tỷ lệ thật, concept tự tạo; người dùng chưa nói rõ sai chỗ nào) | tách, rig, làm anim xong mới biết concept không đạt, bỏ cả anim | gửi concept cho người dùng duyệt TRƯỚC khi tách; tự tạo concept thì càng phải hỏi |
| "ít chi tiết quá" (concept tự tạo) | concept đơn giản, một lớp áo | concept phải có ≥ 3 lớp trang phục, viền hoa văn, phụ kiện treo, tóc nhiều lọn, một mảng vải bay; xem concept trước khi tách |
| "check lại việc sắp xếp lớp, nhiều lỗi nhỏ" (nhân vật 90–110 layer) | thứ tự đặt theo suy đoán, chỉ xem 4 vùng cận | `order_check --suggest`; phiến giáp: phiến DƯỚI đè lên phiến trên; áp cả PSD lẫn thứ tự slot |
| "bổ sung tư duy khi phân tích: chi tiết này là gì, nằm trên / dưới bộ phận nào, phần khuất là gì" | chỉ so màu và hình với concept, vá mép mà chưa hiểu vật | bảng `parts.json` trước khi gen hoặc sửa |
| "cổ đang nằm dưới áo, vũ khí đang nằm dưới cổ tay" (2026-12-24, sau khi máy và người soi đều báo đạt) | cổ áo vẽ liền cả lòng áo thành một mảng, che hết cổ; chỉ soi ngón tay ôm cán, không soi cổ tay | cổ áo sau < cổ < cổ áo trước; cán đè lên giáp cổ tay, ngón đè lên cán. Phóng to 5 lần các chỗ ở `bai-hoc.md#thứ-tự-lớp` |
| "Concept chưa đạt", "Hãy dựa theo tỉ lệ và style Art của <ref>" (3 hướng concept tự nghĩ, 2026-12-24) | tự đoán tỉ lệ và lối vẽ từ lời tả ref | đo ref rồi mới gen: `bai-hoc.md#concept-theo-ref` |
| "tay ở xa đang to hơn tay ở gần cam"; "giày trái đang thiếu chi tiết"; "thừa chi tiết" giữa hai vạt áo (chỉ thấy lúc diễn, 2026-12-24) | concept vẽ tay xa xoè, tay gần chụm; phần khuất ở dáng gốc tô đen tạm; mảng hông rời đùi | `bai-hoc.md#lộ-khi-diễn`, soi trước khi rig |
| "hai chỗ này có vẽ hơi sai" (nắm tay, cổ áo, sau hai lần gọt vá) | vá bằng đa giác trên hình đã sai dáng | gen lại đúng phần đó ở khung phóng 3-4×, một ảnh gộp 2-3 chỗ, căn ECC, thay bằng `swap_layers.py` |
| khoanh gốc tóc | lọn tóc bắt đầu bằng đầu nhọn lơ lửng | mỗi lọn có gốc rộng giấu dưới lớp khác |

## Ghi bài mới
Bài học tách layer ghi vào `references/bai-hoc.md` (sửa thẳng vào bài cũ), lỗi bị trả thêm dòng vào bảng trên. Ca loại nhân vật mới được duyệt: sửa câu "chưa kiểm" ở đầu, thêm bộ layer nếu khác.
