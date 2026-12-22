# AI Anim Studio — gộp Mesh / Rig / Pose Lab thành một ứng dụng

> **Trạng thái (2026-12-22):** đã làm S1–S4, W1–W3, Image Key, file cảnh `.aas`. Chưa làm: S6 (workspace tự tạo, nâng three.js). Các dòng "Còn lại" ở mục cũ là lịch sử. Cách dùng: skill `/studio`.

**Đã duyệt 2026-10-27** (user: "Duyệt thiết kế theo các đề xuất (Studio chạy cục bộ, giữ thao tác Maya). Bắt đầu S1 + S2."). S1 + S2 xong cùng ngày, xem mục 7. Yêu cầu của user: "Gộp mesh lab, Rig lab, Pose lab thành một ứng dụng giống Maya hoặc Blender. Có viewport chung cùng các menu công cụ. Mesh lab, Rig lab, Pose lab bây giờ chỉ là những workspace được cấu hình sẵn."

## 1. Hiện trạng (khảo sát mã)

| | Mesh Lab | Rig Lab | Pose Lab |
|---|---|---|---|
| File | `work/mesh_lab/template.html`, 915 dòng | `work/rig_lab/template.html`, 1 878 dòng | `work/pose_lab/index.html`, 5 260 dòng |
| Đơn vị | cm | cm | m (glTF) |
| Dữ liệu vào | chèn lúc build (`/*DATA*/`) | chèn lúc build + kéo `mesh/edit` | mảng `POSES` cứng + GLTFLoader |
| Mô hình | mảng đỉnh/tam giác | landmark → xương tự tính, skin LBS riêng | THREE.SkinnedMesh/Bone |
| Undo | snapshot 40 | snapshot `{LM,TW}` + undo skin riêng | snapshot 60 |

Chung: three.js r128 (script global), OrbitControls + TransformControls, trục Y lên, kho `window.claude` → `localDB` → localStorage.
Lặp lại 3 lần: renderer/camera, điều hướng kiểu Maya, gizmo, chọn + marquee, undo, chế độ cảm ứng, channel box (Mesh và Pose có hai bản khác nhau). Chỉ Rig Lab có Outliner. Đoạn mã chung được dán vào từng trang bằng khoảng 30 `patch_*.py`.
Chuyển dữ liệu: Home gọi `DDC` trong iframe (Rig → Pose qua file `models/<clip>_rig_vN.json`, Pose → Review qua playblast). Mesh → Rig là Rig tự kéo bản lưu của Mesh.

Hạn chế chính: mỗi Lab là một thế giới riêng. Muốn sửa mesh khi đang pose phải sang tab khác, gửi, build lại. Công cụ chung phải sửa ba lần.

## 2. Mục tiêu

- **Một ứng dụng, một viewport, một cảnh.** Nhân vật (mesh, xương, skin, anim) là một đối tượng duy nhất, sống trong bộ nhớ.
- **Workspace = cấu hình sẵn**: bố cục panel, bộ công cụ trên toolbar, mặt nạ chọn (đỉnh / khớp / control), những gì hiện trong cảnh. Đổi workspace không tải lại gì.
- **Menu công cụ chung** như Maya/Blender. Lệnh nào cũng gọi được từ menu, phím tắt, hoặc tìm lệnh (phím Space/F3).
- Workspace tự tạo được: kéo panel, lưu thành workspace mới.
- Review Lab giữ nguyên là trang riêng (để người duyệt xem trên claude.ai).

## 3. Giao diện

```
┌ Menu: File  Edit  Select  Mesh  Rig  Skin  Animate  Physics  Display  Window  Help ─── [Mesh|Rig|Pose|+] ┐
├ Shelf: icon công cụ theo workspace (đổi theo tab) ─────────────────────────────────────────────────────┤
│Tool │                                                         │ Outliner                               │
│ Q W │            Viewport (1 / 2 / 4 khung,                    ├────────────────────────────────────────┤
│ E R │            persp / front / side / top / cam game)       │ Channel Box / Attribute                │
│ ... │                                                         │ (tab: Thuộc tính | Công cụ | Lớp)      │
├─────┴─────────────────────────────────────────────────────────┴────────────────────────────────────────┤
│ Timeline + key lane (ẩn ở Mesh, thu nhỏ ở Rig để thử pose)          ▶ ⏮ ⏭  khung  fps                │
└ Dòng trạng thái: đối tượng chọn · số đỉnh/khớp · gợi ý thao tác ───────────────────────────────────────┘
```

Theo `docs/ui_guidelines.md`: nút là icon + tooltip, ít chữ, một nút chính mỗi panel.

### Menu (lệnh cũ chuyển vào đâu)

| Menu | Lệnh |
|---|---|
| File | Mở nhân vật / clip, Lưu, Phiên bản, Nhập FBX/glTF, Xuất OBJ / glTF / FBX, Gửi Review (playblast) |
| Edit | Undo/Redo (một lịch sử chung), Copy/Paste key, Duplicate, Delete, Preferences |
| Select | Chế độ Object / Vertex / Face / Joint / Control, Mở rộng, Đối xứng, Pickwalk |
| Mesh | Tách, gộp, hàn, dọn, lật pháp tuyến, làm mượt, mirror X, đặt sàn, chiều cao |
| Rig | Landmark tự động, Dựng xương, Twist, Ngón tay, Kiểm tra xương, cổng duyệt |
| Skin | Auto skin, Cọ vẽ weight, Island, Hammer, Pose thử, Self-test |
| Animate | Key, Breakdown, Stepped/Spline, Timing, IK/FK, Pole, Foot lock, Fit theo ref, Chân chạm sàn, AI self-review |
| Physics | AutoPhysics, Spring, Impact, Ragdoll, Va chạm thân, Cân bằng, Ngã |
| Display | Wireframe, X-ray, Ghost, Motion trail, Lưới, Ref, Camera game |
| Window | Outliner, Channel Box, Attribute, Timeline, Ref, Ghi chú vẽ, Lưu bố cục |

### Ba workspace sẵn

| | Mesh | Rig | Pose |
|---|---|---|---|
| Chọn | đỉnh / mặt / khối | landmark / khớp | control / khớp |
| Cảnh | mesh đặc + wireframe, ẩn xương | mesh mờ + xương + landmark | mesh skin + control + IK + ghost |
| Panel phải | danh sách mesh, Channel Box | các bước rig + cổng duyệt, Outliner | phiên bản, Channel Box, Physics |
| Dưới | ẩn | timeline ngắn để thử pose | timeline + key lane + Timing |

## 4. Kiến trúc

```
studio/
  index.html            vỏ: menu, dock panel, viewport
  core/                 dùng chung, viết một lần
    viewport.js         renderer, camera, điều hướng Maya, chia khung, camera sẵn
    scene.js            Character: meshes, skeleton, skin, anim (một nguồn dữ liệu)
    select.js           chọn + marquee, theo mặt nạ của workspace
    gizmo.js            TransformControls trên pivot (dùng cho đỉnh, landmark, bone)
    history.js          undo/redo chung (lệnh có do/undo, gộp snapshot cũ)
    commands.js         sổ lệnh: id, tên, icon, phím, menu, điều kiện bật
    store.js            localDB / window.claude / localStorage, một namespace theo nhân vật
    panels/             outliner, channel box, timeline, attribute
  modules/
    mesh/  rig/  pose/  physics/  export/   (mã cũ tách ra, đăng ký lệnh + panel)
  workspaces/*.json     bố cục + shelf + mặt nạ chọn + hiển thị
```

- **Đơn vị**: cảnh chung tính bằng mét (như glTF và Unity). Module Mesh và Rig giữ số liệu cm bên trong, đặt dưới một nhóm scale 0,01, nên ngưỡng cũ không phải đổi.
- **Một Character trong bộ nhớ**: sửa mesh ở workspace General thì Rig và Pose thấy ngay. Skin của Rig chuyển thẳng thành SkinnedMesh cho Pose (thay cho vòng file `rig_vN.json`). Vẫn lưu phiên bản để có lịch sử và git.
- **Dữ liệu tải lúc chạy**, không chèn lúc build: Home server thêm `/api/char/<id>` (mesh, landmark, skin) và `/api/clip/<id>` (phiên bản, key, ref). Một ứng dụng mở được mọi nhân vật / clip; bỏ dần `build_mesh.py`, `build_page.py`, `split_pages.py` và các `patch_*.py`.
- **three.js**: giữ r128 dạng script ở giai đoạn đầu để chuyển mã cũ nhanh; nâng bản sau khi gộp xong.
- **Chạy ở đâu**: trong Home (`/studio/<nhân vật>/<clip>`), thay cho các tab iframe Mesh/Rig/Pose. Review vẫn là tab riêng.

