# Kho case active (Spine 2D)

Đọc mục gần nhất trước khi làm; thêm mục mới sau mỗi lần duyệt (mẫu ở cuối). Cột quan trọng nhất: **người dùng tự key gì**. Đó là phần công thức chưa đạt; lần sau đặt pose cho phần đó trước.

## Pháp sư lơ lửng niệm phép (không chân, vật bay quanh người, lớp phát sáng)
- **Yêu cầu**: ý tưởng của AI, người dùng duyệt trước: "co người, ngọc tối đi → vươn gậy, ba rune bay vòng → ngọc bùng sáng, khói và tay áo thổi bung → trôi về".
- **Lượt 1** (74F): duyệt ngay. Người dùng tự key: không.
- **Số chốt**: ctrl −40 px F15 → +78 px F32 → 0 F74; thân −5° → +4°, đầu −11° F17 → +9° F32; tay gậy +13 → −24°, tay kia −15 → +27°; quầng ngọc alpha −0,55 F16 → +0,3 F32, ngọc scale −22 % → +50 % F33.
- **Vật bay một vòng quanh người**: góc pha 0 → 360° (F9–64), x = khoảng cách × cos, y dẹt 0,30 × sin, scale ±20 %; nửa vòng sau đổi `drawOrder` cho vật ra sau lưng. Kết thúc đúng 360° nên trùng idle.
- **Cấu hình chốt**: `examples/float_cast_cfg.py`. Còn 6 tam giác lưới lật nhỏ ở dải vải, tay áo: người dùng không chê.

## Rồng con bay phun lửa (vỗ cánh liên tục)
- **Yêu cầu**: ý tưởng của AI, người dùng duyệt trước: "hít vào, cổ rụt → vươn cổ phun, người giật lùi, cánh đập mạnh → ho ra khói, chớp mắt".
- **Lượt 1** (72F = đúng một vòng idle, nên nhịp vỗ cánh chạy liền, không phải hoà): duyệt ngay. Người dùng tự key: không.
- **Số chốt**: hít F0–18 (cổ −8° mỗi đốt, đầu +15°), phun F23–43 (cổ +9°, đầu −15°, rung 1,6° chu kỳ 4F, thân lùi 58 px), ho F49–53, chớp mắt F55.
- **Lửa**: 4 ảnh (nhỏ → vừa → bung → khói) từ 1 sheet, 11 slot `fx*` con của root, bắn từ vị trí miệng thật của từng frame, cách nhau 1,8F, sống 15F, đi 470 px, scale 0,34 → 1,25, mờ dần từ 62 % đời.
- **Đầu há miệng**: 1 ảnh gen từ đúng layer đầu ("the very same head with ONE change only"), khớp 0,99, đổi attachment F20 / F46.
- **Cấu hình chốt**: `examples/fly_fire_cfg.py`.

## Thú bốn chân gầm đe doạ (đứng tại chỗ, IK bốn chân)
- **Yêu cầu**: ý tưởng của AI, người dùng duyệt trước: "hạ ngực, cụp tai → vươn cổ há miệng gầm, bờm rung, đuôi dựng → lắc đầu, về thế".
- **Lượt 1**: "lúc gầm phần bờm ở cổ giật hơi mạnh" → v2 giảm độ cứng, tăng giảm chấn.
- **Lượt 2**: "bờm dưới vẫn lỗi" → phóng to mới thấy mảng bờm phình thành cục F30–40; v3 bỏ physics riêng của bờm dưới, cả mảng theo một tín hiệu trễ từ cổ (`SKILL.md` mục 4) → "oki rồi".
- **Số chốt** (62F): thu người F14 (thân lùi 24, hạ 24 px; cổ −10°, đầu +15°) → gầm F18–43 (thân tới 27 px, cổ +14°, đầu −17°, rung đầu 1° chu kỳ 5F) → lắc đầu F44–52; đổi ảnh đầu há miệng F18 / F43; tai cụp −34°.
- **Cấu hình chốt**: `examples/quad_roar_cfg.py`. Người dùng tự key: không.
- **Lần sau**: trước khi gửi, phóng to từng mảng lông ở frame đỉnh; nhìn toàn thân không thấy lỗi này.

