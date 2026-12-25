# Xuất FBX (mọi loại anim)
Khi nào được xuất: `review_process.md#approve-export`. Mọi công cụ `tools/fbx_*.py` có hướng dẫn ở docstring đầu file.

## chung — Luật chung
- **Luôn hai loại file (mọi dự án, user 2026-11-12):** **Base** = xương + mesh ở T-pose / bind, không clip; **file anim** = chỉ xương + clip, 0 Geometry / Deformer / Material / Texture. cao bồi súng lục từng bị trả vì file anim còn mesh
  (2026-11-04); game công nhân: "fbx chỉ giữ joint với anim thôi ko cần mesh" (2026-11-03). Tên xương trong file anim trùng Base.
- **Kiểm mọi FBX tự ghi:** 0 mesh ở file anim, 0 liên kết hỏng, số xương, số key, key cuối, tên take, khoảng thời gian; đọc lại so thế giới từng xương từng frame với pose (≤ 0,001 cm); bước Euler lớn nhất / frame (không lật 360°); frame cuối
  so Idle F1 nếu clip kết thúc về Idle. Bộ đọc của ta đọc được **chưa đủ**: kiểm bằng FBX SDK (`mayapy` + `FBXImport`; đừng đặt tên script `imp.py`) hoặc Unity.
- Chỉ chép vào Unity / commit repo Unity khi được bảo. Đọc cảnh báo import trong `Editor.log` (Windows: `%LOCALAPPDATA%\Unity\Editor\Editor.log`) hoặc Unity batchmode.
- **Đẩy FBX vào repo Unity của team:** hỏi nhánh nào và có được commit không (có repo cấm hẳn). Hai nhánh có thể giữ hai bản khác nhau của cùng một file: so mã file trên nhánh đích với bản mình đã sửa, khác thì sửa lại trên bản của nhánh đó. Cây làm việc đang bẩn thì dựng commit bằng index tạm trên nhánh đích, chỉ thêm file của mình, không đổi nhánh.

## anim-only — Anim-only và .meta Unity
- Game bắn ngang: mesh / prop đổi thì mesh đi riêng trong `<Nhân vật>_Base.fbx` đứng **T-pose = bind** (không phải P0; avatarSetup 1, clipAnimations []). Meta anim: avatarSetup 2, `lastHumanDescriptionAvatarSource` = avatar mà **prefab nhân
  vật đang dùng** (`m_Avatar` trong prefab), không mặc định là Base (có Base không mang avatar, phải lấy của FBX khác).
- `.meta` Unity tạo lúc FBX còn hỏng giữ thiết lập sai (`useFileScale: 0`, `fileIdsGeneration: 1`, Humanoid → Generic, mất event): dựng lại từ `.meta` của clip chạy đúng, giữ guid + internalID + tên clip, chỉ đổi lastFrame.
- FBX từ Frolvy có take tên `take1` (Maya team là `Take 001`): chép `.meta` mẫu thì đổi `takeName`, `firstFrame`; guid + internalID mới. Đổi tên / cha xương làm đổi đường dẫn trong `transformMask`: báo dev.
- **Unity Humanoid (nhân vật nỏ): không dời xương người**, trừ hông: translation bị bỏ ("has translation animation that will be discarded") → vai đứng yên, tay lệch nỏ. Giật / nhún vai = **xoay** Scapula (khoảng −15…30°); xương phụ (prop, bím tóc) dời được. Trước
  khi xuất đo mọi xương người trừ Root_M: translation = rest. Chuyển dời → xoay thì giữ cổ tay bằng IK ít đổi nhất (`arms_hands.md#ik-flip`).
- **Prop đổi chỗ tức thì** (đạn từ nòng vào tay): Unity vẫn nội suy giữa 2 frame → prop bay ngang người. Chèn key giữ giá trị cũ ở 1/100 frame trước frame đổi chỗ + meta `resampleCurves: 0` (user xác nhận trong Unity 2026-11-06).

## root-motion-mismatch
Lỗi "Copied Avatar Rig Configuration mis-match … Cannot find root motion transform": file anim chỉ có MỘT nút gốc nên Unity gộp nó vào gốc file, còn Base có mesh cùng cấp. Hai cách, chọn theo dự án:

| Cách | Dùng ở |
|---|---|
| Thêm một nút Null cùng cấp vào file anim: `tools/fbx/fbx_add_sibling.py in out` (sau `fbx_ascii_keep --no-meshes`) | Pet game thủ thành (đã kiểm batchmode), chibi súng trường |
| `.meta` đặt `preserveHierarchy: 1`, không thêm nút | game công nhân; chibi pháp sư (user 2026-11-16: "Bỏ Dummy") |