## 5. Lộ trình (mỗi bước dùng được ngay, Lab cũ giữ đến khi bản mới đủ chức năng)

| Bước | Nội dung | Xong khi |
|---|---|---|
| S1 | Vỏ + core: menu, dock, viewport 1/4 khung, chọn, gizmo, undo chung, Outliner, Channel Box, đổi workspace, `/api/char` | mở được boss chùy, xoay/chọn/di chuyển, đổi 3 workspace |
| S2 | Workspace Mesh: chuyển toàn bộ Mesh Lab | làm đủ các thao tác của Mesh Lab cũ trên boss chùy và <nhân vật> |
| S3 | Workspace Rig: landmark, xương, skin, cọ, cổng duyệt, self-test | ra cùng rig/weight như Rig Lab cũ (so số liệu) — **xong 2026-10-27**, mục 8 |
| S4 | Workspace Pose phần lõi: phiên bản, key, timeline, IK/pole, Channel Box, foot lock, ref, FBX | xuất FBX một clip đã duyệt, so khớp từng khung với bản cũ — **chuyển cả lõi (gồm phần S5) 2026-10-27**, mục 9 |
| S5 | Pose phần còn lại: physics, fit theo ref, AI self-review, playblast → Review | đủ chức năng Pose Lab cũ, tắt tab Mesh/Rig/Pose cũ |
| S6 | Workspace tự tạo, nâng three.js, dọn patch cũ | |

Ước lượng: S1–S2 khoảng 1 phiên làm việc dài; S3 1 phiên; S4–S5 là phần nặng nhất (Pose Lab 5 000 dòng), 2–3 phiên.

## 6. Cần user chọn

1. **Trang claude.ai**: hiện mỗi anim có trang Pose Lab đăng lên claude.ai. Studio chạy cục bộ trong Home (cần server để tải dữ liệu). Đề xuất: Studio chỉ chạy cục bộ; claude.ai chỉ còn trang Review.
2. **Phong cách thao tác**: theo Maya (Alt + chuột xoay, Q/W/E/R, Channel Box) như các Lab hiện tại. Đề xuất: giữ Maya.
3. **Bắt đầu**: S1 + S2 trước (vỏ + Mesh, phần nhỏ nhất) để duyệt giao diện trước khi chuyển Rig và Pose.

## 7. Đã làm: S1 + S2 (2026-10-27)

Mở: `http://127.0.0.1:8780` vào thẳng Studio với cảnh trống (user: "sao không mở một file trống"; ô giữa viewport: Nhập FBX, Mở nhân vật, mở nhanh; Tệp → Cảnh mới = Ctrl+N) (từ 2026-10-27, user: "bây giờ là tool tổng hợp… mở phát ra viewport luôn"; Home chuyển sang `/home`, về Home bằng chữ Studio góc trái hoặc Tệp → Dự án, Ctrl+H). Mở nhân vật cụ thể: `http://127.0.0.1:8780/studio/<nhân vật>` (`<id>`, `<id>`), hoặc trong Home: anim → tab **Studio** (đầu thanh tab, nạp `?clip=<anim>`). Không có nhân vật trong đường dẫn thì hiện hộp Mở nhân vật.
Tham số: `?ws=general|rig|pose` (workspace mở đầu; `mesh` cũ tự thành `general`), `?ns=<kho>` (lưu vào kho riêng để thử, không đụng bản sửa thật).

| File | Nội dung |
|---|---|
| `tools/studio/index.html`, `studio.css` | Vỏ: menu, shelf, hộp công cụ, viewport, dock (Outliner + tab), timeline, dòng trạng thái |
| `tools/studio/core/app.js` | `ST`: sự kiện, icon, lịch sử undo chung (`ST.hist`, owner `{snap, restore}`), sổ lệnh (`ST.cmd`), kho (`ST.store(ns)` → `/api/store`, dự phòng localStorage), workspace, khởi động |
| `tools/studio/core/viewport.js` | Một renderer, 1 / 4 khung (top, persp, front, side), OrbitControls dùng chung đổi camera theo khung dưới chuột, gizmo chung, chọn click / khung kéo, chế độ cảm ứng. Cảnh = mét; `ST.view.cm` = nhóm scale 0,01 cho module cm |
| `tools/studio/core/ui.js` | Menu từ sổ lệnh, shelf / toolbox theo workspace, Outliner (module trả dòng), Channel Box chung (module trả provider), tìm lệnh F3, phím tắt, kéo đổi cỡ dock |
| `tools/studio/modules/mesh.js` | Mesh Lab chuyển sang: đủ thao tác cũ (chọn mesh/điểm/mặt/khối, mềm + đối xứng, Free Transform, tách gộp nhân bản lật mượt hàn dọn, sàn, chiều cao, kiểm tra, OBJ, mesh_cm.json, về gốc) |
| `tools/studio/modules/later.js` | Workspace Rig / Pose tạm: dùng chung cảnh, panel trỏ Rig Lab / Pose Lab cũ, menu ghi bước sẽ chuyển |
| `tools/studio/workspaces.js` | Cấu hình 3 workspace |
| `tools/home/server.py` | `/studio/...`, `/api/chars`, `/api/char/<id>` (mesh gốc cm, cùng nguồn `build_mesh.py`), `labs.studio` |

Ghi chú kỹ thuật:
- Bản sửa mesh lưu vào đúng kho của Mesh Lab cũ (`<nhân vật>_mesh_lab`, doc `mesh/edit`), nên Rig Lab cũ vẫn đọc mesh đã sửa và hai bản dùng thay nhau được.
- TransformControls gắn vào một div ẩn; viewport tự gọi `pointerHover/Down/Move/Up` với toạ độ của khung đang dùng (bản gốc tính chuột theo cả canvas nên sai khi chia 4 khung).
- Undo giữ vùng chọn điểm / mặt khi số điểm không đổi.
- Đã thử trên trình duyệt (kho thử `studio_test_*`, đã xoá): chọn điểm, gizmo dời, Channel Box, Free Transform, undo/redo, 4 khung + nhìn toàn bộ, mọi lệnh Mesh, đổi 3 workspace, <nhân vật>, tab Studio trong Home.

Còn lại: S3 Rig, S4–S5 Pose, S6 workspace tự tạo + nâng three.js. Mesh Lab cũ (`/lab/mesh/...`) giữ đến khi user thôi dùng.

### Nhập FBX (2026-10-27, user: "Không có import file FBX à")

**Tệp → Nhập FBX…** (Ctrl+Shift+I, nút trên shelf Mesh). Studio gửi file lên Home: `POST /api/fbx/parse` (`tools/home/fbx_import.py`, chạy `work/rig_lab/extract_fbx.py` + `fbxread`, không Blender), đổi về cm (UnitScaleFactor; cao < 10 cm thì coi là mét ×100) và trục Y lên (theo UpAxis/FrontAxis/CoordAxis). Hộp thoại liệt kê từng mesh (số điểm, chiều cao, số xương skin, trùng tên hay không), chọn:
- **Thay mesh trùng tên**: thay mesh cùng tên trong nhân vật đang mở, mesh mới thì thêm. Có undo, lưu như mọi sửa mesh (bản gốc không đổi).
- **Thêm vào cảnh**: thêm mọi mesh đã chọn.
- **Tạo nhân vật mới**: `POST /api/fbx/new-char` ghi `work/rig_lab/ref_<id>/` (ref_mesh.json kèm skin, ref_skeleton.json, đã đổi cm/Y), `chars/<id>.json` (body = mesh nhiều mặt nhất, còn lại ở `extra`, ghi nguồn), `chars/<id>/mesh_cm.json`, rồi mở `/studio/<id>`. Trùng id thì từ chối.
Chỉ đọc FBX binary. Mesh skin vào xương hiện ở tư thế bind của file (vd súng map06 skin vào `slingshot_*` nằm dưới sàn), xương và skin dùng ở workspace Rig/Pose (S3–S4).
Đã thử: FBX rig boss chùy (thay 2 mesh trùng tên), FBX map06 (tạo nhân vật thử, đã xoá), file hỏng → báo lỗi.

### Xương trong Outliner (2026-10-27, user: "Trong outliner không hiển thị joint à")

`/api/char/<id>` trả thêm `skeleton` [{name, parent, pos cm}] từ `work/rig_lab/<ref_dir>/ref_skeleton.json` (× `scale` của nhân vật; joint thiếu bind lấy vị trí cha). `tools/studio/modules/skel.js`: vẽ joint (chấm xanh) + đoạn cha → con trong viewport, nhóm **Skeleton** trong Outliner dạng cây mở / gập (nhớ theo nhân vật), bấm joint để tô cam và xem toạ độ ở dòng trạng thái, F nhìn joint đang chọn, Hiển thị → Xương bật / tắt. Chỉ xem; sửa xương là S3. <nhân vật> là model tĩnh nên không có xương.