## Người đứng quay 3/4 đỡ đòn bằng khiên (chibi, kiếm + khiên)
- **Yêu cầu**: người dùng đổi từ chém sang "hành động đỡ đòn", không mô tả thêm.
- **Lượt 1**: "chân phải có vẻ gập sai hướng" → gối gập về phía mặt nhìn (`SKILL.md` mục 4). **Lượt 2**: "cánh tay phải giật hơi mạnh" → tay kiếm một nhịp hạ, một nhịp về. **Lượt 3**: duyệt.
- **Số chốt** (56F): khiên che người F9, trúng đòn F14 (hông 14 → −44 px, hạ 46 px, hai chân trượt 24 px, nhắm mắt F14–20, tia loé 5F bám theo khiên), ghìm F18–29 rung tắt dần chu kỳ 5F, hất khiên F33, bước chân về F37–50.
- **Tay khiên** giải IK bằng mã theo đường cổ tay, khuất sau khiên nên khớp không lộ.
- **Cấu hình chốt**: `examples/stand_block_cfg.py`. Người dùng tự key: không.
- **Lần sau**: kiểm hướng gối và số lần đổi chiều của tay phụ trước khi gửi.

## Quái to nhìn thẳng, bước lên và gầm (hai tay cầm một cán)
- **Yêu cầu**: ý tưởng đầu là dậm chân tại chỗ rồi gầm. Người dùng: "nhấc chân lên cần nâng cả hông, lúc gầm tay phải rung mạnh quá, lúc gầm cần nghiêng người về trước" → sửa, "khá ổn", rồi đổi: "cho nhân vật bước chân lên phía trước, hạ thấp trọng tâm và gầm, sau đó trở về idle".
- **Bước lên, lượt 1** (80F, chạm đất xong 10F mới gầm): "gầm đúng lúc chân chạm đất". **Lượt 2** (70F): "đã xong rồi".
- **Số chốt**: nhấc chân F6–13 (hông nghiêng 8°, ưỡn ngực hít vào), F17 chạm đất = mở miệng = đầu chồm (một frame), lún sâu nhất F19 (−84 px), gầm F17–41, lùi chân F44–55.
- **Nhìn thẳng, "lên trước" là**: bàn chân xuống thấp 52 px + to 13 %, cả thân to 5,5 % quanh hông, đầu hạ 44 px + to 15–19 %; chân co ngắn bằng `scaleX` đùi (−7 % / −22 %) thay vì gập gối gắt.
- **Cấu hình chốt**: `examples/heavy_step_roar_cfg.py`. Người dùng tự key: không.
- **Lần sau**: tiếng gầm / đòn trùng đúng frame chạm đất, hít vào lúc nhấc chân.

## Nhân vật cưỡi vật sống (cá)
- **Yêu cầu**: "làm Active (chuyển từ frame đầu cuối idle): Cá giãy nhảy lên như hình (ctrl tổng cá bay lên, cong người như giãy, cừu cũng hớn hở overlapped (như dáng cưỡi bò tót nhảy)" + ảnh ref.
- **v1** (6,3 phút gen): key mốc + sóng giãy nhiều nhịp + physics.
  - Ngay trong lượt: khăn / chuông lật 180° → cứng hơn lúc nhảy + chặn `tanh`.
  - Góp ý: "cho cá giãy quẫy đuôi mạnh 1 lần thôi, giảm độ giật quá của người, smooth lại mọi thứ".
- **v2**: một cú quẫy, ít đổi chiều, gia tốc giảm ~5 lần.
  - Góp ý: "translate bay lên và rotate của root cá, thân và đuôi vây cá chưa fit với nhau, đang bị cà giật … khi xuống sâu hơn idle … tóc chỉ scale, sừng giảm".
- **v3**:
  - góc ctrl suy từ đường bay;
  - đuôi = tín hiệu dọc thân;
  - rơi sâu 37 px;
  - physics ăn 40% chuyển động (tai quất như roi do cá xoay quanh đầu cá, đầu cừu ở xa ~600 px).

  Góp ý: "giảm rotate lúc giãy của spine 1 … chỉ để overlapped spine 2".
- **v4**: `spine1` bù 3/4 góc cá.
  - **Người dùng tự key** (14:36–14:41, ~20 thao tác): `fish3` thành sóng lớn −34 / +24 / −20°, `fish_tail` 4 nhịp; làm phẳng `spine1`.
  - Rồi góp ý: "dựa theo nhịp mới của cá, sửa nhịp rotate của cừu … chuẩn physics … khăn, tai".
- **v5**:
  - **Lần dựng đầu đè mất key tay** → lấy lại từ sao lưu, lưu `active_user_keys.json`;
  - cừu thành chuỗi physics (`spine1` tự giữ thăng bằng);
  - bỏ hệ số 40%, tai cứng hơn.

  **Người dùng tự key** `spine2` (F16), `head` (F36). Góp ý: "giữ nguyên các key của cá, sửa nhịp của cừu sao cho physics theo nhịp của cá".
- **v6**: `REST_FB` cho chỗ ngồi nghiêng theo nhịp quẫy `fish3`.
  - **Thay key tay `spine2` / `head` bằng physics** → người dùng key lại `head` (29 thao tác) và `arm_L1`.
