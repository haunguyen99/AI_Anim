# Vật lý và ragdoll trên Pose Lab (2026-10-24 → 26)
Đọc khi: bật lớp Vật lý, làm Hit / Die, sửa engine vật lý. Thiết kế đầy đủ: `docs/poselab_physics_p1.md` … `docs/poselab_physics_p5_impact.md`. Số lò xo đã
duyệt cho tay và prop: `timing_spline.md#inertia-layer`, `#prop-overlap-weight`.

## springs
- Thẻ Vật lý: khớp / bản lề / prop / đu khuỷu, mức Nhẹ / Vừa / Nặng / Rất nặng (chu kỳ F, nảy = 1 − zeta, giới hạn), bộ boss chùy = "Mức của nhân vật"; frame
  ghim (dải vàng), ease cuối, bake. Bản Python cùng bước: `tools/legacy_3d/physics_sim.py` (lệch ≤ 0,02°).
- Va chạm phải là **ràng buộc không đàn hồi**, không phải đệm mềm: đệm theo độ sâu trên mesh hỗn loạn (1e-6 → 12°), treo prop ở frame nghỉ, đệm cứng thì rung.
  Đẩy prop ra quanh điểm cầm theo độ sâu (trung bình có trọng số mọi điểm bên trong, không lấy điểm gần nhất), khử tốc độ đi vào, 64 bước con cho prop.
- Cờ đồ thị tốc độ: "stop-go" chỉ tính khi KHÔNG đổi chiều; chỉ hiện cờ do vật lý thêm vào, không tính cú giật của chính key.
- **Chuyển overlap dựng tay sang lò xo (boss chùy Walk phys_v1, user: "áp dụng vật lý cho walk"):** không đưa key về pose tĩnh (vạt khố tĩnh: lò xo chỉ cho 7° so
  với 35° dựng tay, vì đùi mới là cái đẩy). Giữ chuyển động chính trong key nhưng dời SỚM đúng bằng độ trễ của lò xo (vạt khố +2F, mức "Vừa") → cùng nhịp, biên độ
  +13 %. Đo độ trễ bằng tương quan chéo trên trục xoay chính. Đầu là lò xo giữ hướng thế giới, chỉ dời 1F.

## body-collision
- Xuyên = điểm BỀ MẶT của đoạn khác nằm trong LÕI mỏng của đoạn này (capsule, bán kính bách phân vị 40 của chính đỉnh nó). Capsule béo hoặc capsule–capsule báo nhầm
  chạm thành xuyên. Giáp bọc kín đoạn → lấy bán kính của đoạn đối xứng khi dày hơn 30 %. Đỉnh bả vai thuộc thân. Độ sâu so với Idle; tay cầm prop không tính.
- Nhìn bằng mắt mọi cờ trước khi tin (camera nhắm trung điểm hai đoạn).
- Lò xo né thân bằng cùng ràng buộc, không bao giờ sâu hơn pose key; bỏ cặp không chạm bao để khỏi chậm 2–3 lần.

## balance
- "Trọng tâm trong bàn chân" một mình sẽ báo mọi bước đi. Chấm theo đoạn frame với capture point (CoM + v/√(g/h)) ra ngoài vùng đỡ, kết thúc bằng một lần chạm đất:
  đỡ được = ổn; không chạm đất > 3 frame = "lean" hoặc "momentum". Prop nặng tính là khối lượng (boss chùy 15 %) và là chỗ đỡ khi nằm đất. Ngưỡng đất 5 cm.
- boss chùy rất vững (hai chân cách 76 cm trước–sau): ngả thân 34° chỉ dời CoM ~8 cm. Mất thăng bằng thật cần hông lùi + ngả sau cùng lúc.

## falls
- Khối cứng đổ quanh mép bàn chân: θ'' = g·h/(h²+k²)·sin θ (boss chùy k = 0,3 m; đo thật cả chùy là 0,61 m). Thời gian chạm sàn phụ thuộc tốc độ nghiêng ban đầu: đứng yên
  28–43F, bị đánh 60–120°/s 13–20F, sụp thẳng xuống 9–12F. Chấm cú ngã theo độ nghiêng + tốc độ lúc đầu của chính clip.
- Trục = điểm đỡ của BÀN CHÂN xa nhất theo hướng ngã (chùy chống đất không phải trục). Ngã bắt đầu lúc CoM đi xuống không dừng; kết thúc khi một đoạn thân ≤ 2 cm
  cách sàn (không tính chân, prop).
- Lỗi thường gặp là ngã "nhẹ": tốc độ đều rồi ease-out trước va chạm. Ngã thật nhanh nhất ở sàn; báo khi tốc độ cuối < 60 % đỉnh hoặc chạm sàn lệch ≥ 2F so với vật lý.
- Sàn là vật cản cho mọi lò xo, nảy 15 %.

## impacts
- Xung lên cây capsule cứng: khớp lỏng hẳn thì đoạn bị đánh văng ~10 m/s mà hông đứng; trộn 60 % với lời giải khoá khớp (cùng động lượng).
- Mức độ = tốc độ CoM cả người (boss chùy ~1309 kg; một cú đấm thật ~20 N·s chỉ dời 0,015 m/s).
- Hông sau cú đẩy = con lắc ngược, không phải lò xo (lò xo nuốt cú đẩy 5 m/s mà không bước). Chỉ bước vì phần cú đánh THÊM vào so với capture point của key; chọn chân bằng
  dự đoán điểm rơi. Bước cần > 1,6 m = ngã.
