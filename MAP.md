# MAP: bản đồ project AI Animation

File nào ở đâu, file mới lưu vào đâu. Đọc trước khi tạo script hay thư mục mới để tránh trùng. Tạo, đổi tên, dời file thì sửa lại MAP này.

- **Mỗi mục một dòng, ≤ 250 ký tự**: làm gì, khi nào dùng. Cách dùng chi tiết ở docstring đầu file hoặc skill. Lịch sử từng bản: git và nhật ký của clip. Bài học: `knowledge/`, không ghi ở đây.
- `work/<dự án>/…`, `Assets/`, `test_assets/` phần lớn **không có trong git**: chỉ nằm trên máy làm dự án đó. Không thấy trên máy này là bình thường.
- Lệnh Python: `.venv/Scripts/python.exe -I tools/…` (Linux: `tools/setup.sh` tạo sẵn lối tắt cùng tên, hoặc dùng `~/.venvs/ai_anim/bin/python`).

Bắt đầu làm việc: `tools/home/start.bat` (máy khác cùng mạng: `tools/home/start_lan.bat`, không có mật khẩu, chỉ dùng trong mạng tin cậy).

| Địa chỉ | Là gì | Mở bằng |
|---|---|---|
| http://127.0.0.1:8780 | **Studio** (viewport, General / Rig / Image Key / Pose) | `/studio [nhân vật] [workspace]` |
| http://127.0.0.1:8780/home | **Home** (dự án → anim); còn `/keypose`, `/sessions`, `/harness/` | `/project` |
| http://127.0.0.1:8781/spine | **Spine Live** (server riêng) | `/spinelive` |
| http://127.0.0.1:8782/asset | **Asset Split** (server riêng) | `tools/asset_split/start.sh`, `start.bat` |

Trạng thái từng clip: `work/clips.json` (xem trên Home). MAP không ghi tên dự án, nhân vật.

## Kiến thức và quy tắc

| Đường dẫn | Nội dung |
|---|---|
| `CLAUDE.md`, `.claude/rules/vfx-art-lead.md` | Quy tắc mọi phiên đọc tự động; luật art lead cho VFX |
| `.claude/skills/animation/` | Skill làm anim 3D: `SKILL.md` quy trình, `knowledge/CORE.md` luật mọi clip, `knowledge/INDEX.md` mục lục, `knowledge/details/<chủ đề>.md` chỉ mở khi cần |
| `.claude/skills/animation/knowledge/details/physics.md` | Vật lý + ragdoll Pose Lab: lò xo, va chạm, cân bằng, ngã, Về đích |
| `.claude/skills/animation/knowledge/details/pet.md` | Pet bay: anim, rig, thay mesh cho Pet đã có anim |
| `.claude/skills/animation/knowledge/details/asset_split.md` | Asset Split: luồng làm, luật phân vùng, bù phần khuất, sửa code |
| `.claude/skills/animation/knowledge/details/director_standards.md` | Ngưỡng duyệt đã học; đọc trước khi director chấm |
| `.claude/agents/animation-director.md` + skill `/director` | Đạo diễn độc lập, chấm mỗi mốc anim / rig, không sửa; nhật ký `director_log.md` của clip |
| `.claude/memory_store/` | Bản sao bộ nhớ Claude trong git (`tools/claude_memory.py`) |
| `tools/knowledge_check.py` | Kiểm kiến thức: link hỏng, file mồ côi, file quá dài. Chạy sau khi sửa skill / knowledge / docs |
| `.claude/output-styles/anim-team.md`, `.claude/settings.json`, `.claude/launch.json` | Kiểu trả lời "Anim Team"; hook của repo; cấu hình preview server |
| `.mcp.json` | MCP dùng chung: `spine`, `harness`. `frolvy`, `maya`, `horuschat`, `rocketchat`, `comfyui` khai riêng từng máy |
| `.claude/usage/`, `tools/tool_usage.py` | Đếm số lần gọi công cụ; `report` trước khi xoá hay đưa một tool vào Frolvy |

### Skill

