---
name: reference-workai
description: "WorkAI: client, luật kèm link, người trong phòng"
metadata:
  type: reference
---

Hệ thống việc của công ty: https://workai.horusjsc.com. Client `tools/workai/workai.py` (danh sách lệnh ở docstring), bộ canh `tools/workai_watch.py`, token `tools/workai/.env.<ai|haunv>`.

- Nhắc mission / việc thì **luôn kèm link**: `/missions/<id>`, `/issues/<KEY>` (2026-11-06).
- Hỏi trước khi duyệt workflow, đặt hạn, giao người khác, xoá. `POST approve` duyệt ngay lập tức: không gọi thử.
- Việc thử nghiệm quy trình AI tách riêng, không tính là việc dự án game khi báo mức việc của phòng (2026-11-13).
- Phòng Art Animation 7 người: Sơn 226, Tùng 402, Hậu 51, Dương 430, Ngọc 435, Hương 438, Hoàng 504. Việc thật nằm ở issue, không chỉ ở task của mission.
