# Bài học tách layer

Nguồn: ca chibi mặc giáp cầm kiếm + khiên, 6 bản, 2026-12-23 (được duyệt bản 6). Số px tính trên canvas gấp 2 concept trừ khi ghi khác.

Loại nhân vật khác: [loai-nhan-vat.md](loai-nhan-vat.md).

Mục: [cơ thể](#cơ-thể) · [vẽ lại mọi phần](#vẽ-lại) · [vật mặc quanh người](#mặc-quanh) · [tay cầm vũ khí](#tay-cầm) · [mặt, màu, mép](#mặt-màu-mép) · [câu prompt](#câu-prompt) · [luật cắt và tag Spine](#luật-cắt) · [công cụ ngoài](#công-cụ-ngoài)

## cơ-thể
- **Dựng cơ thể bên dưới TRƯỚC khi vẽ phần bị che** (người dùng 2026-12-23: "cần có hình dung về phần bị che khuất của các bộ phận ở lớp dưới, khi đó mới vẽ lại đúng Anatomy"). Triệu chứng: bảo model "vẽ tiếp phần nhìn thấy" thì bắp tay ra hình viên kẹo xoắn, bàn tay không có cổ tay, đùi cụt. Cách làm (chibi mặc giáp, đạt sau 4 ảnh):
  1. đặt khớp lên concept (cổ, vai, khuỷu, cổ tay, bàn tay, hông, gối, cổ chân) + bán kính từng chi, vẽ hình khối; đè lên concept xem lại. Tay khuất sau khiên: suy từ vai thấy được, dài / dày bằng tay kia;
  2. gen MỘT ảnh cơ thể cùng pose, bỏ hết giáp / vải / vũ khí, chỉ mặc áo quần trơn, kèm ảnh khung khớp;
  3. cắt từng chi từ ảnh cơ thể theo khớp, kéo dài 30–50 px qua khớp, làm hình nháp; gen phần cuối với 3 ảnh: nháp + concept + cơ thể;
  4. đầu khuỷu ghi "đầu trơn, không nếp vòng, không mũ": để model tự vẽ nếp ở đầu chi bo tròn thì ra hình phản cảm, phải xem kỹ trước khi gửi;
  5. chi gen xong phải so với phần thấy trong concept (dò xoay / phóng / bề ngang quanh khớp), không tin vị trí của ảnh cơ thể: bắp tay ra hẹp hơn 16 %;
  6. kiểm bằng ảnh "chỉ lớp dưới" (ẩn giáp, vải, tóc): người phải liền từ vai tới tay, hông tới chân.

## vẽ-lại
- **Cắt thẳng pixel từ concept không đạt chất lượng giao** (người dùng 2026-12-23: "đi vào từng chi tiết thì mỗi bộ phận vẫn bị sai tỷ lệ với viền tách nền chưa được làm sạch"): mép dính 1–3 px màu phần bên cạnh, răng cưa, dải kéo màu nhoè; làm mượt mask không cứu được. Cách đạt:
  1. gen lại MỌI phần, không chỉ phần khuất. Xếp 4 phần / ảnh (lưới 2×2, nền xanh lá 0,255,0, mỗi ô là khung cắt vuông của phần đó) kèm ảnh tham chiếu cùng lưới; prompt bắt giữ đúng chỗ, đúng cỡ, viền kín, nền phẳng: 17 phần = 5 ảnh, 42–223 giây / ảnh;
  2. phần gửi đi bào mép giáp phần khác 1 px (`trim_seam`), không thì model vẽ tiếp mảnh thừa;
  3. dựng canvas gấp 2 concept (phần nhỏ được 1,3–4× chi tiết; phần chiếm cả khung chỉ ~1×), tách nền theo kênh xanh lá, khử ám xanh, bơm màu mép ra vùng trong suốt;
  4. căn từng phần theo nét gốc bằng ECC (dời + xoay, chỉ co giãn khi khớp hơn, giới hạn ±8 %): 16/17 phần đúng tỷ lệ trong 1–2 %, bóng ghép lại trùng concept IoU 0,99;
  5. phần khuất hết (tay sau khiên) không có gì để căn: so cỡ với tay kia (nắm tay ra bé 75 %, phải phóng ×1,35);
  6. soi viền trên nền HỒNG, nền xanh giấu mất viền bẩn. Sheet cho người dùng xem phải **cùng một tỉ lệ**, phóng từng ô khác nhau bị đọc thành sai tỷ lệ.

## mặc-quanh
- **Vật mặc quanh người phải vẽ như đang ÔM người, không vẽ như vật rời** (người dùng khoanh đai, cổ giày, gốc tóc 2026-12-23):
  - đai: gen rời thì ra cái vòng rỗng lộ mặt trong phía sau. Prompt "worn tight, only the front, no inner side, no hoop", gửi kèm ảnh cơ thể; phía trên đai phải thấy thân áo (`waist`) liền lên dưới giáp ngực, bỏ mặt trong của vành giáp;
  - giày: gen giày RỖNG có miệng tròn đủ, rồi tách miệng giày (`boot_*_back`, sau ống chân) và thân giày (trước). Ống chân phải có cổ chân rộng gần đều chui vào giày, không vót nhọn;
  - tóc: mỗi lọn phải có GỐC nằm dưới lớp khác. Lọn mai bắt đầu bằng đầu nhọn lơ lửng = sai, tách thành layer riêng có gốc rộng giấu dưới tóc trước; bím tóc có đầu gốc bo tròn giấu sau đầu, tối dần vào bóng gáy; tóc sau chỉ là khối trơn, không lặp lại các lọn của tóc trước (xoay đầu sẽ thấy hai lọn).
- Giáp ngực có lỗ nách: lòng lỗ + nửa vành phía ngoài ra layer `torso_back` nằm SAU tay, phần còn lại nằm trước. Đai: chỉ vẽ phần trước bụng, bỏ hẳn đoạn sau lưng (bản có `belt_back` lộ mặt trong, bị trả). Cần layer `waist` (bụng + hông) nối thân với hai đùi.

## tay-cầm
- **Tay cầm vũ khí tách 2 lớp, vũ khí kẹp giữa** (người dùng 2026-12-23: "bàn tay này cũng cần tách lớp ra để có cảm giác cầm vũ khí đúng nhất"). Thứ tự sau → trước: `hand_palm` (lòng tay + gốc ngón cái + cổ tay) → vũ khí → `grip_shadow` (bóng ngón, layer riêng tắt được) → `hand_fingers` (4 ngón + đầu ngón cái) → giáp cẳng tay. Ngón cắt từ nét có sẵn theo viền đen (không gen lại, khỏi lệch); chỉ gen lòng bàn tay (1 ảnh, gửi nháp + concept + lớp ngón + cả bàn tay). Kiểm: bỏ kiếm xem lòng tay, xoay kiếm ±12° quanh tâm nắm không hở. Xem concept phần nào của tay nằm trước chuôi: gốc bàn tay hay bị vẽ đè lên chuôi dưới ngón út.

## mặt-màu-mép
- Khớp màu theo vùng (tần số thấp) dễ loang màu của phần bên cạnh: mẫu bào vào 9 px, bỏ mảnh nhỏ, giới hạn ±14 quanh độ lệch trung vị; căn hỏng (`after` < 0,8) thì không bù (thân sói bị nhuộm xanh gắt); layer da mặt thì không khớp.
- Viết ghi chú gen cho khớp: "ROUNDED top end" ở gối / vai / khuỷu, nói rõ phần nào KHÔNG được vẽ. Vùng nhìn thấy còn dính viền của phần khác thì model vẽ tiếp viền đó (đùi mọc viền vàng của váy): làm sạch vùng trước khi gen.
- Mặt: gen một ảnh "chỉ nhắm mắt, giữ nguyên mọi thứ" từ layer đầu (30 giây, trùng khung) → vừa có mắt nhắm, vừa có da sạch để tách lòng trắng / tròng / mi / mày / miệng bằng hiệu hai ảnh. Mi vượt ra ngoài viền mặt phải xử riêng.
- Dải kéo màu chỉ đặt đúng dưới phần che và không lấy màu từ nét viền đen; đặt rộng thì lòi vụn màu ở nách / hông khi xoay 45°. Soi khớp phải bẻ tay 45°, chân 20–25°: bẻ 10° không thấy lỗi này.
- Phần không gen: kéo màu mép 8–45 px vào dưới phần che là đủ kín khớp khi xoay 10–20°, nhưng là mảng nhoè, xoay lớn hơn sẽ thấy.
- Ghép nửa cũ nửa mới của cùng một phần (ống chân, đai, lọn mai): trộn trong dải 26–50 px ở chỗ hai bản trùng nét, làm mượt mask 5–9 px rồi vẽ lại viền tối; nối thẳng thì lộ bậc.

## thứ-tự-lớp
- Đo 2026-12-23 trên 3 nhân vật 96–111 layer: 13 / 7 / 4 cặp phải đổi. Hay sai: phiến giáp xếp vảy (vai, hông) bị ngược chiều; vải lót đè lên tay áo; lông / bờm đè lên phần cổ; ống tay đè lên giáp cẳng tay; dây buộc đè lên cán.
- KHÔNG nhận đề xuất khi nó làm lộ mép cắt thô của lớp vốn nằm dưới (vải yên, vạt váy), hoặc sai lúc cử động (`_back` ra trước, nơ chui sau thân). Lớp to hơn concept thì thu lại, đừng giấu bằng thứ tự.
- Đổi thứ tự slot không đụng key; anim có `drawOrder` thì phải dựng lại vì offset tính theo thứ tự gốc.

## câu-prompt
Khung chung (tiếng Anh, chạy được 2026-12-23): "Three images share the same 2x2 grid of FOUR independent crops… Image 1: rough draft on flat pure green; Image 2: finished artwork at the same crops; Image 3: her body underneath at the same crops. TASK: paint the four parts as final production sprites for 2D cut-out rigging, same position, size and angle… crisp smooth continuous dark outline, nothing of neighbouring parts, nothing crosses into another quadrant, background flat pure green RGB(0,255,0), no shadows, no text, no grid lines." Thay màu nền bằng màu `pick_key` chọn, thêm "no <màu> tint on the parts". Model hay tự trả nền trong suốt: tốt, `raw=True` giữ nguyên.

| Phần | Câu phải có |
|---|---|
| Bắp tay | "full round deltoid… plain flat cloth to the elbow, softly squared-off end, NO ring folds, NO cap, NO bulge"; đai trên tay "does NOT squeeze the arm" |
| Đùi | "plain round hip end, entirely plain trousers", tả giáp gối "exactly as visible" |
| Ống chân | "at the boot opening exactly as wide as in image 2, continues straight INTO the boot with nearly constant width, NOT pointed" |
| Giày | "complete and EMPTY, seen from slightly above, round opening with complete back rim, inside one flat very dark colour" |
| Đai | "worn TIGHT… only the FRONT, NOT an empty loop, NO inner side, NO hoop" |
| Lòng bàn tay | "REAR layer that lies BEHIND the grip… slightly cupped palm, NO fingers, NO finger stumps, stays INSIDE the outer silhouette of the hand" |
| Tóc | "every lock has a ROOT… no lock starts from a floating sharp tip"; bím "ROUNDED end hidden behind the head"; lọn thẳng dài thì "cut off straight and flat, NOT a ball" |
| Mắt nhắm | "Change ONLY the two eyes: fully CLOSED… keep everything else exactly the same, same position, scale and framing" |

## luật-cắt
- Luật cắt của Esoteric (blog "How to cut your assets"): khớp chồng nhau hình gần tròn; vẽ đủ phần khuất; phần cần uốn vẽ thẳng; tóc vẽ cả phần sau đầu, lúc không gió; áo choàng tách trước / sau, chỗ giáp vẽ ở cả hai và cùng weight; tranh có viền thì giữ viền ở cả hai phía khớp. Bài không cho số đo độ chồng.
- Tag PSD cho Spine: `[bone]`, `[slot]`, `[skin]`, `[mesh]`, `[origin]`, `[merge]`, `[ignore]`. Import PSD không đọc layer style, lớp chỉnh màu, mask gradient: nướng thành pixel trước.

## công-cụ-ngoài
Đọc tài liệu 2026-12-23, CHƯA chạy thử.
- Spine-AI-Generator (Apache-2.0): cùng hướng, 3 mặt nạ (thấy / bị lấy đi / hình đủ), chấm lệch màu + độ phủ rồi vẽ lại.
- See-through (SIGGRAPH 2026, tối đa 23 layer, ra PSD): chỉ hợp người kiểu anime. Code Apache-2.0, weights OpenRAIL++ cho dùng thương mại có điều kiện. Người thử báo: đuôi tóc dính tóc sau, giày thiếu trong PSD, mép phải dọn; vũ khí chưa ai thử. VRAM ~8 GB ở bản NF4 1280 px, 1024 px thì thấp hơn. GPU đời GTX 10 phải dùng PyTorch cu126, bản cu128 không chạy.
- Qwen-Image-Layered (Apache-2.0): không chọn được layer nào chứa gì, bản gốc đo ~45 GB VRAM → không hợp tách khớp.
- SAM 3 nhận chữ ("glasses") nhưng license riêng, phải xin tải; độ chính xác trên tranh vẽ chưa có số.