### Chọn và sửa joint trong viewport (2026-10-27, user: "Người dùng không thể chọn được joint trong viewport và translate")
Workspace General, chế độ chọn mesh: click gần joint (≤ 10 px, cảm ứng 26 px) thì chọn joint (joint vẽ đè lên mesh nên ưu tiên joint), click chỗ khác hoặc chọn mesh thì bỏ chọn. Joint đang chọn nhận gizmo (W dời, E xoay, R scale) và Channel Box (TX/TY/TZ = vị trí joint, cm; xoay / scale tính quanh vị trí joint lúc chọn); mọi joint con đi theo như Maya. Undo chung. Lưu tự động ở doc `skel/edit` (`{joints: {tên: [x,y,z] cm}}`) của kho `<nhân vật>_mesh_lab`, cạnh `mesh/edit`; mở lại nhân vật thì nạp bản sửa. Code: `tools/studio/modules/skel.js` (pickAt, select, gz*, channel) + `mesh.js` chuyển click / gizmo / Channel Box sang joint khi có joint đang chọn. Chưa có: workspace Rig / Pose chưa dùng vị trí joint đã sửa ở General.

### Mesh skin đi theo joint (2026-10-27, user: "FBX hiện tại đang có Skin, sao khi xoay joint trong General mesh không đi theo")
`/api/char` gửi kèm `weights` của FBX (`{xương: [[đỉnh], [w]]}`, trong `chars/<id>/mesh_cm.json`). `mesh.js` gắn skin cho mesh trùng tên và cùng số đỉnh với bản gốc (4 ảnh hưởng mạnh nhất / đỉnh, chuẩn hoá). Mỗi joint giữ `D` = biến đổi từ bind tới hiện tại (cm, world); dời / xoay / scale joint nhân D cho joint đó và mọi joint con. Mesh hiển thị = Σ w·D·v_bind (LBS trên CPU, ~4k đỉnh tức thì); `o.pos` vẫn là mesh bind nên `mesh/edit` và Rig không bị pose làm hỏng. Skin → **Về Bind Pose** đưa joint + D về bind. Khi xương đang pose, mesh có skin bị khoá sửa đỉnh (gizmo / Channel Box / chế độ điểm-mặt) cho tới khi về bind pose. `skel/edit` v2 lưu thêm `D` (chỉ joint khác bind). Sửa topology (xoá mặt, tách, hàn) thì mesh đó mất skin.

### Ẩn / hiện kiểu Maya (2026-10-27)
Ctrl+H ẩn mesh đang chọn, Shift+H hiện mesh đang chọn (chọn mesh ẩn trong Outliner), Ctrl+Shift+H hiện tất cả (menu Hiển thị).

### Cầu nối Claude ↔ Studio (2026-10-27, user: "có cách nào tối ưu hơn không" / "làm thử và test xem cách cũ với mới chênh lệch như nào")
Trang Studio long-poll `GET /api/studio/poll` (server `tools/home/studio_bridge.py`), Claude gửi `POST /api/studio/cmd {op, args}` qua `tools/studio_cmd.py`, trang làm rồi `POST /api/studio/result`. Lệnh đi tới tab đang xem có nhân vật, poll gần nhất; tab báo đổi nhân vật / workspace / ẩn hiện bằng `/hello`, đóng tab gửi `/bye`. Lệnh (`modules/bridge.js`): state, vis, select, joint {t, r, s}, bindPose, ws, run {id}, open. An toàn: không có eval; `/cmd`, `/result` chỉ nhận `application/json` và Origin rỗng hoặc 127.0.0.1 / localhost (chặn trang web lạ).
Đo trên boss bụng to (ẩn/hiện một mesh): cách cũ (công cụ trình duyệt của Claude chạy JS bấm nút Outliner) ~170 ms mỗi lần gọi, ~340 ms nếu chờ cập nhật, chỉ dùng được trong trình duyệt của app. Cầu nối: trong trang 2–5 ms, khứ hồi HTTP trung vị 3,7 ms (20 lần); một lệnh lẻ qua `studio_cmd.py` ~160 ms (phần lớn là khởi động Python), qua curl ~60 ms; 6 lệnh gộp một lần chạy 185 ms. Dùng được ở Chrome của người dùng.

### Outliner bên trái, không lớp nhóm (2026-10-27, user: "Đưa Outliner sang bên trái giống maya. Bỏ lớp tên nhân vật với nhóm Mesh đi", "Ẩn các lớp này đi")

Outliner là cột riêng giữa hộp công cụ và viewport (kéo mép phải để đổi rộng, Cửa sổ → Outliner bật / tắt); dock phải chỉ còn Channel Box / Công cụ / Kiểm tra. Không còn dòng nhân vật, nhóm Mesh, nhóm Skeleton: mesh và joint gốc nằm ngay cấp đầu; mắt ở joint gốc ẩn / hiện cả bộ xương; nút khoá chỉ hiện khi rê chuột hoặc đang khoá.

## 8. S3: workspace Rig (2026-10-27, user: "làm S3 đi")

Lõi Rig Lab chạy thẳng trong viewport Studio, không viết lại thuật toán: `tools/studio/port_rig.py` lấy phần lõi từ `work/rig_lab/template.html` (khớp, xương, twist, kiểm tra, skin cotan "cấp cao", cọ / khối rời / hammer, pose thử + bộ pose căng, tự kiểm, xuất rig.json / weights / glTF, dùng xương + skin khách) và sinh `tools/studio/modules/rig_engine.js`, chỉ thay chỗ chạm vào renderer, camera, canvas, gizmo, undo, kho lưu, thanh bước. Mỗi phép thay có assert: template đổi thì chạy lại `python tools/studio/port_rig.py` sẽ báo ngay chỗ lệch. Không sửa tay `rig_engine.js`.

`tools/studio/modules/rig.js` nối lõi vào Studio:
- 5 bước của Rig Lab = 5 tab dock (1 Mesh · 2 Khớp · 3 Xương · 4 Skin · 5 Thử) + tab Channel; phím 1–5, nút số ở hộp công cụ; cổng Duyệt / Cần sửa giữ nguyên.
- Bước 2–3: click / kéo khung chọn khớp (khung nào cũng được), Q/W/E/R + gizmo chung, đối xứng R→L, Channel Box nhập toạ độ khớp (cm). E xoay quanh khớp (một khớp) hoặc tâm nhóm: khớp con cháu quay theo như Maya; W chỉ dời khớp đang chọn.
- Bước 4–5: click joint trong viewport, cọ / khối rời chặn chọn khung, thanh xoay joint nằm đầu panel. Gizmo: E xoay = pose thử của xương đang chọn (ghi vào POSE, cùng ba thanh Roll / Gập A / Gập B, không sửa rig); W dời = dời khớp (rig đổi, báo bấm Tính skin).
- Công cụ Q/W/E dùng được ở mọi chế độ: General (mesh, joint), Rig mọi bước có khớp, Pose (hộp công cụ chung ↔ nút Chọn / Dời / Xoay của Pose, hai chiều; R trong Pose báo rig không cho scale). Gizmo ở `port_rig.py` (gzPlace / gzStart / gzChange / gzEnd) và `modules/pose.js` (POSE_MODE).
- Undo chung: khớp / twist và từng nét tô skin là một bước trong Sửa → Hoàn tác.
- Outliner: mesh của rig (ẩn / hiện) + cây xương đang dựng (bấm để chọn khớp ở bước 2, chọn xương ở bước 4–5).
- Mesh: dùng mesh đang sửa ở workspace General (thay theo tên, dời landmark nếu thân đổi cỡ), như MESHLINK của Rig Lab.
- Lưu cùng kho với Rig Lab cũ (`<nhân vật>_rig_lab`: rig/landmarks, rig/gates, rig/skin) nên hai bản dùng thay nhau được.
- Rig → Gửi rig sang Pose…: chọn anim của nhân vật → `POST /api/rig/to-pose` (như nút ➤ của Home cũ).

Server: `tools/home/rig_data.py` — `GET /api/rigdata/<id>` lấy DATA nhúng trong `work/rig_lab/pages/<id>/index.html` (đúng bản Rig Lab đang dùng); nhân vật nhập FBX đã rig thì điền lại vị trí xương khách + skin khách (build_char.py để trống) để "Đặt khớp theo xương khách" / "Dùng skin khách" chạy. `POST /api/rig/build` cho nhân vật chưa có dữ liệu rig: suy cấu hình (ngón, đốt, toes, headEnd…) từ tên xương khách rồi chạy `build_char.py` (cần xương kiểu Advanced Skeleton; model tĩnh chưa hỗ trợ).

