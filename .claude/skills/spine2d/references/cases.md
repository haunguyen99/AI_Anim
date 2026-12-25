# Ca mẫu theo loại

Số đã duyệt, câu góp ý gốc. Luật rút ra nằm ở các file chủ đề. Idle / active: `skillidle/CASES.md`, `skillactive/CASES.md`.

## Tay chỉ (tutorial)

Tay chỉ màn hướng dẫn, đã duyệt.
- GD muốn tay phải, ngón cong nhẹ khi ấn, tay đến từ phía trên cho nút ở thanh dưới.
- "Bàn tay nghiêng về bên trái nhiều quá" → thử `dir` −170 / −182 / −194 / −206, chốt mức 2 (−194). `tap_right` = đối xứng theo trục nhìn (lệch −53.64°).
- v5 cổ tay (2026-10-28, "rig thêm cổ tay thay vì chỉ có ngón"): khớp ở ranh giới da / cổ áo (đường x + y ≈ 205); góc âm = ngón gật vào nút; cần ~10°.

## Bóng nảy rồi lăn

Góc lăn = −quãng / bán kính, chung curve với x.

## Lính cầm súng, có khăn

Physics khăn + dao chạy riêng, chỉ ghi các xương đó, giữ key người dùng. Số khăn: `anim-timing.md`; lưới: `rig-mesh-weight.md`.

## Hộp quà nhiều skin

2026-10-30, 7 mẫu hộp quà, 1 skeleton + 7 skin. 6 vòng sửa mesh, dừng trước anim (asset không tách sẵn).
- "Chỉ cần 1 ctrl tổng cho nắp, nơ cũng chỉ cần 1 ctrl": ctrl nổi trên nơ, dùng translate (xoay quanh điểm cao sẽ quay cả nơ). Weight = mặt nạ nơ × smoothstep theo khoảng cách tới thân nắp, đầy ở 0.6 chiều cao nơ. Kiểm: kéo 60 px → đỉnh nơ 60, thân nắp 0.
- "Mesh dưới nơ, không phải nơ cần giữ lại vào main ctrl nắp hộp" → mặt nạ chính xác thay bao lồi.
- Theo rig tham khảo của người dùng: nơ = 2 xương từ tâm chĩa hai bên, cha là ctrl tổng `bow_j`. Mẫu nơ cao dùng cặp skin bone riêng, chép bằng constraint.

## Thuyền + cờ một mesh liền

Thuyền một mesh liền, cờ / buồm bằng weight theo vùng + điểm ngăn (`leak_check`, `cdt`, `hat_w`). Cờ: sóng 80F, 3 / 5 / 7°.

## Nhân vật cầm vali, trực thăng

- Trục mắt đo từ đường mi. `spawn_L`: "đúng nhịp overlap và mềm mượt hơn" → physics từ F0, cổ tay trễ sau cẳng tay.
- Trực thăng: cánh quay = 2 slot `blades` / `blur` × 12 ảnh (7.5° mỗi ảnh); `fly` 6F loop (2 ảnh / F + blur), `stop` 12F (mỗi ảnh 1 frame; blur F0 100 % / F6 30 % / F8 tắt).
- Gộp hai model một skeleton: đánh lại số xương trong weight, so runtime với file gốc (lệch 0.0001 px). Sửa ở file gốc từng model rồi gộp lại.

## Rương mở 2D, xu, vẹt

Nắp rương 2D, xu, vẹt (luật ở `anim-timing.md`). Giữ thứ tự layer PSD; khung nắp mở tính chiều cao theo đai nắp mỗi frame để không hở.

## Người đứng nửa thân, tay hai mảng

Idle + active: hai file CASES. Rig: mask con ngươi, tay hai mảng, miệng / mày trong mesh đầu (`rig-mesh-weight.md`).
- "Thở chưa hợp lý, kết hợp translate và scale của spine và ngực"; con của chest đặt `noScale`. Scale chest 1,8 % làm vai bè 5–10 px.
- Tay trái hạ khi ngửa: cổ tay giữ thẳng thế giới = −(1 − theo) × tổng góc chuỗi trên + trễ 3F.

## Ruy băng + kéo cắt

Ruy băng 3 nơ + kéo cắt. Kéo = 2 xương quay quanh ốc, ảnh region cứng; mở 51° ở setup, khép −24 / +24. Kéo chui sau nơ giữa bằng `drawOrder` (offset −3 cả hai slot). Dây rơi bằng Verlet; nơ hai bên mờ SAU dây. Khe hở hai nửa ≤ 7,6 px < chồng 8 px.