## variants
- Prop ném: xuất **cả 2 bản** (dao bay demo / dao theo tay, user 2026-10-21 "bản dao chỉ đi theo tay"); bản theo tay kiểm khoảng cách xương dao–cổ tay không đổi.

## loop-and-hold
- Clip loop: xuất F1–F(N+1) với F(N+1) = F1 để Unity loop time khớp.
- Idle "chỉ là một pose": lấy pose F1 của clip đã duyệt dùng chung P0; key đầu và cuối giống hệt.
- Xuất bản stepped theo yêu cầu: vẫn được, nhưng đo bước nhảy cổ tay mỗi frame và báo trước (lính súng trống đạn: tới 35 cm/F), Unity chạy đúng y như vậy.

## reparent-prop
- **Hỏi lúc intake prop treo vào joint nào.** lính súng trống đạn dựng cả clip với súng là con Chest_M, lúc xuất user mới yêu cầu Wrist_R nên phải làm lại cả 3 clip (2026-10-22). Đổi cha: ghi world mọi frame → đổi parent giữ rest → key lại mọi frame;
  kiểm world mọi joint không đổi.

## team-fbx-curve-swap — Thay đường cong trong FBX của team
Cách xuất chuẩn cho rig team (boss chùy Attack / Hit, nhân vật nỏ, cao bồi súng lục): đọc FBX nhị phân của team có giữ kiểu property, chỉ thay đường cong Lcl T/R/S, đổi tên AnimationStack + Takes, ghi lại 7.4 bằng `work/pose_lab/fbx/fbxbin.py`.
- Euler theo đúng **RotationOrder từng xương** sau khi bỏ PreRotation. **Giữ scale từng xương** (`slingshot_*` là 0,01; ép 1 thì nỏ to 100 lần): S = chuẩn cột của ma trận local.
- Khuôn có độ dài khác: đổi TimeSpanStop, LocalStop / ReferenceStop, Takes LocalTime / ReferenceTime = (NF−1)·DT; đường cong không phải TRS (Visibility, fat…) cũng viết lại theo thời gian key mới, nếu không take chạy quá clip.
- **Mã chân file (footer) phải khớp FileId + CreationTime** (2026-10-29, 2026-11-06): không khớp thì Unity báo "Couldn't read file" / "File is corrupted" dù bộ đọc của ta vẫn đọc được. Dùng `fbxbin.serialize(top, ver, fbxbin.foot_id_of(SRC))`; file đã hỏng
  thì vá 16 byte tại chỗ, không cần xuất lại.
- Ma trận trong FBX (PoseNode, Cluster Transform / TransformLink) lưu **theo cột**. Lcl của xương trong file anim team = frame đầu, không phải bind.
- Kiểm trước: ghi lại file gốc không đổi phải ra cây giống hệt.
- **Đổi súng khi chưa có rig mới** (cao bồi súng lục đổi súng): dùng lại xương + cluster súng cũ (đổi tên, cha, bind), thay hình mesh nhưng **giữ tên mesh** (prefab không mất tham chiếu), bỏ mesh thừa bằng `tools/fbx/fbx_remove_mesh.py`. Vật thể phụ của clip khác phải ẩn ở clip
  này (scale xương 0,001); render kiểm cả góc trước.

## pose-lab-fbx — FBX từ Pose Lab / Studio
- Nút "Xuất FBX" ghi FBX 7.4 nhị phân chỉ xương (`work/pose_lab/fbx/fbxexport.js`, bản Python `fbxwrite.py`), lấy mẫu đúng key + spline + khoá chân của trang.
- Đổi hệ: thế giới xương FBX = [xoay của glTF bỏ scale | 100 × vị trí glTF], local = nghịch đảo thế giới cha × thế giới. Trang artifact không tải được `.fbx` nên ra `.zip`.

## frolvy-unity — Frolvy → Unity
FBX ASCII của Frolvy ghi cả scene → `tools/fbx/fbx_ascii_keep.py in out --root <gốc> [--no-meshes]` trước, rồi:

