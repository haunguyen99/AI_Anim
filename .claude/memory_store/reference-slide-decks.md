---
name: reference-slide-decks
description: "Các bộ slide của team (quy trình AI, báo cáo, dạy rigging, hướng dẫn Spine Live) và cách làm slide cho người mới"
metadata:
  type: reference
---

| Deck | Ở đâu |
|---|---|
| Quy trình diễn hoạt với AI (32 trang) | https://claude.ai/artifact/AJH1PgGbgyFCUEdHzoLj9K |
| Làm anim với Claude (8 trang) | https://claude.ai/artifact/JWw4v9fK4Jds6Fh8g55N9Q |
| Báo cáo áp dụng AI (10 trang) | https://claude.ai/artifact/FTgdJwRrGya6BwkQTJXmns |
| Rigging 3D bằng AI trong Frolvy | `docs/slides/`, dựng từ `tools/slides_rigging_deck/` |
| Hướng dẫn Spine Live, bản ngắn 33 trang + bản đầy đủ 98 | thư mục `_guide/` của ca mẫu Spine trên máy làm deck (không có trong git) |

- Slide rigging dùng **thuật ngữ tiếng Anh** (joint, control, skin, weight…), giải thích bằng tiếng Việt (2026-11-26).
- Hình minh hoạ joint: chọn nhân vật lưới 4 cạnh dễ nhìn, chỉnh vị trí joint cho đúng giải phẫu trước khi vẽ.
- Người dùng chê "dài dòng quá": bản ngắn theo thứ tự asset → rig AI → kiểm + sửa rig → kiểm weight bằng demo → anim → sửa → xuất. Ghi rõ "AI dựng bản nháp, bạn sửa"; không hứa quá.
- Kiểm slide dạy người mới: cho một agent không biết 3D đọc PDF, trả 10 câu hỏi và liệt kê từ chưa hiểu.
- Video nhúng phải `color_range tv`, nếu không sẽ không phát. Nguồn dựng để trong repo, `/tmp` bị dọn.