## Nhân vật cầm cờ

Idle 90F thở + active 50F cúi / nảy (số chưa được duyệt). Biên độ tay bé hơn / bằng ngực mới có "ở đỉnh hít tay thấp hơn ngực, ở đáy cao hơn" (`g*cos(phi) < 1`); đòi tay lắc lớn hơn thì mất quan hệ này, phải nói rõ. Đổi độ dài active phải đặt lại `base / env / phys / stiff` + `K_SCALE`.

## Nhiều rương trong một PSD

Rương đóng = thân dưới + nắp đóng đúng toạ độ PSD; bản lề chung; rương khác dùng skin bone + constraint.

## Vật mềm bị máy gắp

Con vật mềm bị máy gắp, loop 157F; sau khi chốt người dùng còn yêu cầu giảm lắc.
- "Phần thân cắt chưa khéo, giảm biên độ lắc của mèo sao cho không bị lộ hoặc cắt": trôi so với máy đo ở F58–110:

| `K_BODY` / `K_STRETCH` | Trôi | Nhìn |
|---|---|---|
| 0.4 / 0.5 | 34.5 px | bậc ở mép vai rõ |
| 0.2 / 0.15 | 14.9 px | dọc ±7, ngang ±4 px |

- Biên độ ở 0.4 / 0.5: đầu 11° → 4.4°, thân −6° → −2.4°, hông 4° → 1.6°, kéo giãn 7 % → 3.5 %.
- Mục tiêu = trôi nhỏ nhất mà vẫn thấy mèo giãy (chân, tai, miệng giữ đủ). Quẫy chân 20° → 5° vì hở khe.
- Sau khi thả mèo, máy đứng yên hẳn ("cho đứng yên luôn"). "Nảy ±0.1" hiểu là 0.1 chiều cao mèo ≈ 86 px.
- Script dựng phải đọc key người dùng trong file trước: lệch script > 0.05° / 0.5 px thì giữ key đó và tính lại xương phụ thuộc.

## Rương 3 skin

Một rig, 3 skin; rig + anim mở chép từ một rương đã duyệt (khoảng dời nhân theo tỉ lệ art).
- File đã có sửa tay thì **không chạy lại script dựng cũ** (mất key); chỉ vá thẳng JSON.
- Cấu trúc cuối: thân = ảnh thường gắn 1 xương đáy `chest` ("chỉ cần 1 xương ở bottom ctrl"); mỗi skin có `lid_<skin>` + `lid_open_<skin>` riêng (skin bone); bản lề chung y = 180; slot nắp trong < `body_copy` < `body` < nắp ngoài.
- **Rương đóng = đúng toạ độ PSD**, không dời cho chạm đáy (người dùng sửa).
- Nhịp Open chốt 41F: lắc 5 lần F0–F11, nhún F9–F12, bật F12–F15, vọt 272,3 / dội 187,7 / nảy 222,6 / dội 204,0 (F29) → yên 212,31 (F37).
- Bản 26F nhanh đều bị chê: "vẫn giữ nhịp lắc trước khi mở như bản trước, rồi nhún nhanh mạnh… giãn timing 1-2 nhịp overlap cuối nhẹ nhàng chậm dần".
- Người dùng key lại frame cuối từng skin (chỗ yên mới, F37 = F41):

| Skin | Yên dời X | Scale nắp trong cuối | Dáng nhịp | Độ bám |
|---|---|---|---|---|
| bronze | 265,30 | 1,633 | dáng gốc (212,31 × 1.25) | 54–89 px |
| gold | 256,27 | 2,574 | bronze × 0.966 | 69 px, còn 30–49 sau PSD lần 5 |
| silver | 251,21 | 1,871 | bronze × 0.947 | 59,4 px |

- **"Biên độ mở như frame cuối", cách tốt nhất**: (1) nhân cùng một dáng nhịp với tỉ lệ chỗ yên từ F13 (giá trị + tay cầm), không sửa từng key rời (gold từng hạ rồi lại lên); (2) scale nắp trong mỗi frame F13–F41 = (đáy nắp ngoài + độ bám frame cuối − gốc xương) / (đỉnh nắp trong ở scale 1 − gốc xương); (3) Idle theo chỗ yên mới; (4) đo lại cả 3 skin. Cách này thay hệ số nhân 1.54.
- Khớp nối đạt: đỉnh nắp trong lấn đáy nắp ngoài ≥ 8 px, đáy nắp trong sau mép thân ≤ −3 px. Dời nắp trong chỉ ≤ 0.
- Muốn gold về độ bám 69 px với ảnh mới: scale cuối ~2,9.
- Idle 90F: thân nở dọc +1,2 % / ngang −0,6 %, nắp +2,5 px trễ 6F, bắt đầu đúng tư thế cuối Open. Static 1F = Open F41.
- `body_copy` ẩn gần hết sau `body`; muốn hiện ra phải hỏi vai trò.

