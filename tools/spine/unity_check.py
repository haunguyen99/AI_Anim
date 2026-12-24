"""Mở thử bản giao Spine trong UNITY THẬT trước khi gửi: đọc được không, đủ anim không, chụp mỗi anim một hình (UI, màu Gamma).
Có vì 2026-12-24 một bản tự đóng gói đã giao xong mới biết Unity không đọc được (thiếu skeleton.hash), còn Spine Live vẫn chạy bình thường.

  python -I tools/spine/unity_check.py <file.json> [<file2.json> ...] --out <thư mục ảnh> [--unity <đường dẫn Unity>]
Cần: Unity 2022.3 trở lên trên máy. Lần đầu tự tải spine-unity 4.2 (11 MB, trang chính thức) và tạo project thử ở work/store/unity_check (vài phút), sau đó ~30 giây.
Thoát 0 = đạt, 1 = có lỗi, 2 = máy không có Unity (ghi "chưa kiểm trong Unity" khi báo).
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
PROJ = os.path.join(ROOT, "work", "store", "unity_check")
PKG = "https://esotericsoftware.com/files/runtimes/unity/spine-unity-4.2-2026-10-29.unitypackage"
MODS = ["ui", "physics", "physics2d", "animation", "audio", "imageconversion", "imgui", "uielements", "unitywebrequest", "unitywebrequesttexture", "jsonserialize"]
CS = r"""using System.IO; using UnityEditor; using UnityEngine; using UnityEngine.UI; using Spine.Unity;
public static class DeliveryCheck {
  public static void Run() {
    PlayerSettings.colorSpace = ColorSpace.Gamma; AssetDatabase.Refresh();
    var mat = AssetDatabase.LoadAssetAtPath<Material>("Assets/Spine/Runtime/spine-unity/Materials/UI-PMATexture/SkeletonGraphicDefault.mat");
    foreach (var p in Directory.GetFiles("Assets/Check", "*.json")) {
      var n = Path.GetFileNameWithoutExtension(p); var d = AssetDatabase.LoadAssetAtPath<SkeletonDataAsset>("Assets/Check/" + n + "_SkeletonData.asset");
      var s = d ? d.GetSkeletonData(false) : null;
      if (s == null) { Debug.Log("KQ|" + n + "|HONG|"); continue; }
      int W = Mathf.Clamp((int)s.Width, 64, 4096), H = Mathf.Clamp((int)s.Height, 64, 4096);   // khung lấy từ skeleton, 1 px = 1 đơn vị canvas
      var cam = new GameObject("cam").AddComponent<Camera>(); cam.orthographic = true; cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(.15f, .22f, .3f);
      var rt = new RenderTexture(W, H, 24); cam.targetTexture = rt;
      var c = new GameObject("Canvas").AddComponent<Canvas>(); c.renderMode = RenderMode.ScreenSpaceCamera; c.worldCamera = cam; c.planeDistance = 10;
      var g = SkeletonGraphic.NewSkeletonGraphicGameObject(d, c.transform, mat); g.allowMultipleCanvasRenderers = true;
      var r = g.rectTransform; r.anchorMin = r.anchorMax = r.pivot = new Vector2(.5f, .5f); r.anchoredPosition = new Vector2(-(s.X + s.Width / 2), -(s.Y + s.Height / 2));
      if (s.DefaultSkin == null && s.Skins.Count > 0) g.initialSkinName = s.Skins.Items[0].Name;
      foreach (var a in s.Animations) {
        g.Initialize(true); g.AnimationState.SetAnimation(0, a, false); g.Update(a.Duration / 2); g.LateUpdate(); g.Rebuild(CanvasUpdate.PreRender);
        Canvas.ForceUpdateCanvases(); cam.Render(); RenderTexture.active = rt; var t = new Texture2D(W, H, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, W, H), 0, 0); t.Apply();
        File.WriteAllBytes("Out/" + n + "_" + a.Name.Replace("/", "_") + ".png", t.EncodeToPNG()); Debug.Log("KQ|" + n + "|" + a.Name + "|" + a.Duration.ToString(System.Globalization.CultureInfo.InvariantCulture));
      }
      Object.DestroyImmediate(c.gameObject); Object.DestroyImmediate(cam.gameObject);
    }
    Debug.Log("KQ|XONG||");
  }
}
"""


def find_unity():
    c = glob.glob(os.path.expanduser("~/Unity/Hub/Editor/*/Editor/Unity")) + glob.glob(r"C:\Program Files\Unity\Hub\Editor\*\Editor\Unity.exe")
    c = [p for p in c if int(re.search(r"Editor[\\/](\d+)", p).group(1)) >= 2022]
    return min(c, key=lambda p: [int(x) for x in re.findall(r"\d+", re.search(r"Editor[\\/]([^\\/]+)", p).group(1))]) if c else None


def run(exe, *a):
    log = os.path.join(PROJ, "check.log")
    r = subprocess.run([exe, "-batchmode", "-quit", "-projectPath", PROJ, "-logFile", log, *a], timeout=900)
    return r.returncode, open(log, encoding="utf-8", errors="replace").read()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--unity", default=os.environ.get("UNITY_EXE"))
    a = ap.parse_args()
    exe = a.unity or find_unity()
    if not exe:
        print("Máy không có Unity 2022.3+: CHƯA kiểm trong Unity.")
        return 2
    A = os.path.join(PROJ, "Assets")
    if not os.path.isdir(os.path.join(A, "Spine", "Runtime")):
        os.makedirs(A, exist_ok=True)
        os.makedirs(os.path.join(PROJ, "Packages"), exist_ok=True)
        json.dump({"dependencies": dict({"com.unity.ugui": "1.0.0"}, **{"com.unity.modules." + m: "1.0.0" for m in MODS})}, open(os.path.join(PROJ, "Packages", "manifest.json"), "w"))
        pk = os.path.join(PROJ, "spine-unity-4.2.unitypackage")
        if not os.path.isfile(pk):
            urllib.request.urlretrieve(PKG, pk)
        rc, t = run(exe, "-importPackage", pk)
        if rc:
            sys.exit("Không cài được spine-unity vào project thử: xem %s/check.log" % PROJ)
    for d in (os.path.join(A, "Check"), os.path.join(PROJ, "Out")):   # hai thư mục do công cụ này tự tạo, làm mới mỗi lần
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(d)
    os.makedirs(os.path.join(A, "Editor"), exist_ok=True)
    open(os.path.join(A, "Editor", "DeliveryCheck.cs"), "w", encoding="utf-8").write(CS)
    want = {}
    for f in a.files:
        n = os.path.basename(f)[:-5]
        want[n] = set(json.load(open(f, encoding="utf-8")).get("animations", {}))
        atlas = next((f[:-5] + e for e in (".atlas.txt", ".atlas") if os.path.isfile(f[:-5] + e)), None)
        if not atlas:
            sys.exit("Không thấy atlas cạnh %s" % f)
        for p in [f, atlas] + [os.path.join(os.path.dirname(f), g) for g in re.findall(r"^(\S.*\.png)\s*$", open(atlas, encoding="utf-8").read(), re.M)]:
            shutil.copy(p, os.path.join(A, "Check"))
    rc, t = run(exe, "-executeMethod", "DeliveryCheck.Run")
    if "KQ|" not in t and "error CS" not in t:   # Unity đôi khi thoát sớm mà không chạy gì (gặp 1 lần 2026-12-24)
        rc, t = run(exe, "-executeMethod", "DeliveryCheck.Run")
    got = {}
    for n, k, v in re.findall(r"^KQ\|([^|]*)\|([^|]*)\|(.*)$", t, re.M):
        got.setdefault(n, {})[k] = v
    os.makedirs(a.out, exist_ok=True)
    for p in glob.glob(os.path.join(PROJ, "Out", "*.png")):
        shutil.copy(p, a.out)
    ok = "XONG" in got
    from PIL import Image, ImageStat
    for p in sorted(glob.glob(os.path.join(PROJ, "Out", "*.png"))):
        if max(ImageStat.Stat(Image.open(p).convert("RGB")).stddev) < 1.5:
            ok = False
            print("LỖI ảnh trống: %s (Unity đọc được nhưng không thấy hình)" % os.path.basename(p))
    for n, w in want.items():
        g = got.get(n, {})
        if not g or "HONG" in g:
            ok = False
            m = re.search(r"Error reading skeleton JSON file.*?%s_SkeletonData\s*\n(.*)" % re.escape(n), t)
            print("LỖI %s: Unity không đọc được. %s" % (n, m.group(1).strip() if m else "Xem %s/check.log" % PROJ))
        elif w - set(g):
            ok = False
            print("LỖI %s: thiếu anim %s" % (n, ", ".join(sorted(w - set(g)))))
        else:
            print("OK %s: %s" % (n, ", ".join("%s %.2fs" % (k, float(v)) for k, v in g.items())))
    if re.search(r"error CS\d+", t):
        ok = False
        print("LỖI biên dịch: xem %s/check.log" % PROJ)
    print("KẾT QUẢ:", "đạt, mở từng ảnh trong %s để xem hình đúng chưa" % a.out if ok else "CÓ LỖI, chưa được giao")
    return 0 if ok else 1


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(main())
