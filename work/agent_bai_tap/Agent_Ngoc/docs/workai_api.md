# WorkAI API (tóm tắt các lệnh agent dùng)

Ghi từ các lệnh đã gọi thật (2026-12-07); không có file HAR, đường dẫn lấy từ thử trực tiếp bằng token.
Gốc: `https://workai-be.horusjsc.com`. Header: `Authorization: Bearer <WORKAI_TOKEN>`, `Accept: application/json`.

| Việc | Lệnh | Ghi chú |
|---|---|---|
| Tôi là ai | `GET /api/auth/me` | `data.user.id` |
| Danh sách dự án | `GET /api/projects` | dự án 59 = G - ViecChungNgoaiDuAn |
| Tạo task | `POST /api/issues` body `{project_id*, summary*, assignee_id, description (HTML), estimated_hours}` | trả `data.id`, `data.issue_key` |
| Xem task | `GET /api/issues/{id}` | `status`, `result`, `requires_result` |
| Nhập Kết quả | `PUT /api/issues/{id}` body `{"result":"<p>…</p>"}` | dự án 59 bắt buộc có Kết quả trước Done |
| Bước chuyển trạng thái | `GET /api/issues/{id}/transitions` | `current_status`, `transitions[{id,name}]` |
| Chuyển trạng thái | `POST /api/issues/{id}/transition` body `{"transition_id"}` | To Do → In Progress → Done |
| Tìm task của tôi | `GET /api/issues?assignee_id=<id>&per_page=N` | |

Lỗi 422: thiếu trường (ví dụ `project_id`, `summary`) — thông báo nằm ở `errors`.