Đã thử (kho thử `studio_test_*`, đã xoá; kho rig thật không đổi): boss chùy bước 1–5 (chọn + dời khớp, đối xứng, undo; 7 kiểm tra xương đạt; tính skin ~1 s; cọ tô + undo; pose "Giơ tay lên" căng 4,5%), boss bụng to (dựng dữ liệu rig từ FBX, dùng xương + skin khách, "Ngồi xổm" căng 3%), <nhân vật> (tính skin, dựng glTF 29 xương). Chưa thử: Gửi rig sang Pose thật (ghi phiên bản vào anim), chuột thật trên gizmo khớp.
Giới hạn: template ngón tối đa 3 đốt (boss bụng to có đốt 4 + Cup: báo thiếu ở bước 3, không ảnh hưởng skin khách).

## 9. S4: workspace Pose (2026-10-27, user: "Bắt đầu S4: chuyển Pose Lab vào workspace Pose của Studio")

Như S3, không viết lại: `tools/studio/port_pose.py` sinh từ `work/pose_lab/index.html` (bản gốc có mọi clip). Bản vá Studio cho lõi (camera ortho, nhớ camera, độ mờ khớp + khớp sắp chọn, timeline theo đối tượng, playblast theo góc xem / Gate, nút [ ], đổi kho / đổi anim tại chỗ…) nằm ở `tools/studio/pose_patches.py` (danh sách cũ → mới, mỗi đoạn cũ đúng một lần), `port_pose.py` áp sau cùng; không sửa tay `pose_engine.js`: thêm mục vào PATCHES rồi chạy lại `port_pose.py` (2026-10-29, trước đó các bản vá sửa thẳng file nên chạy lại là mất):
- `modules/pose_engine.js`: toàn bộ lõi Pose Lab (key, spline / bậc thang, IK tay chân, pole, khóa chân, Timing, copy / paste, Channel Box, vật lý: AutoPhysics, lò xo, tác động, ragdoll, va chạm thân, cân bằng, ngã; khớp ref, chân chạm sàn, vẽ ghi chú, AI tự xem, FBX, playblast) bọc trong `ST.poseEngine(POSES, host)`; chỉ thay renderer / camera / canvas / OrbitControls / TransformControls / vòng vẽ / kho lưu bằng của Studio; nút tải FBX tải thẳng về máy (Pose Lab cũ chỉ tải được trên claude.ai). `ST.POSE_HTML` = giao diện Pose Lab, `ST.poseDB(ns)` = kho Home (có onSnapshot).
- `pose.css`: CSS Pose Lab khoanh trong `.pz` (biến màu dùng của Studio).
`modules/pose.js` đặt giao diện vào vỏ: thanh công cụ → shelf; Khớp / Vật lý / Ghi chú / Phiên bản → tab dock (tab Phiên bản có ô chọn anim); timeline (key, lane, Timing, transport, Xuất FBX) → vùng timeline; HUD, nút camera, ref, vẽ ghi chú → lớp phủ viewport. Viewport vẽ thêm cảnh + lớp phủ của Pose (`V.extra`), 1 hoặc 4 khung. Outliner = cây khớp của model. Phím: workspace Pose tự xử lý (Space phát, 1–7 camera, Q/W/E…), Studio chỉ giữ phím chung (Ctrl+O/H/N, F1, F3). Sửa → Hoàn tác gọi undo của Pose. Animate → Quay playblast và gửi sang Review (như nút 🎞 Home cũ), Đổi anim…, Mở Pose Lab cũ.
Một anim mỗi lần: `?clip=<anim>` (từ Home, lần trước, hoặc anim đầu của nhân vật); đổi anim = tải lại trang. Mở được cả anim không có nhân vật trong Studio (game bắn ngang): `/studio/?ws=pose&clip=sdr_idle`. Kho: đúng kho Pose Lab cũ (`<tiêu đề trang>_pose_lab`), `?ns=` để thử.
Server: `tools/home/pose_data.py` — `GET /api/poses?char=<id>` (anim có Pose của nhân vật), `GET /api/poses/<anim>` (phiên bản lấy từ bản gốc, như split_pages.py).

Đã thử (kho thử, đã xoá): boss chùy Die (goal_v1 72 F): chọn khớp từ Outliner, xoay bằng gizmo, đặt key F30 + Sửa → Hoàn tác, phát / dừng, tab Phiên bản / Vật lý, Xuất FBX (zip 0,8 MB, không tải), đổi General ↔ Rig ↔ Pose; game bắn ngang Idle không nhân vật, 4 khung. Chưa thử: playblast → Review thật, khớp ref, AI tự xem, vật lý chạy thật trên trang Studio.

## 10. W1: workspace chỉ là layout (2026-10-28, user: "General là một workflow tổng có thể làm mọi việc… mỗi WorkSpace chỉ là một layout chứa các công cụ thuận tiện cho một nhiệm vụ")

Studio là môi trường làm việc chung của người và AI: mọi công cụ dùng được ở mọi nơi, workspace chỉ đổi bố cục.

- **Workspace = layout**: panel nào mở sẵn (tab dock), shelf có nút gì, hộp công cụ, Outliner / dock / timeline bật tắt, kích thước, và module được **focus** mặc định. Đổi workspace không khoá lệnh, không đổi dữ liệu, không đổi vùng chọn.
- **Focus** (`ST.focus`, thay cho "module của workspace"): module đang được sửa: `mesh` (mesh + xương), `rig`, `pose`. Focus đổi khi bấm vào thứ của module đó: dòng Outliner, panel / tab dock, shelf / timeline của module, lệnh của module, hoặc click trúng đồ của module trong viewport (`hit`). Chuột, gizmo, Channel Box, phím tắt, Hoàn tác đi theo focus.
- **Lớp** (`ST.layerOn`): `scene` (mesh + xương), `rig` (bản rig đang dựng), `anim` (model của anim đang mở). Ba lớp là ba bản của cùng một nhân vật nên bật một lớp thì hai lớp kia tự ẩn (Shift + bấm mắt để hiện chồng). Lớp nạp lười: bật lần đầu mới tải dữ liệu rig / anim. Focus vào module có lớp đang ẩn thì lớp đó hiện.
- **Lệnh**: bỏ `ws:`; lệnh có `mod` (module chủ). Lệnh chỉ mờ khi thiếu dữ liệu. Chạy lệnh của module khác thì focus chuyển sang module đó (trừ lệnh hiển thị). Phím tắt: lệnh của module đang focus trước, rồi lệnh chung; phím của module khác không chạy (1–5, B, I trùng nhau giữa Mesh / Rig).
- **Panel** (`ST.PANELS` trong `workspaces.js`): `channel`, `mesh:tool`, `mesh:check`, `rig:s1`…`rig:s5`, `pose:joint|phys|notes|versions`. Cửa sổ → Panel… mở / đóng panel bất kỳ trong workspace đang dùng (lưu theo workspace, "Bố cục mặc định" trả lại).
- **Outliner**: mesh + cây xương ở cấp đầu như cũ; thêm nút **Rig** và **Anim · <clip>** (gập được, có mắt = bật lớp) khi có nhân vật / anim. Dòng mờ = lớp đang ẩn. Mở nút Anim: các anim của nhân vật (`/api/poses?char=`), anim đang mở sáng lên, bấm anim khác = đổi anim **tại chỗ, không tải lại trang** (user 2026-10-29 "chỉ lên load lại key thôi"): giữ nhân vật, rig, camera, lõi Pose; `eng.swapClip(POSES, ns)` lưu key đang dở, đổi kho (`db.setNS`, các onSnapshot nhận dữ liệu kho mới), thay danh sách phiên bản, mở phiên bản đầu; URL đổi `?clip=` bằng replaceState. Lõi chưa nạp hoặc lỗi thì tải lại trang như cũ. Dùng chung cho Outliner, ô chọn anim, Animate → Đổi anim…, Anim mới, Xoá anim, cầu nối `anim clip`. (`swapClip` / `setNS` nằm trong `tools/studio/pose_patches.py`); vật thể phụ nằm dưới anim đang mở (user 2026-10-29). Bấm nút Rig / Anim (hoặc một anim) = sang workspace Rig / Pose cùng focus, không chỉ đổi focus (user 2026-10-29). **Animate → Anim mới…** hoặc dấu **+** trên nút Anim của Outliner (user 2026-10-29): tên, số frame, FPS, mô tả → `POST /api/clip/studio-new` đăng ký anim như Home (clips.json, thư mục work/<dự án>/<anim>) và tạo phiên bản Pose p0_v1 dạng key từ glTF của rig hiện tại (`models/<clip>_rig_v1.json`, frame 1 = pose đứng), stage p0, build trang, rồi mở anim đó ở workspace Pose. **Xoá anim** (user 2026-10-29): nút thùng rác trên dòng anim trong Outliner hoặc Animate → Xoá anim này…, hỏi lại rồi `POST /api/clip/studio-delete`: không xoá hẳn, chuyển vào `work/_trash/<anim>_<giờ>/` (clip.json giữ mục sổ clip + dòng phiên bản Pose / Review; files/ giữ trang, model, video, kho key / ghi chú, thư mục anim). Thứ dùng chung với anim khác (tên clip Review trùng như Idle, model, thư mục chung) giữ nguyên. Khôi phục: chép lại files/ và dòng trong clip.json.
- Shelf / timeline của module (thanh công cụ + timeline Pose Lab) là một khối của module: workspace khai báo `shelf: "@pose"`, timeline lấy của module có timeline.
- Cầu nối: `joint` không đổi workspace nữa (focus mesh); thêm `focus`, `layer`, `cmds`; `state` báo focus + lớp.