| Skill (`.claude/skills/<tên>/`) | Dùng khi |
|---|---|
| `new_clip`, `check_fb`, `project`, `studio`, `rig` | Đăng ký clip; nhận góp ý đã gửi; mở Home; mở Studio; rig trong Studio |
| `frolvy_rig` | Luật rig trong Frolvy. `references/`: `joints.md` đặt joint, `skin_rules.md`, `controls_picker.md`, `frolvy_traps.md` bẫy app, `unity_export.md`, `fit_table_example.md` |
| `frolvy_rig/scripts/` | `frolvy_rig_tools.py` (kiểm model, sau Rebuild, thử biến dạng), `frolvy_layers.py` (sửa anim trên layer) |
| `frolvy_auto_rig` | Trình tự rig nhân vật mới. `references/`: `cases.md` số thật từng con, `retopo_blender.md` bước 1b, `make_fit_template.py`; `scripts/auto_rig.py`, `scripts/ctl_rings.py` |
| `clothphysics` | Vải trong Frolvy. `references/team_cloth.md` mốc vải đã duyệt, `references/simulation.md` mô phỏng từng bước, đo xuyên |
| `mirror_arm`, `mirror_arm_run_walk` | Copy tay trái ↔ phải trong Frolvy: cùng nhịp / lệch nửa chu kỳ |
| `vfx-maker`, `vfx-shader`, `vfx-code` | VFX Unity: texture + particle / cần shader / hoàn toàn bằng code |
| `agent-free`, `agent-mini`, `subsession`, `agent-dashboard` | Phiên Paseo dài; subagent ngắn; phiên nền VS Code; sơ đồ agent / skill |
| `assistant`, `assistant_on`, `assistant_off`, `doi_danh_tinh` | Trợ lý cá nhân; đổi danh tính WorkAI / HorusChat |
| `push` | Đẩy mã nguồn + kiến thức lên GitHub `main` |

## Spine 2D

(`tools/spine_live/pack_codex.py` lấy các dòng bảng có chữ "spine" ở cột đầu làm `docs/SPINE_MAP.md`: giữ dạng bảng.)

