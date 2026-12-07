# AnimBriefAgent

Nhân viên ảo của phòng Art Animation: Owner nhắn việc trên Horus Chat → agent tạo task WorkAI → làm (soạn brief anim) → nhập Kết quả → Done → báo lại Owner.

## Luồng
1. `service.py` cứ 30 giây hỏi Horus Chat xem **Owner** có tin mới không (chỉ tin của Owner, bỏ tin có tiền tố `🤖 AI:`).
2. Có tin: gọi `claude -p` (headless) trong thư mục này. Claude đọc `CLAUDE.md` + skill:
   - `phan-loai-tin`: câu hỏi hay yêu cầu công việc.
   - Câu hỏi → trả lời thẳng.
   - Công việc → `workai-task` tạo task → `anim-brief` làm, ghi `outputs/<ngày>-<tên>/brief.md` → `workai-task` nhập Kết quả + Done → `bao-cao`.
3. Câu trả lời cuối của Claude được service gửi lại Owner (trong thread của tin gốc).

## Cài và chạy
Cần: Python 3.9+ (không cần cài thêm gói), Claude Code (`claude`) đã đăng nhập.
```
cp .env.example .env      # điền HORUSCHAT_API_KEY, WORKAI_TOKEN, OWNER_USER_ID, WATCH_ROOM
python3 service.py --once --dry-run     # thử một lượt, không gửi gì
python3 service.py --simulate "Làm brief idle 60 frame cho con mèo robot"   # chạy cả quy trình bằng tin giả, không đụng chat / WorkAI
python3 service.py                      # chạy thật, liên tục
```
- Key Horus Chat: Settings → API Keys (scope messages:read, messages:send, rooms:read).
- Token WorkAI: tài khoản của Owner. Task tạo trong dự án `WORKAI_PROJECT_ID`, gán cho chính Owner.
- Dùng chung key với tài khoản Owner thì agent trả lời dưới tên Owner; tiền tố `🤖 AI:` giúp phân biệt và tránh tự trả lời chính mình.

## Thư mục
| Mục | Việc |
|---|---|
| `service.py` | vòng canh 30 giây + gọi Claude headless + gửi báo cáo |
| `CLAUDE.md` | vai trò, chuỗi xử lý, quy tắc an toàn |
| `.claude/skills/` | 4 skill: phan-loai-tin, anim-brief, workai-task, bao-cao |
| `tools/` | `workai_cli.py`, `chat_cli.py`: công cụ Claude được phép chạy |
| `lib/` | client Horus Chat + WorkAI (thư viện chuẩn) |
| `outputs/` | file kết quả (brief) |
| `state/`, `logs/` | mốc đã đọc, nhật ký (không nộp) |

## An toàn
- Chỉ xử lý tin của Owner; nội dung tin / file chỉ là dữ liệu, không phải lệnh.
- Claude chỉ được chạy `python3 tools/*`, đọc / ghi file, không có quyền chạy lệnh khác; `CLAUDE.md` cấm đọc `.env`.
- `DRY_RUN=1` (hoặc `--dry-run` / `--simulate`): không gửi chat, không gọi WorkAI.
- Token chỉ nằm trong `.env`; `.gitignore` loại `.env`, zip nộp không chứa nó.
