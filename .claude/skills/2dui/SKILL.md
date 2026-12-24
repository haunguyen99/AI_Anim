---
name: 2dui
description: "2DUI: quy trình đồ hoạ 2D cho mọi dự án game: chốt yêu cầu, concept và gen ảnh AI, tách nền, dựng UI trong FigCraft, xuất và bàn giao asset cho dev. Dùng khi bắt đầu một việc art game (icon, vật phẩm, nhân vật, nền, title, màn, popup), khi cần lập chuẩn art cho game mới, viết prompt gen asset, tách nền, cắt sheet, kiểm asset trước khi giao, hoặc hỏi quy trình đang ở bước nào. Không gồm animation và tích hợp vào engine."
---

# Quy trình đồ hoạ game

Skill này không gắn với game nào. Mọi thứ riêng của một game nằm trong **hồ sơ art** của game đó: `art-profile.md`.

## Bắt đầu: tìm hồ sơ art
1. Tìm `art-profile.md` ở gốc dự án, rồi trong `docs/` và `art/`.
2. Có thì đọc hết và làm theo. Lời người dùng vừa nói được ưu tiên hơn hồ sơ.
3. Chưa có thì chép [mẫu](assets/art-profile.template.md) vào gốc dự án. Tự điền phần suy ra được từ file sẵn có của game, hỏi người dùng phần còn thiếu mà việc đang làm thật sự cần. Đừng bắt điền hết mới làm.
4. Không lấy style, mã màu, cỡ hay font của game khác để điền thay.

## Chọn đường đi

| Loại việc | Bước |
|---|---|
| Icon, vật phẩm, vật cản | 1 → 2 → 3 → 4 → 5. Chỉ giao PNG cho dev thì bỏ bước 4 |
| Nhân vật, mascot tĩnh | 1 → 2 → 3 → 4 → 5 |
| Nền | 1 → 2 → 4 → 5 |
| Title, logo chữ | 1 → 2 → 3 → 4 → 5 |
| Màn, popup | 1 → 4 → 5 (thiếu asset thì thêm 2, 3) |

Sửa nhỏ trên thứ đã chốt thì vào thẳng bước liên quan.

## Các bước

| Bước | Xong khi |
|---|---|
| 1. Chốt yêu cầu 🔒 | Người dùng đồng ý bản tóm tắt |
| 2. Concept, gen ảnh 🔒 | Người dùng chọn một bản |
| 3. Tách nền, làm sạch | Viền sạch trên các nền trong hồ sơ |
| 4. Dựng UI 🔒 | Đã đọc lại file thiết kế, người dùng duyệt |
| 5. Xuất, bàn giao 🔒 | `check_assets.py` đạt, có README kèm |

Bước 3 không cần duyệt. 🔒 = dừng chờ người dùng. Chỉ câu đồng ý rõ như "chốt", "ok", "chọn bản B" mới là duyệt. Người dùng nói "làm luôn tới cuối" thì đi tiếp và ghi lại mình đã tự chọn gì.

## Công cụ theo công đoạn

Hồ sơ art ghi công cụ khác thì theo hồ sơ. Trước khi bắt đầu một bước, kiểm công cụ của bước đó có dùng được không; thiếu thì báo ngay kèm cách thay thế, đừng tự đổi âm thầm.

| Bước | Công đoạn | Công cụ mặc định | Ở đâu | Không có thì |
|---|---|---|---|---|
| 1 | Chốt yêu cầu, xem ref | Chat, đọc ảnh | Trong thread | |
| 1 | Ghi chuẩn của game | `art-profile.md` | Gốc dự án game | Tạo từ mẫu |
| 2 | Gen ảnh | Công cụ gen ảnh ghi trong hồ sơ, hoặc API qua `scripts/gen_image.sh` | Người dùng cung cấp | Viết prompt để người dùng tự chạy |
| 3 | Tách nền | MCP `art-tools`, tool `remove_background` | `http://192.168.11.181:8790` (mạng nội bộ) | Photoshop hoặc công cụ tách nền khác |
| 3 | Phóng to | `art-tools`, tool `upscale` | Như trên | Gen lại ở cỡ lớn hơn |
| 3 | Viền, bóng, glow | `art-tools`, tool `outline` | Như trên | Hiệu ứng layer trong file thiết kế |
| 3 | Cắt sheet thành từng item | `scripts/split_sheet.py` | Trong skill | Cắt tay |
| 3 | Sửa tay chi tiết | Photoshop; pixel art dùng Aseprite | Máy của artist | |
| 4 | Dựng màn, popup, component | FigCraft qua MCP `figcraft` | File `.figcraft` và page ghi trong hồ sơ | Dừng và báo người dùng mở app |
| 5 | Xuất PNG | FigCraft, tool `export` | Thư mục xuất ghi trong hồ sơ | |
| 5 | Kiểm asset | `scripts/check_assets.py` | Trong skill | |

