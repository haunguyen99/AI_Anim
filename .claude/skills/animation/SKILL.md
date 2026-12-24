---
name: animation
description: Làm anim 3D cho nhân vật game trên các trang Lab (Mesh/Rig/Pose/Review trong Home, không Blender, không Cascadeur). Claude làm như animator senior - phân tích ref hoặc yêu cầu, dựng P0 và blocking trên Pose Lab, spline + polish, kiểm giải phẫu, xuất FBX cho Unity. Dùng khi người dùng muốn anim cho model của họ từ video ref, từ file blocking FBX của team, hoặc chỉ từ mô tả bằng lời, hoặc muốn sửa/xuất anim đã có.
---

# Animation (animator-first)

Trả lời bằng tiếng Việt. Ref là **ref diễn xuất**, không phải mocap. Công cụ: Home / Studio (Mesh, Rig, Pose, Review Lab: `docs/app_shell.md`, `docs/data_flow.md`) và Frolvy (MCP `frolvy`, `tools/frolvy_port.py`). Không dùng Blender, Cascadeur để làm anim (người dùng bỏ 2026-10-27).

## Kiến thức (đọc lõi mỗi task, chi tiết khi cần)
**Luôn đọc** `knowledge/CORE.md` (luật một dòng cho mọi clip) và `knowledge/INDEX.md` (mục lục kèm "đọc khi…", trạng thái từng loại anim). **Chỉ mở `knowledge/details/<file>.md#<mục>` khi task chạm tới nó.**

**Sau mỗi task** (mỗi vòng review sửa xong, mỗi clip duyệt / xuất), không cần hỏi: ghi bài học theo mục "Cập nhật sau mỗi task" của `INDEX.md`. Một bài một nơi, sửa bài cũ tại chỗ, có ngày + câu gốc + số đo.

## Ba quy trình: chọn theo nguồn vào
Đăng ký clip và nối các trang bằng `/new_clip`; rig bằng `/rig` (Studio) hoặc `/frolvy_rig`, `/frolvy_auto_rig` (Frolvy); đọc note review bằng `/check_fb`.
- **A, từ video ref:** cắt ref → phân tích → ảnh pose chính + GIF → P0 → blocking → spline → polish. `docs/pipeline_v2.md`.
- **B, người dùng tự key blocking:** AI rig trên Frolvy → duyệt rig → người dùng key → "key xong" → FBX sang Studio → khớp file → phân tích → sửa lỗi → pose chuyển tiếp → trọng lượng → polish → FBX. Team đưa sẵn FBX blocking thì vào thẳng bước khớp file. `knowledge/details/user_blocking.md`.
- **C, chỉ có yêu cầu bằng lời:** intake gộp → bản thiết kế + bảng timing → ảnh pose chính + GIF → pose kể chuyện 10 % → blocking 25–50 % → đi tiếp nhánh B từ bước 3. `knowledge/details/text_brief.md`.
- **Giai đoạn 0, có GDD** (chạy trước A/B/C): danh sách anim + câu hỏi → phân tích có nhãn nguồn → ảnh key pose trên render model thật. `knowledge/details/gdd_stage0.md`. Rig team có prop / tóc mà Studio bỏ xương: dựng bằng `tools/rigpose.py`, đưa vào Pose Lab bằng `tools/poselab_model.py`.
- **Làm trọn trong Frolvy** (game công nhân, hero song đao, chibi pháp sư, chibi súng trường, Pet): vẫn theo A / B / C và các cổng duyệt, đọc thêm các mục Frolvy trong `user_blocking.md`.

Mọi quy trình có **cổng duyệt**: không sang bước sau khi người dùng chưa duyệt bước trước.

**Director trước mỗi cổng duyệt:** gọi subagent `animation-director` với clip id, mốc, version, đường dẫn brief / analysis, ref, ảnh sheet, số đo QA, scratchpad. **Cần sửa / Chặn** → sửa lỗi mức A rồi gọi lại (tối đa 2 vòng, vẫn chưa qua thì gửi người dùng kèm phần chưa duyệt). **Duyệt** → gửi người dùng kèm 1–2 dòng tóm tắt.
Người dùng duyệt cuối; ý người dùng thắng ý director. Mỗi khi người dùng duyệt / trả một bản: cập nhật `knowledge/details/director_standards.md` theo mục "Cách học", làm luôn không đợi nhắc.

**Áp dụng cho cả ba quy trình** (Hậu chốt 2026-12-22 và 2026-12-23; chi tiết: `docs/pipeline_v2.md` mục 2D):
- **Ảnh pose chính + GIF trước khi dựng 3D** (A và C, không cần ở B): phân tích chốt xong → tắt phụ kiện che người, chụp model → vẽ các pose chính → ghép GIF mỗi anim → người dùng duyệt → mới dựng pose. `knowledge/details/gdd_stage0.md#body-base`.
- **Nhiều clip:** một Agent blocking tất cả clip → người dùng chốt → hỏi có chia polish không → đủ clip mới ghép, kiểm thế nối, gọi director.
- **Vải và phụ kiện làm sau cùng**, khi thân đã chốt, không đổi key thân (`/clothphysics`).
- **Chốt bước nào thì đưa video bước đó lên SyncSketch**, đúng file người dùng đã xem và chốt. Mới duyệt một phần thì chưa đưa lên.

## Chuỗi trang (trong Home)
Mesh Lab → Rig Lab (khớp, skin; dùng luôn xương / skin khách nếu mesh đã rig) → Pose Lab (pose, key, spline, vật lý, xuất FBX) → 🎞 playblast nhiều camera sang Review Lab → note theo frame, `/check_fb`. Studio gộp các trang này. Dữ liệu ở `work/store/` (`docs/storage.md`): **một phiên chỉ một trang đang sửa**, đừng sửa tay file trong đó khi trang đang mở.

## Nguyên tắc làm việc
1. **Mắt trước.** Mọi lỗi / feedback: đặt REF cạnh ANIM ở mọi view (cả top và view game), gọi tên lỗi bằng lời (bộ phận nào, hướng nào), rồi sửa thẳng vào pose. Bộ giải số chỉ cho bài toán nhỏ, rõ ràng; tối ưu silhouette toàn thân từng ra tư thế hỏng (tay giãn).
2. **Camera trước mọi thứ.** Mỗi clip hiệu chỉnh riêng theo lưới nền của ref (`docs/pipeline_v2.md`). Biết camera game của nhân vật: boss chùy = top-down, game bắn ngang = nhìn ngang, game công nhân = trên cao nhìn lưng.
3. **Đo cái đo được, đọc phần còn lại bằng mắt**, ghi rõ [đo] / [mắt].
4. **Đáp án (FBX gốc), nếu người dùng đưa, chỉ để chấm điểm.** Nếu nó ảnh hưởng lựa chọn thì nói ra.
5. **Mỗi note của người dùng → frame, bộ phận, vấn đề, cách sửa**; sửa mọi note của vòng trong **một** version, tự kiểm bằng render nhanh rồi mới đăng.
6. **Blocking hàng loạt:** làm tay các key khó nhất trước; phần còn lại: trộn key hai bên → khoá chân theo lịch tiếp xúc → bám prop → thân → đầu → tay, rồi **kiểm mắt từng key theo lô**. Fit silhouette không bao giờ thay kiểm mắt.
7. Trục khớp và giới hạn theo từng rig, không suy từ rig khác. Rig FBX team (Maya): trục dọc xương = local −X, khuỷu / gối gập quanh local Z, ngón cuộn quanh local Y; luôn đo lại trên rig mới.
