# Asset Split: kiểm tra bản 2 (doc "Screenshot 2026-11-25 104131_2") và kế hoạch sửa logic — 2026-11-25

Nguồn: doc gốc + nét khoanh `..._3` (8 vùng), kết quả `..._2`, ảnh gửi / trả của GPT trong `_2/gen/`; ảnh tổng hợp ở `work/asset_split/_review/`.

## Khuyết điểm đo được
1. **Nét khoanh hở → thành "sợi"**: 3/8 vòng của người dùng không kín (hở 6–16 px, vòng đầu hở lớn). Code chỉ khép khe ≤ 3 px nên vùng thành chính nét (sợi mảnh), phần ruột mất.
2. **Vùng chồng nhau phân xử theo thứ tự vẽ ("vẽ sau thắng")**: ống nghiệm vẽ sau nên lấy luôn các ngón tay, bàn tay bị khoét lỗ; không dùng màu / cạnh ảnh để tách đúng.
3. **Phần chưa khoanh thành mảnh vụn "Thân còn lại"** (viền tay áo, ống quần…) thay vì gộp vào phần liền kề.
4. **Bù phần khuất không có tác dụng**: cả 4 phần được gửi GPT đều trả về ảnh không bù (chỉ còn viền magenta). Nguyên nhân: (a) vùng cần bù chọn sai vì phần nhìn thấy sai (ống nghiệm dính ngón tay → vùng bù rơi vào râu / tay), (b) prompt cho phép model "để nền nếu phần không tiếp tục" nên model để nền hết.
5. **Không có bước xem trước phân vùng**: phải chờ gen mới biết phần tách có đúng không.
6. **Không có cách sửa tay** khi dò sai (chỉ vẽ lại vòng).

## Kế hoạch sửa (theo thứ tự)
P0 — Engine phân vùng đa nhãn `engine.segment_regions` + `/api/asset/segment` (nguyên mẫu `validation/proto_multilabel.py` đã chạy trên doc `_3`: đầu / thân / áo / tay / ống nghiệm tách đúng, tay không còn bị khoét):
 - khép vòng thích ứng (khép 3 → 80 px, tối đa 0,3 × cạnh lớn; vòng hở lớn → bao lồi; không có ruột → nét tô);
 - vùng độc quyền = ruột vòng (∩ bóng) trừ các vòng khác ⇒ chắc chắn; vùng chồng ≥ 2 vòng: mặc định vòng NHỎ HƠN (khoanh lồng) thắng, rồi **GrabCut theo màu + cạnh** cho từng cặp (hạt giống = vùng độc quyền hai bên) đổi lại pixel đúng phần; 3+ nhãn: màu gần nhất;
 - phần không vòng nào phủ: mảnh < 8 % bóng gộp vào phần kề có biên chung dài nhất, mảnh lớn = "Thân còn lại";
 - hạt giống ép tay (tool F "Tô chọn", Alt = tẩy) ưu tiên cao nhất; mỗi nhãn giữ mảnh lớn, lấp lỗ nhỏ.
P1 — Giao diện hai bước: **① Phân vùng (xem trước)** tô màu từng phần + viền + số px, cảnh báo (vùng rỗng, vòng hở, chồng nhiều); sửa bằng Shift / Alt / Tô chọn rồi chạy lại; **② Tách + bù** dùng đúng kết quả đã xem.
P2 — Vùng bù tự động đúng chỗ: Hc = phần che ∩ (bao lồi của phần nhìn thấy ∪ dải 0,12 × cạnh lớn), chỉ tính phần che thật sự kề; prompt "tô đầy toàn bộ magenta"; nếu model không bù (> 70 % magenta còn nền) thử lại với prompt chặt hơn, rồi vá cục bộ (inpaint) hoặc báo "chưa bù" thay vì im lặng.
P3 — Kiểm định số: `validation/sim_loops.py` mô phỏng nét khoanh thô từ layer PSD mẫu, đo IoU phần nhìn thấy (mục tiêu ≥ 0,9) và chạy lại gen thật 3 phần (vai, tay, ống).
P4 — Sau đó: wizard mắt (ngươi / mí / mắt nhắm), ghép nhiều phần một lượt gen, phóng 2× trước gen, xuất pivot Spine.

## Việc cần người dùng quyết (mặc định đề xuất)
- Vòng chồng nhau: vòng nhỏ hơn thắng (đề xuất) hay vẽ sau thắng?
- Ngưỡng gộp mảnh còn lại: 8 % bóng (đề xuất).

## Trạng thái (2026-11-25, cuối buổi)
Đã làm P0 (engine.segment_regions + /api/asset/segment, Tô chọn F), P1 (nút ① Phân vùng xem trước + bảng cảnh báo, ② Tách dùng kết quả đã xem), P2 (dải bù 0,12 + prompt "tô đầy" + retry strict + vá tạm khi GPT không bù), P3 (seg_check.py, sim_loops.py; IoU ≈ 0,85–0,87 khoanh ôm hình, chưa đạt 0,9; gen thật ống nghiệm 96 %). Quyết định mặc định đã dùng: vòng chồng nhau = vòng nhỏ thắng rồi sửa theo màu; mảnh chưa khoanh < 8 % bóng gộp vào phần kề. Còn lại P4 (mắt / ngươi / mí, ghép nhiều phần một lượt gen, phóng 2×, pivot Spine).
Cập nhật 2026-11-25 chiều: thêm MobileSAM (P0 mạnh hơn GrabCut) + "Vẽ cả vật" (P2 làm lại) sau góp ý doc `_4`; xem asset_split.md mục MobileSAM.
