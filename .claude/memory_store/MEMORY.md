Kiến thức làm anim / rig nằm ở skill (`.claude/skills/`), không ở đây. Mỗi file một chủ đề; sửa file có sẵn thay vì thêm file mới.
## Cách làm việc với người dùng
- [feedback-communication](feedback-communication.md) — Cách nói với người dùng: tiếng Việt, lời thường, báo bước lâu, ít lượt, chụp màn hình khi được bảo; xưng hô theo từng người
- [feedback-learning-loop](feedback-learning-loop.md) — Tự ghi bài học sau mỗi việc, không đợi nhắc; đề xuất tool / skill khi việc lặp lại; mỗi bài một nơi
- [feedback-anim-review-style](feedback-anim-review-style.md) — Người dùng duyệt anim thế nào: mắt trước số, giữ key và pose của họ, từng góc một; chi tiết ở CORE.md
- [feedback-spine-prefs](feedback-spine-prefs.md) — Luật người dùng về Spine 2D và Spine Live (trỏ tới skill)
## Repo và công cụ
- [project-goal](project-goal.md) — Định hướng repo: Agent Animator tự tích luỹ kinh nghiệm và đề xuất skill (Hậu 2026-12-22)
- [project-tools-in-use](project-tools-in-use.md) — Phần mềm đang dùng: Frolvy + Studio (Home) + Spine; Blender / Cascadeur đã bỏ cho việc anim (2026-10-27)
- [project-studio](project-studio.md) — AI Anim Studio + Home: cửa vào làm việc, cách sửa code, cầu nối lệnh, điều người dùng muốn ở Pose / Rig
- [reference-frolvy](reference-frolvy.md) — Frolvy: kết nối trên từng máy, chạy song song, cách gửi báo lỗi
- [reference-codex-img](reference-codex-img.md) — Tạo ảnh key pose bằng Codex (gói ChatGPT): tools/codex_img.py, không chạy song song
- [reference-machines](reference-machines.md) — Các máy của team và chỗ đặt đồ trên từng máy (haunv, tungtq, ngocvb, huongbtx, Windows)
- [reference-git-and-memory](reference-git-and-memory.md) — GitHub main chỉ có mã nguồn, master ở máy; /push gộp trước khi đẩy; memory sao lưu trong repo
- [reference-sub-sessions](reference-sub-sessions.md) — Tạo phiên con: mặc định là phiên người dùng gõ trực tiếp được, tạo xong thì chờ lệnh; chọn công cụ theo app
- [reference-vscode-pilot](reference-vscode-pilot.md) — Team can use Claude Code in VS Code (since 2026-11-05) — setup via tools/setup_vscode.ps1 + docs/vscode_pilot.md §7; endpoint LAN http://192.168.10.29:40741 or public llmpro; key only in eac
- [project-asset-split](project-asset-split.md) — Asset Split: web tách asset 2D (cổng 8782), trạng thái và phần chưa kiểm
## Chat, việc, tài liệu
- [reference-horuschat](reference-horuschat.md) — HorusChat: công cụ, bộ canh, luật trả lời trong thread, vai lễ tân; Rocket.Chat đã bỏ
- [reference-workai](reference-workai.md) — WorkAI: client, luật kèm link, người trong phòng
- [reference-bap-feedback](reference-bap-feedback.md) — BAP (bap.horusjsc.com) feedback API client tools/bap/bap.py; key wap_… in tools/bap/.env (gitignored), Bearer auth
- [project-ai-employee](project-ai-employee.md) — AI Animation = nhân viên AI có tài khoản riêng WorkAI + HorusChat; kiến trúc, luật hành xử, công cụ, bài học (gọn lại 2026-11-13)
- [project-ai-animation-may-truc](project-ai-animation-may-truc.md) — AI Animation: lễ tân chỉ chạy ở một máy trực, làm anim thì nhiều máy; chạy bằng Claude nền thay Paseo (chốt 2026-12-22)
- [reference-slide-decks](reference-slide-decks.md) — Các bộ slide của team (quy trình AI, báo cáo, dạy rigging, hướng dẫn Spine Live) và cách làm slide cho người mới
