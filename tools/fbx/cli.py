"""Đầu mối dòng lệnh thống nhất cho pipeline FBX → Unity (skill /fbx_export).

Cách dùng:
  python -I tools/fbx/cli.py check <file.fbx> [--kind base|anim|auto]
  python -I tools/fbx/cli.py fix-unity <in.fbx> <out.fbx> [--anim-only] [--rot] [--strip-anim]
  python -I tools/fbx/cli.py root-fix <in.fbx> <out.fbx> [mesh]
  python -I tools/fbx/cli.py rebind <tham số cho fbx_rebind.py...>
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)


def is_ascii_fbx(path):
    with open(path, "rb") as f:
        head = f.read(64)
    return not head.startswith(b"Kaydara FBX Binary")


def cmd_check(args):
    path = os.path.abspath(args.fbx)
    if not os.path.isfile(path):
        print(f"LỖI: không tìm thấy file {path}")
        return 1

    fmt = "ASCII" if is_ascii_fbx(path) else "Binary"
    errors = 0
    print(f"=== KIỂM FBX ({fmt}): {os.path.basename(path)} ===")

    if fmt == "ASCII":
        txt = open(path, encoding="utf-8", errors="replace").read()
        meshes = re.findall(r'Model:\s+\d+,\s+"Model::([^"]+)",\s+"Mesh"', txt)
        limbs = re.findall(r'Model:\s+\d+,\s+"Model::([^"]+)",\s+"LimbNode"', txt)
        bind_poses = len(re.findall(r'Pose:\s+\d+,\s+"Pose::[^"]*",\s+"BindPose"', txt))
        curves = len(re.findall(r'AnimationCurve:\s+\d+', txt))
        unit_m = re.search(r'"UnitScaleFactor",\s*"double",\s*"Number",\s*"",\s*([0-9.eE+-]+)', txt)
        unit = unit_m.group(1) if unit_m else "không rõ"
    else:
        import fbxanim
        models, curves_map = fbxanim.load(path)
        meshes = [m["name"] for m in models.values() if m["type"] == "Mesh"]
        limbs = [m["name"] for m in models.values() if m["type"] == "LimbNode"]
        bind_poses = -1  # binary: kiểm chi tiết qua fbx_root_skin / Unity
        curves = sum(len(v) for v in curves_map.values())
        unit = "binary"

    kind = args.kind
    if kind == "auto":
        kind = "base" if meshes else "anim"
    print(f"Phân loại: {kind.upper()} | Mesh: {len(meshes)} | Xương: {len(limbs)} | Đường cong anim: {curves} | UnitScale: {unit}")

    if kind == "base":
        if not meshes:
            print("LỖI  | Base không có mesh nào")
            errors += 1
        if curves > 0:
            print(f"CẢNH BÁO | Base vẫn còn {curves} đường cong animation (nên lọc bằng fbx_strip_anim.py)")
        if fmt == "ASCII" and bind_poses == 0:
            print("LỖI  | Base ASCII thiếu BindPose (chạy fix-unity hoặc fbx_add_bindpose.py)")
            errors += 1
        if fmt == "Binary":
            rc = subprocess.call([sys.executable, "-I", os.path.join(HERE, "fbx_root_skin.py"), "check", path])
            if rc != 0:
                print("LỖI  | Joint root đang có skin (chạy: tools/fbx/cli.py root-fix <in> <out>)")
                errors += 1
    else:
        if meshes:
            print(f"LỖI  | File Anim vẫn còn {len(meshes)} mesh ({', '.join(meshes[:5])}) — cần xuất --anim-only")
            errors += 1
        if curves == 0:
            print("LỖI  | File Anim không có đường cong animation nào")
            errors += 1

    print("KẾT QUẢ:", "ĐẠT" if errors == 0 else f"CÓ {errors} LỖI CẦN SỬA")
    return 1 if errors else 0


def cmd_fix_unity(args):
    src = os.path.abspath(args.src)
    dst = os.path.abspath(args.dst)
    if not is_ascii_fbx(src):
        print("Lưu ý: fix-unity dùng cho FBX ASCII xuất từ Frolvy. File này là Binary.")
        return 1

    with tempfile.TemporaryDirectory() as td:
        step1 = os.path.join(td, "keep.fbx")
        keep_cmd = [sys.executable, "-I", os.path.join(HERE, "fbx_ascii_keep.py"), src, step1]
        if args.anim_only:
            keep_cmd.append("--no-meshes")
        rc = subprocess.call(keep_cmd)
        if rc != 0:
            return rc

        cur = step1
        if not args.anim_only:
            bind_script = "fbx_unity_bind_rot.py" if args.rot else "fbx_unity_bind.py"
            step2 = os.path.join(td, "bind.fbx")
            rc = subprocess.call([sys.executable, "-I", os.path.join(HERE, bind_script), cur, step2])
            if rc != 0:
                return rc
            cur = step2

        if args.strip_anim:
            rc = subprocess.call([sys.executable, "-I", os.path.join(HERE, "fbx_strip_anim.py"), cur, dst])
            return rc

        os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
        with open(cur, "rb") as fi, open(dst, "wb") as fo:
            fo.write(fi.read())
    print("Đã xuất:", dst)
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "rebind":
        return subprocess.call([sys.executable, "-I", os.path.join(HERE, "fbx_rebind.py"), *argv[1:]])
    if argv and argv[0] == "root-fix":
        return subprocess.call([sys.executable, "-I", os.path.join(HERE, "fbx_root_skin.py"), "fix", *argv[1:]])

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_chk = sub.add_parser("check", help="Kiểm FBX Base hoặc Anim trước khi giao Unity")
    p_chk.add_argument("fbx", help="Đường dẫn file .fbx")
    p_chk.add_argument("--kind", choices=["auto", "base", "anim"], default="auto")
    p_chk.set_defaults(fn=cmd_check)

    p_fix = sub.add_parser("fix-unity", help="Lọc FBX ASCII Frolvy và sửa BindPose cho Unity")
    p_fix.add_argument("src", help="FBX ASCII nguồn")
    p_fix.add_argument("dst", help="FBX đích")
    p_fix.add_argument("--anim-only", action="store_true", help="Bỏ toàn bộ mesh (xuất file anim)")
    p_fix.add_argument("--rot", action="store_true", help="Dùng fbx_unity_bind_rot.py (rig có joint orient)")
    p_fix.add_argument("--strip-anim", action="store_true", help="Xóa toàn bộ clip khỏi file Base")
    p_fix.set_defaults(fn=cmd_fix_unity)

    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    raise SystemExit(main())
