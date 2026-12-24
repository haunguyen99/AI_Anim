"""Viết HƯỚNG DẪN CÀI VÀO GAME (PDF) cho một bản giao, tự đọc file thật: tên anim, độ dài, số trang ảnh, PMA, slot cộng sáng, skin.
Người nhận thường không biết Spine / import FBX trong engine: viết từng bước, có ảnh "mở đúng sẽ thấy thế này" (người dùng 2026-12-24).

  python -I tools/setup_doc.py spine <file.json> [<file2.json> ...] --out <HUONG_DAN_SETUP.pdf> [--info info.json] [--image anh.png]
  python -I tools/setup_doc.py fbx <file.fbx> [...] --out <...pdf> --info info.json [--image anh.png]
  python -I tools/setup_doc.py runtime unity|godot --out <thư mục>   # chép bộ cài Spine chính thức (tải một lần, giữ ở work/store/runtime) để gửi kèm
  python -I tools/setup_doc.py check <file.zip | thư mục>      # bản giao có hướng dẫn chưa (jobs.py say tự gọi)
info.json (tuỳ chọn, trừ anim của fbx):
  {"title": "...", "engine": "unity" | "godot" | "unreal" | tên khác, "use": "ui" | "world" | "cả hai",
   "anims": {"idle": {"loop": true, "track": 0, "note": "...", "frames": 120}},      # skeleton thứ hai trở đi: "TênFile/idle"
   "notes": ["điều riêng của bản này"], "steps": ["bước làm thêm"], "code": "C# riêng", "folder": "thư mục cần kéo vào", "extra_files": [["file", "là gì"]]}
Nội dung Unity đối chiếu với tài liệu và mã nguồn spine-unity 4.2 (2026-12-24), và đã chạy thử một bản giao UI trong Unity 2022.3. Gói cho Godot / Unreal / Unity Linear: đóng bằng tools/spine/engine_pack.py trước, rồi đưa JSON của gói đó vào đây.
Đã chạy thật: Unity 2022.3 Gamma + Linear, Godot 4.7.2 (bộ cài 4.6.1). Unreal: mới theo tài liệu, CHƯA chạy thử. Engine khác nữa: tự tra tài liệu, viết vào "steps".
"""
import argparse
import base64
import hashlib
import html
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

RUNTIME = "https://esotericsoftware.com/spine-unity-download"
# bộ cài chính thức cho Spine 4.2, để nguyên file gốc (kiểm link 2026-12-24)
KITS = {"unity": "https://esotericsoftware.com/files/runtimes/unity/spine-unity-4.2-2026-10-29.unitypackage",
        "godot": "https://spine-godot.s3.eu-central-1.amazonaws.com/4.2/4.6.1-stable/spine-godot-extension-4.2-4.6.1-stable.zip"}
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CSS = """@page{size:A4;margin:16mm 15mm}*{box-sizing:border-box}body{font:11pt/1.5 "Segoe UI","Noto Sans","DejaVu Sans",sans-serif;color:#1d2429;margin:0}
h1{font-size:20pt;line-height:1.2;margin:0 0 4px}h2{font-size:13.5pt;margin:20px 0 6px;color:#0c5a78;break-after:avoid}p{margin:6px 0}
.sub{color:#5a666e;margin:0 0 10px}img.hero{width:100%;max-height:78mm;object-fit:contain;background:#26313a;border-radius:4px;margin:8px 0 2px}
.cap{font-size:9.5pt;color:#5a666e;margin:0 0 8px}ol,ul{margin:4px 0;padding-left:20px}li{margin:4px 0}table{border-collapse:collapse;width:100%;margin:6px 0;font-size:10pt}
th{text-align:left;background:#e6eff3}th,td{border:1px solid #c5d0d6;padding:5px 7px;vertical-align:top}tr{break-inside:avoid}
code{font-family:Consolas,"DejaVu Sans Mono",monospace;font-size:9.5pt;background:#eef2f4;padding:1px 4px;border-radius:3px}
pre{font:9pt/1.45 Consolas,"DejaVu Sans Mono",monospace;background:#f1f4f6;border:1px solid #d5dde1;padding:9px 11px;border-radius:4px;white-space:pre-wrap;break-inside:avoid}
.warn{border:1.5px solid #c96a1b;background:#fdf3ea;padding:8px 12px;border-radius:4px;margin:8px 0;break-inside:avoid}a{color:#0c5a78;word-break:break-all}"""
E = lambda s: html.escape(str(s), quote=False)


