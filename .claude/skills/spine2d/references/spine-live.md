# Spine Live: lệnh, trang, phiên bản, bẫy khi sửa code

Mở trang: skill `spinelive`. Code: `tools/spine_live/` (trang), `tools/home/spine_live.py`, `spine_edit.py`, `spine_bridge.py`, `spine_skin.py`, `spine_joint.py` (xử lý), `tools/spine_live/server.py` (cổng 8781, đổi bằng `SPINE_PORT`). Kho: `work/store/_sys/spine_live/`.

Mục: [Lệnh](#lệnh) · [Ghi chú và Gen](#ghi-chú-và-gen-của-người-dùng) · [Phiên bản, Hoàn tác](#phiên-bản-hoàn-tác-sổ-keypose) · [Trang làm được gì](#trang-làm-được-gì) · [Bẫy khi dùng](#bẫy-khi-dùng) · [Sửa và test code trang](#sửa-và-test-code-trang)

## Lệnh

`P=.venv/Scripts/python.exe -I tools/spine_live_cmd.py`

| Lệnh | Việc |
|---|---|
| `status` | trang nào đang mở, có Theo Claude không. Kiểm trước khi dùng lệnh cầu nối |
| `gen-start "<tóm tắt>"` | đầu lượt có ghi file: mọi lần ghi trong lượt gộp MỘT phiên bản (nhóm hết hạn sau 45 phút) |
| `show <json> --anim A --frame 8 --bones --mesh --weight wrist --ui <tên> --say "…"` | trang nhảy theo. Dùng khi đổi file / anim / frame / lớp xem. `--say` nói cái cần nhìn |
| `say "…"` | kết quả đo, bước tiếp |
| `measure <json> --anim A [--from idle] [--attach a:b] [--slots eye_L] [--rot x,y] [--skin S]` | loop, nối anim (vị trí + vận tốc), xương giật nhất, vật bám trôi, ảnh slot theo frame, biên độ góc |
| `pose <json> --anim A --frames 0,20 --bones x,y` | góc / vị trí thế giới + local |
| `snap <json> --anim A --frames 0,12,24 [--bones] [--skin S] [--cell 1040x1500] [--box x0,y0,x1,y1] [--nolabel] [--out x.png]` | contact sheet WebGL (~150 ms), mặc định `<thư mục>/_live/snap.png` |
| `notes [--all] [--bones]`, `note-done <id>`, `wait` | ghi chú, nét vẽ, pose người dùng gửi |
| `history <json>` | lịch sử Hoàn tác / Làm lại |
| `theme dark\|light` | giao diện trang |

- `measure` / `pose` / `snap` cần một trang đang mở (`tools/home/spine_bridge.py` + `bridge.js`, ~20 ms mỗi lệnh).
- `snap` vẽ trên canvas trong suốt nên **không hiện đúng blend additive** (glow, tia ra tối ở rìa). Xem additive trên trang.
- Người dùng muốn **xem quá trình dựng** (2026-10-28): `tools/spine_live_replay.py`. Kiểm `status` trước.
- Nền UI game: `work/<game>/spine/<anim>/ui/<tên>.json` = `{"name", "image" (PNG cạnh file), "at": [x, y] px ảnh (y xuống) = gốc skeleton / điểm chạm, "scale": px ảnh mỗi đơn vị Spine}`.
- Skeleton chỉ có `images/` thì server tự sinh atlas `images/_auto.atlas`. Bản export đọc được `.atlas.txt`.
- **Tham số anim**: `P = Params(<thư mục>, nhóm, nhãn, anim=…, run=[script…]); x = P.num(key, mặc định, min, max, bước, nhãn); P.save()`. Trang hiện thanh trượt, kéo là server chạy lại script (một bước Hoàn tác). Nên khai báo mọi số người dùng hay sửa (frame sự kiện, biên độ, độ mềm). Đổi tham số = dựng lại cả anim, key sửa tay của anim đó mất (Hoàn tác được).

## Ghi chú và Gen của người dùng

- Đầu mỗi lượt làm Spine: `notes --bones`. Có nét vẽ thì xem ảnh trước khi sửa. Xong thì `note-done <id>`. Người dùng gửi ảnh chụp có nét đỏ qua chat thì nhắc họ dùng nút ✎ trên trang.
- Đang làm cùng người dùng: chạy nền `wait` (Bash `run_in_background`). Lệnh thoát khi họ gửi ghi chú / bấm Gen; xử lý, `note-done`, rồi chạy lại `wait`.
- **Gen nhiều keypose**: ghi chú `request: "gen"` có `keyposes` (mọi key đã keypose) và `frames` (keypose được tích), `desc` (mô tả anim). Frame đã tích là mốc cố định: gen các frame giữa / sau cho khớp, không đè. Frame không tích = họ không muốn dựa vào.
- **Gen tiếp từ frame này** (không có keypose): pose đủ xương kèm ghi chú; gen các frame sau từ pose đó.
- Anim mới tạo trên trang chưa có script: dựng script mới theo mô tả + keypose trong sổ.
- `note-done` đánh dấu các keypose trong `frames` là đã dùng (trang ẩn). Hoàn tác bản gen thì chúng hiện lại.
- **Key pose ghi key cho MỌI xương ở frame đó.** Muốn biết họ chủ ý đổi xương nào: so với bản Claude gen ngay trước.

## Phiên bản, Hoàn tác, sổ keypose

- **Phiên bản** (cột trái, `versions/<file>/vNNNN.json` + `index.json`, giữ 300): chỉ bản AI gen, file đổi từ ngoài, và bản người dùng bấm **⬆ Update**. Các lần Claude ghi cách nhau < 10 phút, không ai xen giữa, cũng gộp.
- Bấm một bản = về đúng bản đó, không tạo bản mới (`POST /api/spine/version/restore {json, id}`). Đang ở bản cũ rồi bấm Update = xoá mọi bản sau nó.
- Người dùng hay bấm "Về bản #N" giữa hai lượt. Khi đó **đồng bộ lại script** với bản đó (so `build()` với anim trong file) trước khi sửa tiếp.
- **History** (cột phải): mọi lần ghi file, kiểu Photoshop, giữ ~40 lần gần nhất. Không đủ để biết hết sửa tay: so file hiện tại với bản dựng sạch.
- **Hoàn tác** lùi đúng một lần ghi; bản trước ở `backup/<file>__<id>.json`, sổ `backup/<file>.log.json`. Mất key của người dùng thì lấy lại từ bản backup ngay trước lần ghi của Claude.
- **Sổ keypose** `keyed.json` theo file + anim. Cắt / dời frame của anim thì dời cả sổ này.

## Trang làm được gì

Để hướng dẫn người dùng. Bảng phím đầy đủ: nút `?` trên trang.

- **Setup / Animate** như Spine. Setup: kéo xương rồi **Lưu setup** (key anim là tương đối nên dời theo). Animate: Key (K), Auto key, timeline, graph.
- **Chọn / sửa**: Q chọn, C xoay, V dời, X scale, Z shear, D sửa khớp (Sửa xương, chỉ Setup: dời khớp mà hình đứng nguyên). Ctrl + bấm = chọn nhiều xương, pivot = xương chọn sau cùng. Local / World cho gizmo. Xương trong IK: kéo = dời tay cầm IK. Bấm vào hình không phát / dừng (người dùng 2026-10-28); Space mới phát.
- **Về setup / Về rig gốc**: rig gốc = bản gần nhất Claude ghi có chữ "rig" trong nhãn.
- **Mục Anim**: mọi sửa / key / gen thuộc anim đang xem. Tạo, xoá, mô tả anim. Nút **⟳ Loop / → 1 lần**: anim một lần (stop, spawn, active…) **phải đặt cờ này** (`POST /api/spine/anim {op: "meta", loop}`).
- **Mesh / Bind** (dùng được cả ở Animate):
  - Custom Mesh: tích **Mesh**, Add / Delete / Dời; Auto trace; **Remesh** giảm điểm trên chính lưới đang có.
  - Bind: layer đã bind thì **Bind chỉ thêm xương với weight 0 %** (2026-11-18), weight cũ giữ nguyên; **Auto weight** tính lại cả mesh; ✕ huỷ bind một xương, weight chia cho xương còn lại.
  - Fix Weight: **Quét chọn** (Q) và **Paint brush** (B, `[` `]` cỡ cọ, Thêm / Bớt / Làm mượt, "Chỉ điểm đã chọn"); chỉnh %, Auto smooth. Tối đa 4 xương mỗi điểm.
  - Từ 2026-11-30 lưới và weight **tự lưu**, không còn nút Áp dụng lưới / Lưu weight. **Isolate** chỉ hiện layer đang sửa.
- **Graph** kiểu Maya: nhiều xương, quét chọn nhiều key, Shift khi kéo = khoá trục, Alt khi kéo tay cầm = tách hai bên, **Mượt tự động**, **Tách / Nối X-Y** (dời, scale, shear; cả kênh), **Giảm key**.
  - Key mới mượt theo độ dốc kẹp (đầu, cuối, cực trị, hai key bằng nhau → phẳng). Đoạn chỉnh tay / stepped / linear giữ nguyên. Công thức có ở cả `graph.js` (`slopeAt`, `autoCurve`) và `spine_live.py` (`_slope`, `_auto_curve`): sửa thì sửa cả hai.
- **Physics (overlap)** kiểu Overlappy: chọn xương, Mềm (0–1, tần số 0.6 + (1 − mềm) × 7 Hz), Mạnh, Giảm chấn, Cycle, Hierarchy. Nướng thành key xoay. Chạy lại thì trừ overlap cũ; **Bỏ physics** trả key gốc. Xương trong IK bỏ qua.
- **Skins** dưới Properties: mới / chép / đổi tên / xoá, đổi ảnh từng slot trong skin.
- **Ghi chú cho Claude** + ✎ Vẽ lên hình; **Tham số anim**; cửa sổ **Cây** (T): layer / xương / weight.
- Playblast trên trang đã bỏ (người dùng 2026-12-01). Cần video thì `tools/spine/live_video.py`.

## Bẫy khi dùng

- **Ảnh cũ tưởng là ảnh mới** (4 lần trong một việc, 2026-12-24): script dựng lỗi nhưng lệnh sau vẫn chạy, `snap` không ghi được và ảnh đọc ra là của lần trước. Nối bước bằng `set -e` hoặc `&&`, xoá ảnh ra trước khi chụp.
- Đổi tên hay bỏ xương mà còn anim cũ (`rig_demo`…) trỏ tới nó: `pose` / `snap` của MỌI anim báo "Bone not found". Dựng lại hoặc xoá anim đó.
- Trang chỉ nhận `work/<game>/spine/`: file trong `work/_inbox/<việc>/spine/` ra 404. Tạm thời chạy server riêng (`SPINE_PORT` khác, đặt `spine_live.WORK = work/_inbox`). Phiên nền không có trình duyệt: `google-chrome --headless=new --use-angle=swiftshader` với hồ sơ riêng, `snap` vẫn chạy.
- **Soi cận theo xương**: lấy `pose` của xương từng frame rồi `snap --box` quanh nó (mặt 270 px, bàn tay 130–190, eo 330), xếp 7–8 frame một hàng. Ảnh toàn thân và `mesh_check` 0 lật đều không thấy hở cổ tay, tuột đai, ngón đứt.

- Đang có chỉnh sửa chưa key thì trang giữ nguyên khi file đổi, không nhảy theo Claude.
- Khung trình duyệt bị ẩn: trang không hỏi file mới (`document.hidden`) và player không vẽ. Hiện khung lên rồi kiểm lại.
- Hai server cùng máy (2026-11-30, máy Linux ngocvb): cổng 8781 thuộc bản sao khác, trả 404 file của repo này. Kiểm `curl .../spine-live/f/<json>` ra 200, rồi đặt `SPINE_PORT` cho `spine_live_cmd.py` và gửi đúng cổng.
- Server phải chạy bằng Python có numpy, không thì snap / mesh / weight trả lỗi 500.
- "Animation bounds are invalid" = skin đang xem không có attachment nào (default trống + skin mới trống).
- Đo góc / vị trí bằng `pose` / `measure` hoặc skeleton riêng, không đọc player đang phát (đang trộn anim, số sai).

## Sửa và test code trang

- **Sửa Python của server thì khởi động lại server** (module nằm trong bộ nhớ): dừng tiến trình cũ rồi `tools/spine_live/ensure_server.py`.
- Mọi chỗ đặt thời điểm đi qua `setTrack(e, t)`: tới frame cuối phải tắt loop của track, không thì runtime lấy `t % duration` = F0 (từng làm Key ở frame cuối ghi nhầm pose F0).
- Mọi trạng thái sửa dở phải thêm vào `ed.dirty` (weight: `"__weights"`). Thiếu cờ này trang nạp lại và mất phần người dùng đang sửa (2026-11-18).
- `confirm()` có thể tự đóng trong trình duyệt của app: dùng `armDelete()` (bấm hai lần).
- ShapeRenderer spine-webgl 4.2 **mất cả lô hình khi một lượt vẽ vượt ~10920 đỉnh**. `index.html` đã vá đẩy sớm; thêm lớp vẽ mới thì kiểm với lưới dày.
- Áp anim đã sửa mà không nạp lại player: `readAnimation` → `anim.setTimelines(...)` → `animationState.animationsChanged = true` → xoá `timelinesRotation` của track.
- JSON hỏng thì spine-player treo, không gọi `error()`: trang tự đọc thử JSON + atlas trước.
- Cửa sổ kéo được: không đổi class khi đang kéo (MutationObserver giật về vị trí cũ).
- Dời nhóm xương tính theo **đích tuyệt đối trong thế giới, cha trước con**; tính theo độ lệch local thì con bị dời đôi.
- numpy 2: `.sum()` của mảng uint8 trả số không dấu, hiệu âm tràn ~1e19. Ép `dtype=np.int64` trước khi trừ.
- Áp lưới mới phải neo lại xương bind 0 % (`_anchor_zero`), không thì xương vừa bind thêm biến mất.
- **Test UI bằng Chrome ẩn + CDP** (Linux; Python hệ thống có `websockets`):
  - cờ `--headless=new --remote-debugging-port=… --use-angle=swiftshader --enable-unsafe-swiftshader`; không gọi `recv` đồng thời;
  - **tắt ô `#follow` ngay khi tải**: trang tự nhảy sang file Claude đang `show`, bấm nút ghi là ghi đè file thật (đã xảy ra). Chỉ thử trên bản sao; xong xem `history`;
  - `camera.worldToScreen` trả y ngược; `window.spineMB.E`, `spineGraph.api` lộ trạng thái công cụ; bấm đúng khớp đang chọn là bấm vào ô giữa gizmo.
- Kéo thả phải thử bằng **chuột thật**: `dispatchEvent` giả qua bài thử mà người dùng vẫn không kéo được (2026-11-04).
- Kiểm lớp vẽ: `gl.readPixels` trong `queueMicrotask` ngay sau lượt vẽ.
- `pkill -f <chuỗi>` có thể giết cả lệnh Bash chứa chuỗi đó. `awk` / `printf` theo locale dùng dấu phẩy thập phân: đặt `LC_ALL=C`.

## Không có trang mở

`pose` / `measure` / `snap` / `live_video.py` cần một trang Spine Live đang mở. Không có trình duyệt nào mở (phiên terminal, 2026-12-23, Linux): bật server bằng `tools/spine_live/ensure_server.py`, rồi mở Chrome ẩn, chờ ~9 giây, kiểm bằng `spine_live_cmd.py status`:
`google-chrome --headless=new --no-sandbox --use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --window-size=1500,1000 --user-data-dir=<thư mục tạm> "http://127.0.0.1:8781/spine?json=<json>" &`
Xong thì tắt theo đúng `--user-data-dir` đó, để server chạy cho người dùng xem.
- `--box` viết cách ra (`--box -330,250,300,900`), dạng có dấu `=` bị bỏ qua. Nhiều phiên cùng lúc: mỗi phiên một cổng `SPINE_PORT=<cổng>` cho server, lệnh và rig_demo.
