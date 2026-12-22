---
name: spinelive
description: Mở Spine Live (trang xem / sửa skeleton Spine 2D chạy trên máy, http://127.0.0.1:8781/spine) ngay trong khung trình duyệt của Claude, với file Spine sửa gần nhất (hoặc file khớp từ khoá). Dùng khi người dùng gõ /spinelive, nói "mở spine live", "mở spinelive trong claude", "mở file spine gần nhất", hoặc /spinelive <tên game / anim / file>.
---

# /spinelive: mở Spine Live trong Claude, file gần nhất

Trả lời bằng tiếng Việt, ngắn. Luật làm Spine ở skill `spine2d`; lệnh, công cụ trên trang và bẫy ở `.claude/skills/spine2d/references/spine-live.md`.

**Chỉ mở trong khung trình duyệt của app đang làm việc, không đẩy ra Chrome** (người dùng 2026-11-05: "mở spinelive ngay trong claude ... chỉ mở trong claude, không đẩy ra ngoài chrome"). Không dùng `Start-Process`, Claude in Chrome. Không dùng `start.bat` / `start.sh` của `tools/spine_live/`: cả hai tự mở trình duyệt ngoài.

## Khi gõ /spinelive [từ khoá | list]

1. **Server:** `curl -s -o /dev/null -w "%{http_code}" --max-time 3 http://127.0.0.1:8781/api/spine/ping`.
   - Ra `200`: dùng server đang chạy, không khởi động lại.
   - Không ra `200`: `.venv/Scripts/python.exe -I tools/spine_live/ensure_server.py` (Bash thường, không nền). Lệnh bật server **chạy riêng**, đợi tới khi trả lời rồi thoát. Đóng khung trình duyệt không tắt server.
   - Linux: phải là Python có numpy (`.venv/bin/python -I …` nếu chưa có lối tắt `.venv/Scripts`; môi trường tạo bằng `bash tools/setup.sh`). Python hệ thống không numpy thì trang mở được nhưng snap / mesh / weight lỗi 500.
   - Log: `work/store/_sys/spine_live/server.log`, `server_stdout.log`.
2. **Chọn file:** `.venv/Scripts/python.exe -I tools/spine_live_recent.py [từ khoá]`.
   - In một dòng JSON `{json, label, kind, sửa lúc, url}`: skeleton có lần sửa gần nhất (Claude gen, người dùng Key / sửa lưới đều tính).
   - Người dùng gõ `list` / "chọn file": thêm `--list 8`, đưa danh sách và hỏi file nào.
   - `{"error": ...}`: báo đúng câu đó; không khớp từ khoá thì chạy `--list 8` để gợi ý.
3. **Mở** theo app đang chạy (bảng dưới).
4. **Kiểm đã chạy** (không chụp màn hình): đợi tối đa ~5 s tới khi `player?.skeleton` có, đọc `player.skeleton.data.animations.map(a => a.name)` và `document.getElementById("status").textContent`.
   - `player` khai báo bằng `let`: đọc thẳng `player`, **không** dùng `window.player` (luôn `undefined`).
   - Không có công cụ chạy JS trên trang: `tools/spine_live_cmd.py status`.
   - Lỗi nạp file: đọc `#msg` của trang + console; thử đọc JSON / atlas bằng `spine.SkeletonJson` để biết lỗi do file hay do trang.
5. **Báo một dòng:** đã mở file nào (label + sửa lúc), các anim có trong file.

## Mở theo app

| App | Cách mở |
|---|---|
| Claude desktop | Có tab origin `http://127.0.0.1:8781` (`tabs_context`): `navigate` tới `url`. Chưa có: `preview_start {url}`. Báo **pane hidden** thì `mcp__ccd_view__show_pane {pane: "preview"}` rồi mở lại (khung ẩn thì player không vẽ). Không đưa link |
| Paseo | (người dùng 2026-11-06: "link trực tiếp với những trang spine và update kéo trực tiếp sửa lên những trang spine trong ứng dụng Paseo") `browser_list_tabs` → `browser_navigate` tab Spine Live, chưa có thì `browser_new_tab`; kiểm bằng `browser_evaluate`. Không đưa link. Lỗi `browser_disabled` / `browser_no_host`: nói rõ, vẫn đẩy bằng `spine_live_cmd.py show` cho trang đã mở |
| VS Code | Không có khung trình duyệt của Claude: đưa `url` thành một dòng riêng để người dùng bấm (ngoại lệ duy nhất của "không đưa link"). Mở trong trình duyệt tích hợp cần `workbench.browser.openLocalhostLinks: true` ở `.vscode/settings.json`; repo hiện không có file này, thiếu thì link ra Chrome. Kiểm bằng `spine_live_cmd.py status` |

Linux, trang báo "browser does not support WebGL": app Claude tự tắt GPU, xem `.claude/memory_store/reference-machines.md`.

## Sau khi mở

- Đẩy bước đang làm: `tools/spine_live_cmd.py show <json> --anim <a> [--frame N] [--say "..."]` (trang Theo Claude tự nhảy).
- Ghi chú / pose người dùng gửi: `tools/spine_live_cmd.py notes --bones`.
- Ghi file xong chỉ báo "đã ghi", không bảo người dùng tải lại trang (2026-11-20). Họ vẫn không thấy đổi: khung có đang ẩn không, rồi `curl ".../api/spine/stat?json=..."` xem `t` có đổi không, server có chạy đúng bản repo không.
