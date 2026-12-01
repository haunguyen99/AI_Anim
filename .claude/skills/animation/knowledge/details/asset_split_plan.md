# Asset Split: kế hoạch đạt chất lượng như PSD mẫu (char4.psd) — 2026-11-25

Nguồn: so sánh doc người dùng tách vs `char4.psd` (17 layer, đủ hình, z-order kẹp vật cầm, mắt / ngươi / mí riêng) + phản biện của agent thứ hai. Lỗi gốc: tool cắt PHẦN NHÌN THẤY rồi gen lấp layer gốc bị khoét (lỗ ~95 % → GPT bịa người mới, ghi đè Background); PSD thì bù PHẦN KHUẤT của TỪNG phần.

## Quy trình mới (Gen chế độ Tách)
1. Xoá nền (matte) → bóng toàn thân S. Layer gốc KHÔNG bị ghi đè: giữ nguyên, ẩn, tên "Ảnh gốc (ẩn)".
2. Vùng người dùng vẽ (tool N) có **thứ tự trước/sau (z-order)** (▲▼ trong panel; mặc định vẽ sau = trước). Dò asset từng vùng → phần nhìn thấy Vi, vùng trước thắng vùng sau.
3. Tự thêm phần **"Thân còn lại"** = S − ∪Vi (cổ, quần…), z sau cùng: không còn gì dồn vào layer gốc.
4. Mỗi phần = layer riêng (copy pixel gốc, không cắt khỏi gốc).
5. **Vùng khuất của từng phần**: Hi = (các phần ở TRƯỚC nó ∩ nở(Vi, m)) ∪ nét "Vùng bù" người dùng vẽ (tool U) − Vi. Phần trước nhất không có gì che thì không gen.
6. **Gen THEO TỪNG PHẦN**: ảnh 1 = chỉ phần đó trên nền key, Hi tô magenta; ảnh 2 = ảnh gốc cùng khung làm tham chiếu; prompt nêu tên phần + phần che nó + ghi chú riêng. Kết quả chỉ ghép trong Hi (pixel nhìn thấy giữ nguyên 100 %), chỗ model để nền key = trong suốt. Kiểm lệch (model vẽ lại / dời phần), thử lại 1 lần.
7. **Tự kiểm anim**: ghép mọi phần == bóng gốc (phủ thiếu %, sai màu); dời từng phần ±N px, đếm pixel lộ khuyết, báo phần nào lộ.
8. Mắt / ngươi / tay kẹp vật cầm làm bằng chính cơ chế này (ngươi vẽ trước mắt → gen bù tròng trắng sau ngươi; ngón che trước ống nghiệm → ống được bù; ghi chú "mắt nhắm" cho layer đầu).

## Chặn lỗi
- Phần quá nhỏ (< 300 px) không gen; không có phần che thì không gen; model lệch vị trí thì thử lại rồi báo.
- Selftest cũ dùng model giả nên không bắt được lỗi ngữ nghĩa: thêm kiểm "ghép lại == gốc" và "dời không lộ khuyết".

## Chưa làm (ghi nhận)
- Ghép nhiều phần vào một ảnh gen (atlas) để giảm lượt; hai lớp mí ẩn full-canvas; pivot / xương Spine; phóng 2× trước khi gen.
