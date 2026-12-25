---
name: rig
description: "[Legacy — Studio web] Gọi tool rigging Rig Lab trên web Studio (three.js). Chỉ dùng cho nhân vật cũ trong Studio hoặc khi người dùng yêu cầu rõ Rig Lab; mọi nhân vật 3D mới dùng skill /frolvy_rig trong Frolvy."
---

# /rig: rig trong Studio (Rig Lab — Legacy)

> **Lưu ý:** Luồng rig 3D chính hiện nay là **Frolvy** (dùng skill `/frolvy_rig`). Chỉ dùng `/rig` khi mở lại nhân vật cũ trên Studio / Rig Lab hoặc khi người dùng chỉ định rõ làm trên Rig Lab web.

Rig từ mesh trên trang web (three.js): kiểm mesh, đặt khớp, sinh xương (có twist), skin tự động + tô tay, thử khớp. **Nhân vật mới làm trong Studio** (`tools/studio`, từ 2026-10-28). Trang Rig Lab trên claude.ai chỉ còn cho hai nhân vật cũ (cuối file). Không dùng Blender, kể cả headless (người dùng 2026-10-23). Rig trong Frolvy là skill `frolvy_rig`.

Thiết kế: `docs/rig_lab_design.md`. Bản đồ file: mục `work/rig_lab/` trong `MAP.md`. Lệnh: docstring `tools/studio_cmd.py`.
Lệnh Python viết `.venv/Scripts/python.exe -I` là của Windows; Linux dùng python của venv trên máy đó.

| Người dùng nói | Chế độ |
|---|---|
| Chỉ gõ `/rig`, "mở Rig Lab" | 1. Mở trang |
| "/rig fb", đã duyệt, đã ghi note, đã lưu skin; hoặc bộ canh báo `rig_gate` | 2. Đọc phản hồi |
| Nhân vật mới / mesh mới | 3. Nhân vật mới |

## 1. Mở trang

Mở nhân vật ở bước Rig: `studio_cmd.py open <nhân vật> rig` (Studio chưa mở thì skill `/studio`). Hai nhân vật cũ thì đưa link Artifact ở cuối file.
Nói một dòng: đang ở bước nào (đọc `gates`) và phím chính: Alt+chuột trái xoay, giữa kéo, phải hoặc lăn zoom, Q W E R công cụ, F nhìn vùng chọn, A nhìn toàn bộ, Ctrl+Z hoàn tác.

## 2. Đọc phản hồi: AI làm, người dùng chỉ duyệt (người dùng 2026-10-28)

Mỗi bước Rig có cổng Duyệt / Cần sửa. `tools/notes_watch.py` chạy nền, thấy cổng mới thì thoát và in `{"kind": "rig_gate", ns, char, step, step_name, status, note}`. Dữ liệu: `work/store/<id>_rig_lab/rig/gates.json`.

- **`ok` → tự làm bước kế tiếp**, rồi dừng chờ duyệt. Không đi hai bước một lần.
  - 2 Khớp: đặt theo giải phẫu bằng `studio_cmd.py rig lm …`;
  - 3 Xương: kiểm `skelChecks`, sửa khớp gây lỗi;
  - 4 Skin: skin tự động + Hammer + `mirror_skin.py`, đo `lbs_test.py`;
  - 5 Thử khớp: thử góc hay dùng, sửa skin;
  - 6 Vật lý (`rig step 6`): khớp điều khiển, giới hạn, collider, khối lượng. Duyệt bước 6 = rig xong: báo và gợi ý gửi sang Pose (`rig.toPose`).
