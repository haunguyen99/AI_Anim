---
name: animation
description: Quy trình tổng làm anim 3D cho nhân vật game (Frolvy là công cụ chính, xuất FBX cho Unity; Studio/Lab dùng cho xem/review hoặc dự án cũ). Điều phối từ viết brief, ảnh key pose + GIF, rig, chọn skill theo từng loại anim (anim3d_*), blocking, spline/polish, vải sau cùng (/clothphysics), chấm duyệt (/director), xuất FBX (/fbx_export), tới tự rút kinh nghiệm (/anim3d_retro).
---

# Animation 3D (Frolvy-first, animator-first)

Trả lời bằng tiếng Việt. Ref là **ref diễn xuất**, không phải mocap.
- **Công cụ chính:** **Frolvy** (MCP `frolvy` hoặc `tools/frolvy/cli.py`) + **Unity** (đầu ra qua `/fbx_export`).
- **Phụ trợ xem / review / dự án cũ:** Home / Studio (Mesh, Rig, Pose, Review Lab: `docs/app_shell.md`, `docs/data_flow.md`).
- **Không dùng Blender, Cascadeur** để làm anim (Blender chỉ dùng duy nhất cho bước retopo lưới trước khi rig).

## Kiến thức & Bộ skill 3D

**Luôn đọc** `knowledge/CORE.md` (luật mọi clip) và `knowledge/INDEX.md` (mục lục kèm "đọc khi…"). **Chỉ mở `knowledge/details/<file>.md#<mục>` khi task chạm tới nó.**

### Skill khung quy trình
- **Rig mới / sửa rig Frolvy:** `/frolvy_rig` (gộp kiểm lưới/retopo, tái sử dụng hero, đặt joint, Build, skin, control).
- **Đối xứng tay (cùng nhịp & đối pha run/walk):** `/mirror_arm`.
- **Vải & phụ kiện (luôn làm sau cùng khi thân đã chốt):** `/clothphysics`.
- **Xuất & kiểm FBX cho Unity:** `/fbx_export`.
- **Đạo diễn chấm trước mỗi cổng duyệt:** `/director` (subagent `animation-director`).
- **Tự rút kinh nghiệm & nâng cấp Skill/Tool sau mỗi việc:** `/anim3d_retro` *(bắt buộc chạy khi chốt clip hoặc xong order)*.
- **Quản lý clip / review trên Home & Studio:** `/new_clip`, `/check_fb`, `/project`, `/studio`.

### Skill theo từng loại Anim Game (chọn đúng skill ngay khi biết loại clip)
| Loại clip | Skill |
|---|---|
| Đứng chờ, thở, thế thủ, ngắm, bay / pet bay | `/anim3d_idle` |
| Đi, chạy, sprint, strafe, nhảy, dash, quay người | `/anim3d_locomotion` |
| Cận chiến (vũ khí nặng / nhanh), ném, đòn khi di chuyển | `/anim3d_attack` |
| Bắn & nạp đạn (súng lục, trường, trống đạn, nỏ, cung) | `/anim3d_shoot_reload` |
| Ra chiêu phép, gồng lực, Ultimate, triệu hồi, Showcase | `/anim3d_skill` |
| Trúng đòn (Hit), choáng (Stun), hất văng, ngã / Chết | `/anim3d_hit_death` |
| Thao tác máy / công nhân, nhặt đồ, tương tác, Emote | `/anim3d_interact` |

## Ba luồng vào (chọn theo nguồn đầu vào)

- **A — Từ video ref:** cắt ref → viết brief → ảnh pose chính + GIF → P0 → blocking → spline → polish → vải → FBX. (`docs/pipeline_v2.md`).
- **B — Người dùng tự key blocking (hoặc team đưa FBX blocking):** rig Frolvy → duyệt rig → người dùng key → khớp file → phân tích → sửa lỗi → breakdown → trọng lượng → polish → vải → FBX. (`knowledge/details/user_blocking.md`).
- **C — Chỉ có yêu cầu bằng lời / GDD:** intake gộp → viết brief + bảng pha (mẫu: `references/mau_brief.md`) → ảnh pose chính + GIF (`knowledge/details/gdd_stage0.md#body-base`) → P0 → blocking → đi tiếp nhánh B. (`knowledge/details/text_brief.md`).