## PSD mới chỉ bỏ layer

2026-11-30: PSD mới chỉ bỏ `banhxe1/2`, 42 layer còn lại giống hệt → vá JSON, không dựng lại rig (`psd-asset.md#cập-nhật-psd-mới`).

## Người béo xoa bụng, loop bám video ref (toàn thân, 2026-12-24)

Đã duyệt sau 5 bản (bản đầu gửi người order là v3), khoảng 100 phút từ order tới duyệt. Ref là đúng dáng nhân vật đó trong bộ đồ khác; ảnh gốc chỉ có một dáng chống hông.
- **Vẽ dáng mới một lần rồi mới tách**: gen MỘT ảnh nửa trên theo ảnh gốc + frame ref (tay, mặt cười), sau đó tách tay / tay áo từ ảnh đó; thân áo không tay và đầu gen riêng từ ảnh gốc. 5 lượt gen + 1 lượt lại do sai khung cắt.
- **Tay ngắn áp lên bụng: không IK.** Đo ref bằng dò mẫu, nhân tỉ lệ chiều cao; dời + xoay khuỷu, bàn tay trễ thêm; vải dưới tay kéo theo ~12 %. Nhịp 24F một vòng, 72F một loop, một hơi sâu ở giữa.
- "bị hở khớp tay nối với ống tay áo": tay hạ xuống lộ lòng ống tối (director đã cho qua). Sửa: thêm mảng da trơn cho mỗi tay, đứng yên theo ống áo, nằm sau tay; thân áo nới ra sau cẳng tay. Đo số px tối ở cửa ống trên mọi frame.
- "cần thêm chút chuyển động của vai": anim tay phải có vai dẫn ngay từ bản đầu. Vai đi trước tay 3F, hai vai ngược nhịp, tay áo + cổ áo theo weight vai; nhịp thở có thể triệt tiêu một bên nên đo px trên ảnh (đã duyệt: 10 và 16 px, nhân vật cao ~1000 px).
- Lớp áo sau tay áo có hoa trùng: vai chạy là ló mép, bỏ hoa ở chỗ luôn bị che.

### Dùng lại rig + nhịp cho nhân vật khác cùng khung người (2026-12-24)
Người béo mặc áo sơ vin, thắt lưng khóa to, khăn cổ, mũ vành rộng, ria. Order "tương tự bản trước", nói thêm "không cần làm giống y hệt". Người duyệt nhận ngay bản đầu gửi đi, 38 phút từ order tới demo (ca đầu 25 phút tới demo nhưng thêm 2 vòng sửa); director chấm 3 lượt.
- **Giữ nguyên**: danh sách xương, hàm weight tay / đầu, key thân + tay + vai. **Đo lại**: toạ độ khớp, vùng weight bụng, mũ, ria. Dùng ảnh dáng đã duyệt của ca trước làm ảnh mẫu tư thế khi gen thì hai tay nằm gần trùng, hàm weight tay chỉ cần đổi khung toạ độ.
- Đưa sẵn mọi góp ý của ca trước vào bản đầu (da trong ống áo, vai dẫn): không bị nhắc lại lỗi nào.
- **Áo sơ vin**: quần + thắt lưng nằm TRÊN áo; vạt áo chuyển dần từ bụng sang hông trong ~150 px (canvas gấp 2) trước mép thắt lưng, thắt lưng theo bụng 16 %. 72 frame không hở. Tay xuống thấp nhất phải nâng ~5 px so với ca áo thả để không che khóa.
- **Nét riêng của nhân vật để ở phụ kiện + mặt**, không đổi nhịp thân: ngửa đầu 1,6 độ và mày nhướng lúc hít sâu, ria nhún hai cái, khăn / vành mũ trễ 5–9F.

## Người mặc vest vẫy tay, mỉm cười theo ref (toàn thân, 2026-12-25)