| Đường dẫn | Nội dung |
|---|---|
| `.claude/skills/spine2d/` | Quy trình rig + anim Spine. `references/`: `psd-asset.md`, `rig-mesh-weight.md`, `skin-constraint-json.md`, `anim-timing.md`, `spine-live.md`, `cases.md` |
| `.claude/skills/tachlayer/` (Spine) + `tools/asset_split/partkit.py` | Tách concept phẳng thành layer rig được: `guide` khớp + khối chi, sheet gửi model, căn theo nét gốc, `review` xem lại (viền, cùng tỉ lệ, bẻ thử) |
| `.claude/skills/gamedesign/` | Nghiên cứu game tham khảo có ghi nguồn, viết design game mới từ base của game mẫu, viết / soát GDD, tách thành danh sách màn, asset, anim, VFX cho các khâu sau. Mẫu ở `assets/`; file từng game ở `work/<dự án>/gdd/` |
| `.claude/skills/2dui/` | Quy trình đồ hoạ 2D cho game (icon, vật phẩm, nền, title, màn, popup): chốt yêu cầu, gen ảnh, tách nền bằng MCP `art-tools`, dựng UI trong FigCraft, kiểm và giao PNG. Chuẩn riêng từng game ở `art-profile.md` của game đó |
| `tools/asset_split/check_machine.py` | Bước 0 của `/tachlayer`: máy có gì để vẽ bù phần khuất, thiếu gì, nối thế nào |
| `tools/asset_split/lama.py` | LaMa trên máy, dự phòng cuối: `fill` lấp phần khuất nhỏ và tự xét được / xem kỹ / không; `download` |
| `tools/asset_split/part_table.py` | Kiểm bảng phân tích chi tiết (là gì, gắn vào đâu, trên / dưới, phần khuất) và đối chiếu với bộ layer |
| `tools/asset_split/part_check.py` | Soi từng chi tiết sau khi ghép: so concept + xoay thử xem đủ cho rig / anim chưa |
| `tools/asset_split/order_check.py` | Dò lớp Spine / PSD xếp sai thứ tự so với concept; `--suggest` thử đổi từng cặp |
| `tools/asset_split/closeup.py` | Phóng to cổ, bàn tay, khuỷu, giày: concept cạnh bản ghép, bắt buộc trước khi gửi |
| `tools/spine/swap_layers.py` | Thay hình vài layer trong rig đã có anim, giữ nguyên xương và key |
| `tools/spine/rig_kit.py` | Dựng skeleton từ thư mục layer + bảng khai báo xương / lưới / weight / IK; mẫu `.claude/skills/spine2d/examples/stand_rig_cfg.py` |
| `tools/setup_doc.py` | Viết `HUONG_DAN_SETUP.pdf` (cài vào Unity / Godot / Unreal từng bước) từ bản giao Spine / FBX; `check` soát gói trước khi gửi, `runtime` lấy bộ cài Spine |
| `tools/spine/engine_pack.py` | Đổi bản xuất Spine chuẩn thành gói cho Godot / Unreal / Unity màu Linear |
| `tools/spine/unity_check.py` | Mở thử bản giao Spine trong Unity thật, chụp từng anim |
| `tools/spine/mesh_check.py` | Soát lật / đè lưới Spine mọi frame hoặc theo tư thế bẻ thử, có tính IK |
| `tools/spine/gap_check.py` | Soi khe hở giữa các lớp Spine khi diễn (lộ nền / lớp dưới), ghi ảnh soi từng khe |
| `.claude/skills/skillidle/`, `.claude/skills/skillactive/` (Spine) | Dựng idle loop / active nối idle; `CASES.md` kho case đã duyệt, `examples/` cấu hình mẫu |
| `.claude/skills/exportspine/` + `tools/spine/export_spine.py` | Xuất bản giao theo setting Export của người dùng; `--dry` xem trước, `--rename cũ:mới`. Máy không cài Spine thì tự đóng gói (`tools/spine/pack_nospine.py`), `--max-mb`, so từng frame với bản duyệt |
| `.claude/skills/spinelive/` + `tools/spine_live_recent.py` | Mở Spine Live với file sửa gần nhất; `--list N` |
| `.claude/skills/skillreport/` + `tools/report/` (Spine Live) | Báo cáo phiên làm việc AI + slide: `session_stats.py` số liệu, `render_versions.py` video tiến độ; danh sách ở `REPORTS.md` |
| `tools/spine/new_spine_anim.py` | Bắt đầu anim Spine mới: tạo thư mục, brief, script mẫu, ghi sổ clip. Không ghi đè |
| `tools/spine/anim_kit.py`, `idle_engine.py`, `active_engine.py` | Bộ máy dựng idle / active từ file cấu hình; `anim_kit.user_edits` gọi trước khi dựng lại để giữ key tay |
| `tools/spine/anim_params.py` | Script khai tham số (`params.json`) để kéo thanh trượt trên Spine Live |
| `tools/spine/key_reduce.py`, `tools/spine/anim_cut_range.py` | Giảm key mà giữ nguyên chuyển động; cắt một đoạn frame khỏi anim |
| `tools/spine/rig_demo.py` | Anim demo rig, chạy sau mỗi lệnh rig |
| `tools/spine/trial.py` | Bản thử: `new` / `add` / `done` / `list` / `sweep`; ghi `trials.md` rồi xoá file thử |
| `tools/spine/render_spine.py` | Xem trước GIF + contact sheet không cần trang mở. Không có IK, clipping |
| `tools/spine/render_runtime.py` | Ảnh / video bằng runtime Spine thật trong Chrome ẩn, không cần trang mở: nhiều skeleton, nhiều track, nối đoạn, soi cận |
| `tools/spine/live_video.py` | Video MP4 bằng runtime thật qua trang Spine Live, có số frame |
| `tools/spine_live_cmd.py` | Lệnh tới Spine Live: `show`, `pose`, `measure`, `snap`, `notes`, `wait`, `history` |
| `tools/spine_live_replay.py` | Dựng lại skeleton từng bước cho người dùng xem |
| `tools/spine_live/` | Trang Spine Live: `server.py`, `ensure_server.py` bật server, mỗi tính năng một file `.js`. Trang làm được gì: `spine2d/references/spine-live.md` |
| `tools/spine_live/make_portable_win.py`, `tools/spine_live/pack_codex.py` | Đóng gói: bản chạy offline cho Windows; gói Spine cho Codex / Claude |
| `tools/home/spine_live.py`, `spine_edit.py`, `spine_joint.py`, `spine_skin.py`, `spine_bridge.py` | Phần server của Spine Live: xem + key, curve + lưới, sửa xương (phím D), skin, cầu nối lệnh |
| `tools/spine_mcp/` | MCP server `spine`: chạy Spine CLI, sửa skeleton JSON |
| `work/<dự án>/spine/<Anim>/` | Một anim Spine: `images/`, `src/` PSD, `ui/` nền game, `build_*.py`, `export/`, `preview/`, `_live/` bản tạm, `_vN/` bản cũ |

## tools/: dùng chung

### Studio, Home, Lab