### Viết Brief trước khi dựng (áp dụng cho A và C)
Hỏi đủ nếu thiếu: nhân vật + prop; loop hay một lần; số frame/fps; góc camera game; có ref không.
Brief gọn gồm 5 phần (mẫu `references/mau_brief.md`): (1) bối cảnh & ràng buộc, (2) bảng pha (`Tên | Frame | Easing | Ý định`), (3) chuyển động theo bộ phận (hông/chân → thân/đầu → prop → tay), (4) bộ phận phụ (vải/tóc/đuôi + độ trễ), (5) key plan gắn nhãn nguồn `[ref]` / `[concept]` / `[thiết kế]`. Chưa dựng pose khi brief chưa được duyệt.

## Luật bắt buộc cho mọi luồng (đã chốt)
1. **Cổng duyệt + Director:** Không sang bước sau khi người dùng chưa duyệt bước trước. Trước mỗi cổng duyệt gọi `animation-director` kèm brief, ref, ảnh sheet, **ảnh cận bàn tay/vũ khí 2 góc**, số đo QA. **Cần sửa / Chặn** → sửa lỗi mức A rồi gọi lại (tối đa 2–3 vòng). Người dùng duyệt cuối; ý người dùng thắng ý director.
2. **Ảnh pose chính + GIF trước khi dựng 3D** (A và C): tắt phụ kiện che người, chụp model → vẽ các pose chính → ghép GIF mỗi anim → người dùng duyệt → mới dựng 3D.
3. **Nhiều clip:** một Agent blocking tất cả clip → người dùng chốt → hỏi có chia polish không → đủ clip mới ghép, kiểm thế nối, gọi director.
4. **Vải và phụ kiện làm sau cùng**, khi thân đã chốt, không đổi key thân (`/clothphysics`).
5. **Chốt bước nào đưa video bước đó lên SyncSketch**, đúng file có số frame mà người dùng đã xem và chốt.
6. **Chốt clip / xong order → chạy `/anim3d_retro`:** ghi bài học vào `knowledge/details/`, hiệu chuẩn `director_standards.md`, nâng cấp skill/tool nếu gặp lỗi lặp hoặc điểm nghẽn, và chủ động đề xuất skill/tool mới khi thực sự cần.

## Nguyên tắc làm việc
1. **Mắt trước.** So REF cạnh ANIM ở từng view (cam game, top, side), gọi tên lỗi bằng lời rồi sửa thẳng vào pose. Không lạm dụng bộ giải số toàn thân.
2. **Camera game trước mọi thứ.** Biết góc nhìn thật của game (top-down, side-scroll, 3/4 sau lưng) trước khi đặt P0.
3. **Đo cái đo được, đọc phần còn lại bằng mắt**, ghi rõ `[đo]` / `[mắt]`.
4. **Mỗi vòng feedback sửa trọn trong một version**, tự kiểm bằng render/chụp viewport trước khi gửi.
5. **Blocking thô → tinh:** hông/chân (khoá sàn) → thân/đầu → vũ khí/prop → tay/ngón.
6. **Trục khớp đo lại trên từng rig**, không suy từ rig khác. Không tự ý sửa file `.fv` / FBX / layer đã chốt.

## Luồng phụ: Studio / Lab (xem, review hoặc dự án cũ)
Mesh Lab → Rig Lab → Pose Lab → Review Lab (`work/store/`, `docs/storage.md`). Một phiên chỉ một trang đang sửa. Rig FBX team có prop/tóc mà Studio bỏ xương: dùng `tools/rigpose.py` + `tools/poselab_model.py`.
