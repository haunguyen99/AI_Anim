---
name: project-spine-live-skins-pitfall
description: Spine Live: skin default trống + skin mới trống = "Animation bounds are invalid"; op new tự chép từ skin đang xem
metadata:
  type: project
---

Spine Live báo "Animation bounds are invalid" khi skin đang xem không có attachment nào (cả default trống). `spine_skin.py` op `new` vì vậy chép từ skin đang xem khi default trống. Kiểm UI trên Linux: Chrome headless + CDP (python hệ thống có `websockets`), flags `--use-angle=swiftshader --enable-unsafe-swiftshader`.

**Why:** lỗi thấy khi thử tạo skin trống trên rương 3 skin (2026-12-01).
**How to apply:** khi thêm tính năng skin / attachment, thử file có default trống; liên quan [[project-ruong-anim]].

Graph kiểu Maya (2026-12-01): cột trái Outliner, chọn nhiều xương, Shift khi kéo = khoá trục (graph.js). Test bằng `spineGraph.api` + CDP.

Graph v2: cột trái chỉ xương đã chọn + chip ngang; key mới mượt tự động (độ dốc kẹp, tính ở graph.js và spine_live.py `_set_key`), đoạn tay cầm chỉnh tay / stepped giữ nguyên. Sửa thẳng JSON khi người dùng đang mở trang dễ bị mất (bản chép bronze->gold/silver 2026-12-01 mất).

Chọn nhiều xương trên hình (ed.sels, pivot = xương chọn sau cùng, dời theo thế giới tuyệt đối) dùng chung với graph (2026-12-01).

Graph: Tách/Nối X/Y áp mọi chỉ số X,Y (dời/scale/shear) theo key đang chọn, tách cả kênh (2026-12-01).