## Luật chung
- Bản mới đặt cạnh bản cũ, tên có phiên bản. Không ghi đè file người dùng tự sửa.
- Chỉ đổi đúng thứ được yêu cầu.
- Không mang nhân vật, logo hay chi tiết nhận diện của game khác vào sản phẩm. Ref chỉ để lấy cảm giác, bố cục, độ bóng.
- Key và token để trong file hoặc biến môi trường, không ghi vào prompt, skill, hồ sơ hay repo.
- Gọi dịch vụ tốn tiền thì báo số ảnh trước. Không gửi thông tin mật của dự án trong prompt.
- Không để bản chính trong thư mục tạm của hệ điều hành.
- Mỗi bước báo: đã làm gì, file ở đâu, phần chưa kiểm, điều cần người dùng quyết.
- Điều người dùng chốt hoặc chê mà còn đúng cho lần sau: ghi một dòng vào mục "Đã chốt, đã bác" của hồ sơ.

## Script
Chạy bằng `python3`, chỉ cần Pillow. Đường dẫn tính từ thư mục skill.
- `scripts/check_assets.py`: kiểm PNG và dựng sheet để soi mắt.
- `scripts/split_sheet.py`: cắt một sheet trong suốt thành từng item.
- `scripts/gen_image.sh`: gọi API sửa ảnh kiểu OpenAI, cần `curl`.

---

## Bước 1. Chốt yêu cầu 🔒

1. Đọc hồ sơ art, nhất là mục "Đã chốt, đã bác".
2. Mở xem từng ảnh ref. Gán mỗi ảnh **một** vai trò: style, bố cục, góc nhìn, hoặc chi tiết. Không trộn.
3. Xem asset cùng loại đang có trong game để khớp góc, ánh sáng, độ dày viền và cỡ.
4. Gửi bản tóm tắt. Hỏi tối đa 3 câu, chỉ hỏi điều làm thay đổi kết quả. Phần còn lại đề xuất mặc định.

```
Việc: <tên> · Loại: <icon / vật phẩm / nhân vật / nền / title / màn / popup>
Dùng ở: <màn, vị trí> · Cỡ hiển thị: <px trên khung thiết kế>
Giữ nguyên: <...>
Được đổi: <...>
Ref: 1 = <vai trò>, 2 = <vai trò>
Giao: <file thiết kế / PNG cho dev / cả hai>
Mặc định tôi chọn: <...>
Cần bạn trả lời: <...>
```

- Người dùng muốn "chốt quy tắc trước": chỉ trình bày, chưa sửa gì.
- "Giữ nguyên" nghĩa là giữ đúng góc, tỉ lệ, bố cục và nhận dạng của thứ đó.

---

## Bước 2. Concept và gen ảnh 🔒

**Công cụ:** theo hồ sơ art. Có API kiểu OpenAI `images/edits` thì dùng `scripts/gen_image.sh`:
```bash
GEN_API_URL=<.../v1/images/edits> GEN_MODEL=<model> GEN_TOKEN_FILE=<file key> SIZE=1024x1024 \
  bash scripts/gen_image.sh out.png prompt.txt ref1.png ref2.png
```
Không có API thì viết prompt cho người dùng tự chạy trên công cụ của họ.

### Khung prompt
Viết tiếng Anh, theo thứ tự này. Lấy phần trong ngoặc từ hồ sơ art.