Mở: W2 (cầu nối đầy đủ cho AI), W3 (một bản nhân vật chung cho Mesh / Rig / Pose).

## 11. W2: cầu nối đầy đủ cho AI (2026-10-28, user: "Làm W2")

AI làm việc trong Studio đang mở như người dùng: không cần trình duyệt của Claude, không chụp màn hình, người dùng thấy ngay trên trang. Mọi lệnh qua `tools/studio_cmd.py` (server `tools/home/studio_bridge.py`, trang `modules/bridge.js`), chỉ lệnh có tên.

- `state`: nhân vật, workspace, focus, lớp, tab, công cụ, trạng thái lưu, bước Hoàn tác kế; mesh; xương (joint chọn, pose); **rig** (bước, khớp chọn, có skin chưa, cổng duyệt, lưu); **anim** (anim, phiên bản, frame / tổng, khớp chọn, key, đang phát, khớp đã sửa chưa key).
- Chung: `undo`, `redo`, `save`, `view` (1 / 4 khung, khung persp / top / front / side, nhìn toàn bộ / vùng chọn), `snap` (ảnh viewport PNG lưu ra file: để AI tự kiểm, không gửi người dùng nếu họ không hỏi).
- Rig: `rig` với `lms` (danh sách khớp + toạ độ cm), `lm <tên> x,y,z` (đặt khớp, theo đối xứng nếu bật), `sel <tên…>`, `step <1–5>`.
- Anim: `frame <f>`, `play on|off`, `jsel <khớp…>`, `rot <khớp> x,y,z` (xoay thêm theo trục local của khớp, độ; `--abs`: đặt góc local XYZ tuyệt đối), `pos <khớp> x,y,z` (dời thêm, cm, trục Blender X, Y, Z lên; hông / cổ chân / cổ tay theo IK như Channel Box), `key` / `unkey` (frame hiện tại), `keys`, `read [khớp…]` (góc local + vị trí thế giới), `versions`, `version <tên>`. Sửa khớp ở bản dạng key thì Auto key đặt key luôn (như kéo gizmo trên trang).
- Lõi Pose mở thêm `ai` (sinh trong `port_pose.py`, không sửa tay `pose_engine.js`). Nhìn toàn bộ khi focus Pose dùng khung của lõi Pose.

Đã thử (kho thử, đã xoá): boss chùy: view 1 / 4 khung + nhìn toàn bộ, snap (ảnh đúng cảnh mesh và cảnh Anim), rig step / sel / lm (đối xứng) + undo, anim info / versions / frame / read / rot (góc local Z +15° đúng) / pos hông / key / unkey / undo (lõi Pose) / đổi phiên bản, báo lỗi khớp sai tên và key trên bản nướng sẵn. Lõi Rig / Pose nạp lười: lệnh đầu chờ 1–2 s.

## 12. W3: một nhân vật chung cho Mesh / Rig / Pose (duyệt 2026-10-28, user: "Duyệt, làm W3a")

Ba bản cùng một nhân vật: lớp Cảnh (mesh đã sửa + khớp + skin của Rig, đã là bản gốc), lõi Rig (bản sao mesh để đặt khớp / tô skin), lớp Anim (mỗi phiên bản Pose trỏ tới một model glTF chụp lúc tạo). Lộ trình: **W3a** anim dùng nhân vật hiện tại · **W3b** Rig vẽ khớp / skin lên chính mesh của lớp Cảnh, bỏ bản sao · **W3c** Outliner một cây, một khớp dùng chung (General sửa bind, Anim sửa pose của frame).

### W3a: anim dùng nhân vật hiện tại (2026-10-28)
- Phiên bản dạng key có model xuất từ rig Studio (`models/<clip>_rig_vN.json` của "Gửi rig sang Pose", hoặc `model: "live"` trong POSES) của nhân vật đang mở: lõi Pose nạp model dựng trực tiếp bằng lõi Rig (`buildGltf`: mesh đã sửa + khớp + skin hiện tại), không dùng file chụp. Rig nạp lười, ẩn lớp vẫn dựng được.
- Key vẫn lưu theo model chụp của phiên bản (Pose Lab cũ đọc đúng): khi hiện, vị trí xương = vị trí nghỉ của rig mới + phần dời thêm so với model chụp, góc xoay giữ nguyên (xương của rig Studio không có góc nghỉ nên góc local áp thẳng được); khi lưu đổi ngược lại. Không còn file chụp trên máy thì chỉ hông (`root`, `Root_M`) giữ vị trí của key.
- Chọn model theo phiên bản: Animate → "Model: nhân vật hiện tại" (doc `studio/model` trong kho Pose, chung mọi máy). Mặc định: sống, trừ anim đã xuất (stage `export`) giữ model chụp. Không có file chụp trên máy thì không chuyển sang chụp được.
- Rig / mesh đổi (lưu khớp, tô / tính skin, sửa mesh) → quay lại lớp Anim hoặc focus Pose thì model dựng lại.
- Phiên bản có model từ FBX / Blender (mọi anim boss chùy, game bắn ngang) giữ model của chúng: hướng xương có thể khác rig Studio.
- FBX xuất ra từ phiên bản đang dùng nhân vật hiện tại là bản chụp của lúc xuất; chưa ghi model đó lại vào phiên bản.
- Lõi: `port_pose.py` (`host.liveModel`, `liveIn` / `liveOut`, `reopen`, `isLive`); Studio: `modules/pose.js`; `/api/poses/<anim>` trả thêm `stage`. Cầu nối: `anim info` có `model: live|snap`.

Đã thử (kho thử chép từ boss bụng to, đã xoá): rig_v1 (file chụp không có trên máy) chạy trên rig hiện tại sau khi tính skin; xoay khuỷu −40° + key, dời cổ tay trong Rig (cẳng tay 37 → 51 cm) → quay lại Anim tự dựng lại, khuỷu vẫn −40°, cổ tay theo đúng hướng, xa hơn; tải lại trang key còn nguyên; boss chùy Hit vẫn dùng model riêng.

### W3b: Rig là chế độ sửa của nhân vật, không còn lớp riêng (2026-10-28, user: "Làm W3b")
Lõi Rig vẽ mesh theo kiểu riêng từng bước (thân mờ khi đặt khớp, màu trọng số khi tô, biến dạng khi thử khớp, quần áo bám thân), nên không vẽ thẳng lên mesh của Cảnh mà đổi cách coi: **Rig là chế độ sửa của nhân vật trong Cảnh**.
- Hai lớp: `scene` (nhân vật: mesh + xương + rig) và `anim`. `rig` chỉ còn là tên cũ của `scene` (link, cầu nối `layer rig` vẫn chạy).
- Focus Rig: lõi Rig vẽ nhân vật, mesh + xương của Cảnh ẩn. Rời Rig: lõi Rig ẩn, Cảnh vẽ lại (mesh đã sửa, skin + khớp của Rig). Trên màn hình luôn một nhân vật.
- Ẩn / hiện mesh (mắt Outliner, Ctrl+H, cầu nối `vis`) là của mesh trong Cảnh, áp sang lõi Rig theo tên (thân, quần áo, prop). Bỏ ba lệnh Hiển thị → Rig: thân / quần áo / prop.
- Outliner: mesh chỉ một dòng ở cấp đầu; nút Rig không có mắt (bấm = sửa rig), con là cây xương đang dựng.
- Còn lại: lõi Rig vẫn giữ bản dữ liệu mesh riêng để tính (cọ, biến dạng) và dựng lại khi mesh đổi (lần focus Rig sau). W3c: một khớp dùng chung giữa General và Rig.

Đã thử (kho thử, đã xoá): boss chùy General ↔ Rig ↔ Pose, mesh / xương / rig hiện đúng một bản; ẩn vũ khí ở General thì Rig cũng ẩn, hiện lại từ Outliner lúc đang ở Rig thì Rig hiện ngay; cầu nối `layer rig on` + `focus rig`.

