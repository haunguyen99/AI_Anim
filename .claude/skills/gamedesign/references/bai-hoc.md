# Bài học game design

Nguồn: một ca, 2026-12-24, đường "game mới từ game mẫu" (game mobile hành động nhẹ, đi ra gom đồ rồi về nâng cấp; người order chỉ gửi link cửa hàng + link video). Đã qua: phân tích, chọn hướng. **Chưa duyệt: vòng chơi chính. Chưa thử: phần còn lại của GDD, tách việc, soát GDD, đường ý tưởng mới.** Sửa thẳng vào bài cũ, không ghi nối nhật ký.

Mục: [nhận đề](#nhận-đề) · [lấy nguồn](#lấy-nguồn) · [mổ game gốc](#mổ-game-gốc) · [đưa hướng](#đưa-hướng) · [vòng chơi chính](#vòng-chơi-chính) · [cách gửi](#cách-gửi)

## nhận-đề
- **Người order trả lời rất ngắn, bỏ qua câu hỏi mở.** Gửi 3 câu, chỉ câu có / không được trả lời ngay; câu "thích nhất điều gì ở game mẫu, gần tới mức nào" bị bỏ qua cả hai lần hỏi. Cách qua được: đưa sẵn mặc định và một từ để đồng ý ("trả lời 'làm luôn' thì mình giữ 4 ý này"). Câu hỏi nên trả lời được bằng một chữ.
- **Bối cảnh của game mới tới sau khi phân tích xong**, cùng câu "làm luôn". Chưa hỏi từ đầu vì phiếu nhận đề không có dòng đó. Bối cảnh không làm hỏng phần mổ game gốc, nhưng phải có trước khi viết hướng.
- Kiểm tên (kể cả tên tạm) ngay từ đầu: ca này tên tạm trùng một game sắp ra **của chính hãng làm game mẫu**, chỉ lộ ra nhờ đọc kết quả tìm kiếm về hãng. Không gõ tên dự án vào tìm kiếm; tra danh sách game của hãng, của thể loại rồi tự đối chiếu.

## lấy-nguồn
- **Video YouTube chỉ xem được 1 phút đầu** (2026-12-24, máy Linux của team, Chrome trống không đăng nhập): video 21 phút, tua mốc hay phát 2× đều báo lỗi ở phút 1:00, cỡ 360–480p. `yt-dlp` bản mới đòi đăng nhập để chứng minh không phải máy. Không lách, không mượn đăng nhập của người dùng. **Xin file video ngay tin đầu tiên**, đừng đợi tới lúc gửi bản phân tích. Phút đầu vẫn đáng chụp dày (3 giây / ảnh): thường là phần hướng dẫn, đủ ra điều khiển và 5–6 luật.
- **Ảnh cửa hàng cỡ lớn cho nhiều luật nhất.** Lấy địa chỉ ảnh trong mã trang Google Play, đổi đuôi `=w526-h296` thành `=w1080`. Sáu ảnh đọc ra được: oxy, túi, vùng sâu, cây nâng cấp có giá, quầy bán, quảng cáo thưởng. Trailer của cửa hàng có khi chỉ là quảng cáo 7 giây, không có cảnh chơi.
- **Đọc đánh giá ở App Store nước của hãng làm game**, không chỉ Mỹ và Việt Nam: chỉ 4 đánh giá Hàn đã lộ luật "sang màn mới thì nâng cấp về 0", 16 đánh giá tiếng Anh và tiếng Việt không ai nhắc. Trang App Store thêm `?see-all=reviews` ra khoảng 10 đánh giá đủ chữ.
- **Đánh giá chê nhiều lượt "hữu ích" trên Steam** nói rõ lý do hơn đánh giá khen: `steamcommunity.com/app/<id>/negativereviews/?browsefilter=toprated`. API đánh giá của Steam treo quá 2 phút trên máy này, trang thường thì đọc được.
- `web_view.py` bị chặn ở AppBrain và namu.wiki (trang kiểm tra người thật): bỏ qua, tìm nguồn khác.
- Phần tóm tắt của công cụ tìm kiếm có thể trích số không có trên trang gốc. Chưa mở trang thấy tận mắt thì ghi rõ là nguồn gián tiếp.
- Đếm số người chê theo chủ đề phải **đếm lại trên văn bản** trước khi ghi: lần đầu ước theo trí nhớ sai 4 trong 8 con số.

## mổ-game-gốc
- **Tìm "ông tổ" của game mẫu.** Một đánh giá nói game mẫu chép game khác; lần theo thì thấy bản gốc trên Steam gần như cùng công thức. Biết vậy mới thấy làm sát game mẫu là ra bản thứ ba. Chê trùng nhau giữa hai bản là chỗ để làm khác.
- Bảng "giữ / đổi được / điểm yếu / của riêng họ" dùng tốt: người order duyệt cả bốn ý giữ lại chỉ bằng "làm luôn".

## đưa-hướng
- Người order chọn hướng **gần base nhất**, không phải hướng Claude đề xuất, và không nói lý do. Đừng viết hướng A sơ sài vì nghĩ sẽ không được chọn.
- **Đề tài lạ chưa phải điểm khác.** Tìm nhanh "đề tài + thể loại" trước khi viết hướng: đề tài của ca này đã có ít nhất 6 game.
- Hướng gần base phải có **một luật lõi khác game mẫu, có mặt từ phút đầu**. Để điểm khác ở nâng cấp thì đầu game vẫn y hệt. Ca này phải đưa một nâng cấp lên thành luật gốc sau khi hướng đã được chọn, rồi nói rõ với người order là đã đổi. (Cách làm chưa được duyệt.)

## vòng-chơi-chính
- **Tính thử một chuyến đi trước khi viết số** (thời gian ra, gom, về; tài nguyên còn; tiền được, cho từng vùng). Vài dòng tính cho thấy ngay vùng xa tự khoá bằng oxy, không cần cửa khoá, và cho ra bảng chuyến mẫu khớp số. Chưa chơi thử.
- Bảng "game mẫu | game mình" theo từng luật, kèm đoạn "vẫn giống gì", trả lời thẳng nỗi lo bản thay áo.

## cách-gửi
- PDF 2 trang + bản `.md` đủ luật, nguồn. Tin nhắn nêu ý chính và câu cần quyết, đọc xong tin là trả lời được, không cần mở file.
- Hình phác vẽ bằng SVG (mỗi hướng một khung điện thoại, mỗi bước chơi một khung) đủ tả luật. Ghi rõ "hình phác, không phải phong cách". Mở lại từng ảnh cắt ra trước khi đưa lên trang xem: một ảnh đã bị cắt mép.
- Thời gian Claude làm (đo theo sổ việc): phân tích 14 phút, 3 hướng 3 phút, vòng chơi chính 2 phút. Phần lâu là chờ người order trả lời.
