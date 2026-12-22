# PSD và ảnh: tách layer, mask, màu, cập nhật asset

Mục: [Tách PSD](#tách-psd) · [Layer có mask](#layer-có-mask) · [Chia một layer thành hai mảnh](#chia-một-layer-thành-hai-mảnh) · [Kiểm tư thế gốc](#kiểm-tư-thế-gốc) · [Cập nhật PSD mới](#cập-nhật-psd-mới)

## Tách PSD

- `psd-tools`: mỗi layer một PNG theo bbox. Duyệt từ **dưới lên trên** = thứ tự slot. (Đo ở vật bị gắp: đúng thứ tự lệch 0.008, ngược lệch 0.08.)
- Nhóm ẩn thì `composite()` / `composite(force=True)` trả ảnh trống → dùng `layer.topil()`. Smart object lấy bản đã đặt.
- `topil()` **bỏ qua** hiệu ứng layer (Stroke…), mask và lớp clip. Đọc `layer.effects` trước; opacity 0 thì bỏ qua.
- **Lớp chỉnh màu clip** (Hue/Saturation): `topil()` ra màu gốc sai. Nướng: `psd.composite(layer_filter=lambda q: q.name in {layer, lớp chỉnh})`, cắt theo bbox, giữ alpha của `topil()`. Luôn so màu với `psd.topil()`.
- **Nền xanh lá chưa khử**: điểm có g > max(r, b) lấy màu từ điểm sạch lân cận (tích chập chuẩn hoá, 3 vòng). Không clamp kênh g (đỏ ra vàng).
- **Multiply làm SÁNG** khi PNG không PMA (runtime không nhân alpha). Bóng multiply nhạt: dùng blend normal với alpha đã nướng (lệch < 2/255).
- Nhiều vật chung một layer: tách theo thành phần liên thông (`cv2.connectedComponentsWithStats`).
- Nhóm biến thể: so từng điểm ảnh, chỉ giữ phần khác (mắt, miệng) thành attachment cùng một slot, đổi bằng timeline `attachment`.
- Cắt vật ra khỏi thân gộp thì cắt **theo hình**, không theo một hàng pixel (nhân vật có chong chóng: dải đáy cánh chong chóng còn dính ở mũ).
- **KHÔNG tách phần anim khỏi layer người dùng đưa** (cờ / thuyền: "giữ nguyên lại nguyên vẹn và đi mesh, weight sao cho hợp lý"). Một mesh liền, phân vùng bằng weight.
- Mắt vẽ liền trong thân / đầu:
  - thân người dùng đã sửa weight: làm **miếng vá mắt** cắt từ thân (mép mờ, giữ màu ở phần trong suốt để không lộ viền tối, bỏ vùng có xương riêng như mũ) vẽ đè lên;
  - hoặc tách con ngươi (alpha mềm, màu kéo từ lõi) và vá chỗ mắt bằng `cv2.inpaint`.
- Drop Shadow của layer: nướng vào ảnh. Layer trùng tên phải đổi tên.
- Ghép mảnh PNG rời theo ảnh mẫu: so khớp có mặt nạ alpha, sai số có trần để chịu được vùng bị che.

## Layer có mask

Bài học 2026-11-27, sau 3 lần sửa ("cây kẹp bị móp theo hình con mèo", "vẫn bị lẹm"):
- Nướng mask (`composite(viewport=layer.bbox, force=True)`) khớp PSD ở tư thế gốc, nhưng chỗ khoét đi theo layer có mask. Vật kia cử động là thấy vết móp hoặc bị cắt lẹm.
- **Cách chốt** (người dùng gợi ý: "đầu ở trên, thân ở dưới layer gắp"): bỏ mask, thân máy = pixel gốc nguyên vẹn; tách **vật bị che** thành hai mảnh, mảnh thân nằm dưới, mảnh nằm trong chỗ khoét đặt trên.
- Khi đổi thứ tự lớp so với PSD: liệt kê mọi layer nó che / bị che, trả lại từng quan hệ bằng mảnh nhỏ.

## Chia một layer thành hai mảnh

Hai mảnh chồng nhau (đầu / thân, bàn tay đặt trước râu…) phải biến dạng y hệt:
- Mảnh phụ dùng **bản sao lưới của mảnh chính**: cùng ảnh, cùng kích thước, chỉ khác alpha, `copy.deepcopy` mesh. Lưới riêng cùng hàm weight vẫn rách ("tai bị rách rồi") vì nội suy khác trong từng tam giác.
- Không sao được lưới (mảnh vẽ lại): weight nội suy barycentric từ mesh nguồn bên dưới; xoay mạnh lệch < 1 px.
- Mép cắt **sắc, theo mép vật che thật** (nới 1 px, mờ 0.8 px). Mờ 24 px nhìn như vệt nhoè. Trừ cả những layer nằm trên nó trong PSD (nới 2 px).
- Ranh giới chỉ đặt ở nơi có vật khác che. Mép cắt là bản sao ở tư thế gốc nên lắc quá vài px sẽ lộ bậc: giảm biên độ thân / đầu, giữ chân, tai, miệng. Đo độ trôi bằng `pose` trong hệ xương vật che (số ở `cases.md#meowinstreak`).

## Kiểm tư thế gốc

- Ghép lại mọi PNG đã tách (blend + opacity) rồi trừ với `psd.composite()`.
- Render JSON ở scale 1 rồi trừ với PSD: `render_spine.py --size <W H PSD> --at <gốc> --ss 1 --frames 0`. Khung frames lệch 22 px dọc vì dòng nhãn. Đúng thì chỉ lệch ở viền (người đứng nửa thân: TB 0.24).
- Ảnh PSD rất lớn thì `render_spine.py` chậm (1695×4899: ~2 phút): chỉ dùng cho phép trừ này, xem bằng `snap`.

## Cập nhật PSD mới

Quy trình gọn (đã lặp nhiều lần; "cập nhật lại file asset của mèo, giữ nguyên gốc anim đã chốt"):
1. So từng layer cũ / mới: tên (kèm số lần trùng tên), thứ tự, bbox, ẩn / hiện, blend, opacity, điểm ảnh. Người dùng gửi cùng file hai lần thì so md5.
2. Chỉ thay ảnh của layer đổi. PSD cũ dời `src/_vN/`, giữ bản JSON trước.
3. **Vá file, không chạy lại script rig**: tính lại đỉnh mesh / vùng ảnh của layer đổi. Layer không đổi điểm ảnh thì giữ mesh / weight người dùng sửa.
4. Bỏ layer: bỏ slot + attachment + xương + timeline, trừ chỉ số xương trong mọi mesh có weight (xem `skin-constraint-json.md#bẫy-json-spine-42`). Kiểm: so mesh theo TÊN xương trước / sau phải giống hệt.
5. Kiểm: `animations` trước == sau; render vài frame trước / sau cùng khung rồi trừ, chỉ khác đúng vùng đổi. Có khớp nối (nắp, tay) thì đo lại khe hở trên mọi anim, mọi skin. **Chỉ sửa key khi có chỗ hở.**
6. Sửa luôn script dựng để không còn nhắc xương đã bỏ. Layer mới không rõ vai trò thì hỏi.
