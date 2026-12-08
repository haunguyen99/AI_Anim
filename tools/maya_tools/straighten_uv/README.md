# Straighten UV (Maya 2022–2026), bản 1.3

**Cài:** kéo thả `straighten_uv.py` vào viewport Maya. Tool tự chép vào thư mục scripts, thêm nút **SUV** lên shelf đang mở và mở cửa sổ. Bản mới cũng kéo thả lại như vậy, nút không bị nhân đôi.

**Mở bằng tay:** `import straighten_uv; straighten_uv.show()`

## 1. Rectify (shell UV đã cắt tay)
Chọn face / shell / object → **RECTIFY**. Mỗi cạnh thành ngang hoặc dọc, cột / hàng thẳng tuyệt đối.
- Khoảng cách: **Theo 3D** (độ dài theo mesh, không giãn), Đều, Vuông. Giữ diện tích shell (texel density), xoay về trục gần nhất.
- Ngang / dọc xét theo **hàng ô** (cả hàng cạnh đối diện cùng loại), nên dải uốn cong, dải viền chạy vòng quanh hộp có góc vát 45° vẫn duỗi thành dải thẳng.
- Góc / điểm sao / tam giác: vùng đó giữ dáng unfold, không lật ô.
- **Tự sửa lỗi UV** (mặc định bật): shell có ô lật / dẹp thì Unfold lại trước khi làm thẳng.
- **Tự cắt seam qua điểm sao** (mặc định tắt): cắt seam từ điểm sao ra mép shell, Unfold, rồi làm thẳng. Thêm seam mới, Undo để bỏ.
- Không bao giờ ghi kết quả làm lật ô: shell đó giữ nguyên.

**Kiểm tra UV** (chỉ xem, không sửa) và sau mỗi lần Rectify: ô lỗi được **chọn sẵn** trong viewport / UV Editor, bảng "Kết quả / cách sửa" trong cửa sổ ghi loại lỗi + cách sửa:

| Lỗi | Chặn Rectify? | Cách sửa |
|---|---|---|
| Ô bị lật | Có | Unfold lại shell (hoặc để tool tự sửa); vẫn lật thì cắt thêm seam chỗ gập |
| Ô bị dẹp (UV gần 0) | Có | Unfold lại; vẫn dẹp thì thiếu seam |
| Cạnh UV dùng chung > 2 ô | Có | Mesh > Cleanup (Nonmanifold) hoặc Cut UV ở cạnh đó |
| Điểm sao (đỉnh nối 3/5 ô) | Không | Cắt seam từ điểm sao ra mép shell theo edge loop, hoặc tick tự cắt |
| Tam giác / n-gon | Không | Sửa topo thành quad nếu muốn thẳng hết |
| Ô giãn mạnh so với 3D | Không | Chỉ báo; Rectify dùng độ dài 3D nên vẫn đúng |

## 2. Align shell (chọn nhiều shell, click 1 face mỗi shell là đủ)
| Nút | Làm gì |
|---|---|
| Xoay theo flow mesh | Hướng lên của mesh (trục X/Y/Z thế giới) thành hướng +V của mọi shell; "Giữ shell thẳng" = chỉ xoay bước 90°. |
| Xoay thẳng shell | Cạnh về trục, cạnh dài nằm dọc / ngang / giữ. |
| Nối theo mesh | Shell chung seam: xoay + đặt sát nhau như trên mesh, cách "Khoảng hở". Shell chọn đầu tiên đứng yên. |
| Căn / Xếp hàng-cột / Cùng density | Theo khung bao vùng chọn / sát nhau / texel density theo shell đầu. |

## 3. Lệnh gốc Maya
Straighten Shell, Straighten Border.

Mỗi lệnh là một bước Undo.