| Triệu chứng trong Unity | Nguyên nhân | Sửa |
|---|---|---|
| Nhân vật cao 1 cm | `UnitScaleFactor 1` dù số liệu là mét | `tools/legacy_3d/pet_fbx_finalize.py in out <TênTake>` (đặt 100, đổi tên take, kiểm nan) |
| Mesh co quắp, đầu / chân bay khỏi thân | Unity đọc `Transform` của Cluster làm bindpose, bỏ `TransformLink`; Frolvy ghi identity | `tools/fbx/fbx_unity_bind.py`; xương có joint orient (Lcl Rotation ≠ 0) → `tools/fbx/fbx_unity_bind_rot.py` |
| Clip tĩnh thừa / "length of 0 frames" ở Base | Base xuất kèm `take1` | `tools/fbx/fbx_strip_anim.py` + meta Base `importAnimation: 0` |
| "Cannot find root motion transform" | một nút gốc duy nhất | `#root-motion-mismatch` |
| Đường dẫn clip không khớp Base có `root` | Frolvy không thêm `root` | `tools/fbx/fbx_add_root.py`, chạy TRƯỚC `fbx_unity_bind_rot.py` |
| Vũ khí mất hẳn | nhóm Null của súng nằm ở gốc, bị `fbx_ascii_keep` bỏ → mesh mồ côi | trước khi lọc, nối Null vào `DEF_Weapon_R` bằng `tools/fbx/fbx_reparent.py in out <nhóm> DEF_Weapon_R --child-type Null`; đếm sub-asset mesh trong Unity = số mesh. `tools/fbx/fbx_fix_mesh_frame.py` chỉ khi mesh thật sự không có cha |
| Xương vai vẽ xuống giữa hai chân | xương không skin nhưng con có skin (`DEF_Shoulder`, phần tay do twist gánh) thiếu cluster | thêm cluster rỗng, TransformLink = bind |

- **Base đúng tư thế bind:** mọi switch FK (`fkIk=0`, `autoSnap=0`) + mọi control = 0; để IK thì gối / cổ chân lệch ~0,15. Xoá hết key làm control giữ giá trị cũ → để 1 key 0 ở frame 0 rồi xuất. `go_to_bind_pose` có thể kẹt: lấy `api.rest_matrix`, xương có skin lấy TransformLink.
- Bản đã sửa bindpose cho Unity nhập lại Frolvy sẽ sai: giữ bản gốc `_Frolvy`.
- User đang mở scene chưa lưu: làm trên Frolvy thứ hai (cổng riêng), lệnh chạy nhầm cổng là lên scene của user. Script trong Frolvy chỉ ghi được `~/.frolvy` và `/tmp`.
- Kiểm batchmode (project tạm, không dùng project team): `BakeMesh().bounds` = `sharedMesh.bounds` ở bind.
- Mesh shop khác mesh game vài phần: skin = chép đỉnh trùng, đỉnh mới trộn barycentric tam giác gần nhất.
- **Bộ xương game ràng buộc theo DEF (2026-12-25, chibi cầm trượng, Frolvy 0.9.101, Unity 2022.3):** không cần `bake_keys`; `export_scene(path, "fbx_ascii", True, đầu, cuối, 30)` nướng sẵn các khớp bị ràng buộc. Bỏ trống đầu / cuối thì clip dài 0 frame.
  - Rig 1 bộ xương ràng buộc này xuất Base ở **công tắc mặc định** (IK), control 0: lệch bind 0,000003. Chuyển FK rồi xuất thì lệch 2 mm. Luôn đọc số `max |computed world - TransformLink|` của `fbx_unity_bind_rot.py`, phải gần 0.
  - FBX từ Frolvy không có material: tự thêm Material + Texture + `LayerElementMaterial` (giữ tên material gốc), không thì vào Unity trắng.
  - Kiểm lúc ghi key phải so cả **góc xoay** từng khớp, không chỉ vị trí: khớp giữa cẳng tay của rig tự chia nửa độ xoắn cổ tay, đùi IK có thể xoay quanh trục (tới 23–27°) mà vị trí khớp vẫn đúng 1–2 mm. Cách chữa (chibi cầm súng phóng, 2026-12-25): key chân bằng FK, đùi lệch 19° về 0, vị trí dưới 0,4 mm. Soi cận hai chỗ đó trong Unity trước khi giao.
  - Giao kèm `.meta` đã chỉnh (Generic, `preserveHierarchy`, Loop Time), rồi mở lại trong project Unity sạch chỉ có đúng gói giao.
  - **Ảnh chụp batchmode thấy đầu / tay rời khỏi áo dù số đo khớp đúng:** Unity không cập nhật skin giữa hai lần chụp trong Editor. Chụp bằng `BakeMesh` + MeshRenderer, và so khung mesh với pose đã chốt (đạt ≤ 1,5 mm).
