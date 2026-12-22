# Retopo + bake bằng Blender (bước 1b)

người dùng cho dùng Blender cho riêng bước này (2026-11-18). Dùng lệnh có sẵn trước: `tools/retopo/ai_retopo.py` (check / run). File này ghi thông số đã chạy và giới hạn.

## Đường tự động đã chạy (thú chibi, mèo Tripo 2026-11-18)

Voxel remesh 0,004 → làm mịn Taubin 25 vòng (bỏ lồi lõm lông Tripo) → Quadriflow 6k quad (~12k tam giác, 5 giây) → `smart_project` + pack → bake DIFFUSE (COLOR) từ mesh gốc sang UV mới (24 mẫu, 1024²) → FBX.
- Xuất FBX: `global_scale=0.01`, `apply_unit_scale=False`, forward `-Z`, up `Y`. Không đặt 0,01 thì Frolvy nhận cm (cao 100).
- **Không bake normal** từ mesh Tripo: nó mang lại lồi lõm. Mất ria 3D mỏng, chỏm lông, lưỡi.
- Frolvy lật V của texture: dùng ảnh lật dọc trong Frolvy (`_albedo_vflip.png`), ảnh gốc trong Unity.
- Blender qua flatpak: `flatpak run --user org.blender.Blender -b --python <script tuyệt đối>`.
- Phương án nhẹ hơn: Instant Meshes (dựng quad) + MeshLab (bake). Chưa cài thì xin phép cài, không bỏ qua bước.

## Giới hạn: tự động không ra edge flow đúng

người dùng 2026-11-18: "cách đi lưới chưa đúng" (mẫu `male-base-model` 38k quad).
- Mẫu đúng: vòng vuông góc xương dọc tay / chân / thân (~1 cm), vòng đồng tâm quanh cổ toả xuống ngực / lưng, vòng quanh mắt, mũi, miệng, đỉnh đầu toả tròn, nách / háng là pole có chủ ý, toàn quad.
- Quadriflow / voxel chỉ cho quad đều, **không theo xương, không có vòng mắt / miệng**: dùng tạm.
- Đã thử Skin modifier + Shrinkwrap nearest: hỏng (bàn chân thành nón, đuôi thành dải). Muốn đúng phải dựng vòng bằng tia từ trục xương, bridge nhánh tay / chân vào thân, tự dựng vòng mắt / miệng: ước 3–4 giờ một nhân vật, hoặc nhờ artist.