### W3c: một bộ khớp dùng chung (2026-10-28, user: "Tiếp đi")
- **Một cây khớp trong Outliner**: cây xương của nhân vật (khớp của Rig nếu đã rig, chưa thì xương khách) ở cấp đầu, một lần. Nút Rig / Anim không lặp lại cây riêng; chỉ anim không có nhân vật (vd game bắn ngang) mới có cây riêng dưới nút Anim.
- **Chọn khớp dùng chung**: bấm khớp trong cây = chọn ở chế độ đang sửa (General: xương Cảnh; Rig: khớp ở bước 2, xương ở bước 4–5; Anim: khớp của model). Khớp chế độ đó không có thì dòng mờ, bấm thì báo, không đổi chế độ. Đổi chế độ (`ST.setFocus`) thì khớp đang chọn đi theo (`ST.jsel`; module có `curJoint / hasJoint / selectJoint`).
- Vai trò giữ như kiểu Maya: General = xoay / dời thử (mesh skin đi theo, không key), Rig = vị trí khớp gốc (bind), Anim = pose có key. (Đề xuất cũ ghi "General sửa bind": đổi lại vì General đang là chỗ thử pose có skin.)
- Cầu nối: `state` có `jointSel` (khớp đang chọn của chế độ đang sửa).

Đã thử (kho thử, đã xoá): boss chùy chọn Elbow_R ở General → Rig bước 2 → Anim vẫn là Elbow_R; ở Anim bấm Head_M trong cây chung → chọn Head_M, vẫn ở Anim; 6 khớp model anim không có (vd `root`) mờ, bấm chỉ báo.

### Chạy thử trọn vòng boss chùy qua cầu nối (2026-10-28, user: "hãy chạy thử một nhân vật với app mới xem sao")
Bản sao kho boss chùy, General (xoay vai có skin, bind pose) → Rig (bước 2 chọn khớp, tính skin, bước 5) → Anim (Walk, Hit: đọc, xoay + key, hoàn tác, phát / dừng, đổi anim) → chọn khớp đi theo. Lệnh trong trang 3–300 ms, Rig nạp lần đầu ~2 s, Anim ~5 s. Lỗi tìm ra và đã sửa:
- `snap` ra ảnh 0×0 khi trang ẩn (khung trình duyệt thu nhỏ): giờ tự vẽ ra 1280×720 (`offscreen: true`) rồi trả canvas như cũ; "nhìn toàn bộ" khi khung 0 px dùng tỉ lệ 16:9.
- Camera trực giao (trên / trước / bên) vẽ cả vật sau lưng (near −100): tấm ref của Pose đè kín khung thành màu cam. Near 0,05, far 200.
- Anim "nhìn toàn bộ": khung trực giao dùng bounds; bounds lấy mẫu đỉnh mesh đã pose (chùy vươn 1,5 m ngoài khớp), vùng chọn theo khớp.
- Cầu nối thiếu đổi anim: thêm `anim clips`, `anim clip <id>`. `open` / `anim clip` từng tải lại trang trước khi gửi kết quả (báo hết giờ): giờ gửi xong mới đổi trang.
- Hai trang Studio cùng mở: cầu nối gửi tới trang đang hiện, có thể không phải trang định thử: thêm `--cid` (xem `clients`).
- `select joint` không chạy khi đang ở Anim: giờ tự về General. Rig vào bước 2 / 4–5 mà chưa chọn khớp thì lấy khớp dùng chung.

### Vẽ ghi chú lên viewport (2026-10-28, user: "Ô bạn bỏ tính năng vẽ lên viewport để fb rồi ạ" → "Thêm nút vẽ")
Rig Lab cũ chưa từng có; Pose Lab có "✎ Vẽ" (lưu vào điều chỉnh của Pose, vẫn còn ở chế độ Anim). Studio thêm `modules/notes.js` cho mọi chế độ:
- Nút ✎ góc dưới trái viewport (và shelf General / Rig, Cửa sổ → Vẽ ghi chú): khoá camera, vẽ tay (4 màu, bỏ nét, xoá), gõ một dòng, Lưu (Enter) / Huỷ (Esc).
- Lưu vào kho `<nhân vật>_studio`: `notes/<id>` = chữ, trạng thái, nét (toạ độ 0..1), ngữ cảnh (workspace, chế độ, tab, khớp đang chọn, bước Rig + khớp chọn, anim + phiên bản + frame, camera: khung, vị trí, hướng, tâm, zoom); `noteimg/<id>` = ảnh JPEG khung nhìn kèm nét (≤1600 px).
- Panel dock "Ghi chú vẽ" (mặc định trong General và Rig; không đổi chế độ sửa): ảnh nhỏ, Xem (về đúng chế độ, bước / frame, góc camera, hiện lại nét), Đã sửa / Mở lại, Xoá.
- Claude: `studio_cmd.py notes [nhân vật] [--all] [--out DIR]` đọc thẳng file trong `work/store/*_studio`, ghi ảnh, kèm `strokes_cm` (khung trực giao: nét → toạ độ cm theo camera + `aspect` lưu trong ngữ cảnh); `note-done <id> [--open]`.
- **Gửi cho AI** (panel Ghi chú vẽ, 2026-10-28, user: "tôi nhớ trước đây có nút gửi fb cho AI"): đánh dấu ghi chú đang mở `sent`, chép sẵn `/check_fb` để dán vào chat (trang không tự gọi được Claude); skill `/check_fb` đọc ghi chú Studio trước Review Lab.
- **Tự nhận khi bấm Gửi** (user: "trước đây tôi ấn nút gửi FB trong app là AI đọc được luôn"): `tools/notes_watch.py` chạy nền trong phiên chat (chỉ đọc thư mục `work/store/*_studio/notes` mỗi 2 s, không tốn lượt AI), thoát khi có ghi chú đã gửi chưa nhận và đánh dấu `picked` → Claude được gọi dậy, sửa, `note-done`, bật lại. Panel tự đọc lại mỗi 4 s khi có ghi chú đang chờ: "đã gửi AI" → "AI đã nhận, đang sửa" → "AI đã sửa".
- **Tự bật bộ canh khi Studio mở** (user: "hãy tự khởi động vòng canh nhỏ, khi studio được mở"): `notes_watch.py` ghi nhịp tim `work/store/_sys/watch/notes.json` mỗi 2 s (`--status` = running/stopped, không chạy trùng). Hook dự án `.claude/settings.json` (SessionStart + UserPromptSubmit) chạy `tools/notes_watch_hook.py`: có trang Studio nối (`/api/studio/clients`) mà nhịp tim cũ hơn 10 s thì nhắc Claude bật bộ canh nền. Panel Ghi chú vẽ hiện "● Claude đang canh" / "○ Claude không canh". Giới hạn: chỉ phiên chat đang mở mới bật được; trang không tự gọi Claude khi không có phiên.
- **Cổng Rig gửi cho AI** (2026-10-28, user: "AI sẽ làm mọi việc người dùng chỉ duyệt và fb thôi"): nút Duyệt / Cần sửa ở mỗi bước Rig ghi `rig/gates.json` `g[n] = {status, note, at, sent, picked, done, doneMsg, char}`. `notes_watch.py` canh cả `work/store/*_rig_lab/rig/gates.json` (sent, chưa picked), in mục `kind: rig_gate`. Claude: duyệt → tự làm bước kế rồi chờ duyệt; cần sửa → sửa bước đó; xong `studio_cmd.py gate-done <id> <bước> "việc"`. Trang hỏi lại gates mỗi 3 s, dòng dưới cổng: "Claude đang canh" → "Đã gửi AI" → "AI đã nhận, đang làm" → "AI đã xong: …".
Đã thử (kho thử, đã xoá): boss chùy General vẽ vòng quanh tay + chữ, ảnh + nét + khớp đang chọn đúng; Xem đưa camera về; nút có ở Rig và Anim; đọc + đánh dấu xong qua studio_cmd.
- **Rig 6 · Vật lý: sửa collider trên viewport** (2026-10-28, user: "không chọn và chỉnh trực tiếp được à"): khi panel 6 mở, bấm vào một capsule = chọn đoạn (dòng bảng sáng lên), kéo = bán kính theo khoảng cách từ tia chuột tới trục đoạn; đoạn đối xứng đổi theo, giữ Shift để chỉ một bên; khối lượng tự tính lại (trừ đoạn đã nhập tay). Bấm chỗ trống thì lõi Rig xử lý như thường. Mã: `RS.pointerDown` trong `modules/rig_setup.js`, nối ở `M.pointerDown` (`modules/rig.js`). Cầu nối: `rig step 6` mở panel này (thêm tab nếu bố cục lưu cũ thiếu). Chưa có hoàn tác cho collider. Panel 6 có cổng Duyệt / Cần sửa riêng (`gates[6]`, dùng chung `gateHtml` / `setGate` của lõi Rig), bộ canh gửi cho AI như bước 1–5.
- **Collider dài / ngắn** (2026-10-28, user: "Hiện tại chỉ scale được 1 chiều", chọn: dọc xương): kéo gần một đầu capsule (20 % mỗi đầu) = nới / rút đầu đó, lưu `colliders[k].e0` (đầu khớp cha) / `e1` (đầu khớp con), cm, âm = rút, tối thiểu 20 % đoạn xương; cột Dài = xương + e0 + e1, khối lượng theo chiều dài mới; "Tính lại theo mesh" xoá e0/e1. Pose (`buildBody` trong `pose_engine.js` và `work/pose_lab/index.html`) nới hai đầu capsule theo e0/e1.

