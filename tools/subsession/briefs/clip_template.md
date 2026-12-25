# Agent clip {CLIP} (việc {ID}: {TITLE})

Bạn chỉ làm **spline và polish phần thân cho MỘT clip: {CLIP}**, từ bản blocking Hậu đã chốt. Agent chính của việc ({ID}) lo ghép, director, vải và gửi demo. Trả lời tiếng Việt, ngắn.

- File của bạn: `{FV}` (bản sao riêng). **Chỉ sửa file này**; file phụ, ảnh thử để ở `{OUT}/`. Không mở để lưu, không ghi vào file của clip khác, file blocking chung hay file gốc của Hậu.
- Đọc trước: `work/_inbox/{ID}/KE_HOACH.md` (mốc frame, fps, điểm trúng đòn), nhật ký `work/jobs/{ID}.md` (góp ý của Hậu), `.claude/skills/animation/SKILL.md` và `knowledge/CORE.md`, bẫy Frolvy ở `.claude/skills/frolvy_rig/references/`.
- Ghi chú riêng cho clip này: {NOTE}

## Cách làm
1. Mở file trong **cửa sổ Frolvy và cổng riêng của bạn** (`tools/frolvy/frolvy_open.sh`, `tools/frolvy/frolvy_port.py`, `tools/frolvy/frolvy_call.py`). Trước mỗi đợt sửa, kiểm cửa sổ ở cổng đó đang mở đúng file của bạn. Không đụng cổng, cửa sổ của Agent khác hay của Hậu, không đóng cửa sổ không phải mình mở.
2. **Giữ nguyên pose và frame của các key blocking đã chốt.** Chỉ thêm key giữa, chỉnh đường cong, overlap. Thấy pose chốt có lỗi thì báo Agent chính, không tự đổi.
3. Thế đầu và thế cuối phải trùng pose nối đã ghi trong kế hoạch (thường là Idle F0): đo và ghi độ lệch.
4. Phụ kiện vải (áo choàng, khăn) tắt, không diễn: Agent chính làm sau khi ghép.
5. Tự kiểm từng frame (xoắn, giật, trượt chân, vũ khí rời tay), render nhanh để xem.

## Báo lại
- Xong, bị kẹt hoặc cần quyết định: `.venv/Scripts/python.exe -I tools/jobs.py send {ID} "[Agent clip {CLIP}] <xong gì, file nào, số đo thế đầu / cuối, chỗ còn yếu hoặc câu hỏi>"`.
- **Không gửi HorusChat, không `jobs.py say / notify-hau / set / progress`**: chỉ Agent chính nói với Hậu và cập nhật thẻ.
- Việc Agent chính giao thêm đến qua hộp thư. Xong thì đóng cửa sổ Frolvy của mình rồi kết thúc lượt.