| Đường dẫn | Nội dung |
|---|---|
| `tools/studio_cmd.py` | Cầu nối Claude → Studio đang mở: state, vis, joint, rig, anim, obj, notes, snap… Danh sách lệnh: `cmds` |
| `tools/studio/` | Mã Studio: `core/` (lệnh, viewport, giao diện), `modules/` (mesh, skel, rig, pose, props, notes, keypose…), `workspaces.js` bố cục. Thiết kế: `docs/studio_design.md` |
| `tools/studio/port_rig.py`, `port_pose.py`, `pose_patches.py` | Sinh `modules/rig_engine.js`, `pose_engine.js` từ bản Lab gốc. **Không sửa tay** hai file đó |
| `tools/home/` | Server Home 8780 (`server.py`), trang dự án, kho `store.py` + `localdb.js`, nhập FBX `fbx_import.py`, dữ liệu rig / pose, cầu nối `studio_bridge.py` |
| `tools/home/scene_file.py` | File cảnh `.aas`: chuyển một nhân vật kèm rig + anim sang máy khác (`docs/storage.md`) |
| `tools/home/sessions.py`, `sessions.html` | Trang `/sessions`: xem, giao việc, nhắn, dừng phiên Claude trên máy này |
| `tools/clip_registry.py` | Đọc / ghi sổ `work/clips.json`, thêm version, `build` lại trang Pose / Review |
| `tools/notes_watch.py`, `tools/notes_watch_hook.py` | Bộ canh nền: ghi chú vẽ, cổng Rig, góp ý Pose, yêu cầu ảnh / anim mới; hook nhắc bật khi Studio đang mở |
| `work/pose_lab/` | Pose Lab gốc: `index.html` (POSES), `split_pages.py`, `fbx/` đọc + ghi FBX, `models/` glTF. Vật lý: `docs/poselab_*.md` |
| `work/review_page/` | Review Lab gốc: `index.html`, `split_pages.py`, `clips/` webm + jpg |
| `work/rig_lab/` | Rig Lab gốc `template.html`; `build_char.py`, `build_page.py` dựng trang; `extract_fbx.py`, `propose.py`, `skel_from_weights.py` lấy khớp; `chars/<id>.json` nhân vật |
| `work/rig_lab/` (sửa skin) | `lbs_test.py` đo biến dạng, `mirror_skin.py`, `clean_skin.py`, `arm_skin.py`, `leg_skin.py`, `elbow_ring.py`. `patch_*.py` chỉ là lịch sử sửa, không chạy lại |
| `work/mesh_lab/` | Mesh Lab gốc: `template.html`, `build_mesh.py` (`docs/mesh_lab.md`) |
| `work/patch_localdb.py` | Nhúng lại `localdb.js` vào ba Lab gốc (`--refresh`) |
| `work/store/` | Kho dữ liệu các trang (key, ghi chú, cổng duyệt, skin); `_sys/` là trạng thái bộ canh, log |
| `work/snapshots/` | Bản nhân vật cố định cho team xem, xoay khớp, khoanh ghi chú; https://claude.ai/artifact/WBG7GjNKiCq17YTa3m8wH9 |

### Anim và rig ngoài Frolvy

| Đường dẫn | Nội dung |
|---|---|
| `tools/rigpose.py` | FK + IK tay + skin + render trên đủ khung xương FBX của team (có prop, tóc) |
| `tools/poselab_model.py` | Rig FBX + texture + frame pose → model Pose Lab |
| `tools/joint_rules.py` + `tools/joint_rules/biped.json` | Giới hạn + liên động khớp: `audit`, `apply`. Chạy sau mỗi key; luật riêng của job ở `joint_rules.json` |
| `tools/retarget/` | Retarget Mixamo → xương team: `retarget.py`, `restyle.py` theo style game, `compare.py`, `compare_video.py`, `maps/` bảng nối xương |
| `tools/physics_sim.py` | Bản Python của lớp vật lý Pose Lab, để kiểm chéo |
| `tools/render_fbx_tex.py` | Ảnh tĩnh FBX đúng màu, trực giao, không cần GPU; làm ảnh ref model thật |
| `tools/quick_sheet.py`, `tools/lookgrid.py` | Gộp render nhanh / ảnh look nhiều frame thành một ảnh để tự kiểm |
| `tools/ref_timing.py`, `tools/part_strips.py`, `tools/part_overlay.py` | Phân tích video ref: đo chuyển động từng bộ phận, dải thời gian, chồng khối lên ref |
| `tools/eye_diff.py`, `tools/sweep_score.py`, `tools/clip_check.py`, `tools/keyedit.py` | Đồ của quy trình ref cũ: so silhouette, chấm điểm, prop xuyên thân, sửa `keys.json` |
| `tools/frame_burn.py` | Ghi số frame lên video demo |
| `tools/maya_mcp/` | MCP Maya 2024 qua cổng 7022; bật listener trong Maya trước (README) |
| `tools/maya_tools/straighten_uv/` | Tool Maya duỗi thẳng UV, kéo thả vào viewport để cài (README) |

