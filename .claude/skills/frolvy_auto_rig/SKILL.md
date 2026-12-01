---
name: frolvy_auto_rig
description: Cả quy trình rig một nhân vật game mới trong Frolvy từ model trần tới rig chạy được, theo đúng cách đã làm với Hero RPG2 (2026-11-04) - đo model theo từng mảnh rời, đặt joint fit từ số đo, giữ joint người dùng sửa rồi đặt lại joint con, thêm chuỗi joint cho váy / vạt áo / khăn / áo choàng, Build Rig kiểu game, dọn bản nhân đối xứng, vẽ control ôm sát mesh (snug), kiểm rig. Dùng khi người dùng nói "rig con <nhân vật>", "làm rig nhân vật mới", "rig từ đầu", "đặt lại joint các xương còn lại", "thêm joint váy / khăn", "build rig" cho một nhân vật mới trong Frolvy. Luật chi tiết (skin, switch, picker, bẫy Frolvy) ở skill frolvy_rig.
---

# Rig nhân vật mới trong Frolvy (quy trình Hero)

Trả lời bằng tiếng Việt. Frolvy điều khiển qua MCP `frolvy` (`execute_code`, `find_api`, `list_instances`). **Đọc skill `frolvy_rig` trước**: luật rig game đã chốt (chỉ joint base, Root_M = hông, skin chỉ DEF, control ôm sát), skin, switch, picker và bẫy Frolvy. Skill này là trình tự và công cụ cho một nhân vật mới.

```python
import sys; sys.path.insert(0, r"D:\Project\AI_Anim\.claude\skills\frolvy_auto_rig\scripts")
import importlib, auto_rig as A; importlib.reload(A)      # nạp luôn frolvy_rig_tools (A.R) và fit_controls (A.FC)
```

Mỗi bước dừng ở **cổng duyệt**: báo số đo bằng chữ, người dùng xem trực tiếp trong Frolvy, không chụp màn hình trừ khi được yêu cầu. Người dùng sửa joint thì ý họ thắng, kể cả khi lệch số đo. Khi đó nói một dòng nếu thấy rủi ro (Hero: Neck/Head hạ dưới vai), không tự đổi lại.