### File cảnh .aas (2026-10-28, user: "Có thể lưu thành file dạng như .ma hay .blend như các phần mềm DCC khác không")
- Tệp → **Lưu cảnh…** (Ctrl+Shift+S) / **Mở cảnh…** (Ctrl+Shift+O, thêm nút ở ô Cảnh trống): một file `.aas` (zip) chứa nhân vật, rig, skin, ghi chú và các phiên bản Pose, mang sang máy khác. Chi tiết định dạng và những gì không gói: `docs/storage.md`. Mã: `tools/home/scene_file.py`, `tools/studio/modules/scene.js`.
- Mở cảnh hỏi trước khi ghi đè nhân vật đã có; sau khi bung thì mở luôn nhân vật đó.
Đã thử: boss bụng to lưu ra 0,6 MB (18 file); gỡ dữ liệu + mục sổ + dòng POSES rồi mở lại: 18 file trùng md5, sổ và POSES cùng nội dung (thứ tự mục mới nằm cuối). Trong trang: lệnh có trong menu Tệp sau Nhập FBX, `/api/scene/save` trả `application/zip`, mở thử `dry` đọc đúng manifest, không lỗi console.

## 13. Vật thể phụ của anim (2026-10-29, cho nhân vật nỏ Shoot: mũi tên bay ra cắm vào đối thủ)

Trong game, đạn / mũi tên do code sinh ra; anim chỉ cần vật thể để **xem trước**. `modules/props.js` thêm vật thể có key riêng vào lớp Anim, không phải xương nên **không vào FBX** nhân vật.
- **Hình**: bản sao một mesh (của model anim, hoặc mesh của Cảnh gồm mesh nhập FBX), lấy hình đã pose ở frame đang xem; hộp (cm); capsule (bán kính, cao; gốc ở chân) làm hình nộm. Bản sao mesh của model anim mặc định gắn vào xương skin chính của nó (mũi tên `MC_char_map1_V2_VK_bow` → `slingshot_1`) và **ẩn mesh gốc** khi vật thể đang hiện (chỉ trên màn hình; `--keep-src` để giữ).
- **Key**: mỗi key = cha (xương của model anim hoặc world) + vị trí / hướng trong không gian cha (bỏ scale của xương). Đổi cha ở một key = gắn / thả, giữ nguyên chỗ ở frame đó; đoạn trước key đổi cha đi theo cha cũ, nên mũi tên bám nỏ tới đúng frame bắn rồi mới rời. Nội suy theo vật thể: `step` / `linear` (mặc định, vận tốc đều như đạn) / `spline` (Hermite theo key hai bên); hướng nội suy slerp. Ẩn / hiện theo key (bậc thang). Trước key đầu / sau key cuối giữ key gần nhất (vẫn theo cha của nó).
- Đọc tư thế xương ở frame khác (để đổi không gian khi đổi cha) bằng `sampleBones(f, names)` của lõi Pose (thêm trong `port_pose.py`, không đổi frame đang xem).
- **Vẽ**: nhóm `__props` trong cảnh của lõi Pose, đặt lại trong `scene.onBeforeRender` → đúng ở viewport, khi phát, `snap` và playblast (camera playblast nhắm nhân vật: vật thể xa như hình nộm 5 m chỉ vào khung khi kéo "Khoảng cách" ra xa hoặc chọn camera trên / phối cảnh).
- **Lưu**: kho Pose của anim, doc `props/<clip>-<version>` (mỗi phiên bản một bộ; `?ns=` thử trên kho riêng). **Hoàn tác** (2026-10-29, user: "điều chỉnh các vật thể phụ đang không nhận Undo"): Ctrl+Z, nút ↶ của thanh Pose, Sửa → Hoàn tác và cầu nối `undo` đều đi qua nút `#undo` của lõi Pose; `props.js` bắt nút đó trước và giữ một hàng thứ tự chung (vật thể / khớp), nên lùi đúng từng bước xen kẽ, không cần đang chọn vật thể. Kéo gizmo vật thể làm lõi ghi một bước rỗng của nó: hoàn tác lần kéo đó thì bỏ luôn bước rỗng (gọi thẳng `onclick`, vì `click()` lồng trong click của chính nút bị trình duyệt bỏ qua). Lõi xoá hàng của nó khi đổi frame; hàng của vật thể giữ qua frame.
- **Giao diện**: tab dock **Vật thể** (workspace Pose; Cửa sổ → Panel ở workspace khác): thêm bản sao / hộp / hình nộm, danh sách, key / xoá key frame này, đổi cha từ frame này, nội suy, ẩn mesh gốc, xoá. Outliner: vật thể nằm dưới anim đang mở trong nút Anim (mắt = tắt vật thể, bấm đúp đổi tên, nút xoá). Bấm vật thể trong viewport = chọn + gizmo (W dời / E xoay, trục world); thả chuột = key frame đang xem.
- **Cầu nối** (cm, trục Blender, Z lên như `anim read`): `obj list [f]`, `obj read <tên> [f]` (vị trí, `fwd` = trục `--axis`, mặc định +z, cha), `obj add <tên> --mesh M [--bone B|world] [--keep-src]` / `--box x,y,z` / `--capsule r,h` `[--at x,y,z] [--bone B]`, `obj key <tên> <f> [--at] [--move] [--along cm] [--rot] [--aim x,y,z] [--par B|world] [--interp] [--hide|--show]`, `obj parent <tên> <xương|world> <f>`, `obj unkey`, `obj set [--interp] [--axis] [--rename] [--hide-src on|off] [--off on|off]`, `obj del`, `obj select`.

Mẫu (nhân vật nỏ Shoot b3, nhân vật nhìn −Y):
```
studio_cmd.py anim frame 1 ";" obj add arrow --mesh MC_char_map1_V2_VK_bow     # gắn slingshot_1 ở F1
studio_cmd.py obj add dummy --capsule 25,180 --at -28,-545,0                    # hình nộm cách ~5 m
studio_cmd.py obj parent arrow world 3                                          # thả ra ở F3 (event shot), giữ chỗ
studio_cmd.py obj key arrow 6 --at -27.96,-471.01,131.14 --aim -27.96,-629.98,128.08   # mũi cắm vào ngực hình nộm F6
```
Đổi anim của nỏ quanh frame thả thì chạy lại `obj parent … world 3` (key world lưu chỗ của lúc đặt).

Đã thử (kho thử `studio_test_obj_pose`, đã xoá): mũi tên theo dây nỏ F1–F3, F3 nối liền, F4–F5 bay thẳng (~43 m/s), F6 cắm hình nộm rồi giữ; mesh mũi tên gốc ẩn; tải lại trang key còn; playblast đặt mũi tên đúng từng frame; FBX xuất ra (76 xương) không có mũi tên / hình nộm; chọn từ Outliner + gizmo, kéo thả = key, key từ panel, hoàn tác; hộp gắn `Wrist_R`.

### Cầu nối: playblast → Review (2026-10-29, user: "Đưa lên reviewlap")
`studio_cmd.py anim playblast [right,front,top] [--dist 1] [--label …] [--note …]`: quay bản anim đang mở (không hộp thoại) rồi gửi `/api/playblast` (lưu webm, nén, thêm version pbN, build trang Review). Dùng chung `ST.mods.pose.sendPlayblast` với lệnh menu Animate → Quay playblast. Vật thể phụ ở xa (hình nộm) có thể chắn góc front: `obj set <tên> --off on` trước khi quay.

