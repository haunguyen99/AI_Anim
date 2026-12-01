---
name: project-ruong-anim
description: Rương 3 skin (gold/bronze/silver) rig + Open/Idle chép từ win_treasure; Spine Live Skins tạo skin trong 1 file (2026-12-01)
metadata:
  type: project
---

`work/test/spine/RuongAnim/ruong.json` (build_ruong.py): PSD Rương_anim.psd → 1 skeleton + 3 skin dùng chung xương chest/chest_top/lid/lid_open, anim Open 40F + Idle 150F chép từ `PirateTreasureWin/win_treasure_final.json` (khoảng dời × 0.77). Spine Live có mục Skins luôn hiện dưới Properties, tạo/chép/đổi tên/xoá skin + đổi ảnh từng slot (`skins.js`, `tools/home/spine_skin.py`).

**Why:** người dùng muốn làm nhiều skin trong 1 file như Spine và dùng lại dữ liệu sửa tay của win_treasure cho rương mới.
**How to apply:** rig mới từ rig đã sửa tay = đọc `*_final.json`, nhân khoảng dời theo tỉ lệ art; rương đóng PHẢI đúng toạ độ PSD (người dùng sửa 2026-12-01), nắp trong giấu bằng scale 0.05 như win_treasure, không đổi slot / attachment; chưa được duyệt look cuối. Bẫy skin trống: [[project-spine-live-skins-pitfall]].

**v2 (2026-12-01):** mỗi skin có xương nắp riêng lid_gold/bronze/silver (skin bone, nắp ngoài mesh 4 điểm), key tay của người dùng lưu ở `lid_user.json` (dời X F0 -8.789, scale Y cuối 0.9913); dựng lại bằng build_ruong.py không mất key. Idle scale Y chưa đồng bộ với Open.

**v3 (2026-12-01):** xương nắp mỗi skin chép NGUYÊN key người dùng (bản lề chung y=180, không nhân tỉ lệ); scale lid_open đo bằng runtime để nắp trong bám sát đáy nắp ngoài (lid_in_measure.json, đo theo mép đục thật). Bài học: đừng tự đổi key người dùng đã key.

**v4 (2026-12-01):** key tay Open.lid_bronze (nảy vọt F12, scale y cuối 1.02) đã chép cho lid_gold / lid_silver; xương chung chest / chest_top / lid_open giữ key tay (shared_user.json). Bản trước đó: ruong_user_v2.json.

**v5 (2026-12-01):** Open làm nhanh + mạnh 26F cho cả 3 skin (build_open_fast.py), khớp nối đã đo mọi frame; bản 40F của người dùng ở ruong_user_v3.json. Idle chưa đồng bộ với Open mới.

**v6 (2026-12-01):** Open 32F: giữ lắc cũ, nhún + bật nhanh, overlap như cũ, 2 nhịp cuối giãn dần (3/5/7F). Bài học: co đều thời gian làm mất nhịp, chỉ nén phần chủ động và giãn nhịp tắt cuối. Bản 26F bị chê: ruong_fast_v1.json.

**v7 (2026-12-01):** Open 48F: lắc 5 lần, nhún + bật nhanh, overlap 5 nhịp giãn dần (thêm 2 nhịp nhỏ dần). Bản 32F ở ruong_fast_v2.json.

**v8 (2026-12-01):** bỏ nhịp overlap sau cùng: Open 41F, 4 nhịp overlap (bản 48F ở ruong_fast_v3.json).

**v9 (2026-12-01):** thân 3 rương = ảnh thường gắn 1 xương đáy chest, bỏ chest_top + mesh; lid không bị ảnh hưởng. Bản trước: ruong_before_body_region.json.

**v10 (2026-12-01):** chép key tay bronze mới (nhịp overlap mềm hơn) sang gold + silver, nâng scale nắp trong cho gold; bản trước ruong_user_v4.json.

**v11 (2026-12-01):** nắp trong tách xương riêng từng skin (lid_open_gold/bronze/silver); gold nâng biên độ scale nắp trong + dời X nắp ngoài ×1.54 theo frame cuối (bám cố định ~80px). Builder scripts lỗi thời, ruong.json chỉ sửa tay/JSON. Bản trước ruong_before_split_lidin.json.

**v12 (2026-12-01):** PSD mới: chỉ lid in gold đổi (bỏ họa tiết trên, 127->96 px); đã thay ảnh + mesh, chỉnh scale gold Open/Idle để không hở. PSD cũ: src/Ruong_anim_v1.psd.

**v13 (2026-12-01):** bronze: biên độ mở x1.25 + scale nắp trong x1.54 theo frame cuối (rest 265,3), Idle bronze đồng bộ. Bản trước ruong_before_bronze_final.json.

**v14 (2026-12-01):** silver: biên độ mở x1.096 + scale nắp trong x1.54 theo frame cuối (rest 232,77), Idle đồng bộ; cả 3 skin đã theo frame cuối. Bản trước ruong_before_silver_final.json.

**v15 (2026-12-01):** PSD lần 3: lid in bronze (-17px) + silver (-28px) ngắn đi, đã thay ảnh + mesh, không cần đổi key. PSD cũ src/Ruong_anim_v2.psd.

**v16 (2026-12-01):** PSD lần 4: lid in bronze (-10px) + silver (-11px) ngắn thêm, thay ảnh + mesh, không đổi key. PSD cũ src/Ruong_anim_v3.psd.

**v17 (2026-12-01):** gold: scale nắp trong theo độ bám frame cuối (69 px cố định mọi frame, F41 = 2,574), Idle gold đồng bộ. Cách này thay hệ số G cho các skin sau.

**v18 (2026-12-01):** gold làm lại nhịp mở từ dáng bronze (x0.966), không còn hạ rồi lên cuối; scale nắp trong theo độ bám 69px. 3 skin cùng dáng nhịp, khác chỗ yên.

**v19 (2026-12-01):** silver theo biên độ mở mới (yên 251,21, scale cuối 1,871): dáng bronze x0.947 + scale nắp trong theo độ bám 59,4px. Quy trình dùng chung cho gold/bronze/silver.

**v20 (2026-12-01):** PSD lần 5: lid in gold ngắn thêm 11px (85px), giữ key, độ bám gold còn 30-49px. PSD cũ src/Ruong_anim_v4.psd.

**v21 (2026-12-01):** PSD lần 6: thêm body copy (3 skin) -> slot body_copy gắn chest, sau body, trước nắp. PSD cũ src/Ruong_anim_v5.psd.

**v22 (2026-12-01):** PSD lần 7 (body copy bronze/silver đổi); thêm anim Static (giữ tư thế mở) + Idle thở 90F loop (thân + nắp trễ 6F) bắt đầu từ tư thế cuối Open. build_idle_static.py.
