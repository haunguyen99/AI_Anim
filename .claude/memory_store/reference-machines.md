---
name: reference-machines
description: "Các máy của team và chỗ đặt đồ trên từng máy (haunv, tungtq, ngocvb, huongbtx, Windows)"
metadata:
  type: reference
---

| Máy | Repo | Ghi chú |
|---|---|---|
| **haunv** (Linux) | `/home/haunv/Documents/AI_Animation` | cài 2026-12-22: `.venv` đủ thư viện (Python của uv), Frolvy `/opt/frolvy`, có uv, ffmpeg, Blender; chưa thấy Spine và Codex. Bản repo cũ có dữ liệu ở `/media/haunv/ổ d/AI Animation/` |
| **tungtq** (Linux) | `/media/tungtq/New Volume/Claude2Danim/AI_Anim` | Python `~/.venvs/ai_anim/bin/python -I`; chưa có Spine CLI (11/2026) |
| **ngocvb** (Linux) | | dữ liệu `/home/ngocvb/Desktop/DataHDD/`; trợ lý riêng `/assistant` (chủ ghi ở `tools/.tro_ly_owner`) |
| **huongbtx** | `/home/huongbtx/Desktop/DataHDD/Project/AI_Anim` | thư mục con `AI_Anim/AI_Anim` là gói Spine cũ hơn; `.venv` dùng chung ổ với Windows, đừng chạy `setup.sh` ở đó khi chưa hỏi |

- Lệnh trong tài liệu ghi `.venv/Scripts/python.exe`: trên Linux chạy `bash tools/setup.sh` là có lối tắt này. Python hệ thống không có numpy.
- Trang không vẽ được hình (báo thiếu WebGL): app Claude tự tắt GPU. Sửa hai khoá `isHardwareAccelerationDisabled`, `isHardwareAccelerationAutoDisabled` = false trong `~/.config/Claude/claude_desktop_config.json` (hỏi trước), mở lại app.
- Log phiên cũ của máy ngocvb: sao lưu mỗi giờ ở `/home/ngocvb/Desktop/DataHDD/claude_log_backup/` (`projects/`, `paseo_agents/`), dùng cho `/skillreport`.
- Phòng "You" của trợ lý không có tên thì phải `tro_ly.py room --set <id>`.
- Không `find` cả ổ đĩa (treo phiên). `pkill -f <chuỗi>` có thể giết luôn lệnh đang chạy.
