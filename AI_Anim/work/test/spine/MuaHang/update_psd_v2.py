"""Cập nhật asset MuaHang theo PSD mới (2026-11-30): PSD mới bỏ 2 layer `banhxe1`, `banhxe2` (bánh mờ bay phía sau, bone ghost_wheel_1/2);
42 layer còn lại GIỐNG HỆT bản cũ từng điểm ảnh (đã so bằng composite). Vá thẳng muahang.json, KHÔNG dựng lại rig (build_rig.py đè lưới / anim người dùng):
  - bỏ slot + attachment banhxe1 / banhxe2, bỏ 2 xương ghost_wheel_1 / 2 (không có xương con), đánh lại chỉ số xương trong weight của mesh (tai / tay),
  - bỏ timeline của 2 xương đó trong mọi anim (idle, rig_demo); mọi timeline khác GIỮ NGUYÊN,
  - bỏ images/banhxe1.png, banhxe2.png + 2 dòng trong layers.json, PSD cũ dời vào src/_v1/, PSD mới vào src/.
Chạy: .venv/Scripts/python.exe -I work/test/spine/MuaHang/update_psd_v2.py <PSD mới>   (chạy lại lần hai: không còn gì để bỏ, báo và thoát)"""
import json, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.stdout.reconfigure(encoding="utf-8")
GHOST_BONES = ("ghost_wheel_1", "ghost_wheel_2")
GHOST_SLOTS = ("banhxe1", "banhxe2")

new_psd = sys.argv[1]
js = os.path.join(HERE, "muahang.json")
sk = json.load(open(js, encoding="utf-8"))
names = [b["name"] for b in sk["bones"]]
if not any(n in names for n in GHOST_BONES) and not any(s["name"] in GHOST_SLOTS for s in sk["slots"]):
    sys.exit("file đã được cập nhật rồi (không còn ghost_wheel / banhxe1 / banhxe2)")
removed = sorted(names.index(n) for n in GHOST_BONES if n in names)
assert not any(b.get("parent") in GHOST_BONES for b in sk["bones"]), "ghost_wheel có xương con"

try:
    import spine_live_cmd
    spine_live_cmd.claude_backup(js, "Claude cập nhật asset MuaHang (PSD mới, bỏ 2 bánh mờ)")
except Exception as e:
    print("(không ghi được backup Spine Live:", e, ")")


def remap(i):
    assert i not in removed, "mesh còn dùng xương đã bỏ"
    return i - sum(1 for r in removed if r < i)


sk["bones"] = [b for b in sk["bones"] if b["name"] not in GHOST_BONES]
sk["slots"] = [s for s in sk["slots"] if s["name"] not in GHOST_SLOTS]
n_mesh = 0
for skin in sk["skins"]:
    for s in GHOST_SLOTS:
        skin["attachments"].pop(s, None)
    for slot, atts in skin["attachments"].items():
        for nm, a in atts.items():
            if a.get("type") == "mesh" and len(a["vertices"]) != len(a["uvs"]):      # có weight: [n, (xương, x, y, w) * n] cho từng đỉnh
                v, i, out = a["vertices"], 0, []
                while i < len(v):
                    n = int(v[i]); out.append(v[i]); i += 1
                    for _ in range(n):
                        out += [remap(int(v[i])), v[i + 1], v[i + 2], v[i + 3]]; i += 4
                a["vertices"] = out; n_mesh += 1
n_tl = 0
for an in sk["animations"].values():
    for b in GHOST_BONES:
        if an.get("bones", {}).pop(b, None) is not None:
            n_tl += 1
    for s in GHOST_SLOTS:
        an.get("slots", {}).pop(s, None)
json.dump(sk, open(js, "w", encoding="utf-8"), indent=1, ensure_ascii=False)

for n in GHOST_SLOTS:
    p = os.path.join(HERE, "images", n + ".png")
    if os.path.isfile(p):
        os.remove(p)
lj = os.path.join(HERE, "layers.json")
L = json.load(open(lj, encoding="utf-8"))
L["layers"] = [r for r in L["layers"] if r["name"] not in GHOST_SLOTS]
json.dump(L, open(lj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

src = os.path.join(HERE, "src"); v1 = os.path.join(src, "_v1"); os.makedirs(v1, exist_ok=True)
cur = os.path.join(src, "mascot_muahang_anim.psd")
if os.path.isfile(cur) and not os.path.isfile(os.path.join(v1, "mascot_muahang_anim.psd")):
    shutil.move(cur, os.path.join(v1, "mascot_muahang_anim.psd"))
shutil.copy(new_psd, cur)
print(f"đã cập nhật: bỏ {len(GHOST_BONES)} xương {list(GHOST_BONES)} (chỉ số {removed}), {len(GHOST_SLOTS)} slot, {n_tl} timeline; "
      f"đánh lại chỉ số xương trong {n_mesh} mesh; còn {len(sk['bones'])} xương, {len(sk['slots'])} slot")