- Kẹp TỐC ĐỘ đầu của khớp để đỉnh vung vừa giới hạn; kẹp góc thì đầu kẹt ở 30°.
- Key đã diễn sẵn cú giật thì đừng thêm lớp Tác động ở đó: lực tắt chậm, lệch 2–5 cm tới 17F sau, `pin` không chặn được (boss chùy Die).

## ragdoll-xpbd
- Mỗi ràng buộc MỘT PHÍA (sàn, va chạm, giới hạn khớp) cần bước vận tốc riêng: tốc độ tách sau không được vượt trước. Thiếu nó người nằm sàn tự bơm lên 1,45 m.
- Năng lượng TĂNG khi thêm bước con = có thứ bơm vào mỗi bước. Rơi tự do không va chạm để cô lập khớp / giới hạn.
- Giới hạn gập / xoắn suy biến gần 180° so với rest: unwrap theo thời gian, đặt lại tâm cho khớp bắt đầu xa rest.
- Không hàn prop 170 kg vào bàn tay 19 kg: gộp vào khối bàn tay, tách khi thả, giữ tốc độ.
- Người lỏng rung ở giới hạn khớp vài giây: giảm chấn khớp ở giới hạn, ma sát lăn trên sàn, ngủ khi < 2,5 cm/F trong 6F. boss chùy lắng 0,6–1,2 s sau khi chạm.
- Ma sát sàn tính trên xung (μ·lực pháp tuyến·h); bản cũ yếu 3–5 lần, người trượt mãi.
- Bản Python chép đúng công thức three.js thì khớp 0,00000 cm; đổi 20 → 19 bước con lệch 43 cm.

## active-ragdoll
- Vùng đỡ = mọi điểm đế trong 2 cm sát sàn (chỉ lấy điểm vừa bị đẩy thì bàn chân thành một chấm).
- Giữ hông về key chỉ khi capture point còn trong chân (+8 cm); ra ngoài thì không giữ, đó chính là cú ngã. boss chùy chịu 0,3 m/s mọi phía, 1 m/s ngang; 1 m/s lùi cần bước.
- Phản xạ lấy từ key: tay ở ≥ 60 % lực bám key trong 5° khi thân ngã.

## ragdoll-goal
Cú ngã kết thúc đúng pose user đặt: Ragdoll "Về đích" (`docs/poselab_physics_p5_impact.md` mục 17). Mặc định **chỉ dáng**: hông nằm chỗ cú đánh đưa tới, không bớt lực để về đúng
chỗ key cuối (người dùng duyệt 2026-10-26).
- Chỗ nằm: dò cú đẩy ban đầu theo phần lệch đo được; dò từng bước nhỏ dễ kẹt ở cú ngã sấp.
- Dáng tay chân: cơ kéo về pose cuối sau khi chạm sàn, mục tiêu đi dần ≤ 4°/F (đổi ngay thì bàn chân bị quất).
- Phần dư trộn ở 10 frame cuối, nâng khỏi sàn; prop là xương riêng, nâng riêng.

## ragdoll-in-clip
boss chùy Die (quy trình C + ragdoll, 2026-10-25/26):
- Đo vật lý trước khi thiết kế nhịp: lưng chạm đất 10–14F sau đòn, nằm yên 40–67F. Đổ thuần vật lý quá nhanh để kể chuyện → chèn pha "gượng và khuỵu" key tay trước ragdoll.
- **Ragdoll chạy ở spline**, không chạy trên key bậc thang (frame trước giữ pose cũ → vận tốc đầu khổng lồ).
- Frame chạm sàn đo theo NGỰC; khiên và chùy chạm trước lưng 2–6F.
- Chân đổ muộn quá clip: một cú đẩy nhẹ vào gối (light ×0,15 ở F42) cho nằm yên ở F63; đẩy F44–46 thì vẫn lắc ở F72.
- Đầu ngửa của pose đã duyệt không chép được sang lần ragdoll khác (thân nằm nghiêng khác): tìm lại góc cổ / đầu trong giới hạn khớp.
- Sửa xuyên thân sau ragdoll: xoay hông 4→8→14° rồi GIỮ tới hết, không trả về 0 (nằm yên mà chân nhúc nhích thì thấy ngay).
- Lớp chỉnh tính theo frame bằng smoothstep, không chỉnh từng key riêng (các frame giữa lại xuyên). Né chùy khỏi vai: quy hoạch động trên từng frame, phạt độ xuyên + đổi góc.
- Quay đầu về pose cuối: 18°/F trông giật, kéo từ 6 ra 12 frame còn 13°/F.
- Hơi thở cuối: gập Spine1 / Chest 3–4°, ngực nhấc 3 cm, hai tay giữ góc thế giới.
- Nối vào ragdoll: lớp mềm tay / chùy tắt dần bằng smoothstep F17–22. Khoá chân: frame spline đã bắt đầu nhấc chân chỉ khoá một nửa.
- Khớp "ngoài khoảng key" lúc sập (khuỷu duỗi 170°) là vật lý thật, không phải lỗi.