### FBX

| Đường dẫn | Nội dung |
|---|---|
| `tools/fbxanim.py` | Đọc xương + đường cong anim FBX binary |
| `tools/fbx_rebind.py` | Mesh mới vào rig cũ của game, một lệnh, có báo cáo + ảnh kiểm |
| `tools/fbx_replace_mesh.py`, `tools/fbx_remove_mesh.py` | Thay / xoá mesh trong FBX binary, phần còn lại giữ từng byte |
| `tools/fbx_root_skin.py` | Kiểm / sửa joint `root` lỡ có skin (luật: root không skin); chạy trước khi đẩy rig |
| `tools/fbx_ascii_keep.py` | Lọc FBX ASCII của Frolvy: giữ cây xương + mesh; `--no-meshes` cho file anim |
| `tools/fbx_unity_bind.py`, `fbx_unity_bind_rot.py`, `fbx_add_bindpose.py` | Sửa bind pose FBX Frolvy cho Unity; bản `_rot` cho rig có joint orient |
| `tools/fbx_add_root.py`, `fbx_add_sibling.py`, `fbx_reparent.py`, `fbx_strip_anim.py`, `fbx_fix_mesh_frame.py` | Thêm nút root / Dummy, đổi cha, bỏ clip khỏi Base, sửa mesh sai khung. Chọn cái nào: `export.md#frolvy-unity` |
| `tools/sdr_paths.py` | Đường dẫn Unity game bắn ngang theo map |

### Frolvy

| Đường dẫn | Nội dung |
|---|---|
| `tools/frolvy_port.py` | Windows: chạy code / lệnh một bước trong Frolvy theo cổng: `scene`, `keys`, `clear`, `reset` |
| `tools/hero_reuse.py` (+ `hero_reuse_frolvy.py`, bước `dung` trong Frolvy) | Model mới trùng thân hero đã rig: `so` (trùng từng vùng), `chep` (khớp + skin thân, báo mảnh phải làm riêng), `dung` (Build + bind trong Frolvy trống, cổng riêng). Trình tự: skill `frolvy_auto_rig` mục 0b |
| `tools/frolvy_call.py`, `tools/frolvy_open.sh`, `tools/frolvy_play_toggle.py` | Linux: chạy code trong Frolvy; mở file `.fv` ở cửa sổ mới; phím tắt Play |
| `tools/frolvy_shot.py`, `tools/_pt_frames.py` | Chụp viewport một / nhiều frame theo cổng để tự kiểm |
| `tools/frolvy_inbetween.py` | Thêm breakdown vào hero song đao Attack_02, không đổi key có sẵn |
| `tools/frolvy_plugins/fit_controls/`, `rig_pose_tools/` | Đưa control ra ngoài mesh (chạy ngay sau Build Rig); về T-pose một nút |
| `tools/frolvy_plugins/anim_ops/`, `loop_seam/`, `mirror_limb/`, `overlapper/` | Lệnh scene / key một bước; nối mượt loop; copy tay trái ↔ phải; overlap cho chuỗi |
| `tools/frolvy_plugins/motion_trail/`, `hero_textures/`, `ai_retopo/` | Vẽ quỹ đạo (Clear trước khi lưu / xuất); gắn texture hero song đao; retopo |
| `tools/retopo/` | Bước 1b: retopo + bake bằng Blender nền (`ai_retopo.py`), bake sang mesh có sẵn, add-on Blender. Chỗ duy nhất còn dùng Blender |
| `tools/cloth_job.py`, `tools/cloth_launch.sh` | Vải: một lệnh cho một file anim; mở / tắt cửa sổ Frolvy ở cổng riêng |
| `tools/cloth_batch.py`, `cloth_generic.py`, `frolvy_cloth_sim.py`, `frolvy_cloth_drape.py`, `cloth_test_run.py` | Vải: bộ mô phỏng chạy trong Frolvy (rig mẫu / rig bất kỳ), chạy lô thử |
| `tools/cloth_eval.py`, `cloth_fit.py`, `cloth_fit_collect.py`, `cloth_ref_run.py`, `cloth_ref_dump.py`, `cloth_ref_analyze.py`, `cloth_ref_apply.py` | Vải: đo xuyên, học tham số, thu và cóp vải đã duyệt của team |
| `tools/pet_chot.py`, `pet_fbx_finalize.py`, `pet_frolvy_tidy.py`, `pet_playblast.py`, `workai_pet_sync.py` | Pet: dọn + kiểm khi chốt, sửa FBX cho Unity, mở bản mới nhất, playblast, trạng thái WorkAI |
| `work/frolvy_feedback.md` | Sổ lỗi Frolvy, soạn sẵn để gửi khi người dùng đồng ý |