- **`fix` → sửa đúng bước đó** theo `note`, không đi tiếp.
- **Ghi chú vẽ** (nút ✎): `studio_cmd.py notes <id> --out <scratchpad>`, mở từng ảnh, xem khớp bị khoanh + `ctx` rồi mới sửa; xong `note-done <id>`.
- **Director trước khi báo xong** (2026-10-30: "check cả skin trong bước rig"): xong bước 2/3, 4 hoặc 5 thì gọi subagent `animation-director` với id nhân vật, mốc `rig-joints` / `rig-skin` / `rig-test`, bảng `lbs_test.py <id>`, ảnh `snap` / `--wire` cận khớp. Cần sửa → sửa lỗi mức A rồi gọi lại (tối đa 2 vòng). Rig FBX của team cũng gọi director kèm báo cáo kiểm skin (`tools/rigpose.py`). Người dùng duyệt / trả bước rig → ghi vào `animation/knowledge/details/director_standards.md`.
- Xong: `studio_cmd.py gate-done <id> <bước> "việc đã làm"`, báo một dòng, bật lại bộ canh.
- Bài học mới ghi vào mục "Bẫy" của file này.

## 3. Nhân vật mới

1. **Hỏi một lần, gộp:** mesh / FBX ở đâu, có rig sẵn hay mesh trần, loại (biped, biped + đuôi, quadruped, nhện), quy ước tên xương, prop rời và khớp cha.
2. **Nhập:** Studio Tệp → Nhập FBX → nhân vật mới (`/api/fbx/new-char`). Đọc FBX tay: `work/rig_lab/extract_fbx.py <fbx> work/rig_lab/ref_<tên>`.
3. **Có rig Unity cùng mesh:** lấy xương của nó làm gợi ý khớp + tên (`ref_<id>_unity/ref_skeleton.json`, `names_from` + `auto_from_ref` trong `work/rig_lab/chars/<id>.json`); dời cho khớp mesh bằng trung bình đỉnh hai bản. Rồi `/api/rig/build` → Studio Rig bước 2–5.
4. **Gợi ý khớp tự động (`propose.py`)** tuned trên boss chùy: đối chiếu bằng mắt ở view Trước và Cạnh; đầu và cổ sai nhiều nhất.
5. Ghi sổ nhân vật / clip theo skill `/new_clip`; thêm dòng vào `MAP.md`.
6. **Giữ cổng duyệt từng bước.**

## Bẫy đã gặp

### Khớp
- **Đặt theo giải phẫu mesh**, không chỉ "nằm giữa" (zombie: "Các khớp chưa đúng vị trí"). Đo mặt cắt dọc chi: gối ở bánh chè (đùi dài hơn ống chân ~1,25×), hông trên đũng ~6 cm, cột sống ở ~40% độ dày tính từ lưng, khuỷu ở u khuỷu, cổ tay ở chỗ thắt trước bàn tay, Toes ở ụ bàn chân sát đất. Bộ khớp của thân khác không dùng nguyên được.
- `lbs_test.py` cần `rig/landmarks.json`: chưa đổi khớp nào thì Studio chưa lưu. Ghi lại một khớp đúng vị trí cũ (`rig lm Root_M x,y,z`).

### Skin
So bằng `lbs_test.py <id> --wire KHỚP TRỤC ĐỘ out.png` ở góc hay dùng, không chỉ bảng góc cực. Các script dưới ở `work/rig_lab/`, đều đọc docstring trước. Ghi xong **nạp lại mọi trang Studio** (`studio_cmd.py --cid … open <id> <ws>`), nếu không trang ghi đè skin cũ.

| Lỗi | Sửa |
|---|---|
| Hammer tự động chỉ sửa bên phải (pose căng chỉ giơ tay phải) | Đóng trang Rig, `mirror_skin.py <id>` chép phải → trái, đo lại |
| Xương lấn bộ phận khác (chibi kunai: "các joint đang ảnh hưởng đến cả những vertex ở ngoài bộ phận") | `clean_skin.py <id> [--dry]`: luật theo vùng, chỉ mảnh thân chính |
| Hông / gối gãy khi gập ("phần này paint vẫn chưa được xử lí đẹp") | `leg_skin.py <id> [--out f] [--write] [--bands …]`, mặc định −8..10 / −8..8 / −8..6 / −5..4 cm; so `Hip_R x -90`, `Knee_R x 100` |
| Vai / khuỷu gãy ("sửa lại phần paint chỗ khớp tay") | `arm_skin.py <id> [--out f] [--write] --bands -4,10,-6,10` (4 số = giữ cổ tay). chibi kunai: giơ tay 231 → 94%, khuỷu 397 → 169%. Cũng dọn xương ngón khỏi cẳng tay ("cánh tay méo") |
| Khuỷu low-poly bị bóp ở 90° (chỉ một vòng đỉnh) | `elbow_ring.py 0.3 0.9 <ra.json>` (viết cứng cho chibi kunai). Số đo cạnh xấu đi nhưng giữ độ dày: kiểm bằng mắt |

