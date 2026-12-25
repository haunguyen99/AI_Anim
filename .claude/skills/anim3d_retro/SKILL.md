---
name: anim3d_retro
description: "Tự rút kinh nghiệm sau mỗi clip hoặc order Animation 3D, tự tối ưu quy trình, tự nâng cấp Skill và vá nhỏ Tool, đồng thời chủ động đề xuất tạo Skill mới hoặc Tool mới khi thực sự cần thiết. Chạy bắt buộc sau khi chốt clip / đóng order, hoặc gọi tay bằng /anim3d_retro bất cứ lúc nào."
---

# /anim3d_retro: Tự rút kinh nghiệm & Tự tối ưu Quy trình / Skill / Tool

Skill chạy ở **cuối mỗi clip đã chốt / cuối mỗi order**, hoặc giữa chừng khi bị trả bài **≥ 2 vòng ở cùng một lỗi** hay phải lặp tay một thao tác **≥ 3 lần**. Mục tiêu: mỗi việc làm xong phải khiến hệ thống 3D **thông minh hơn, ít lỗi lặp hơn và ít thao tác tay hơn**.

## Bước 1 — Thu thập dữ liệu thật của việc vừa làm
Rà nhanh 4 nguồn (không đoán):
1. Nhật ký sửa / góp ý của người dùng và `director_log.md` (lỗi nào bị bắt, mất mấy vòng, điểm nào người dùng duyệt khác thiết kế).
2. Số đo thật vừa đạt được (góc, biên độ, frame timing, số đỉnh/weight, tỉ lệ pha).
3. Công cụ vừa dùng & thống kê `tools/tool_usage.py report` (lệnh nào chạy nhiều, lệnh nào lỗi/thiếu cờ, bước nào phải làm tay lặp đi lặp lại).
4. Loại anim vừa làm (`anim3d_*`) có rơi vào trường hợp chưa có skill phù hợp không.

## Bước 2 — Xử lý theo 3 tầng quyền hạn

### Tầng 1 — Kiến thức & Hiệu chuẩn Director *(tự làm luôn, không cần hỏi)*
1. **Ghi bài học mới** vào đúng mục trong `.claude/skills/animation/knowledge/details/<chủ đề hoặc loại>.md` (hoặc `frolvy_rig/references/`, `clothphysics/references/`):
   - Đọc file ngay trước khi sửa; **một bài một nơi**, bài mới thay bài cũ thì sửa tại chỗ.
   - Ghi ngày + câu gốc / nguyên tắc + số đo thật; **tuyệt đối không ghi tên dự án hay tên nhân vật**.
   - Chỉ thêm vào `CORE.md` nếu đúng cho mọi clip (< 8 KB).
2. **Hiệu chuẩn Director:** cập nhật `.claude/skills/animation/knowledge/details/director_standards.md` theo mục `#calibration` từ các quyết định duyệt / trả thật của người dùng.

### Tầng 2 — Tự tối ưu Quy trình & Nâng cấp Skill *(tự sửa + báo tóm tắt 2–3 dòng)*
- Nếu một lỗi đã xuất hiện **≥ 2 lần** ở cùng loại anim hoặc bước rig/cloth/export → tự bổ sung ngay vào mục **Bẫy hay gặp / Checklist** của skill tương ứng (`anim3d_<loại>/SKILL.md`, `frolvy_rig/SKILL.md`, `clothphysics/SKILL.md`, `fbx_export/SKILL.md`).
- Nếu một bước trong quy trình gây thừa thao tác hoặc hay gây hiểu nhầm → rút gọn trực tiếp trong `SKILL.md` (giữ ngắn gọn < 25 KB, không chép lặp kiến thức đã có ở `details/`).
- Nếu phát hiện mô tả/đường dẫn tool cũ → cập nhật khớp với thực tế.

### Tầng 3 — Nâng cấp Tool & Chủ động đề xuất Skill / Tool mới
- **Vá nhỏ tool có sẵn** (sửa bug rõ ràng, thêm cờ tiện ích, gộp 2 bước chạy nối tiếp hay dùng trong `tools/frolvy/`, `tools/cloth/`, `tools/fbx/`): **tự sửa + chạy kiểm chứng** (`--help`, dry-run hoặc test trên bản sao) rồi báo rõ đã nâng cấp gì.
- **Chủ động đề xuất tạo Skill mới hoặc Tool mới** *(chỉ đề xuất khi **thực sự cần thiết**, không spam)*:
  - **Ngưỡng đề xuất Skill mới:** gặp loại anim / cơ chế mới lặp **≥ 2 lần** chưa có skill chuyên biệt (vd `anim3d_mount`, `anim3d_climb`, `anim3d_facial`, `anim3d_swimming`), hoặc 1 quy trình con phức tạp hay bị sai.
  - **Ngưỡng đề xuất Tool mới:** một thao tác thủ công phải lặp **≥ 3 lần**, tốn **> 5 phút/lần**, hoặc làm tay rất dễ sai số đo.
  - **Khuôn mẫu đề xuất (tối đa 3 dòng cho mỗi đề xuất):**
    1. *Vấn đề & bằng chứng thật:* (gặp ở đâu, lặp mấy lần, tốn bao lâu / sai gì).
    2. *Lợi ích cụ thể:* (giảm mấy bước, tránh lỗi nào).
    3. *Phạm vi dự kiến:* (tên skill/tool đề xuất — chờ người dùng gật đầu mới tạo).

## Bước 3 — Kiểm chứng & Chốt an toàn (bắt buộc)
1. Chạy `.venv/Scripts/python.exe -I tools/knowledge_check.py` → bắt buộc **0 lỗi** (0 link hỏng, 0 tên dự án lọt vào kiến thức).
2. Nếu có sửa tool Python: chạy kiểm thử cú pháp / `--help` / dry-run xác nhận chạy sạch.
3. **Không đụng** file `.fv` / FBX / layer đã chốt của dự án. **Không tự `git push`** khi chưa có lệnh.

## Bước 4 — Báo cáo kết quả (luôn gọn trong 3 mục)
Trả người dùng đúng 3 gạch đầu dòng:
- **Đã học & hiệu chuẩn:** file kiến thức / `director_standards.md` nào vừa cập nhật.
- **Đã nâng cấp Skill / Tool:** sửa gì ở skill/tool nào (hoặc "không có").
- **Đề xuất Skill / Tool mới (chờ duyệt):** tối đa 1–2 đề xuất đạt ngưỡng theo mẫu 3 dòng (nếu chưa thực sự cần thì ghi "chưa cần thêm").