### Ảnh key pose, GDD, asset 2D

| Đường dẫn | Nội dung |
|---|---|
| `tools/gpt_image.py` | Vẽ / sửa ảnh bằng gpt-image qua API của team (cấu hình Claude Code của máy); `--check` xem máy dùng được chưa |
| `tools/codex_img.py` | Tạo ảnh qua Codex CLI (gói ChatGPT), ~80–120 s / ảnh |
| `tools/keypose_gen.py`, `keypose_chain.py`, `keypose_scale.py` | Làm yêu cầu ảnh key pose; chuỗi ảnh như flipbook, ghép GIF duyệt (`gif`); đo tỉ lệ vũ khí. Quy trình: `gdd_stage0.md` |
| `tools/keypose/` + `tools/home/keypose.py` | Trang `/keypose` duyệt ảnh; dữ liệu `work/<dự án>/<job>/keys/`, `work/store/keypose/` |
| `tools/gdd_read_xlsx.py`, `tools/gdd_xlsx_images.py` | Đọc chữ / tách ảnh từ GDD xlsx |
| `tools/asset_split/` | Trang tách asset 2D thành layer, bù phần khuất, xuất PSD; dữ liệu `work/asset_split/<doc>/` |

### Chat, WorkAI, phiên con

| Đường dẫn | Nội dung |
|---|---|
| `tools/ai_animation.py` + `tools/claude_cmd.py` | Chạy AI Animation bằng Claude nền, không cần Paseo (2026-12-22): `ai_animation.py on/off/status` = lễ tân + bộ canh HorusChat trên **một máy trực** (ghi ở `work/jobs/may_truc.json`, máy khác đang trực thì từ chối bật); `claude_cmd.py run/ls/logs/send/inbox/flush/stop` = phiên nền, `jobs.py start/send/logs` gọi qua nó (đổi lại Paseo: ghi `paseo` vào `tools/.runner`). Làm anim thì nhiều máy cùng được. Quy trình: `docs/quy_trinh_nhan_viec_horuschat.md` |
| `tools/ai_animation_app.py` + `.svg` | App nhỏ (GTK, Linux, chạy bằng `/usr/bin/python3`) bật / tắt Quản lý (lễ tân + bộ canh) và từng Agent, nút Mở để gõ trực tiếp với phiên. `--install` thêm biểu tượng vào menu + desktop (2026-12-22) |
| `tools/job_live.py` + `job_watch.py` + `job_live*.html` | Trang xem trực tiếp cho người order, mỗi việc một link chỉ xem (cổng 8790); gọi qua `jobs.py live` |
| `docs/quy_trinh_nhan_viec_horuschat.md` + `tools/jobs.py` + `tools/subsession/briefs/job_template.md` + `horuschat_intake.md` | Quy trình nhận và xử lý order qua HorusChat (2026-11-13): lễ tân `le-tan-horuschat` (nhận tin, phân loại, mở thẻ + phiên làm) → phiên làm mỗi order (kế hoạch, làm, demo, giao, gửi thẳng vào thread, không cần người dùng duyệt) ; sổ thẻ `work/jobs/index.json` + `<id>.md` ; `jobs.py new/ls/find/set/start/say` |
| `tools/subsession/briefs/` | Brief mẫu: `horuschat_intake.md` lễ tân, `job_template.md` phiên làm, `clip_template.md` Agent polish một clip (`jobs.py split`), `tro_ly_ca_nhan.md` trợ lý |
| `tools/horuschat_cli.py`, `tools/horuschat_mcp/` | HorusChat bằng dòng lệnh (phiên nền) / MCP |
| `tools/horuschat_watch.py`, `horuschat_daemon.py`, `horuschat_daemon_install.ps1` | Canh HorusChat: trong phiên / chạy ngầm từ lúc mở máy (chỉ đọc) |
| `tools/workai/workai.py`, `tools/workai_watch.py`, `workai_daemon.py`, `workai_daemon_install.ps1` | WorkAI: client API, canh trong phiên, canh ngầm. Mission team Anim: 636 (3D), 637 (2D), 638 (VFX) |
| `tools/identity.py` | Danh tính `ai` / `haunv`; khoá ở `.env.<tên>` (git bỏ qua) |
| `tools/tro_ly.py` | Trợ lý cá nhân; chủ đặt ở `tools/.tro_ly_owner`; sổ việc `work/assistant/` |
| `tools/le_tan_ensure.py`, `tools/paseo_cmd.py` | Đường Paseo: giữ phiên lễ tân sống; tạo / xem / nhắn phiên |
| `tools/subsession/subsession.py` | Phiên con `claude --bg`, báo cáo ở `work/_subsessions/<id>/report.md` |
| `tools/vscode_ext/` | Extension VS Code "Phiên Claude"; đóng gói bằng `build_vsix.py`, không cần Node |
| `tools/harness/` | MCP `harness` + hook đầu phiên, bù công cụ của app desktop (`docs/harness.md`) |
| `tools/rocketchat_mcp/`, `tools/rocketchat_watch.py` | Chat cũ, team đã sang HorusChat |
| `tools/web_view.py` | Xem trang web công khai bằng Chrome tạm (chữ + ảnh từng màn) cho phiên Terminal; `--window` khi trang chặn chế độ ẩn (Behance) |
| `tools/bap/bap.py`, `tools/syncsketch/ss.py` | Gửi phản hồi lên BAP; client SyncSketch (cần API key, chưa có; đang dùng `tools/syncsketch/ss_chrome.py` qua cửa sổ Chrome riêng, gọi bằng `jobs.py chot`) |