```
BACKGROUND: perfectly flat solid pure green #00FF00 edge to edge, including inside any holes.
No gradient, glow, vignette, floor or cast shadow.

SUBJECT: one [object], centered, wide margin, fully visible, not cropped.
VIEW: [front / three-quarter / top-down]. LIGHT: [direction].
STYLE: [three style words], [material and gloss], [outline rule], [corner shape].
COLORS: [main hex], [accent hex].
SIZE NOTE: must stay readable at [N] px.

Reference image 1 = [role] only. Reference image 2 = [role] only.

DO NOT: text, numbers, badges, frames, extra props, sparkles, [things to avoid].
```

| Loại | Thêm vào prompt |
|---|---|
| Vật có màu xanh lá | Đổi nền sang hồng `#FF00FF`, ghi "no magenta in the design" |
| Bộ nhiều item | "N items in a [cột]×[hàng] grid, equal cells, wide gaps, same light, scale and angle" |
| Nhân vật | Tả rõ tỉ lệ đầu và thân, trang phục, biểu cảm. Nhiều góc thì ghi "same character" và đưa ảnh đã chốt làm ref |
| Nền màn chơi | Bỏ câu nền xanh. Ghi vùng nào phải trống cho UI, tương phản thấp ở giữa, dùng đúng tỉ lệ màn |
| Title | "spelled exactly: ..." và ghi khoảng cách giữa các chữ. Luôn kiểm chính tả |
| Vẽ lại icon cũ | Ghi rõ REMOVE từng thứ cần bỏ, "keep the exact angle and composition" |

### Cách làm
1. Gen ít nhất 2 bản mỗi hướng. Bị giới hạn tốc độ (429) thì gửi ít ảnh một lượt rồi chờ.
2. Xem từng bản ở cỡ lớn **và ở cỡ hiển thị thật**. Icon không đọc được ở cỡ thật là hỏng.
3. Tự loại bản sai góc, sai chữ, thừa chi tiết, bị cắt mép, lệch style, giống game khác.
4. Đặt bản còn lại cạnh asset thật của game để so.
5. Đưa người dùng: đánh số, nêu điểm yếu từng bản và bản mình đề xuất.

- Sửa chồng 2 đến 3 lần chưa đạt: gen lại từ ref gốc với prompt gộp. Đừng lấy ảnh đã sửa nhiều lần làm ref.
- Đổi style thì bỏ ref style cũ, nếu không ảnh mới bị kéo về look cũ.
- Vật phải khớp nhau trong một bộ: gen chung một sheet, hoặc dùng món đã chốt làm ref style.
- **Chưa chọn bản thì chưa tách nền.**
- Lưu ảnh gốc, prompt và ref cùng chỗ để sau này gen lại được.

---

## Bước 3. Tách nền và làm sạch

**Công cụ:** theo hồ sơ art. Mặc định là MCP **`art-tools`**, chạy trên một máy trong mạng nội bộ; ảnh được gửi sang máy đó. Kiểm trước khi dùng: `curl -s -m 5 http://192.168.11.181:8790/health` phải có `"ready":true`.

Tách nền gọi thẳng, nhận luôn PNG:
```bash
U=http://192.168.11.181:8790
curl -sSf --data-binary @in.png "$U/remove-bg?name=in.png" -o out.png                        # giữ cỡ gốc
curl -sSf --data-binary @in.png "$U/remove-bg?name=in.png&refine=1&trim=1&pad=8" -o out.png  # viền sạch hơn, cắt sát
curl -sSf --data-binary @in.png "$U/remove-bg?name=in.png&output=mask" -o mask.png           # chỉ lấy mask
```
Viền và phóng to **chỉ có qua tool MCP**, không gọi thẳng bằng `curl` được:
1. Gửi ảnh lên, lấy `file_id`: `curl -sSf --data-binary @out.png "$U/upload?name=out.png"`. File trên server tự hết hạn sau 24 giờ.
2. Gọi tool `upscale` (`image` = file_id, `scale`) hoặc `outline` (`image`, `thickness`, `shadow`, `glow`...). `outline` chỉ nhận ảnh đã tách nền, tối đa 4096 px.
3. Tải kết quả về: `download_url` trả về ghi `127.0.0.1`, phải đổi thành `192.168.11.181` rồi mới tải.