def rich(s):
    """`mã` và **đậm** trong câu; còn lại là chữ thường."""
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", E(s))
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)


def ol(xs):
    return "<ol>%s</ol>" % "".join("<li>%s</li>" % rich(x) for x in xs)


def table(head, rows):
    return "<table><tr>%s</tr>%s</table>" % ("".join("<th>%s</th>" % E(h) for h in head), "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % rich(c) for c in r) for r in rows))


def length(o):
    if isinstance(o, dict):
        t = o.get("time")
        return max([t if isinstance(t, (int, float)) else 0] + [length(v) for v in o.values()])
    return max([length(v) for v in o] or [0]) if isinstance(o, list) else 0


def slim_unity(src, out):
    """bỏ thư mục "Spine Examples" (cảnh ví dụ) cho lọt giới hạn 10 MiB của HorusChat; mã, shader, license giữ nguyên từng byte."""
    import tarfile
    with tarfile.open(src) as t:
        M = t.getmembers()
        drop = {m.name.split("/")[-2] for m in M if m.name.endswith("/pathname") and t.extractfile(m).read().decode("utf-8").startswith("Assets/Spine Examples")}
        with tarfile.open(out + ".part", "w:gz", compresslevel=9) as o:
            for m in M:
                if not drop & set(m.name.split("/")):
                    o.addfile(m, t.extractfile(m) if m.isfile() else None)
    os.replace(out + ".part", out)


def kits(engine):
    """các file bộ cài để gửi, mỗi file dưới 10 MiB: [(đường dẫn, câu kèm)]."""
    p = kit(engine)
    if engine == "unity":
        q = p.replace(".unitypackage", "-gon.unitypackage")
        if not os.path.isfile(q):
            slim_unity(p, q)
        return [(q, "Bộ cài Spine cho Unity")]
    out = []
    with zipfile.ZipFile(p) as z:
        for tag, pre, say in (("may-tinh", ("bin/windows", "bin/macos", "bin/linux", "bin/web", "bin/spine_godot"), "Bộ cài Spine cho Godot, phần chính (bắt buộc)"),
                              ("dien-thoai", ("bin/android", "bin/ios"), "Bộ cài Spine cho Godot, phần thêm khi xuất game ra điện thoại, giải nén chung chỗ với phần chính")):
            q = p.replace(".zip", "-%s.zip" % tag)
            if not os.path.isfile(q):
                with zipfile.ZipFile(q + ".part", "w", zipfile.ZIP_DEFLATED, compresslevel=9) as o:
                    for i in z.infolist():
                        if i.filename.startswith(pre):
                            o.writestr(i, z.read(i), zipfile.ZIP_DEFLATED, 9)
                os.replace(q + ".part", q)
            out.append((q, say))
    return out


def kit(engine):
    """đường dẫn bộ cài gốc trên máy, tải nếu chưa có."""
    u = KITS[engine]
    p = os.path.join(ROOT, "work", "store", "runtime", os.path.basename(u))
    if not os.path.isfile(p):
        import urllib.request
        os.makedirs(os.path.dirname(p), exist_ok=True)
        urllib.request.urlretrieve(u, p + ".part")
        os.replace(p + ".part", p)
    return p


def read_spine(p):
    d = json.load(open(p, encoding="utf-8"))
    base = re.sub(r"(-data)?\.(json|spine-json)$", "", p)
    atlas = next((base + e for e in (".atlas.txt", ".atlas") if os.path.isfile(base + e)), None)
    if not atlas:
        sys.exit("Không thấy atlas cạnh %s" % p)
    if atlas.endswith(".atlas") and p.endswith(".json") and not p.endswith("-data.json"):
        print("CẢNH BÁO: atlas đuôi .atlas, Unity cần .atlas.txt")
    t = open(atlas, encoding="utf-8").read()
    pages = re.findall(r"^(\S.*\.png)\s*$", t, re.M)
    lost = [g for g in pages if not os.path.isfile(os.path.join(os.path.dirname(p), g))]
    if lost:
        sys.exit("Thiếu ảnh: %s" % ", ".join(lost))
    s = d["skeleton"]
    if not s.get("hash"):   # spine-unity đọc thẳng khoá này, thiếu là không mở được file (gặp 2026-12-24 ở bản tự đóng gói, không qua Spine editor)
        d["skeleton"] = s = dict(hash=base64.b64encode(hashlib.sha1(json.dumps(d, sort_keys=True).encode()).digest()).decode()[:11], **{k: v for k, v in s.items() if k != "hash"})
        json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        print("Đã thêm skeleton.hash bị thiếu vào", p, "(đóng gói lại zip)")
    skins = [k.get("name") if isinstance(k, dict) else k for k in d.get("skins", [])]
    return dict(name=os.path.basename(base), file=os.path.basename(p), ver=s.get("spine", "?"), w=round(s.get("width", 0)), h=round(s.get("height", 0)), atlas=os.path.basename(atlas), pages=pages,
                pma=bool(re.search(r"^pma:\s*true", t, re.M)), blend={x["blend"] for x in d["slots"] if x.get("blend", "normal") != "normal"}, skins=skins,
                anims={n: length(a) for n, a in d.get("animations", {}).items()}, events=list(d.get("events") or {}))


def anim_rows(S, info):
    rows = []
    for i, s in enumerate(S):
        for n, t in s["anims"].items():
            a = info.get("anims", {})
            a = a.get("%s/%s" % (s["name"], n)) or (a.get(n) if i == 0 or len(S) == 1 else None) or {}
            loop = a.get("loop", bool(re.search(r"idle|loop|run|walk|fly", n, re.I)))
            rows.append([s["name"], "`%s`" % n, "%d frame (%.2f giây)" % (round(t * 30), t), "Lặp" if loop else "Phát một lần", a.get("track", 0), a.get("note", ""), loop, n])
    return rows


def unity_spine(S, info):
    use, one, major = info.get("use", "cả hai"), S[0], ".".join(S[0]["ver"].split(".")[:2])
    pages, pma = max(len(s["pages"]) for s in S), one["pma"]
    blend = set().union(*[s["blend"] for s in S])
    o = ["<h2>1. Cài bộ chạy Spine cho Unity (mỗi project chỉ làm một lần)</h2>",
         "<p>%s</p>" % rich("Project đã dùng Spine %s thì bỏ qua. Kiểm nhanh: trong `Assets` có thư mục `Spine`." % major),
         ol((["Lấy file `%s` **mình gửi kèm** trong thread. Mất file thì tải ở %s, **phải đúng bản %s**." % (os.path.basename(KITS["unity"]).replace(".unitypackage", "-gon.unitypackage"), RUNTIME, major)] if major == "4.2" else
             ["Mở %s, tải file **spine-unity %s** (đuôi `.unitypackage`), **phải đúng bản này**." % (RUNTIME, major)]) + [
             "Mở project Unity, kéo file đó vào cửa sổ **Project**, bấm **Import**.", "Chờ Unity chạy xong, cửa sổ **Console** không có lỗi đỏ là được."])]
    if pma:
        o += ["<div class=warn><b>Kiểm màu trước:</b> %s</div>" % rich("vào `Edit > Project Settings > Player > Other Settings > Color Space`. Ảnh trong gói này là kiểu Premultiplied Alpha, "
              "chỉ hiện đúng khi ghi **Gamma**. Nếu ghi **Linear** thì đừng đổi (ảnh hưởng cả game), nhắn lại trong thread để mình xuất bản ảnh Straight Alpha.")]
    else:
        o += ["<div class=warn><b>Bản này dành cho project màu Linear</b> %s</div>" % rich("(ảnh Straight Alpha). Unity không tự chỉnh giúp, nhớ làm đủ các bước đánh dấu **(bắt buộc)** ở mục 2 và 3.")]
    folder = info.get("folder")
    o += ["<h2>2. Đưa file vào project</h2>",
          ol((["Giải nén gói, vào thư mục `%s`." % folder] if folder else ["Giải nén gói."]) + [
              "Kéo **cả thư mục** (`.json`, `.atlas.txt`, `.png` cùng lúc) vào một thư mục con trong `Assets`, ví dụ `Assets/Spine_%s`. Không đổi tên từng file." % one["name"],
              "Unity tự tạo thêm file: `%s_SkeletonData`, `%s_Atlas` và Material. File cần dùng là **`%s_SkeletonData`**." % ((one["name"],) * 3)] + ([] if pma else [
              "**(bắt buộc)** Chọn mọi file `.png` vừa kéo vào: bật **sRGB (Color Texture)** và **Alpha Is Transparency**, bấm **Apply**.",
              "**(bắt buộc)** Chọn file có đuôi `_Material`: bật **Straight Alpha Texture**."]))]
    ui = ["Có sẵn một **Canvas** (chưa có: chuột phải trong Hierarchy, chọn `UI > Canvas`).",
          "Kéo `%s_SkeletonData` thả lên Canvas trong cửa sổ **Hierarchy**, chọn **SkeletonGraphic (UI)**." % one["name"]]
    if not pma:
        ui.append("**(bắt buộc)** Ô **Material** của SkeletonGraphic: chọn `SkeletonGraphicDefault-Straight`.")
    if pages > 1:
        ui.append("Bản này có %d trang ảnh: trong Inspector mở mục **Advanced**, bật **Multiple CanvasRenderers**. Không bật là thiếu hình." % pages)
    elif blend - {"additive"}:
        ui.append("Có phần hoà màu đặc biệt: mục **Advanced**, bật **Multiple CanvasRenderers**, rồi ở **Blend Mode Materials** bấm **Assign Default**.")
    ui.append("Ở **Starting Animation** chọn anim, tích **Starting Loop** nếu anim lặp. Bấm **Play** để xem.")
    wo = ["Kéo `%s_SkeletonData` vào **Scene**, chọn **SkeletonAnimation**." % one["name"], "Trong Inspector: **Animation Name** chọn anim, tích **Loop** nếu anim lặp. Bấm **Play** để xem."]
    if use != "world":
        o += ["<h2>3%s. Đặt vào màn hình UI</h2>" % ("a" if use == "cả hai" else ""), ol(ui)]
    if use != "ui":
        o += ["<h2>3%s. Đặt vào cảnh game (không phải UI)</h2>" % ("b" if use == "cả hai" else ""), ol(wo)]
    if [s for s in S if s["skins"] and "default" not in s["skins"]]:
        o.append("<div class=warn>%s</div>" % rich("Nhân vật này chia skin: phải chọn **Initial Skin** (%s), để trống sẽ không thấy hình." % ", ".join("`%s`" % k for k in one["skins"])))
    if info.get("steps"):
        o += ["<h2>Riêng cho bản này</h2>", ol(info["steps"])]
    R = anim_rows(S, info)
    o += ["<h2>4. Các anim có trong file</h2>", table(["File", "Tên anim", "Độ dài", "Cách phát", "Track", "Dùng khi"], [r[:6] for r in R])]
    code = info.get("code")
    if not code:
        comp = "SkeletonAnimation" if use == "world" else "SkeletonGraphic"
        L = next((r[7] for r in R if r[6]), None)
        once = next((r[7] for r in R if not r[6]), None)
        body = ["using UnityEngine;", "using Spine.Unity;", "", "public class %sView : MonoBehaviour" % re.sub(r"\W", "", one["name"]).capitalize(), "{", "    public %s spine;   // kéo object Spine vào ô này" % comp, ""]
        if L:
            body += ["    void Start() { spine.AnimationState.SetAnimation(0, \"%s\", true); }" % L]
        if once:
            body += ["", "    public void Play()", "    {", "        spine.AnimationState.SetAnimation(0, \"%s\", false);" % once] + (["        spine.AnimationState.AddAnimation(0, \"%s\", true, 0);   // xong thì về %s" % (L, L)] if L else []) + ["    }"]
        code = "\n".join(body + ["}"])
    o += ["<h2>5. Gọi anim bằng code (gửi cho lập trình viên)</h2>", "<pre>%s</pre>" % E(code)]
    bad = [["Báo lỗi đỏ khi import, nhắc tới version", "Cài sai bản spine-unity. Xoá thư mục `Assets/Spine`, cài lại đúng %s." % major],
           ["Không thấy file `_SkeletonData`", "Thiếu một trong ba loại file, hoặc `.atlas.txt` bị đổi đuôi. Kéo lại cả thư mục."],
           ["Viền đen, viền trắng quanh hình", ("Chọn file `.png`: **sRGB** và **Alpha Is Transparency** đều phải **tắt**; Material: **Straight Alpha Texture** **tắt**. Vẫn bị thì xem Color Space ở mục 1."
                                              if pma else "Chọn file `.png`: **Alpha Is Transparency** phải **bật**; Material: **Straight Alpha Texture** **bật**.")],
           ["Quá to hoặc quá nhỏ", "UI: chỉnh **Scale** của object. Trong cảnh game: chọn `_SkeletonData`, chỉnh ô **Scale** (mặc định 0.01, tức 100 px = 1 đơn vị)."],
           ["Hình bị mờ", "Chọn `.png`, tăng **Max Size** cho bằng cỡ ảnh, thử **Compression: None** rồi bấm **Apply**."]]
    if use != "world":
        bad.append(["Mờ dần UI (CanvasGroup) thì hình bị sáng loá", "Trong SkeletonGraphic, mục **Advanced**: bật **CanvasGroup Compatible** rồi bấm **Detect** ở cạnh Material."])
    bad.append(["Nhận bản sửa mới", "Chép đè lên file cũ, giữ nguyên tên và thư mục. Không xoá rồi kéo lại, mất liên kết."])
    return o + ["<h2>6. Gặp lỗi thì xem đây</h2>", table(["Bạn thấy", "Cách sửa"], bad)]


def anims_table(S, info, no):
    return ["<h2>%d. Các anim có trong file</h2>" % no, table(["File", "Tên anim", "Độ dài", "Cách phát", "Track", "Dùng khi"], [r[:6] for r in anim_rows(S, info)])]


def godot_spine(S, info):
    n = S[0]["name"]
    L = next((r[7] for r in anim_rows(S, info) if r[6]), None) or list(S[0]["anims"])[0]
    code = info.get("code") or "extends SpineSprite   # gắn vào chính node SpineSprite\n\nfunc _ready():\n    get_animation_state().set_animation(\"%s\", true, 0)   # tên, lặp, track" % L
    return ["<h2>1. Cài bộ chạy Spine cho Godot (mỗi project chỉ làm một lần)</h2>",
            ol(["Đóng Godot. Giải nén file `%s` **mình gửi kèm**, chép **cả thư mục `bin`** vào thư mục gốc của project, cạnh file `project.godot`." % os.path.basename(KITS["godot"]).replace(".zip", "-may-tinh.zip"),
                "Mở lại project. Bấm **+** trong bảng Scene, gõ `Spine`: thấy **SpineSprite** là cài được.",
                "Bản này cho **Godot 4**, dùng với GDScript. Project dùng C# thì phải lấy bản Godot riêng ở https://esotericsoftware.com/spine-godot."]),
            "<h2>2. Đưa file vào project</h2>",
            ol(["Cài xong mục 1 rồi mới kéo **cả thư mục** (`.spine-json`, `.atlas`, `.png`) vào bảng **FileSystem**. Không đổi tên file.",
                "Chuột phải thư mục đó, chọn `Create New > Resource...`, tìm **SpineSkeletonDataResource**, lưu tên `%s.tres`." % n,
                "Bấm đúp `%s.tres`: ô **Atlas Res** kéo `%s` vào, ô **Skeleton File Res** kéo `%s` vào. Mỗi nhân vật / file làm một `.tres`." % (n, S[0]["atlas"], S[0]["file"])]),
            "<h2>3. Đặt vào cảnh</h2>",
            ol(["Bấm **+**, thêm node **SpineSprite**.", "Ô **Skeleton Data Res**: kéo `%s.tres` vào, hình hiện ngay trong khung." % n,
                "Xem thử: mục **Preview** của SpineSprite, chọn anim. Chạy trong game thì dùng code ở mục 5."]
               + (["Dùng ở UI: SpineSprite là node 2D, đặt nó làm con của một **Control** rồi chỉnh vị trí tới chỗ cần."] if info.get("use") != "world" else []))] + (
            ["<h2>Riêng cho bản này</h2>", ol(info["steps"])] if info.get("steps") else []) + anims_table(S, info, 4) + [
            "<h2>5. Gọi anim bằng code</h2>", "<pre>%s</pre>" % E(code),
            "<h2>6. Gặp lỗi thì xem đây</h2>", table(["Bạn thấy", "Cách sửa"], [
                ["Không có SpineSprite", "Thư mục `bin` đặt sai chỗ (phải cạnh `project.godot`), hoặc chưa mở lại Godot."],
                ["Báo `No loader found` khi mở `.atlas`", "File được kéo vào trước khi cài Spine. Đóng rồi mở lại project để Godot nhập lại."],
                ["Viền đen quanh hình", "Lấy nhầm gói cho Unity (Premultiplied Alpha). Dùng đúng gói cho Godot."],
                ["Không thấy hình", "Kiểm hai ô **Atlas Res** và **Skeleton File Res**. Gốc của hình thường ở chân nhân vật, dời node vào giữa khung."],
                ["Nhận bản sửa mới", "Chép đè file cũ, giữ nguyên tên. Godot tự nhập lại."]])]


def unreal_spine(S, info):
    n = S[0]["name"]
    return ["<h2>1. Cài bộ chạy Spine cho Unreal (mỗi project chỉ làm một lần, nên nhờ lập trình viên)</h2>",
            ol(["Project phải là loại **C++**. Project chỉ có Blueprint: chọn `Tools > New C++ Class...`, tạo một class trống. Máy cần cài **Visual Studio**.",
                "Tải bộ mã **đúng nhánh 4.2**: https://github.com/EsotericSoftware/spine-runtimes/archive/refs/heads/4.2.zip.",
                "Đóng Unreal. Chép thư mục `spine-ue/Plugins` vào thư mục gốc của project.",
                "Chép thư mục `spine-cpp/spine-cpp` vào `Plugins/SpinePlugin/Source/SpinePlugin/Public/`. **Quên bước này là không biên dịch được.**",
                "Thêm `\"SpinePlugin\"` vào `PublicDependencyModuleNames` trong file `.Build.cs`, rồi mở lại project, đồng ý biên dịch."]),
            "<h2>2. Đưa file vào project</h2>",
            ol(["Trong **Content Browser** bấm **Import**, chọn `%s` và `%s` (ảnh `.png` để cùng thư mục, Unreal tự lấy)." % (S[0]["file"], S[0]["atlas"]),
                "Unreal tạo ra một asset Skeleton Data, một asset Atlas, và texture trong thư mục `Textures`. **Không đổi tên file cho trùng nhau**, từ Unreal 5.3 sẽ không nhập được."]),
            "<h2>3. Đặt vào cảnh</h2>",
            ol((["**UI:** trong Widget Blueprint thêm **Spine Widget**, điền ô **Atlas** và **Skeleton Data**."] if info.get("use") != "world" else []) + (
                ["**Cảnh game:** tạo Actor trống, thêm **Spine Skeleton Animation** rồi thêm **Spine Skeleton Renderer**. Ở Spine Skeleton Animation điền **Atlas** và **Skeleton Data**."] if info.get("use") != "ui" else []) + [
                "Xem thử: gõ tên anim vào ô **Preview Animation**. Xem xong thì xoá đi.",
                "Chạy trong game: trong Blueprint, từ **Event BeginPlay** gọi node **Set Animation** (Track Index, Animation Name, Loop). Nối anim tiếp theo bằng **Add Animation**."])] + (
            ["<h2>Riêng cho bản này</h2>", ol(info["steps"])] if info.get("steps") else []) + anims_table(S, info, 4) + (
            ["<h2>5. Gọi anim bằng code</h2>", "<pre>%s</pre>" % E(info["code"])] if info.get("code") else []) + [
            "<h2>Gặp lỗi thì xem đây</h2>", table(["Bạn thấy", "Cách sửa"], [
                ["Không biên dịch được, báo thiếu `spine/...`", "Thiếu thư mục `spine-cpp` ở mục 1, bước 4."],
                ["Import mà chỉ ra một asset", "File JSON và atlas trùng tên. Giữ nguyên tên trong gói."],
                ["Viền đen quanh hình", "Lấy nhầm gói cho Unity (Premultiplied Alpha). Dùng đúng gói cho Unreal."],
                ["Nhận bản sửa mới", "Chép đè file nguồn, bấm đồng ý khi Unreal hỏi nhập lại."]]),
            "<div class=warn>%s</div>" % rich("Phần Unreal viết theo tài liệu chính thức, mình **chưa chạy thử** trong Unreal. Vướng chỗ nào nhắn mình ngay.")]


def unity_fbx(files, info):
    A = info.get("anims") or sys.exit("fbx: info.json phải có anims {tên: {frames, loop, note}}")
    hum = info.get("rig", "generic")
    return ["<h2>1. Đưa file vào Unity</h2>", ol(["Kéo file `.fbx` (và thư mục texture nếu có) vào một thư mục trong `Assets`.",
            "Chọn file FBX, tab **Rig**: **Animation Type** = **%s**, bấm **Apply**.%s" % (hum.capitalize(), " File chỉ có anim: **Avatar Definition** = **Copy From Other Avatar**, chọn Avatar của file model." if info.get("anim_only") else ""),
            "Tab **Animation**: chọn từng clip, tích **Loop Time** cho clip lặp (bảng dưới), bấm **Apply**."]),
            "<h2>2. Các clip</h2>", table(["Clip", "Độ dài", "Cách phát", "Dùng khi"], [["`%s`" % n, "%s frame" % a.get("frames", "?"), "Lặp (bật Loop Time)" if a.get("loop") else "Phát một lần", a.get("note", "")] for n, a in A.items()]),
            "<h2>3. Cho nhân vật chạy anim</h2>", ol(["Kéo model vào **Scene**.", "Chuột phải trong Project, chọn `Create > Animator Controller`, mở ra rồi kéo các clip vào. Clip đầu tiên (màu cam) là clip chạy mặc định.",
            "Kéo Animator Controller vào ô **Controller** của component **Animator** trên model. Bấm **Play**."])] + (["<h2>Riêng cho bản này</h2>", ol(info["steps"])] if info.get("steps") else []) + [
            "<h2>4. Gặp lỗi thì xem đây</h2>", table(["Bạn thấy", "Cách sửa"], [["Nhân vật đứng dang tay, không cử động", "Chưa gắn Animator Controller, hoặc **Animation Type** của model và file anim khác nhau."],
            ["Anim chạy một lần rồi đứng", "Chưa bật **Loop Time** ở tab Animation."], ["Nhân vật màu hồng / trắng", "Mất material: tab **Materials**, bấm **Extract Materials**, rồi gắn lại texture."],
            ["Quá to hoặc quá nhỏ", "Tab **Model**: chỉnh **Scale Factor**, bấm **Apply**."], ["Nhân vật trôi khỏi chỗ", "Animator: tắt **Apply Root Motion**."]])]


def build(kind, files, info, image):
    S = [read_spine(f) for f in files] if kind == "spine" else []
    title = info.get("title") or " + ".join(os.path.splitext(os.path.basename(f))[0] for f in files)
    b = ["<h1>Hướng dẫn cài vào game: %s</h1>" % E(title)]
    if S:
        b.append("<p class=sub>Spine %s · %s · %s</p>" % (E(S[0]["ver"]), ", ".join("%s %d×%d" % (E(s["name"]), s["w"], s["h"]) for s in S), "Premultiplied Alpha" if S[0]["pma"] else "Straight Alpha"))
    if image:
        m = mimetypes.guess_type(image)[0] or "image/png"
        b.append("<img class=hero src='data:%s;base64,%s'><p class=cap>Cài đúng thì bạn sẽ thấy hình như thế này.</p>" % (m, base64.b64encode(open(image, "rb").read()).decode()))
    b += ["<div class=warn>%s</div>" % rich(n) for n in info.get("notes", [])]
    rows = [["`%s`, `%s`, %s" % (s["file"], s["atlas"], ", ".join("`%s`" % p for p in s["pages"])), "Đưa vào game, đi theo bộ, không tách rời"] for s in S] or [["`%s`" % os.path.basename(f), "Đưa vào game"] for f in files]
    b += ["<h2>Trong gói có gì</h2>", table(["File", "Dùng để"], rows + info.get("extra_files", []))]
    eng = info.get("engine", "unity").lower()
    if S and eng in ("godot", "unreal") and S[0]["pma"]:
        sys.exit("%s không nhận Premultiplied Alpha: đóng gói bằng tools/spine/engine_pack.py --engine %s trước." % (eng, eng))
    if S and eng == "godot" and not S[0]["file"].endswith(".spine-json"):
        sys.exit("Godot cần file .spine-json: đóng gói bằng tools/spine/engine_pack.py --engine godot trước.")
    if eng == "unity":
        b += unity_spine(S, info) if kind == "spine" else unity_fbx(files, info)
    elif kind == "spine" and eng in ("godot", "unreal"):
        b += godot_spine(S, info) if eng == "godot" else unreal_spine(S, info)
    else:
        if not info.get("steps"):
            sys.exit("Chưa có mẫu cho engine này: tra tài liệu runtime của engine đó rồi viết từng bước vào info.json 'steps'.")
        b += ["<h2>Các bước với %s</h2>" % E(info["engine"]), ol(info["steps"])]
        if S:
            b += ["<h2>Các anim có trong file</h2>", table(["File", "Tên anim", "Độ dài", "Cách phát", "Track", "Dùng khi"], [r[:6] for r in anim_rows(S, info)])]
    b.append("<p class=sub>%s</p>" % rich("Vướng bước nào, chụp màn hình gửi vào thread của việc và tag @animationa, ghi rõ đang ở bước mấy."))
    return "<!doctype html><html lang=vi><meta charset=utf-8><title>Hướng dẫn cài: %s</title><style>%s</style><body>%s</body></html>" % (E(title), CSS, "".join(b))


def to_pdf(src, out):
    exe = next((p for p in [shutil.which(x) for x in ("google-chrome", "chromium", "chromium-browser", "chrome", "msedge")] + [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"] if p and os.path.isfile(p)), None)
    if not exe:
        return False
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-first-run", "--user-data-dir=" + t, "--no-pdf-header-footer", "--print-to-pdf=" + os.path.abspath(out), "file://" + os.path.abspath(src)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
    return os.path.isfile(out)


def names_in(p):
    if os.path.isdir(p):
        return [f for _, _, fs in os.walk(p) for f in fs]
    if zipfile.is_zipfile(p):
        return [os.path.basename(n) for n in zipfile.ZipFile(p).namelist()]
    return [os.path.basename(p)]


def jsons_in(p):
    if os.path.isdir(p):
        return [(f, open(os.path.join(d, f), encoding="utf-8").read(3000)) for d, _, fs in os.walk(p) for f in fs if f.endswith(".json") and f[:-5] + ".atlas.txt" in fs]
    if zipfile.is_zipfile(p):
        z = zipfile.ZipFile(p)
        n = set(z.namelist())
        return [(f, z.open(f).read(3000).decode("utf-8", "ignore")) for f in n if f.endswith(".json") and f[:-5] + ".atlas.txt" in n]
    return []


def engine_of(p):
    """engine của gói cho game, để gửi kèm bộ cài; '' nếu không cần."""
    n = [x.lower() for x in names_in(p)]
    if any(x.startswith("spine-unity") or x.startswith("spine-godot") for x in n):
        return ""   # bộ cài đã nằm trong gói
    return "unity" if any(x.endswith(".atlas.txt") for x in n) else "godot" if any(x.endswith(".spine-json") for x in n) else ""


def is_game(p):
    return any(x.lower().endswith((".atlas.txt", ".atlas", ".skel.bytes", ".skel", ".spine-json", ".fbx")) for x in names_in(p))


def check(p):
    """'' nếu ổn; không thì câu nói thiếu gì. Chỉ đòi hướng dẫn với gói đưa vào game (atlas Spine, FBX)."""
    n = [x.lower() for x in names_in(p)]
    if is_game(p) and not any(re.match(r"huong_dan_setup.*\.(pdf|html)$", x) for x in n):
        return "Bản giao thiếu HUONG_DAN_SETUP.pdf (cách cài vào game). Tạo bằng tools/setup_doc.py, đóng vào gói rồi gửi lại."
    for f, t in jsons_in(p):   # chỉ JSON đi cùng atlas (bản cho game)
        if '"skeleton"' in t[:3000] and not re.search(r'"hash"\s*:\s*"[^"]+"', t[:3000]):
            return "%s thiếu skeleton.hash: Unity không đọc được. Chạy lại tools/setup_doc.py spine (tự thêm), rồi đóng gói lại." % f
    return ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=["spine", "fbx", "check", "runtime"])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out")
    ap.add_argument("--info")
    ap.add_argument("--image")
    a = ap.parse_args()
    if a.kind == "check":
        m = [r for r in map(check, a.files) if r]
        print("\n".join(m) or "đủ hướng dẫn")
        return sys.exit(1 if m else 0)
    if not a.out:
        ap.error("thiếu --out")
    if a.kind == "runtime":
        os.makedirs(a.out, exist_ok=True)
        for e in a.files:
            [print("->", shutil.copy(q, a.out), "%.1f MB" % (os.path.getsize(q) / 2 ** 20)) for q, _ in kits(e)]
        return
    info = json.load(open(a.info, encoding="utf-8")) if a.info else {}
    h = build(a.kind, a.files, info, a.image)
    if a.out.lower().endswith(".html"):
        open(a.out, "w", encoding="utf-8").write(h)
        return print("->", a.out)
    with tempfile.TemporaryDirectory() as t:
        f = os.path.join(t, "d.html")
        open(f, "w", encoding="utf-8").write(h)
        if to_pdf(f, a.out):
            return print("->", a.out)
    a.out = a.out[:-4] + ".html"
    open(a.out, "w", encoding="utf-8").write(h)
    print("Không có Chrome / Edge để ra PDF ->", a.out)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