## 0. Tìm nhân vật
- `work/<dự án>/` (vd `work/rpg2_hero/gdd/anim_list.md`) cho biết model, file rig, phạm vi; file gốc thường ở `C:\Project\<game>\<nhân vật>\` (FBX, texture, `Rig\*.fv`).
- `list_instances`: Frolvy nào đang mở file nào. Scene đang có thay đổi chưa lưu thì hỏi trước khi mở file khác.

## 1. Đo model
- `A.survey(api)`: mỗi mesh có kích thước, đơn vị, đối xứng, **từng shell** (mảnh rời) kèm bounds, và số cạnh hở. Đặt tên vai trò cho từng shell. Hero: 0 thân + đầu + bắp tay, 1/2 bàn tay, 3 quần, 4/5 giày, 6 khăn thắt lưng, 7 váy, 8 thắt lưng, 9/10 + 14/15 giáp cẳng tay, 11/13 đệm vai, 16 vạt trước, các mảnh nhỏ là dây/khoá; mũ trùm và 2 khăn là mesh riêng.
- `A.cut(api, "body", [shell…], trục, [giá trị…], side="R")` cắt **đúng các mảnh cần**. Cắt cả model sẽ lẫn váy vào chân, giáp vào tay.
  - chân: cắt quần và giày theo y;
  - tay: cắt thân, giáp, bàn tay theo x;
  - cổ / đầu: cắt thân theo y, lấy chỗ hẹp nhất;
  - bàn chân: cắt giày theo z;
  - ngón: quét ngang bàn tay theo z. Liền một khối thì là **găng** → một chuỗi ngón + ngón cái.
- Báo mốc: cao, đơn vị (mét, Y lên, mặt +Z, phải −X), tay cầm gì (Hero: song đao, mỗi tay một), mảnh nào gắn vào joint nào, mảnh vải nào cần chuỗi joint riêng (GDD hay ghi "chuyển động phụ").

## 1b. Kiểm lưới và Retopology (trước khi đặt joint; cổng duyệt)
Mesh phải hợp rig và animation trước khi đặt joint. Luật chi tiết: `docs/retopology_cho_rig.md`.
1. **Kiểm:** toàn quad hay tam giác tự động (model AI như Tripo hay ra 100k–300k tam giác lộn xộn); edge loop quanh vai, khuỷu, gối, hông, cổ, cổ tay, ngón, mặt (miệng, mắt); pole và tam giác ở vùng gập; pose mesh (T/A) và khớp hơi gập; mảnh chéo / lồng nhau; số tam giác so với mức game mobile (~1.500–15.000 tùy vai trò). Báo bằng chữ: **đạt / chưa đạt, chỗ nào**.
2. **Chưa đạt → Retopology:** người order có bản retopo thì xin trước. Không có thì dựng lưới mới (tự động rồi sửa tay vùng khớp, mặt); **giảm mesh (decimate) không phải retopo**, chỉ giảm số tam giác, không sửa được edge flow nên chỉ dùng tạm.
3. **Bake texture sang UV của mesh mới:** mesh mới có UV riêng (không chồng), rồi bake albedo (và normal nếu có) từ mesh gốc + texture gốc sang UV mới. Bake xong so với bản gốc ở vài góc nhìn (mặt, tay, lưng); báo vùng bị mờ, lệch đường may, lòi màu.
4. Báo người order và Hậu (số tam giác trước / sau, chỗ yếu), được duyệt mới sang bước 2. Mesh đạt ngay thì ghi một dòng "đã kiểm, đạt" rồi đi tiếp.
**Công cụ (Hậu 2026-11-18: thêm Blender vào quy trình):** Blender (miễn phí, chạy nền bằng dòng lệnh) **chỉ dùng cho bước 1b**: retopo (Quadriflow / Remesh, sửa tay vùng khớp) và bake texture sang UV mới. Rig, skin, anim vẫn làm trong Frolvy / Studio, không dùng Blender cho các việc đó. Nhẹ hơn thì Instant Meshes (dựng quad) + MeshLab (bake). Chưa cài thì xin Hậu cho phép cài; không bỏ qua bước. **Một lệnh: `python3 -I tools/retopo/ai_retopo.py run <mesh> --role hero [--tex ảnh]`** (hoặc Plugins → AI Retopo trong Frolvy), xem MAP.md.

## 2. Đặt joint fit
- Chép `references/make_fit_template.py` (bảng Hero) vào `work/<dự án>/rig/make_fit.py`, thay **mọi số** bằng số đo mới, rồi chạy ngoài Frolvy:
  `.venv/Scripts/python.exe -I work/<dự án>/rig/make_fit.py "%USERPROFILE%/Documents/Frolvy/fit_skeletons/<Tên>.fvfit"`
- Rồi `api.load_fit_skeleton(path)`. Lệnh này bị từ chối khi scene đã có fit; khi đó sửa bằng `api.move`, không nạp lại.
- Luật bảng: chỉ joint giữa + phải; Root = hông (nhãn `root`), Spine1, Chest, Neck, Head (ngang cằm), HeadEnd; Scapula → Shoulder → Elbow → Wrist; ngón theo số đo (găng = `MiddleFinger1–4`); ngón cái 4 joint; Hip → Knee → Ankle → Toes → ToesEnd + Heel, FootSideInner/Outer.
- Đạo cụ:
  - Mỗi tay một đạo cụ (song đao): `Weapon` + `WeaponEnd` ở lòng bàn tay, nhãn `prop`, giữ cả hai bên.
  - Đạo cụ một tay, hoặc khăn chỉ ở một bên: đặt bên phải, xoá bản trái ở bước 5.
- Báo bảng vị trí chính, chờ duyệt.

## 3. Người dùng sửa joint → đặt lại phần còn lại
Câu thường gặp: "mình đặt lại joint thân, đặt lại các joint còn lại", "đặt lại joint từ joint chest".
- `A.fit_diff(api, path)` in joint **đã đổi** (offset cục bộ khác file đã lưu) và joint chỉ bị kéo theo.
- `A.restore_children(api, path)`: giữ nguyên joint người dùng đổi, đưa **con trực tiếp** của chúng về vị trí thế giới cũ. Joint sâu hơn tự về theo, rồi lưu fit.
- Hero, ví dụ đã gặp:
  - Hạ Root/Spine1/Chest/Neck/Head khoảng 4–13 cm → đưa lại Hip, Scapula, ScarfA1, ScarfB1, HeadEnd.
  - Dời Chest ra trước 2,9 cm → đưa lại Neck, Scapula, ScarfA1.
- Joint con bị người dùng chỉnh vài mm (ngón tay) thì cũng tính là sửa: giữ nguyên, ghi một dòng.

## 4. Chuỗi joint cho vải (váy, vạt áo, khăn, áo choàng)
- `A.panels(api, "body", shell, [y…])`: nhìn từ trên, góc 0 = trước, ±180 = sau, âm = phải. Lệnh in các khoảng có vải và các khe xẻ.
  - Hero, shell 7: vạt sau ±155..180, hai vạt hông −150..−30 / 30..150, xẻ trước và sau. Vạt trước là shell 16 riêng.
- `A.panel_line(api, "body", shell, góc_đầu, góc_cuối, [y…])` lấy đường tâm từng vạt và mép thấp nhất. Khăn là mesh riêng thì dùng `A.cut(api, "scarf_1", [0], 1, ys)`.
- Mỗi vạt có 3 joint + 1 joint cuối:
  - joint đầu ở **mép trên vạt** (cạp váy), không ở Root, để vạt gập từ cạp;
  - joint cuối ở mép dưới;
  - váy: cha là Root;
  - khăn cổ / áo choàng vai: cha là Chest;
  - khăn đeo thắt lưng: cha là Root.
- Nhãn `prop`, joint cuối `""`. Vạt giữa (trước/sau) để side `centre`; vạt hông đặt bên phải, Build nhân sang trái (giữ cả hai).
- `A.add_chains(api, rows, path)`: tạo, gắn cha, đặt vị trí, kiểm cha, lưu fit.
  - **`api.parent(n)` một đối số là GỠ cha**: hỏi cha bằng `api.joint_info()`.
- Dải vải ngắn (Hero: khăn thắt lưng shell 6, tới y 0,73) không cần chuỗi; skin theo Root/Hip. Hỏi nếu người dùng muốn nó đung đưa.

## 5. Build Rig
- `A.build(api, one_side=("ScarfA","ScarfB"), save_to=<file .fv đang mở>)` làm trọn:
  1. `zero_controls`;
  2. tắt helper / bendy, `build_rig`;
  3. `after_rebuild`: xoá bản nhân của chuỗi một bên (truyền **tiền tố**: control các đốt sau không nằm trong `_grp` đốt đầu), translate cho FK, DEF đúng fit, pivot, ngón cái vào lòng bàn tay, switch, nhãn;
  4. `snug` vẽ control ôm sát mesh; `fit` cũ chỉ lo switch / pole;
  5. kiểm và lưu.
- Kết quả phải là:
  - không twist / helper;
  - không còn bản `_L` của chuỗi một bên;
  - switch dưới `CTL_Wrist_*_follow` / `CTL_Ankle_*_follow` / `CTL_Chest_M_follow` (đi theo ở cả IK và FK);
  - switch hai bên **cùng cỡ, đối xứng** (`R.match_switches` trong `build`; Hero: switch tay phải ra 2 cm trong bàn tay, tay trái 5,6 cm trên cổ tay → người dùng phải nhắc hai lần);
  - `DEF vs fit` ở FK rỗng (IK có thể lệch vài mm ở gối);
  - `check_rig` rỗng;
  - `rig moves: True`.
- Hero: 84 DEF. Offset group có xoay ở `SkirtSide1`, `MiddleFinger1`, `Heel` là do hướng joint, không phải pose bị nướng (build mới).
- **Control trục giữa cùng cỡ, ở giữa, trừ Root** (người dùng 2026-11-04: "shape controls ở thân cho cùng kích cỡ và ở giữa", rồi "cho nằm giữa và cùng kích cỡ trừ root"): mọi control giữa — RootX (Hip), Spine1, Chest, IKMid, IKChest, Neck, Head, HipSwinger, **cả Main** — **một bán kính chung** = mặt cắt lớn nhất ở các độ cao đó + ~1,2% chiều cao. Main ở sàn quyết định cỡ (hai bàn chân: Hero 0,335 → chung 0,36, rộng 0,72; thân chỉ cần 0,31). Tâm x = 0 tại khớp (Neck / Head giữ độ cao vòng hiện có), nằm phẳng; hộp IK vuông nửa cạnh = bán kính; HipSwinger giữ hình riêng, dời về giữa, rộng bằng các vòng. **Root_M không đổi** (to hơn, 1,23 m). Đặt `snug = 1`, `fitScale = 6`. Kiểm tâm bằng **tâm khung bao**, không lấy trung bình CV (điểm đóng vòng bị đếm hai lần, lệch 3 cm).
- Báo số control đã vẽ, cỡ các vòng chính, chỗ còn bị váy che (Hero: vòng hông/gối nằm trong váy một phần). Người dùng vẫn chỉnh tay được; chạy lại `snug()` không ghi đè (chỉ `force=True` hoặc menu *Snug Controls to Mesh* mới vẽ lại).

## 6. Skin theo luật (nhân vật nhiều mảnh rời)
Hero (2026-11-04) gần như mỗi bộ phận là một shell: bind rồi **ghi lại weight mọi đỉnh theo luật từng mảnh**, thay vì dọn kết quả bind. Mẫu: `work/rpg2_hero/rig/skin_hero.py` (`S.run(api, A)`); hàm trong `auto_rig.py`: `ramp`, `chain_w` (vải: hoà tuyến tính giữa hai joint của xương gần nhất, trên joint đầu hoà vào cha), `bone_w` (tay, ngón: chủ = joint của xương gần nhất, 50% ở khớp), `write_skin` (tối đa 4, bỏ < 1%, chuẩn hoá), `save_weights` / `load_weights` (JSON, lưu trước mỗi lần sửa lớn).
1. `R.zero_controls`, `api.select([mesh]); api.bind_skin(R.influences(api))` cho từng mesh.
2. Viết bảng luật theo shell (từ `A.survey`):
   - mảnh cứng 100%: giáp cẳng tay → Elbow, đệm vai/dây bắp tay → Shoulder, băng tay → Wrist, khoá thắt lưng → Root;
   - thân: Root → Spine1 → Chest theo chiều cao;
   - tay: Shoulder hoà từ thân theo |x|, Scapula ít ở vai trên;
   - quần: Root → Hip → Knee; giày: Knee → Ankle → Toes;
   - váy theo góc (vạt sau / vạt hông, hoà ở mép) + `chain_w`;
   - mũ: Head, mép phủ vai → Chest;
   - khăn: `chain_w`.
3. Thử từng khớp ở FK bằng `R.edge_stretch` (đọc cả độ dài cạnh; cạnh < 1–2 cm cho tỉ lệ ảo). Lỗi Hero đã sửa:
   - vùng hoà hông/gối hẹp → giãn ×3,3 / ×2,6: nới Root→Hip 0,66–0,88, Hip→Knee 0,35–0,53;
   - **đường may giữa đáy quần (x = 0) bị tính hết về chân trái**: chia đôi Hip_L/Hip_R, đáy quần Root 70% (×3,8 → ×2,6);
   - cổ: đỉnh ở trục cổ chia **theo bán kính tới trục cổ**: cột cổ (r ≤ 11,5 cm) Chest → Neck → Head theo chiều cao, cằm/mặt Head, cổ áo (r ≥ 13 cm) 100% Chest (co ×0,14 → ×0,47);
   - **mesh nằm trên xương Scapula đi theo Scapula 100%** (người dùng nhắc lần 2: "hãy cho mesh nằm trên phần scapula đi theo scapula luôn"): lõi |x| 0,11 → khớp vai, y 1,22–1,37 = 100% Scapula (Shoulder lấy phần tay trước), dải chuyển ngắn: cột sống |x| 0,06–0,11, nách y 1,12–1,22, đầu 1,37–1,40; mép mũ trùm phủ vai và đầu khăn vắt vai cũng theo Scapula. Lõi dời 3,3–4,9 cm khi xoay 20° (trước 1,2), vùng khác 0, cổ áo / cổ / đầu không ăn Scapula. Nách co ×0,14 khi xoay Scapula xuống 20° là bình thường.
   - **đai cứng khi xoay Spine1** (người dùng: "skin phần đai khi xoay spine1 cứng quá"): khớp Spine1 nằm giữa đai; luật Bastion (đai Root + 15% Spine1) làm đai dời 3 mm khi thân trên dời 9 cm. Sửa: đai Root → Spine1 theo chiều cao 15% → 75% (mép dưới → mép trên), khoá trên đai cứng theo weight đai tại tâm khoá, thân nối từ mép dưới đai (Root→Spine1 0,93–1,06). Đai dời 4,1 cm, giãn ×1,57 → ×1,36. Luật Bastion chỉ đúng khi Spine1 nằm **trên** đai.
   - **Khuỷu hở khi gập** (người dùng: "xoay khuỷu tay bị hở mesh", gập 57°): bắp tay (mảnh thân) lồng vào **ống giáp cẳng tay hở** (mảnh rời, cứng 100% Elbow) từ |x| 0,515; đầu bắp tay chỉ có Elbow 35–50% nên trượt ra khỏi ống 4,1 cm. Sửa: **chỉ phần đầu nằm trong ống = 100% joint của ống**, trước miệng ống giữ như cũ (Elbow ≤ 50% trong một vòng đỉnh, 0,49–0,515). Lần đầu mình kéo dải chuyển dài 0,38–0,515 → cả bắp tay theo Elbow, người dùng: "chỉ gắn cứng phần mesh ở đầu thôi, giờ xoay lại bị móp tay". **Đo độ móp chỉ trên phần nhìn thấy** (cạnh ngoài miệng ống): dải dài 71 cạnh xấu, chỉ-đầu 12, trước khi sửa 9; đếm cả cạnh trong ống thì ra ngược lại (37 vs 43) — số đo sai chỗ. Làm mịn không đụng phần đầu. Luật chung: **mảnh rời lồng vào nhau** (tay áo trong găng, ống quần trong giày): chỉ đoạn nằm trong theo 100% joint của mảnh ngoài.
   - **Làm mịn khớp** (người dùng: "skin tay chân ổn, smooth 1 chút ở các khớp"): `A.smooth_pairs` — chỉ san phần chia giữa **hai joint của khớp** với đỉnh kề cùng mảnh, tổng của cặp và joint khác giữ nguyên; bỏ qua mảnh cứng, đường may đáy quần, và vùng cố ý giữ hẹp (mỗi cặp có hàm bỏ qua riêng: sau gối, đáy quần). Lần 1 (3 lượt, 0,5, không bỏ qua) làm sau gối co lại ×0,45 → ×0,29 → hạ 2 lượt × 0,35 + bỏ qua. Đo bằng **số cạnh co < 0,6 / giãn > 1,6** (cạnh > 1,2 cm) trên 11 động tác, không nhìn một cạnh tệ nhất: 52 → 43.
   - **Chân phải chia theo xương như tay, không theo dải chiều cao** (người dùng: "sao skin tay không bị móp khi xoay, phần chân lại bị móp? nhiều vertex ở chân bị ảnh hưởng sai joint"). Tay đúng vì luật bám vị trí khớp (|x| vai 0,24, khuỷu 0,53) và cẳng tay là giáp cứng. Chân dùng dải chiều cao tự đặt, không bám khớp: ống giày (cẳng chân) theo Ankle dù cổ chân ở y 0,10, đùi ngoài trên y 0,77 theo Root dù khớp hông ở 0,80 → 74/545 đỉnh sai joint. Sửa: `bone_w` cho quần + giày (chủ = joint của xương gần nhất, 50% ở khớp, blend 0,15), Root chỉ cho chậu **trên** khớp hông (dải hy−0,10 → hy+0,12, bớt 70% ở hông ngoài), đường may giữa (x = 0) chia đôi Hip_L/Hip_R ở mọi độ cao, đo chỗ quần tách hai ống (Hero y 0,71) — đùi trong dưới đó chỉ theo Hip. Còn 10 đỉnh "sai" là chậu trên khớp hông (đúng). Kiểm bằng cách đếm đỉnh có joint chính khác xương gần nhất. **Vị trí khớp để chia weight phải lấy ở tư thế gốc** (`api.rest_matrix`), không lấy pose hiện tại: `A._jp` đã sửa.
   - Bẹn trước khi nhấc đùi rất cao vẫn gập (×0,24) vì lưới quần chỉ có 2 hàng đỉnh cách 9 cm qua nếp bẹn; dải "rộng" trước đó giảm gập bằng cách cho đùi ăn Root (sai joint) nên đã bỏ.
   - **chân móp khi kéo IK chân** (người dùng: "phần chân bị móp khi di chuyển IKAnkle_L"; pose: IK lên 17 cm, ra trước 28 cm): đo bằng `R.pose_stretch` theo đúng pose người dùng (rest = đưa 2 control đó về 0). Hai chỗ: sau gối co ×0,38 (vùng chuyển Hip→Knee rộng 0,35–0,53 làm lõm nếp gối) và nếp bẹn trước ×0,36. Sửa: **trước / sau khác nhau** — sau gối chuyển gọn quanh khớp (0,41–0,48), trước gối giữ rộng; bẹn trước Root→Hip rộng hơn (0,55–0,95, thử 5 dải chọn dải ít co nhất), sau giữ 0,66–0,88. Kết quả: sau gối ×0,74 (gập FK 90° trước ×0,09), bẹn ×0,54. Gập gối ngược chiều (hyperextend) bỏ qua. Lưới quần thưa (cạnh 9 cm) nên không thể hết hẳn.
   - **Thử biến dạng phải bọc trong `A.keep_pose(api, fn)`**: `R.fk_rest` đưa control về 0 nên làm mất pose người dùng đang thử (Hero: 2 lần). Khi trả công tắc: **tắt autoSnap → trả fkIk → trả control → bật autoSnap**; trả autoSnap trước fkIk làm Frolvy snap control IK theo FK, mất pose IK (Hero: tay IK trái về 0). Đã sửa thứ tự trong `deform_test`, `check_rig_moves`, `keep_pose`.
   - Người dùng có thể "Save As" sang file khác giữa chừng (Hero: `skele.fv` → `skin.fv`): `save_scene` sẽ trả `False` khi ghi vào file cũ. Lưu vào đường dẫn `list_instances` báo.
   - **bả vai đi theo Scapula quá yếu** (người dùng 2026-11-04: "rotating the Scapula CTRL, the surrounding shoulder blade mesh should follow the movement more strongly"): Scapula chỉ có ở |x| > 0,17, tối đa 35% → 20/79 đỉnh, trung bình 4%. Sửa: Scapula tới 75% trên bả vai và đỉnh vai (|x| 0,07 → 0,17, y 1,12 → 1,24, tắt dần ở 1,37–1,40, mặt ngực trước bớt 45%), áp cho thân, giáp ngực và mép mũ trùm phủ vai (60% phần Chest ở |x| > 0,1); Shoulder vẫn lấy phần tay trước. Kết quả 53/79 đỉnh, TB 21%, vùng bả vai dời ×1,8, giãn ≤ ×1,3, vùng khác 0.
   - **ngón cái liền găng**: chỉ đỉnh ngón cái thật (đo vùng) theo xương ngón cái, không theo "xương gần nhất" (×4,8 → ×3,4, phần còn lại là chỗ ngón cái dính mặt găng).
4. `R.skin_report` cho mọi mesh: không cross-side, không non-DEF, ≤ 4 joint.

## 7. Picker đơn giản
Hero (2026-11-04, "tạo picker dễ nhìn dễ sử dụng"): một trang `Hero_Simple`, 57 nút, khung 420×640, xuất `C:\Project\RPG_2\Hero\Rig\Hero_Simple.fvpicker`.
- Nhìn chính diện: bên phải nhân vật nằm **bên trái** trang. Định nghĩa bên phải rồi lật x = W − x − w cho bên trái.
- Màu: phải đỏ, trái xanh dương, giữa vàng, vải / đạo cụ xanh lá, IK/FK tím, All xám. FK chữ nhật, IK tròn.
- Thân: chỉ FK (Head, Neck, Chest, Spine, Hip = RootX, Root; Main dưới đáy). Nút thân **nhỏ (64×20), cùng cỡ, xếp dọc ở giữa hai tay** (x 178–242, nằm gọn giữa hai nút Clav; Chest ngang tầm vai), Root rộng hơn chút (84×20) để phân biệt. Người dùng 2026-11-04: "kích cỡ control thân ở picker vẫn chưa thay đổi" (đổi cỡ control 3D thì đổi luôn nút picker), rồi "cho nhỏ lại và nằm ở giữa 2 tay".
- Tay: Clav, Sh, El, Wr + IK tròn to + Pole + IK/FK + Blade.
- Chân: ưu tiên IK (IK Foot tròn to, Knee = pole tròn, Toes); FK Hip/Knee/Ankle nhỏ màu nhạt ở cột ngoài; IK/FK cạnh bàn chân.
- Vải: vạt hông 3 nút cạnh hông, vạt trước + vạt sau 3 nút mỗi chuỗi ở cột giữa giữa hai chân, khăn (một bên) ở góc trên.
- Không nút ngón (curl/handPose trên switch), không IK thân, HipSwinger, công tắc thân.
- Kiểm: `select_picker_button` từng nút = đúng `picker_button_nodes`, không nút nào đè nhau, liệt kê control không có nút; nút All chứa mọi control.
- Mở bảng bằng `show_panel("Tool Picker")`.

## 8. Tiếp theo
Sửa skin theo vùng thêm, picker: theo skill `frolvy_rig` mục 4–5. Mảnh cứng gán 100%:
- mũ trùm → Head;
- giáp cẳng tay → Elbow;
- đệm vai → Shoulder (hoặc Scapula);
- vạt váy → chuỗi Skirt;
- khăn → chuỗi Scarf.

## Hero Axe (Mob Era, 2026-11-12): bài học
- Máy repo ở `G:\Claude2Danim\AI_Anim` (không phải D:): `auto_rig.py` nạp R / FC theo đường dẫn D:, nên chèn `frolvy_rig/scripts` + `tools/frolvy_plugins/fit_controls` của repo vào `sys.path` TRƯỚC khi import.
- Nhân vật đã có khung xương đo sẵn (Studio Rig `work/rig_lab/ref_<nv>_*/ref_skeleton.json`, cm, tên AdvancedSkeleton): lấy lại vị trí đó cho fit, đo lại bằng `A.cut` (chỉ sửa cán rìu, đầu ngón). Script: `work/mob_era/hero_axe_rig/make_fit.py`, `skin_axe.py`, `make_picker.py`.
- **Vải hai bên không đối xứng, không muốn Build nhân đôi** (người dùng: "cần cả bên trái nữa và hãy tắt mirror của xương vải"): mỗi dải một chuỗi riêng (`FurR1..`, `FurL1..`), side `centre` → ra `DEF_FurR1_M`, Build không nhân. Đường tâm dải: chiếu đỉnh của shell lên trục chính (SVD), lấy tâm từng lát; joint đầu ở nút thắt.
- **`build(one_side=())` từng xoá TOÀN BỘ control bên trái**: tiền tố rỗng thành mẫu khớp mọi `_L`. Đã chặn trong `delete_one_side_props`. Hoàn tác không lấy lại được → `api.rebuild_rig()` (chưa skin) dựng lại đủ.
- Ngón cái (găng): Rig Builder mới tự lái trục Z, `thumb_into_palm` không tạo `fng_cy` nữa; `fix_thumb_curl` tìm node bằng `api.graph_nodes()` (math node không có trong `api.ls()`). Hero Axe: phải lật dấu `fng_c_DEF_ThumbFinger*` cả hai bên (đầu ngón cái 13,7 → 11,3 cm tới ngón giữa khi nắm).
- Skin chibi đầu to: **trên cổ (y > chỗ hẹp nhất) mọi đỉnh là đầu**, kể cả vành mũ rộng hơn vai (|x| 0,47); lọc theo |x| đã cho vành mũ ăn Shoulder (×4,4). Tay chỉ ở độ cao tay **gần thân** (bụng tròn |x| 0,28 ở y 0,8 từng ăn Shoulder), xa thân thì không giới hạn (ngón cái thõng xuống y 1,04).
- **Control to quá sau `snug`** (người dùng: "sửa lại scale ctrl đi, đang bị to quá"): vòng ôm cả rìu / đệm vai (cổ tay 1,46 m, vai 1,12 m, mũi chân 1,19 m, Root 1,85 m). `work/mob_era/hero_axe_rig/ctl_sizes.py`: bảng cỡ đích (m) theo mặt cắt thân, thu mỗi control quanh tâm hình của nó (IK tay quanh tâm bàn tay), rồi `tidy`: vòng giữa về x = 0, bên trái = soi gương bên phải. Sau `snug` luôn đọc cỡ từng control, đạo cụ to (rìu) làm hỏng phép cắt.
- **Global** (người dùng 2026-11-12: "vẫn thêm được global bằng add attribute mà?", rồi "hãy thêm lại ... để học đi, và build lại"): Global là tính năng có sẵn của Rig Builder, bật bằng **thuộc tính `global` (int 0–10, không keyable) trên JOINT FIT** gốc chi: `A.set_global(api, ("Shoulder",), 10)` rồi Build / Rebuild. Rig Builder dựng: `Global` 0–10 trên `CTL_Shoulder_*` (mặc định = giá trị cờ), group `CTL_Shoulder_*_global` dưới `_grp`, orient constraint `global_CTL_Shoulder_*` (đích `_grp` / `MotionSystem`, trọng số do node `global_*_world` / `_local` lái), IK Orient `orientGlobal_CTL_Shoulder_*` trên DEF (trọng số = 1 − fkIk nên IK tay không bị ảnh hưởng). Rebuild giữ và dựng lại theo cờ. Chỉ gốc chi (Shoulder, Hip đều được); **Chest (khối Spine) không có**, giá trị 0 = không dựng. Đầu thì đã có `space` (Neck/Chest/Root/World): đặt mặc định World. Đo Hero Axe: Global 10 → xoay ngực 36°, vai 0°; Global 0 → 35,9°; IK tay không đổi; skin không đổi đỉnh nào sau 3 lần Rebuild. **Bài học:** trước khi kết luận app không làm được, tìm trong chính Frolvy (chuỗi trong `Frolvy.exe`: `global`, `orientGlobal_`, `Switch Global`) và xem cách người dùng làm; các phép thử tay của mình (constraint lên `_grp`, lên DEF, IK phụ) đều sai hướng.
- **Global**: đầu đã có `space` (Neck/Chest/Root/World) của Rig Builder → đặt mặc định World là xoay ngực đầu đứng yên (0°). **Vai FK chưa làm được Global trong Frolvy 0.9.59**: DEF đọc thẳng kênh xoay cục bộ của control, nên constraint lên group control không tác dụng; orient constraint lên DEF thì đúng ở FK nhưng chặn IK, và trọng số constraint tự tạo không lái được (node toán, driven key, `set_node_output` đều không nhận); thêm IK thứ hai trên chuỗi tay thì Frolvy bỏ qua. Đã ghi `work/frolvy_feedback.md` #1–3. Dùng IK tay ở space World khi cần tay đứng yên lúc xoay người.
- Cổ tay: giáp cẳng tay và phần tay nằm trong nó dùng **cùng một luật** Elbow → Wrist theo |x| 0,70 → 0,82 (cổ tay 0,82): giáp cứng 100% Elbow thì cổ giáp không theo tay (người dùng: "phần giáp gần cổ tay chưa được skin theo"), dải ngắn 0,80 → 0,88 thì bóp ×0,08. Ngón cái chỉ tính từ cổ tay ra (ngón cái thõng thấp, đỉnh đáy cẳng tay từng ăn 100% ngón cái).
- Đáy quần liền (chibi): |x| < 8 cm dưới khớp hông = Root 50% + hai Hip chia mượt qua đường giữa; gấu quần ngang gối chuyển Hip→Knee trong 8 cm. Nhấc đùi 60°: 66 → 54 cạnh xấu, 35°: 16. Lưới quần thưa nên chưa hết.

## Pyromancer (Runner6, 2026-11-13): rig từ bộ xương team có sẵn
Người dùng: "dựng rig, bỏ các xương inbetween cũ và thêm vào ctrl đầu, 2 vai, ngực global, riêng phần vai, cẳng tay sẽ được thêm attribute twist". Script: `work/runner6/hero_pyromancer_rig/` (`make_fit.py`, `skin_pyro.py`, `make_picker.py`).
- **Frolvy không Build thẳng từ bộ xương đầy đủ**, chỉ từ fit. Cách làm: lấy vị trí bộ xương team (AdvancedSkeleton, cm) làm khởi điểm, bỏ joint `Part` (inbetween), đo lại trên mesh nhân vật bằng `A.cut`, viết bảng fit, rồi xoá mesh + xương cũ (sao lưu file trước).
- **Cờ trên joint fit** (Rig Builder đọc khi Build / Rebuild; chuỗi trong `Frolvy.exe`): `global` (int 0–10), `twistJoints` (số joint twist của đoạn xương bắt đầu từ joint đó), `noMirror` (joint bên phải + con không nhân sang trái), `inbetween` (số joint chia đều), `rigModule`, `correctiveJoint`, follow joint. "Thêm attribute twist" = `twistJoints` trên fit `Shoulder` + `Elbow` (2 mỗi đoạn): joint `DEF_<j>_Twist_01/02` chạy bằng IK "Twist" tự chia (cổ tay xoay 60° → cẳng tay 20/40; vai xoay 60° → `Shoulder_Twist_01` 0°, `_02` 30°); không có núm twist trên control, và API không chỉnh được góc twist của solver.
- Global: vai được (cờ `global`); **Head và Chest đặt cờ không ra gì** (Head đã có `space` → đặt mặc định World = Global; Chest thuộc khối Spine, đổi `set_rig_module("Spine1","FK")` cũng không ra, và báo "trùng joint").
- `api.move(joint, x, y, z)` là **translate cục bộ so với cha**, không phải thế giới; đặt sai làm hỏng cả chuỗi. Sau Rebuild vì dời gối/cổ chân, nhóm IK chân KHÔNG cập nhật (cổ chân IK lệch 6,7 cm) → mở lại bản Build đã lưu thay vì sửa tiếp; lệch gối 2 mm ở IK thì để nguyên.
- Model **cm**: `snug` vẽ vòng hỏng (ngực 122 cm, Root 173, cổ 5, vòng cổ chân ôm cả hai chân). Dùng `scripts/ctl_rings.py`: `apply(api, {tên: đường kính})` vẽ lại vòng tròn đúng cỡ trong mặt phẳng của nó, tâm ở khớp; `keep={"CTL_IKWrist_*": "hand"}` thu và đặt hộp IK tay lên bàn tay; `tidy` cho vòng giữa về x = 0, trái = soi gương phải.
- Skin váy pháp sư: tay áo rộng rủ xuống dưới cổ tay (y 100) phải theo tay (cổng độ cao chỉ áp gần thân, không thì giãn ×7); phần tay áo qua cổ tay chủ yếu theo `Elbow_Twist_02` (30% Wrist, không thì bóp ×0,18 khi gập cổ tay); khăn choàng vai chỉ theo `Shoulder_Twist_01` + Scapula, không gì trên đỉnh vai (y 124) theo tay; vạt choàng sau = chuỗi Cloth giữa (side centre); váy = Root trên, hai đùi chia mượt qua giữa bên dưới, chút gối ở gấu; ống ủng theo gối (ống ủng tới 30, gối 34).
- **Quần ≠ váy** (người dùng gửi ảnh hở giữa quần và ủng khi nhấc chân, "skinweight fix lại phần hở này"): cắt dọc x (`A.cut(..., axis 0)`) để biết mảnh là hai ống quần (x 2..20 mỗi bên) hay một ống váy; mình đã skin quần bằng luật váy (gấu 40% gối, phần còn lại hông/Root/chân kia) → gấu quần không theo chân. Luật quần: mỗi ống theo chân của nó, Hip → Knee chuyển dài 13 cm (y 50 → 37; dải ~3 cm giãn ×2 trước gối), đoạn gấu nằm trong ống ủng = Knee 100% như ống ủng, đáy quần (|x| < 5) chia Root + hai đùi, cạp (y > 66) vào Root. Kiểm bằng khoảng cách tâm gấu quần ↔ miệng ủng trên mesh thật khi nhấc chân (giữ 1,2 cm như lúc đứng). Cổ mesh đầu: phần dưới chỗ cổ hẹp nhất theo Chest (người dùng: "phần dưới cổ của mesh body cần được skin vào với chest").
- **Kéo hộp IK chân mà chân đứng yên** (người dùng gửi ảnh: "ctrl chân làm gì di chuyển được đâu?"): `PIV_Heel_R_grp` (trong `CTL_IKAnkle_R`) bị dời đúng NGƯỢC lần kéo hộp (−5,8 / −28,5 / −33) nên bù hết chuyển động. Đặt lại = gót − cổ chân (soi gương bên kia: (−0,2, −9,5, −8,5)). Kiểm trong mọi lần tự kiểm IK: `PIV_Heel_*_grp` hai bên đối xứng, kéo hộp IK → `DEF_Ankle` trùng hộp. Chưa rõ thứ gì dời nó (có thể chế độ sửa trục khi kéo trong viewport); mình bật/tắt fkIk có autoSnap không làm lệch lại.
- **Vết lõm trên vạt áo trước đùi khi chân bước** (người dùng khoanh, "sửa lại rig bind skin phần chân trái này", IdleShop Pyromancer chân trái đưa ra trước): quần (100 % Hip_L) phồng ra trước, chọc qua váy chỉ theo đùi 42 %; lớp lót s10 bên trong váy cũng đi theo luật riêng. Sửa: váy NẰM TRƯỚC ĐÙI theo đùi tới 95 % (ramp y 76 → 58, chỉ khi z > 2..8 và |x| > 3..8), mép trên quần trước đùi thêm 25 % Root, lớp lót lấy weight của điểm gần nhất trên mặt váy (nội suy tam giác, `skin_pyro.lining_follows_surface`; lấy 3 đỉnh gần nhất vẫn còn khe 0,2 cm). Phép đo xuyên bằng chiếu z đã không bắt được lỗi: luôn nhìn ảnh cận bằng camera tạm ở frame người dùng chỉ. Sửa skin trong file anim xong thì nạp cùng weight vào file rig (`A.load_weights`, id đỉnh giữ nguyên).
- Chân chỉ IK (người dùng: "ctrl chân chỉ có ik thôi"): FK chân vốn tự ẩn khi `fkIk` = 1 (node `vis_CTL_*`); khoá `edit_attr(LegSwitch, "fkIk", default=1, keyable=False)`, bỏ nút FK chân + IK/FK chân khỏi picker. Người dùng xoay vòng FK hông lúc chân đang IK thì "không di chuyển được" — hỏi / kiểm `fkIk` trước khi nghĩ rig hỏng; trục X joint chân chạy dọc xương (rx = vặn xoắn).
- **Skin nổ tung sau khi mở lại file** (người dùng gửi ảnh: mesh bay lên trên, "vừa skin lỗi tôi ctrl z lại rồi"): sau `open_scene`, `bind_skin` lấy ma trận bind của joint DEF = đơn vị → mỗi đỉnh lệch đúng bằng toạ độ joint (Root 70, Head 128 cm). Joint mới tạo thì bind đúng. Sửa: `api.rebuild_rig()` (+ `after_rebuild`) rồi mới bind. **Luôn kiểm bằng `A.bind_check(api, meshes)`** (mesh thật của Frolvy, `mesh_data(o, True)` ở tư thế gốc phải lệch 0) và thử biến dạng trên mesh thật; phép tính LBS tự làm từ `rest_matrix` đã báo "tốt" trong khi mesh thật đã nổ. Lỗi của mình: gửi skin mà chưa đo mesh thật.
- Trong lúc mình làm, skin bị hoàn tác (frame đổi 0 → 2, hai mesh mất bind) → luôn lưu weight ra JSON ngay sau khi ghi để nạp lại (`A.load_weights`), và lưu scene sau mỗi bước.

## Sau mỗi nhân vật
Ghi bài học mới vào đúng mục của skill này (bước nào, số đo, câu người dùng, ngày). Luật áp cho mọi rig thì ghi vào `frolvy_rig`. Hàm còn thiếu thì thêm vào `scripts/auto_rig.py` (Python thuần, Frolvy không có numpy).

## Lỗi của Frolvy
Gặp lỗi Frolvy: thêm một dòng vào bảng `work/frolvy_feedback.md`, viết ngắn (Lỗi / Cách thấy / Mong muốn, mỗi ý một câu). Hỏi người dùng rồi mới gửi.

## MeoTom (mèo Tripo, 2026-11-18): bài học
- **1b làm được hoàn toàn bằng Blender nền** (`flatpak run --user org.blender.Blender -b --python <script tuyệt đối>`; script ở `work/_inbox/dong-meotom-rig/blender/`): voxel remesh 0,004 → làm mịn Taubin 25 vòng (bỏ lồi lõm lông Tripo; Đồng chê lồi lõm) → Quadriflow 6k quad (~12k tam giác, 5 giây) → `smart_project` + pack → bake DIFFUSE (COLOR) từ mesh gốc + texture sang UV mới (24 mẫu, 1024², vài giây) → xuất FBX `global_scale=0.01`, `apply_unit_scale=False`, `-Z` forward, `Y` up (không đặt 0,01 thì Frolvy nhận cm: cao 100). **Không bake normal** từ mesh Tripo: nó mang lại lồi lõm. Mất: ria 3D mỏng, chỏm lông, lưỡi.
- **Frolvy lật V của UV**: texture bake từ Blender phải lật dọc (`ImageOps.flip`) mới đúng trong Frolvy; Unity dùng ảnh gốc.
- **Decimate không phải retopo**: script `decimate.py` (QEM thuần Python, giữ UV, 27 giây cho 340k) chỉ dùng tạm.
- **`api.rest_matrix` không đáng tin** sau Build (đuôi, hàm, tai, chân phải lệch 0,1–0,9 m so với `world_matrix` ở control = 0): `A._jp` ở rig này phải dùng `world_matrix` ở tư thế 0 (kiểm bằng so hai ma trận). **Đừng gọi `api.go_to_bind_pose()`**: nó đẩy các joint cuối (HeadEnd, Heel, ToesEnd, FootSide) lệch cả mét; chạy `R.sync_rest(api)` để đưa về. Nếu mesh méo ngay ở tư thế 0 thì `unbind_skin` rồi bind lại khi controls = 0.
- Rig không ngón tay: `fix_thumb_curl` giờ thoát sớm khi không có `DEF_ThumbFinger*` (trước đó `after_rebuild` vỡ ở bước này; Build vẫn xong).
- Trục điều khiển FK (joint orient dọc xương): Hip/Knee/Shoulder/Elbow gập quanh **z** (đùi, gối), **y** (khuỷu tay ra trước), vai nâng/hạ quanh z; cột sống, cổ, đầu: **x** = cúi/gật, **y** = xoay, **z** = nghiêng; hàm **x+** = mở. Bên phải (_R) dấu ngược bên trái.
- Skin mesh một mảnh liền khối: luật theo vùng (xem `work/_inbox/dong-meotom-rig/rig/skin_meotom.py`) + làm mịn weight theo cạnh lưới 5 vòng; thân Root→Spine1→Chest dải rộng (0,24–0,42 / 0,36–0,56) giảm cạnh xấu khi gập 40° (141 → 123–139, 3 khớp cùng gập 87 → 49). Đo bằng `stretch_test.py` (cạnh co <0,6 / giãn >1,6). Pinch khi gập đùi ≥ 60° và cúi thân 40° bằng một khớp là giới hạn của LBS; anim nên chia góc cho Spine1/Chest/Neck.
- **Retopo đúng edge flow (Hậu 2026-11-18: "cách đi lưới chưa đúng", đưa `male-base-model` 38k quad làm mẫu)**: mẫu có vòng vuông góc xương dọc tay/chân/thân (đều, ~1 cm), vòng đồng tâm quanh cổ rồi toả xuống ngực/lưng (hình sao ở xương đòn), vòng đồng tâm quanh mắt, mũi, miệng, đỉnh đầu toả tròn, nách / háng là pole có chủ ý, toàn quad. Quadriflow / voxel remesh chỉ cho lưới quad đều **không theo xương và không có vòng mắt / miệng**: dùng tạm. Thử Skin modifier (mỗi đỉnh xương = 1 vòng) + Shrinkwrap nearest: hỏng (bàn chân thành nón, đuôi thành dải, đầu không có đặc điểm): muốn đúng phải dựng vòng bằng tia từ trục xương (không shrinkwrap) và nối nhánh tay/chân vào thân bằng bridge, tự dựng vòng mắt / miệng. Ước 3–4 giờ cho một nhân vật; hoặc nhờ artist retopo tay.
- **Cách viết tin gửi Hậu / người order (Hậu 2026-11-18)**: câu đầu là kết quả, mỗi ý một dòng ngắn, gạch đầu dòng, không dồn thành một đoạn dài. Dùng `$'...\n...'` trong bash để xuống dòng.
- **Kiểm control sau `A.build` (MeoTom 2026-11-18, Hậu: "rig chưa ổn")**: `FC.fit` phóng một bên (Shoulder_R 0,84 m vs L 0,15; Hip_R 0,49 vs 0,18; Head vòng nghiêng và lệch 9 cm; HipSwinger lệch 33 cm khỏi hông). Luôn liệt kê cỡ mọi `CTL_` (`api.curve_points`), so R/L, sửa bằng `mirror_curve_shape` (L → R), `scale_curve_shape`, `set_curve_points(name, indices, flat_xyz)`. Ẩn control/joint khi soi mesh: `create_display_layer` + `set_layer_visible`.
- **Đặt joint chân/tay bằng mặt cắt mỏng nhất (MeoTom, Hậu: "mọi joint sai")**: cổ chân nằm ở chỗ **mặt cắt nhỏ nhất** giữa bàn chân và cẳng (y 0,115, không phải 0,07 trong bàn chân); cổ tay ở chỗ thắt trước bàn tay cầu (x 0,32, không 0,345); khuỷu ≈ 55% từ vai tới cổ tay; z tay lấy từ tâm mặt cắt (0,15, không 0,175); đầu trục xoay ở gáy, hàm ở sau má (z 0,12), gối cao hơn giữa chân và hơi ra trước 2–3 cm. Quét `m.cut`/tâm theo y (chân) và theo x (tay) rồi đặt, in bảng cũ → mới. Dựng lại: scene mới, nạp mesh, `load_fit_skeleton`, `A.build`, `fix_controls.run`, bind, `skin_meotom.run`.
- **Kiểm joint bằng số trên chính mesh đang rig (MeoTom v4, Hậu: "check lại vị trí joint")**: so tâm mặt cắt (bbox) của chân theo y, thân theo y, tay theo x với joint, lệch > 1,5 cm thì dựng lại fit. Mesh Tripo của Hậu nằm lùi 3 cm so với bản retopo (z thân 0,13 vs 0,16): joint cũ lệch 2–3 cm đồng loạt → đo xong dịch cả bảng. **FBX nạp mới có thể xoay 90° quanh Y** (tay dọc z): xoay đỉnh `x'=z, z'=-x` bằng `set_vertex_positions` trước khi bind (đo `mesh_data` đỉnh thấp để biết đuôi nằm ở trục nào).