## Key Pose theo anim (2026-10-30)
Người dùng: "Thêm tool review ảnh vào studio. mỗi anim sẽ có danh sách keypose tương ứng." Panel `keypose:list` (`modules/keypose.js`, tab trong workspace Pose, mở ở mọi workspace qua Cửa sổ → Key Pose của anim). Dữ liệu chung với trang Home `/keypose`: ảnh `work/<dự án>/<job>/keys/`, đánh dấu `work/store/keypose/marks/`, yêu cầu `work/store/keypose/requests/` (thêm trường `clip`, `from: studio`). Anim → job: job có `keys/keypose.json` "clips" nhắc anim → `dir` của anim trong `clips.json` → job trùng tiền tố id anim (`<id>_shoot` → `<id>`). Anim → key: `keypose.json` "clips" {anim: [key…]}; chưa ghi thì đoán: phần sau tiền tố là một chữ trong tên key (`k2_shoot_f05`). Gắn / bỏ trong panel ghi lại file này (`POST /api/keypose/assign`); yêu cầu key mới từ panel gắn key vào anim trước nên ảnh ra là hiện. Mỗi key: ảnh lớn (đang chọn, mặc định ảnh ★ mới nhất hoặc ảnh mới nhất), dải ảnh nhỏ các bản, ★ / ✕ / ↻ Sửa / Ghim, ghi chú. Ghim = ảnh nổi góc phải trên viewport để dựng pose theo ảnh (bước C3). Đổi anim (`pose:clip`) tải lại panel và bỏ ghim; panel đang mở đọc lại mỗi 4 s.

### Pha và trình chạy ảnh (2026-10-30)
Người dùng: "mỗi pha ... coi là một keypose", "ghép các ảnh lại theo timing của anim hiện tại để tạo thành 1 bản demo blocking", "viết tool để ảnh chạy luôn thay vì phải chuyển ảnh thành video". `keypose.json` "clips"[anim] = {frames, fps, phases[{f, name, desc, key|null}], keys[]} (dạng danh sách key cũ vẫn đọc được). `GET /api/keypose/clip` trả thêm phases (có `i` = chỉ số trong file), frames, fps, extra (key gắn thêm chưa vào pha); `POST /api/keypose/phase {clip, i, f?, key?}` sửa frame / key một pha (i = -1 thêm pha, dùng khi gõ frame cho key gắn thêm). Panel: mỗi pha một khối (frame sửa được, tên, mô tả, ảnh của key); pha chuyển tiếp và pha dùng lại key hiện gọn; key chưa có ảnh: nút Tạo ảnh điền sẵn mô tả pha vào yêu cầu. Trình chạy ảnh `#kpPlay` phủ viewport và **dùng chung timeline của Pose** (user 2026-10-30 "sao không cho nó dùng chung timeline với pose luôn"): không có thanh chạy riêng, chạy / dừng / tua / Space bằng timeline của anim, ảnh đọc frame của lõi Pose mỗi 15 ms (setTimeout, không rAF). Ảnh của pha có key giữ tới pha có key kế (bậc thang); ảnh của key = ảnh đang chọn → ★ mới nhất → mới nhất chưa loại. Góc phải: thanh **Đậm** (kéo nhỏ là thấy pose 3D bên dưới, để so ảnh với pose) + ×; Esc đóng; nút trong panel bật / tắt (▶ Chạy ảnh / ■ Tắt ảnh). Lệnh Cửa sổ → Chạy Image Key của anim. Tab tên **Image Key**.

### Workspace Image Key (2026-10-30)
Người dùng: "nên tạo thành một layout riêng ... khi tạo ảnh cũng cần feedback giống như lúc chỉnh pose", "đưa image key lên trước pose", rồi "workspace Image Key chỉ phục vụ cho việc tạo ảnh key cho các anim theo tài liệu ... không cần hiển thị model 3D". `ST.WS.imagekey` (General → Rig → Image Key → Pose): focus `mesh` (không nạp lõi Pose), không timeline Pose, `body.ws-imagekey` ẩn `#cv`. Cột trái `keypose:anims` (ws.left): anim của nhân vật đang mở (`/api/poses?char=`) kèm số pha / key / thiếu ảnh, bấm để chọn (pref `kp:clip:<char>`); panel phải `keypose:list` (pha, ★ / ✕, Tạo ảnh) + `notes:list`. Viewport = ảnh của pha theo frame + thanh chạy riêng (▶ / ⏮ ⏭ / tua có vạch pha / Lặp; Space, ← →), frames / fps lấy từ `keypose.json`. Lăn chuột zoom ảnh, kéo dời, nhấp đúp về khít. Ngoài Image Key (tab Image Key trong Pose) ảnh vẫn chạy theo timeline Pose như trước. Góp ý: ✎ Vẽ khoanh trên ảnh → `snapshot` lấy `ST.mods.keypose.shot()` (ảnh như đang thấy), `ctx.imagekey` {clip, job, frame, phase, phaseKey, key, image, zoom, pan}; danh sách ghi chú trong Image Key chỉ hiện ghi chú ảnh của anim đang chọn, bấm ghi chú = về đúng anim / frame / zoom (`K.goto`). AI nhận qua bộ canh (`/check_fb`): tạo yêu cầu ảnh, `keypose_gen.py --extra ... --markup <ảnh ghi chú>`. `goMode` (bấm node Anim) ưu tiên workspace trùng tên mode nên vẫn sang Pose. Sự cố 2026-10-30: bảng pha nhân vật nỏ Reload bị server Home bản cũ ghi đè thành danh sách tên trường (assign cũ gọi list(dict)); đã ghi lại. Đổi `tools/home/keypose.py` thì phải khởi động lại server 8780.

### Image Key nhiều góc (2026-10-30)
Người dùng: "với anim 3D chỉ một góc thì chưa đủ để tham khảo", "lõi của Image key nên để đầy đủ các góc cơ bản. việc nhân vật nào cần những góc nào người dùng sẽ lựa chọn". Góc: right / left / front / back / top / q34 (Phải, Trái, Trước, Sau, Trên, 3/4). Tên ảnh `<key>[__<góc>][_vN|_mN|_rN]`, không hậu tố = góc chính. `keys/keypose.json` "views": {main, use[]} theo job (nhân vật), mặc định main right, chỉ dùng góc chính; đổi bằng ⚙ Góc trong viewport (`POST /api/keypose/views`). Server (`tools/home/keypose.py`): `parse`, `views_cfg`, `camref` (ảnh render model ở góc đó: keys/camref_<góc> hoặc model_ref/char_<góc>…), ảnh trả kèm `view`, clip trả `views` {main, use, all, camref}. Studio: chip góc trên viewport (chỉ các góc đang dùng), ⊞ = lưới tối đa 4 góc cùng frame (bấm ô = xem góc đó), panel hiện ảnh của góc đang xem + nhãn góc; ★ / bản xem riêng từng góc. Góc phụ chưa có ảnh: nút **Tạo góc X** gửi yêu cầu {key, view, base = ảnh góc chính đã chọn, n 1}. `tools/keypose_gen.py`: yêu cầu có view khác góc của ảnh gốc → VIEW CHANGE (thay dòng Camera, dựng lại đúng pose ở góc mới) + ảnh camref làm khung; ảnh ra `<key>__<góc>_rN`. Ghi chú vẽ: ctx.imagekey có `view` và `grid` (các góc đang hiện). Giới hạn: ảnh AI các góc không khớp hình học tuyệt đối; dùng hiểu ý đồ, số đo lấy trên rig. **Mọi góc là camera trực giao** (user: "các góc camera này luôn là Orthographic. chiếu vuông góc với đối tượng. giống các cam front, left, side trong maya"), kể cả 3/4: dòng Camera của prompt + `ORTHO` trong keypose.py; ảnh khung chỉ nhận render trực giao `model_ref/char_<side_r|side_l|front|back|top|q34>` (`tools/render_fbx_tex.py --views …`) hoặc `keys/camref_<góc>`, không dùng ảnh phối cảnh. Cột trái: mỗi anim là một nút cây (▸ / ▾) với các góc đang dùng làm mục con (giống lớp Anim trong Outliner, user "cho các góc làm con của layer này"), mỗi góc ghi đủ ảnh / thiếu N; bấm góc = mở anim + xem góc đó; + ở hàng anim = hộp ⚙ Góc.

### Image Key: + Anim mới gửi AI (2026-10-30)
Nút **+ Anim mới** đầu cột Anim: hộp tên / anim làm gì / một lần hay lặp / số frame (trống = AI đề xuất) / fps / tài liệu GDD → `POST /api/store/keypose/animreqs` (status sent). Nhóm **Chờ AI** trên danh sách anim hiện yêu cầu của nhân vật với trạng thái (Đã gửi, AI đã nhận, Đang phân tích, Chờ duyệt phân tích, Đang tạo ảnh, Xong, Lỗi) + lời nhắn AI, đọc lại mỗi 5 s. `notes_watch.py` bắt kind `anim_req`, `--anim-status` cập nhật; cách AI làm: gdd_stage0.md mục "Anim mới từ Studio".
