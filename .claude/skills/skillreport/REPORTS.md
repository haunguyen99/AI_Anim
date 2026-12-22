# Mốc so sánh theo loại việc

Chỉ giữ số để so hiệu quả, không ghi tên dự án, nhân vật hay link. Thêm dòng khi có loại việc mới hoặc số khác hẳn.

| Loại việc | AI gen | Người | Điều rút ra |
|---|---|---|---|
| Spine 2D idle + active, làm từ đầu | 59–66′ (tổng ~2 g 05–2 g 26) | 0 tới ~95 thao tác key tay | Người key nhịp chính thì ít vòng mơ hồ hơn |
| Spine 2D idle + active, đã có skill | 50′ (tổng ~1 g 39) | | Nhanh nhất nhờ dùng lại preset |
| Spine 2D, asset không tách sẵn | | | 6 vòng sửa mesh, dừng trước anim: đòi asset tách sẵn trước |
| 3 clip thao tác máy 3D + rig, phiên song song | 3 g 59′ | 0 key tay | 3 g 18′ gen gói trong 2 g 24′ nhờ chạy song song; yếu ở ý đồ diễn |
| Hero 3D idle + attack + skill, 210 lượt | 15 g 50′ | 8 g 06′ | Lỗi lặp: đổi pose đã duyệt |
| Hero 3D idle + attack + skill, 186 lượt | 8 g 37′ | 9 g 01′ | Riêng overlap vải mất ~3 g 29′ |
| Hero 3D rig + 4 clip + vải / giáp, 327 lượt | 8 g 40′ | 15 g 40′ | 73 lượt chê, 62 lần báo "chưa xem bằng mắt" |
| Hero 3D rig + 5 clip, 4 phiên song song, 133 lượt | 3 g 45′ | 5 g 54′ | 13 lượt chỉ vì hiểu sai "trễ / offset / ngược chiều" |
| Một pet 3D rig + idle + attack | 82′ | | Tổng thực 121–135′ |
| Đổi mesh 6 pet đã có anim, 6 phiên con | 97′ | 95′ | Phiên con làm quá lệnh; chưa kiểm Unity |
