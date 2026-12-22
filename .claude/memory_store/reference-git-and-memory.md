---
name: reference-git-and-memory
description: "GitHub main chỉ có mã nguồn, master ở máy; /push gộp trước khi đẩy; memory sao lưu trong repo"
metadata:
  type: reference
---

- GitHub `haunguyen99/AI_Anim` (private): nhánh `main` chỉ mã nguồn + kiến thức. `master` là nhánh làm việc trên máy, có dữ liệu, **không bao giờ đẩy**. Chỉ giữ hai nhánh này (2026-11-11).
- Đẩy bằng `/push` (`tools/push_source.py`). Trước đó luôn gộp: `tools/knowledge_merge.py --apply`. Chạy thử thấy dòng `XOÁ` ngoài ý muốn = người khác vừa đẩy: dừng, gộp lại.
- Xung đột cả file thường chỉ do CRLF / LF: so nội dung trước.
- Kiến thức (skill, memory) tự đẩy: hook nhắc, và lịch hằng ngày trên máy có cài. Máy haunv chưa cài lịch (2026-12-22, chờ Hậu quyết).
- Trên máy: commit sau mỗi lần duyệt / trả kèm lý do, bản duyệt gắn tag `<nhân vật>-<clip>-v<N>-approved` (2026-10-21).
- Memory nằm ở `.claude/memory_store/`. Ghi xong chạy `tools/claude_memory.py backup`. Bỏ memory: thêm đường dẫn vào `.claude/memory_store/retired.txt` rồi chạy `claude_memory.py prune` (mọi máy tự dọn theo, file cũ chuyển vào `work/store/_sys/retired/`).