- Không chọn được cách tách theo màu hay theo AI. Vật có lỗ hở trên nền xanh có thể còn sót xanh trong lỗ, kể cả khi bật `refine`: soi lại, còn sót thì xoá tay hoặc tách theo màu bằng công cụ khác.
- `outline` làm khung ảnh to ra và trả về `sourceOffsetX`, `sourceOffsetY` (vị trí ảnh gốc trong khung mới). Ghi lại nếu cần khớp vị trí.
- Chỉ tách nền khi việc đang làm cần. Ảnh ref hoặc ảnh gửi để xem thì không tách.

Server không chạy thì dùng công cụ tách nền khác của người dùng. Nguyên tắc dưới đây vẫn áp dụng.

### Nguyên tắc
- Ảnh đã trong suốt sẵn: không tách lại, chỉ cắt sát.
- Nền phẳng một màu: tách theo màu cho viền chuẩn hơn AI. Phải khử màu nền ám ở viền.
- Vật có mảng cùng màu nền: chỉ xoá vùng nền nối với mép ảnh, nếu không vật bị thủng hoặc mất màu.
- Lỗ hở thật (khe tay, quai túi) phải trong suốt. Mắt trắng, vệt sáng không được thủng.
- Phóng to trước, thêm viền hoặc bóng sau. Viền và bóng làm khung ảnh lớn hơn.
- Sheet nhiều item: tách nền cả sheet rồi cắt:
```bash
python3 scripts/split_sheet.py sheet.png <thư mục ra> --names Coin,Heart,Star
```
Item gồm nhiều mảnh rời thì tăng `--gap`.
- Dev cần title rời từng chữ: tách từng chữ và nền bọc riêng, ghi lại vị trí từng mảnh.

### Riêng pixel art
- Ảnh AI thường là pixel giả: ô lệch lưới, viền mờ. Coi nó là bản nháp, không phải asset giao được ngay.
- Thu về đúng cỡ gốc bằng nearest, ép về bảng màu trong hồ sơ, rồi sửa tay từng pixel.
- Alpha chỉ có 0 hoặc 255. Không làm mềm viền, không phóng to bằng AI. Cần to hơn thì nhân số nguyên bằng nearest.

### Kiểm
1. Chạy script rồi **mở sheet ra xem**. Script không biết vật bị thủng hay sai hình.
```bash
python3 scripts/check_assets.py <thư mục> --profile <art-profile.md> --draft --sheet sheet.png
```
2. Phóng to 3 lần: mắt, khe hở, mép sáng, đầu nhọn.
3. Hồ sơ có mã màu thì đo màu trên ảnh xuất và báo số lệch.

---

## Bước 4. Dựng UI trong FigCraft 🔒

**Công cụ:** MCP `figcraft` (`figcraft-cli mcp`). Khi khai báo MCP phải ghi thư mục được đọc (`--automation-read-root`) và thư mục được ghi (`--automation-write-root`), thiếu thì không chạy; file thiết kế, ảnh nguồn và thư mục xuất phải nằm trong các thư mục đó. Muốn sửa trên cửa sổ đang mở: mở app FigCraft và cho phép AI agent trong Preferences › AI agents. Chưa bật thì lệnh chạy ở phiên ẩn, người dùng không thấy trên app.

### Trước khi sửa
1. `run_command doc.list` để xem file đang mở. Xác định đúng **file, page, frame** theo hồ sơ; nhiều tab tên giống nhau thì hỏi.
2. Truyền `document` ở mọi lệnh để không rơi nhầm tab. Nên dùng đường dẫn file, vì id đổi sau mỗi lần mở lại.
3. Kiểm đang làm trên đúng file người dùng mở: `doc.list` phải có tên file đó. Chỉ thấy `Untitled` là đang ở phiên ẩn, dừng và báo.
4. Tìm node bằng tên (`node.find`), không dùng lại id cũ.
5. Làm trên bản sao của màn, bản gốc giữ nguyên để so. Dùng component và style có sẵn, không tự tách instance.

