# Horus Chat Developer API (tóm tắt các lệnh agent dùng)

Ghi từ các lệnh đã gọi thật khi làm agent (2026-12-07), không phải bản tài liệu gốc trong app (Settings → API Keys).
Gốc: `https://chat.horusjsc.com`. Mọi lệnh: header `Authorization: Bearer <HORUSCHAT_API_KEY>`, JSON. User id dạng `@tên:localhost`, phòng `!abc:localhost`, tin `$xyz:localhost` (phải URL-encode khi nằm trong đường dẫn).

| Việc | Lệnh | Ghi chú |
|---|---|---|
| Tài khoản của key | `GET /v1/developer/me` | `user_id`, `display_name`, `is_bot` |
| Danh sách phòng | `GET /v1/developer/rooms?limit=100&from=` | `rooms[]`, `next_from` để lật trang |
| Mốc "từ bây giờ" | `GET /v1/developer/events?after=now&wait=0&limit=1` | trả `next_cursor` |
| Tin mới | `GET /v1/developer/events?after=<cursor>&wait=0&limit=200&addressed_only=false&include_own=true` | `events[]`, `next_cursor`; HTTP 410 = mốc hết hạn, đặt lại bằng `after=now` |
| Lịch sử phòng | `GET /v1/developer/rooms/{room}/history?limit=N` | |
| Gửi tin vào phòng | `POST /v1/developer/rooms/{room}/messages` body `{"body","msgtype":"m.text","format":"markdown","thread_root_event_id"?}` | header `Idempotency-Key` tránh gửi trùng; trả `event_id` |
| Nhắn riêng | `POST /v1/developer/messages` body `{"user_id","body","msgtype":"m.text"}` | |

Sự kiện tin nhắn có: `event_id`, `room_id`, `origin_ts`, `sender{user_id,display_name,is_bot}`, `message{body, thread_root_event_id, attachments}`.
Lỗi: 401/403 key sai hoặc thiếu scope (cần messages:read, messages:send, rooms:read); 429 có `Retry-After`.