- **Giao**:
  - key tay `fish3`, `fish_tail`, `spine2`, `head`, `arm_L1`;
  - physics của AI cho khăn, tai, chuông, vây, sừng;
  - mix 168F; xuất atlas scale 1.3.
- **Thời gian**: 6 lượt, 20,8 phút gen + 35,2 phút người dùng; ~95 thao tác sửa tay (~15 phút).
- **Cấu hình chốt**: `.claude/skills/skillactive/examples/ride_active_cfg.py`.
- **Lần sau**: hỏi người dùng key pose `thân vật cưỡi` / `đầu nhân vật` trước; không thay key tay bằng physics khi chưa hỏi.

## Nhân vật treo dưới ô, tay kia xách giỏ
- **Yêu cầu v2**: "active cần có hành động mạnh hơn để gây chú ý khi chuyển idle-active-idle, key đầu cuối của active là từ idle. Ô bay nhanh dứt khoát nhẹ lên trên rồi từ từ hạ xuống, lúc bay nhanh lên cừu cũng bị overlapped xoay người tiến về phía trước, tay cầm giỏ trái cây cũng giơ lên" (bản loop 60F cũ bị bỏ).
- **v3** — góp ý "đang giật cục quá mạnh … bay lên nhanh chứ không phải giật cục", ô xoay về bên phải → smootherstep, ô lên 55 px chếch phải, nghiêng 6°.
- **v4** — góp ý "trục xoay của ô xoay luôn chứ không hold … bay xoay lên nhanh nhưng mượt" → mốc nối spline C2 liên tục (không dừng ở mốc), ô lên ~70 px, nghiêng 7° rồi quay về ngay.
- **v5**:
  - chuỗi tay → thân → đầu / chân / đuôi cùng một nhịp (đốt sau trễ vài frame);
  - giỏ (`noRotationOrReflection`) key = góc thế giới tay;
  - bớt key 861 → 417.
- **Physics**:
  - `phys.py` cho ruy băng / khăn / tai: active tiếp trạng thái idle F0, hoà về idle F64–90;
  - nhắm mắt F20–49 (người dùng chỉnh 27 → 20, mở lại F50).
- **Người dùng tự key**: không (sửa qua lời).

## Nhân vật treo dưới chùm bóng bay (6 bóng)
- **Yêu cầu** : "Active: bay nhẹ lên lắc 1 lần như gió thổi" (idle: "lơ lửng nhẹ nhàng, các object overlapped nhẹ nhàng, nhịp có thể khác nhau nhẹ nhàng"; rig "lấy ctrl tổng từ bóng, dây, rồi kéo xương xuống người").
- v1 (bay 90 px, gió 7°, 2-3 nhịp lắc): "idle oki, active chưa ổn lắm" (mơ hồ) → tự soi: bay quá thấp (7% chiều cao) + bóng lắc 2-3 lần = rung.
- v2: bay 150 px có hạ lấy đà, một cú gió 9°, chuỗi bóng ít wind (0.3x lúc active) → "nhịp lắc cuối mạnh quá, thân dưới đứt rời thân trên".
- v3: bỏ nảy lại cuối, giảm lim; quần dính hông (`fade`), bỏ body2 khỏi chain → "ổn hơn, chuyển active -> idle hơi khựng".
- v4-v5: mục 4b (đường hạ giảm dần, BLEND rộng, giảm chấn chân tay, bỏ chain tay trái, `smooth_tail.py` σ 5.5) → "tách 2 anim, chỉ playblast active" → "Oki rồi".
- **Giao**: idle 90F loop + active 72F một lần, 45 xương, export JSON + atlas `.atlas.txt` + PNG 2 MB + `.spine`.
- **Thời gian**: 5 vòng góp ý của người dùng (qua lễ tân), ~10-15 phút mỗi vòng; dựng rig + idle + active đầu ~60 phút. Người dùng tự key: không.
- **Khác preset**: khác preset: bóng = chuỗi 3 xương, active 150 px, gió một thùy.
- **Lần sau**: đo tốc độ cuối active trước khi gửi (mục 4b); đo chiều cao bay theo % nhân vật; lọc `animations` chỉ idle + active khi xuất.