| Việc | Lệnh |
|---|---|
| Nhân bản màn | `edit.duplicate {ids, dx, dy, map: true}` |
| Đặt ảnh, thay ảnh | `image.place {path, x, y, width, height, parent, name}`, `image.replace {ids, path}` |
| Sửa thuộc tính | tool `set_properties` |
| Nhiều lệnh một lần | tool `batch`, tính là một bước undo |
| Xem lại | tool `get_node`, `screenshot` |
| Chưa rõ lệnh | tool `list_commands` với `filter` |

`x`, `y` của layer con tính theo frame cha. Layer nằm trong instance không dời được, phải sửa ở component gốc.

### Khi dựng
- Khung, lề, font, bậc cỡ chữ, màu nút: theo hồ sơ art. Chưa có thì đo từ màn đã duyệt.
- Mỗi màn một hành động chính nổi nhất. Màu nút giữ một nghĩa trên cả game.
- Vùng chạm đủ lớn (tối thiểu khoảng 44 pt iOS, 48 dp Android, quy đổi theo khung thiết kế).
- Tránh tai thỏ, thanh hệ thống. Thử cả màn cao và màn thấp.
- Chữ trên nền phức tạp phải đọc được. Chừa chỗ cho bản dịch dài hơn.
- Thông tin quan trọng không chỉ phân biệt bằng màu.
- Popup: lớp tối phía sau, nút đóng rõ, giá và nút mua đọc được ngay.
- Kiểm tổng thể: nhìn 1 giây có biết phải bấm gì không.

### Sau khi sửa
1. Đọc lại bằng `get_node`. Lệnh có thể trả thành công mà thay đổi bị mất, do file đầy hoặc người khác đang sửa cùng file.
2. `screenshot`, so với ref và màn gốc.
3. Báo file, page, tên frame, toạ độ, và **đã lưu file hay chưa**. Chỉ `save_file` khi hồ sơ hoặc người dùng cho phép.

---

## Bước 5. Xuất và bàn giao 🔒

### Quy tắc xuất
- Người dùng duyệt danh sách asset, tên và cỡ trước khi xuất.
- Mỗi asset xuất **một lần**. Dùng ở nhiều màn thì đặt tên chung, không xuất lại theo từng màn.
- Asset cùng loại cùng cỡ khung, vật nằm cân giữa khung.
- Cạnh chia hết theo `size_multiple` trong hồ sơ. Thiếu thì thêm trong suốt, **không co kéo hình**.
- Tên tiếng Anh, không dấu, không khoảng trắng, theo mẫu trong hồ sơ.
- Các mảnh của một vật dùng chung khung để chồng lên là khớp.
- Nút và khung co giãn: xuất dạng 9-slice, ghi rõ lề cắt.
- Chữ cần dịch thì không in chết vào ảnh.
- Hỏi dev cần tỉ lệ nào (1x, 2x) nếu hồ sơ chưa ghi.

### Làm
1. Tạo thư mục mới có tên bộ và phiên bản, rồi xuất từng frame bằng tool `export` (`ids`, `format: png`, `scale: 1`, `path` tuyệt đối).
   - `includeBoundingBox: true` giữ đúng cỡ khung nhưng cắt phần bóng và viền tràn ra ngoài. Vật có bóng thì khung phải đủ rộng để chứa.
   - Việc bỏ qua bước 4: lấy PNG từ bước 3, căn khung và đặt tên theo hồ sơ.
2. Kiểm:
```bash
python3 scripts/check_assets.py <thư mục> --profile <art-profile.md> --sheet sheet.png
```
3. Mở sheet ra xem. Còn dòng LỖI thì sửa ở nguồn rồi xuất lại, không vá file xuất.
4. Viết `README.md` kèm theo:
```
Bộ: <tên> · Phiên bản: <n> · Ngày: <...>
Nguồn: <file, page, frame>
Gồm: <số lượng, cỡ, tỉ lệ>
Thay cho: <bộ cũ, hoặc "mới">
Lưu ý cho dev: <9-slice, mảnh ghép, tâm xoay, thứ tự lớp>
Chưa kiểm: <...>
```
5. Bản cũ chuyển vào `backup/`, không xoá.

Chỉ nói đã giao khi script đạt và đã xem sheet. Chưa xem trong game hoặc trên điện thoại thì ghi rõ.