- Đã thử và bỏ: luật "hai xương kề nhau" dọc tay trên mesh 507 đỉnh (góc 60–90° xấu đi); tối ưu weight từng đỉnh theo khoảng cách (đỉnh cùng vòng lệch 0↔0,7).
- Soi trọng số từng vòng đỉnh trước khi đoán: tay low-poly chỉ 2–3 vòng mỗi đoạn.
- Tô skin khi đang pose: dùng vị trí đã pose, `computeBoundingSphere` sau khi pose.

### Mesh phụ, mã trang
- **Mọi mesh trong cảnh đều nằm trong lõi Rig** (2026-10-29): mesh phụ (`extra` trong `chars/<id>.json`: tóc, phụ kiện, vũ khí) thành lớp mặc thêm. Có skin khách thì giữ trọng số theo tên xương (`tools/home/rig_data.py` điền `clothes[i].refW`); xương khách chỉ mesh phụ dùng thành joint phụ `noBody`. Sửa `rig_data.py` thì khởi động lại server Home.
- `tools/studio/modules/rig_engine.js` đang sửa thẳng, có phần chưa có trong `template.html`: **đừng chạy `port_rig.py` đè**, dù đầu file ghi "sinh tự động".
- Three.js r128: tạo đủ position, normal, uv và vật liệu có `map` **trước** lần vẽ đầu, nếu không Lambert ra đen.
- Raycast gán khối rời phải bỏ khối thân chính (> 30% đỉnh).
- Màu "xương chiếm ưu thế" cố định theo bộ phận (`BONE_HUE`).
- Sửa template bằng script Python thì viết ra file rồi chạy, không heredoc có ngoặc kép lồng. Trang có thể cache bản cũ: tải lại trước khi thử.
- Chỉ chụp màn hình khi người dùng yêu cầu; `snap` để tự kiểm thì được.

## Trang Rig Lab cũ trên claude.ai

Link trang: `characters` trong `work/clips.json`; dựng lại bằng `work/rig_lab/build_char.py <id>`.

`pages/` là file sinh ra, không có trong git. Capabilities đã khai: `db`, `user`, `downloads` (publish lại thì bỏ trống `capabilities`). Preview: cấu hình `rig-lab` trong `.claude/launch.json` (cổng 8772).
Phản hồi nằm trong db của artifact (`ArtifactData`), collection `rig`: `gates` (`g[1..5] = {status, note, at}`), `landmarks` (`lm` cm, `tw` số xương twist), `skin` (`names`, `I`, `W`, `sig`, `nv`).
1. Đọc cả ba doc, báo bước nào duyệt / cần sửa, `sig` của skin có khớp `landmarks` không. Trống nghĩa là người dùng chưa lưu được: nói thẳng.
2. Sửa note **gộp một lần** trong `template.html`, dựng lại, xem thử, publish cùng file path. File dữ liệu tạm chép vào `pages/<nv>/` phải xoá trước khi publish.
3. Khiên / giáp rời trên cẳng tay: 100% cho joint twist cẳng tay; `*End_*`, `Finger3`, `Weapon` không skin.

## Chưa làm

Xuất FBX có skin (`work/pose_lab/fbx/fbxwrite.py` mới ghi xương và animation), Pose Lab đọc `rig.json` và xương twist, template quadruped / nhện. Khi người dùng đòi, kiểm sớm bằng một FBX tối thiểu nạp lại vào Pose Lab.