- **Rig có namespace, hoặc scene còn bộ xương `root` thừa:** lọc bằng tên đủ `--root <namespace>:root`, rồi bỏ tiền tố. `--root root` giữ nhầm bộ thừa, mất vũ khí. Kiểm vị trí thế giới ở ~12 frame, ghép node theo ID (có thể có hai node trùng tên).
- File Base xuất ra trùng tên mesh gốc trong cùng thư mục sẽ đè mất mesh gốc: chép mesh gốc sang chỗ khác trước.

## pet-chốt — Pet game thủ thành
- Tên file nối bằng `_`, không dùng `@` (user 2026-11-12): `Pet_<Tên>.fbx`, `Pet_<Tên>_Idle.fbx`, `Pet_<Tên>_Attack.fbx`. Nhân vật khác theo quy ước của dự án.
- User nói **"chốt <Pet>"** (2026-11-13): `tools/legacy_3d/pet_chot.py clean <ID>` (giữ .fv mới nhất mỗi clip, còn lại vào Thùng rác) → xuất 3 FBX → `check <ID>` → `mark <ID>` ghi CHOT.txt để WorkAI tích Done. Thư mục Pet đã chốt chỉ còn đúng 3 FBX + .fv mới nhất.

## rebind — Thay mesh mới vào rig team có sẵn
**Dùng `tools/fbx/fbx_rebind.py <rig> <model> <thư mục ra> [--map CŨ=MỚI] [--keep MESH]`** (~40 s): tự thử skin cứng / trộn từng mesh trên 18 anim chung, ra `report.md` + ảnh + prefab dùng rig. Xong thì gọi Director.
- **So đỉnh model mới với model cũ trước:** có file "mới" y hệt 0,000 cm (không cần làm), quay ngược 180°, tên file / tên mesh sai (file con này chứa mesh con kia). Tên rig và prefab hai con đặt chéo: tra guid trong prefab.
- Chỉ thay hình + UV + weight; xương, bind, anim, material giữ nguyên từng byte. ICP chỉ để ĐO, s ≈ 1 thì dời thuần. MC có súng 2 cluster: ICP theo thân, súng có thể lệch 60 cm.
- Thân của rig team có ranh giới CỨNG → chép đúng 1 đỉnh gần nhất (trộn sinh 73/27 → giãn vai 1,72). Vải thì trộn 1/d² khi xa > 0,3 cm. Luôn cùng bên trái / phải. Khối có bản cũ chỉ lấy từ chính mesh cũ đó.
- **Không thêm cluster** vào mesh mà prefab đã unpack (`m_Bones` = đúng số cluster): chuyển khối sang mesh có sẵn cluster đó, hoặc điền cluster rỗng có sẵn.
- Tỉ lệ người mới khác hẳn (cao 188 → 177, sải tay 206 → 163): không giữ bind được, phải rig lại.

## maya-ghi-ngược — Ghi anim vào file Maya của team
chibi rìu Walk_Atk (2026-11-10): xuất đích theo thế giới, dùng mayapy key control FK mọi frame, thử trên file nháp, đo lệch 0 cm rồi mới ghi file thật.

## rig-tĩnh — Rig zombie từ model tĩnh theo khuôn team
game bắn ngang zom_v2 (2026-11-02 → 05):
- Lấy rig team cùng loại làm mẫu: giữ tên + PreRotation / Lcl Rotation, chỉ đổi Lcl Translation, bind pose, cluster. Model UnitScale 100 → ×100 sang cm.
- Thân low-poly = mảnh rời: đặt khớp ở chỗ nối mảnh, skin cứng theo mảnh, hàm dưới → Head_M. Thân liền khối: khớp = cụm "núm" đỉnh dọc trục; Neck / Head theo ĐÁY HÀM, không theo đỉnh sọ; gán cứng khối giải phẫu trước (chậu, cổ, sọ), khoảng cách chỉ để hoà khớp.
- Quần áo: 1/d⁶ tới đoạn xương + mượt + đối xứng; áo giữa thân không theo cẳng tay / chân; mảnh nhỏ (< 40 đỉnh, < 20 cm) cứng theo xương trội; mảnh vắt qua đường giữa (khoá thắt lưng, mũ) không lấy xương một bên.
- Ngưỡng cm cố định hỏng với tay ngắn: tính theo tỉ lệ đầu ngón. Sửa script rig xong chạy lại các con cũ, joint phải 0,000 cm.
- Kiểm bằng pose cực + quét giãn cạnh trên mọi anim chung của game + tay xuyên thân (tay ngắn + anim Humanoid chung).