## Người đứng nửa thân — cử chỉ tay lắc ống nghiệm
- Không phải nhảy / cưỡi: cử chỉ tay. Script riêng: idle nền giãn đúng 1 vòng + lớp hành động 0 ở 2 đầu (WIN 8F, Hermite dốc 0 hai đầu, không ngoại suy); tay theo mốc GÓC (IK theo điểm cổ tay bắt bắp tay sau áo xoay 54°).
- Góp ý: "nhịp lắc bắt đầu nửa đường đưa lên, lắc dần" · "con ngươi nhìn theo ống" · "ngả đầu + ngực ngước nhìn" · "đập vào mặt F56" = cả người lao từ ngả sau ra trước (mắt dời 100 px / 16F) cùng lúc ống lao vào -> ngả nhỏ, ngó chậm 38F, tư thế soi tìm bằng FK (khoảng cách ống - mắt đo bằng `pose`) · "mắt nhắm sớm hơn" (nhắm trước khi ống tới) · "chuyển hơi giật nhanh" -> 120F lên 168F.
- Người dùng tự key nhiều (F27 mắt, F46 tay cao 50°, soi F55-87, F68 cổ tay -25°): lọc đúng xương đổi, lần đầu uốn đường cong qua key (`active_user_keys.json`), khi đổi timing thì chuyển thành mốc tư thế.
- "Thêm anim physic của tóc và râu" → lò xo đuổi theo góc thế giới xương cha, nhân cửa sổ về 0 hai đầu. "Lông mày cần nhíu xuống thêm… không bị đè mesh vào nhau" → sửa weight da quanh mày, không giảm biên độ.
- **Giao**: idle 90F + active 168F; bản giao gọn dùng biến thể `active_wide` (không nheo mắt) đổi tên thành `active`.

## Bộ 6 anim chiến đấu: pháp sư tay không, áo choàng nhiều dải (toàn thân, chibi 3/4)
- **Yêu cầu**: Idle, Walk, Attack, Ultimate, Hit, Death theo một ref; hiệu ứng do bên khác ghép. 12 bản trong một ngày, ~4 giờ 25 phút từ order tới chốt đủ 6 (chốt từng anim, bản 9 tới 12).
- **Bản 5** (blocking, director duyệt): "tay ở xa đang to hơn tay ở gần cam", "khi diễn lộ ra nhiều lỗi layer với bộ phận. quần áo tóc cũng đang cứng quá". → Làm vải, tóc và soi cận từng vùng TRƯỚC khi gửi cả bộ, dù ở blocking.
- **Bản 8**: nhịp và ý đồ ổn, trả vì **tay**:
  - "Cả hai bàn tay các ngón đều quá cứng" → xương ngón.
  - "tay phải không nhất thiết phải chuyển sang bàn tay khác" (cả Attack, Ultimate, Death) → một dáng bàn tay suốt anim, diễn bằng ngón. Bỏ đổi ảnh tay phải thì chỗ đổi ảnh tay trái lộ ra: bỏ cả hai.
  - "Cánh tay phải cũng không cần phải duỗi thẳng ra sau quá nhiều" → lấy đà khuỷu gập, bàn tay cách vai ~80 % tầm với (bị trả ở ~96 %).
  - Ultimate nhiều pose quá → "đơn giản là đưa hai tay lên trời tụ năng lượng rồi sau đó vung cả hai tay xuống".
- **Bản 9–11, Ultimate**: "Tay phải đưa lên phía trước thay vì ra sau", rồi "phần vai này cũng cần nhấc lên một chút". Tay gần giơ lên thì khuỷu ở TRƯỚC thân, cổ tay ngang cổ áo, ngón ngang mắt, không che mắt; vai, giáp vai, cổ áo cùng nhấc 16–28 px, bàn tay giữ chỗ.
- **Lực** (director bắt, bản đầu hông xoay 0° nên bụng đứng thẳng, người gãy khúc): đổ người từ **hông** 14–17° (đòn đẩy) / 16–20° (đòn dập), hông tới 170 / 124 px và thấp 60 / 126 px. Vẽ đường gót sau – hông – ngực – tay cùng quỹ đạo từng frame của hai bàn tay để soi.
- **Số chốt**: Attack 48F, gom F3, vung F17, tung F21, giữ tới F31. Ultimate 102F, gom F8, bị đè lún F34, đẩy ngược tới F56, tung F60, nổ F80. Hit 24F giật xa nhất F3–5. Death 60F, phép tắt F26, chạm đất F45.
- **Người dùng tự key**: không; góp ý bằng hình vẽ lên ảnh, làm theo nét vẽ là duyệt ngay lượt sau.
- **Lần sau**: hỏi trước bằng ảnh tĩnh pose tụ lực và pose nằm cuối (hai chỗ bị vẽ lại); đặt cạnh hình người dùng vẽ rồi mới gửi.

---
Mẫu mục mới:
```
## <loại nhân vật + tình huống>   (không ghi tên nhân vật, dự án, đường dẫn)
- Yêu cầu: "<nguyên văn>" (+ ref)
- vN (phút gen): đã làm gì · góp ý "<nguyên văn>"
- Người dùng tự key: <xương, frame, số thao tác> (lý do suy ra)
- Giao: <anim, độ dài, xuất>
- Thời gian: N lượt, gen / người dùng
- Lần sau: <điều cần làm khác>
```