### Máy, git, kiến thức

| Đường dẫn | Nội dung |
|---|---|
| `tools/setup.ps1`, `tools/setup.sh`, `requirements.txt` | Cài môi trường Python: Windows / Linux |
| `tools/setup_vscode.ps1`, `tools/ai_effort_high.py`, `.vscode/extensions.json` | Cài VS Code + extension, đổi endpoint; đặt mức suy nghĩ high |
| `tools/ensure_master.py` | Tạo nhánh làm việc `master` trên máy mới |
| `tools/claude_memory.py` | `backup` / `restore` / `status` bộ nhớ Claude |
| `tools/push_source.py`, `tools/knowledge_merge.py` | Đẩy mã nguồn lên GitHub `main`; gộp với `main` trước khi đẩy (skill `/push`) |
| `tools/knowledge_sync.py`, `knowledge_sync_install.ps1` | Hook nhắc + lịch Windows tự đẩy kiến thức |
| `tools/auto_commit.sh` | Linux: commit + push tự động 17:25 (cron); tắt bằng `crontab -e` |

## docs/

| Đường dẫn | Nội dung |
|---|---|
| `README.md` | Hướng dẫn team cài và dùng, nhánh git |
| `docs/pipeline_v2.md` | Quy trình anim chuẩn, cổng duyệt; mục 2D: nhiều clip, vải sau cùng, đưa bản chốt lên SyncSketch |
| `docs/app_shell.md`, `data_flow.md`, `storage.md`, `mesh_lab.md`, `ui_guidelines.md` | Home chứa các Lab; nối dữ liệu Mesh → Rig → Pose → Review; kho dữ liệu; Mesh Lab; quy tắc giao diện |
| `docs/studio_design.md`, `docs/rig_lab_design.md` | Thiết kế Studio (đã làm) và Rig Lab (bản gốc) |
| `docs/poselab_physics_p1.md` … `p2`, `p3`, `p4_fall`, `p5_impact`, `docs/poselab_autophysics.md` | Vật lý Pose Lab: lò xo, va chạm, cân bằng, ngã, tác động + ragdoll, AutoPhysics |
| `docs/retopology_cho_rig.md` | Chuẩn lưới cho rig: edge loop, polycount, lỗi skin, checklist |
| `docs/harness.md`, `docs/paseo_phien_con.md`, `docs/vscode_subsessions_design.md` | Công cụ thay thế ngoài app desktop; giao việc bằng Paseo; thiết kế phiên con VS Code |
| `docs/huong_dan_vscode_claude.md`, `docs/vscode_pilot.md`, `docs/huong_dan_tro_ly.md` | Hướng dẫn đồng nghiệp: Claude trong VS Code, số đo thử nghiệm, trợ lý cá nhân |
| `docs/workflow_missions_anim.md`, `docs/huong_dan_ai_vfx.md` | Bản nháp cũ: 10 mission team Anim; kế hoạch agent VFX (nay dùng ba skill `vfx-*`) |
| `docs/slides/` | Slide HTML (← →, F, Ctrl+P): quy trình AI 3D, Rigging 3D (`rigging_3d_cho_nguoi_moi.html`, `rigging_3d_ngan.html`); bản gửi đi ở `share/` |
| `tools/slides_rigging_deck/`, `tools/*_slide_images.py`, `tools/*_joint_overlay.py` | Dựng slide Rigging: `build.py [short]`; sinh hình nhân vật mẫu |
| `Docs/VFX/` | VFX: `_Anatomy/` tạo hình theo loại, `_ArtDirection/` quy trình bàn giao, `_Library/` thư viện texture, `<Effect>/Plan.md` từng hiệu ứng |