Đã chốt ở v5, 82 phút từ order tới chốt (09:31 gửi bản đầu là v2). Một ảnh gốc, tay kia đút túi giữ nguyên pixel gốc. 8 lượt gen + 1 lượt miệng cười nhẹ.
- Order viết "cười tươi" nhưng ý là **mỉm cười hé răng**: bản cười to, híp mắt bị trả "chỉ mỉm cười nhẹ nhàng như ref". Độ cười lấy theo ref, không theo chữ; chưa chắc thì gửi một ảnh mặt trước khi dựng anim.
- **Hỏi độ dài ngay tin đầu**: 107F → 72F → 54F, ba lần tính lại nhịp. Người order nói frame có thể theo fps khác, lấy giây làm chuẩn.
- "lúc đang vẫy tay không cần phải chớp mắt", sau đó "khi đưa tay lên và mỉm cười cần chớp mắt 1 cái để đổi trạng thái": chớp mắt để che chỗ đổi, không phải để trang trí.
- Cách làm: hai bộ ống tay và miệng ở `rig-mesh-weight.md`, nhịp ở `anim-timing.md`, nén ảnh ở `exportspine`.

## Người đeo ba lô lo lắng, xem giờ trên điện thoại (toàn thân, 2026-12-25)

Chốt sau 4 bản gửi (v2–v4, rồi rút độ dài), 72 phút từ order tới chốt. Order: "biểu cảm lo lắng… tham khảo ref này làm anim và biểu cảm"; ref là nhân vật khác, há miệng, xoè hai tay.
- **"Theo ref" không có nghĩa là lấy dáng của ref.** Bản đầu buông quai ba lô để xoè tay như ref và vẽ lại cả mặt → trả: "giữ nguyên shape mặt của nhân vật mắt hơi đảo để nhìn điện thoại thôi, tay trái giữ nguyên tư thế". Trước đó: "lo lắng thôi không cần há mồm". Mất công tay xoè (vẽ bù, rig, 2 lượt director). Lần sau: ref chỉ cho cảm xúc và nhịp; muốn đổi dáng tay hoặc nét mặt so với concept thì gửi MỘT ảnh tĩnh hỏi trước khi rig.
- **Mặt**: giữ pixel concept, chỉ thay vùng lông mày và miệng từ ảnh vẽ bù (prompt "Change ONLY the eyebrows and the mouth"), rồi trừ frame nghỉ với concept.
- "tay cầm điện thoại hơi nhấc lên thêm gần mặt hơn. Mắt hướng về phía điện thoại như kiểu đang xem giờ": bản chỉ đảo mắt quá nhẹ, không đọc ra hành động. Đã duyệt: mắt + mí đi trước 4–5F (chớp che lúc đổi hướng), tay nhấc 15F theo thứ tự vai → bắp → khuỷu → cổ tay (10 / 20 / −28°, đỉnh máy cách cằm ~17 px), giữ ~22F, mắt ngước lên trước rồi tay hạ 20F.
- Độ dài: đã hỏi ngay tin đầu nhưng không được trả lời; chốt 72F = 2,4 giây.

### Cùng nhân vật, bộ đồ khác (2026-12-25)
Order "làm tương tự với shipper này": áo hoa tay ngắn, tay trần. Chốt ngay bản gửi đầu, 33 phút từ order tới chốt; director duyệt lượt 1.
- **Đo trước**: dò mẫu từng vùng giữa hai ảnh (mặt, mũ, ba lô, tay). Lệch 1 px thì dùng thẳng toạ độ, xương, key cũ; chỉ đo lại chỗ lệch (hai tay 4–7 px). 20 xương giữ key y hệt, thêm 3 xương cho vạt áo và dây rút (trễ 5–7F).
- **Tay trần gập khuỷu**: bắp tay và cẳng tay hai lớp, cẳng tay weight nan quạt quanh đỉnh nếp gập (góc 20 → 128° chuyển từ bắp sang cẳng), lớp bắp chạy tiếp dưới nếp gập ~15 px. Gập 20° không lộ đường nối.
- **Hoạ tiết sau tay**: gen riêng một ảnh "chỉ điền vùng xám", rồi uốn cho đầu lá trùng nét gốc (lệch tới 7 px). Bóng đổ của tay trong ảnh gốc phải cho nhạt dần ở phần vẽ bù, không thì có đường cắt ngang khi tay nhấc.
- Hai skeleton riêng 0,21 MB mỗi bộ; gộp chung chỉ bớt ~24 KB (hoạt ảnh + xương) nên không gộp. Đổi đồ trong Godot: hai SpineSprite cùng chỗ, cùng phát, bật / tắt Visible (đã thử, khớp nhịp).