## Assets/ (input từ khách hoặc team, chỉ đọc, không có trong git)

| Đường dẫn | Nội dung |
|---|---|
| `test_assets/` | Rig thử, ref thử (`CREDITS.md`) |

## work/: thư mục dự án

`work/<id dự án>/<job>/`, id dự án = `projects[].id` trong `work/clips.json`; mỗi clip có khoá `dir`. Đồ dùng chung nằm thẳng dưới `work/`: sổ clip, các Lab, kho `store/`, thẻ việc `jobs/`.

| Dự án | Nguồn ngoài repo |
|---|---|
| `work/_inbox/`, `work/_trash/`, `work/_subsessions/`, `work/_harness/` | File order nhận qua chat; anim đã xoá (khôi phục được); brief + báo cáo phiên con; trang của harness |
| `work/workai/`, `work/comfyui_out/`, `work/_baitap_skill/`, `work/skill_homework/` | Mission WorkAI; ảnh ComfyUI; bài về nhà "Tạo skill" |

## File mới lưu ở đâu

| Loại file | Lưu ở |
|---|---|
| Công cụ dùng cho nhiều clip | `tools/` (Spine: `tools/spine/`; plugin Frolvy: `tools/frolvy_plugins/<tên>/`), có docstring cách dùng |
| Script, phân tích, brief, ghi chú review của một clip | `work/<dự án>/<job>/` |
| File Frolvy của clip | `work/<dự án>/<job>/frolvy/`, hoặc thư mục team đang dùng cho dự án đó |
| FBX bàn giao | `work/<dự án>/<job>/export/` (`anim_only/` cho bản không mesh) |
| Video review | `work/review_page/clips/` rồi `clip_registry.py review-version` |
| Anim Spine | `work/<dự án>/spine/<Anim>/`, tạo bằng `new_spine_anim.py` |
| Bản thử rig / anim | Spine: `tools/spine/trial.py`. Lab 3D: scratchpad, xong ghi kết quả vào sổ của clip rồi xoá |
| File của một order qua chat | `work/_inbox/<id thẻ>/`, thẻ `work/jobs/<id>.md` |
| Bài học anim | `.claude/skills/animation/knowledge/details/<chủ đề>.md` (+ dòng ở `INDEX.md` nếu mục mới; `CORE.md` chỉ khi đúng với mọi clip) |
| Bài học rig Frolvy / vải / Spine | `references/` của `frolvy_rig`, `clothphysics`, `spine2d`; case ở `cases.md`, `CASES.md` |
| Sở thích người dùng, trạng thái dự án | Bộ nhớ Claude, rồi `tools/claude_memory.py backup` |
| Trạng thái clip | `work/clips.json` + bảng "Đang làm gì" ở trên |
| Tài liệu cho người đọc, slide | `docs/`, `docs/slides/` |
| Kế hoạch VFX | `Docs/VFX/<Effect>/Plan.md` |

Không tạo file `.blend`, `.casc` mới (team đã bỏ Blender và Cascadeur, trừ bước retopo). File nặng (FBX, video, ảnh, `.npy`) git bỏ qua: đánh version bằng `_vN`. Bản được duyệt có tag git `<nhân vật>-<clip>-v<N>-approved`.
