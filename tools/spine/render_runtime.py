"""Vẽ ảnh / video anim Spine bằng runtime Spine 4.2 THẬT trong Chrome ẩn: đủ IK, clipping, đổi ảnh slot, constraint, physics.
Không cần mở trang Spine Live, không cần Spine editor. Skeleton ở thư mục nào cũng được.

  python -I tools/spine/render_runtime.py <json> --anim idle --out demo.mp4                    cả vòng loop
  python -I tools/spine/render_runtime.py <json> --anim idle --out kiem/a --frames 0,30,60-65  ảnh kiem/a_000.png...
  python -I tools/spine/render_runtime.py <json> --anim idle --frames 0,30,60 --sheet s.png --cols 3
  python -I tools/spine/render_runtime.py <json> --seq "idle*2,attack,idle:0-59" --out x.mp4   nhiều đoạn nối tiếp (đổi thẳng, không mix)
  python -I tools/spine/render_runtime.py <json> --anim loop+blink --out x.mp4                 nhiều track chồng nhau, track sau đè track trước
  python -I tools/spine/render_runtime.py --scene canh.json --out x.mp4                        nhiều skeleton, mỗi con nhiều track

Tuỳ chọn: --size WxH · --view x0,y0,x1,y1 (toạ độ skeleton; thu nhỏ lại = soi cận) · --bg "#9cc7d4" | none (nền trong, chỉ cho ảnh)
  · --hide a,b · --only a,b · --skin S · --fps 30 · --once (anim một lần: lấy cả frame cuối) · --burn (ghi số frame lên video) · --jobs 4
Không ghi --view thì tự lấy khung bao mọi frame. Frame đếm từ 0.
Ảnh lấy từ atlas cạnh JSON (<tên>.atlas.txt / .atlas, tự nhận PMA), không có thì từ images/. Chỉ định bằng --atlas / --images.

File --scene (đường dẫn tính từ chỗ file đó):
{"size": [1920, 1070], "view": [-960, 0, 960, 1070], "bg": "#ff00cc", "fps": 30, "frames": 360,
 "skeletons": [
  {"json": "spine/skeleton.json", "tracks": [{"anim": "idle"}]},
  {"json": "ui/bar.json", "x": 0, "y": 0, "scale": 1, "hide": [], "tracks": [
    {"anim": "loop"},
    {"anim": "fill", "map": [[0, 0], [62, 30], [296, 100]]},          frame video -> frame anim, nội suy mượt (PCHIP)
    {"anim": "complete", "start": 296, "loop": false}]}]}             start / end tính theo frame video, end không gồm
Track còn nhận "range": [a, b] (chỉ lấy đoạn frame a..b của anim), "speed".
Script khác gọi: render(scene, frames) -> list ảnh; scene_of(json, anim, ...) -> scene.
Mỗi đợt vài chục frame chạy trong một Chrome riêng, song song; skeleton có physics thì mỗi đợt mô phỏng lại từ frame 0.
"""
import argparse
import base64
import glob
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
VENDOR = os.path.join(ROOT, "tools", "spine_live", "vendor", "spine-player.min.js")
QUIET = 90   # giây không có frame mới thì coi như treo

PAGE = r"""<!doctype html><meta charset=utf-8><canvas id=c></canvas><script src=/spine.js></script><script>
const post=async(u,b)=>{for(let k=0;;k++){try{return await fetch(u,{method:'POST',body:b})}catch(e){if(k>8)throw e;await new Promise(r=>setTimeout(r,300))}}};
const J=location.search.slice(1);window.onerror=m=>post('/err?'+J,''+m);
(async()=>{try{
const C=await(await fetch('/cfg?'+J)).json(),c=document.getElementById('c');c.width=C.size[0];c.height=C.size[1];
const gl=new spine.ManagedWebGLRenderingContext(c,{alpha:!C.bg||C.mode=='probe',preserveDrawingBuffer:true}),am=new spine.AssetManager(gl,'/'),g=gl.gl;
C.skeletons.forEach((k,i)=>{am.loadTextureAtlas(i+'/a/skeleton.atlas');am.loadText(i+'/j/skeleton.json')});
while(!am.isLoadingComplete())await new Promise(r=>setTimeout(r,30));
if(am.hasErrors())throw 'không nạp được: '+JSON.stringify(am.getErrors());
const K=C.skeletons.map((k,i)=>{
  const d=new spine.SkeletonJson(new spine.AtlasAttachmentLoader(am.get(i+'/a/skeleton.atlas'))).readSkeletonData(am.get(i+'/j/skeleton.json')),sk=new spine.Skeleton(d);
  if(k.skin){if(!d.findSkin(k.skin))throw 'không có skin '+k.skin;sk.setSkinByName(k.skin)}else if(!d.defaultSkin&&d.skins.length)sk.setSkin(d.skins[0]);
  for(const s of(k.hide||[]).concat(k.only||[]))if(!d.findSlot(s))throw 'không có slot '+s;
  const T=k.tracks.map(t=>{const an=d.findAnimation(t.anim);if(!an)throw 'không có anim '+t.anim+' (có: '+d.animations.map(a=>a.name).join(', ')+')';return{...t,an}});
  sk.setToSetupPose();sk.x=k.x||0;sk.y=k.y||0;sk.scaleX=sk.scaleY=k.scale||1;return{k,d,sk,T}});
const phys=K.some(o=>(o.d.physicsConstraints||[]).length),fps=C.fps;
const when=(t,f)=>{if(t.times)return t.times[Math.min(f,t.times.length-1)];
  let r=(f-(t.start||0))*(t.speed||1),a=t.range?t.range[0]:0,D=t.an.duration*fps;if(Math.abs(D-Math.round(D))<1e-3)D=Math.round(D);
  const n=t.range?t.range[1]-a+1:D;if(t.loop!==false&&n>0)r%=n;else r=Math.min(r,t.range?t.range[1]-a:D);return(a+r)/fps};
const pose=(f,dt)=>{for(const o of K){const{sk,k,T}=o;sk.setToSetupPose();
  if(f>=0){let n=0;for(const t of T){if(f<(t.start||0)||(t.end!=null&&f>=t.end))continue;t.an.apply(sk,0,when(t,f),false,[],1,n++?spine.MixBlend.replace:spine.MixBlend.setup,spine.MixDirection.mixIn)}}
  for(const s of sk.slots)if((k.hide||[]).includes(s.data.name)||(k.only&&!k.only.includes(s.data.name)))s.setAttachment(null);
  if(dt)sk.update(dt);sk.updateWorldTransform(spine.Physics.update)}};
let at=-1;const go=f=>{if(!phys||f<0)return pose(f,0);if(f<at)at=-1;while(at<f){at++;pose(at,1/fps)}};
const V=C.view,R=new spine.SceneRenderer(c,gl,false),bg=C.bg||[0,0,0,0];
const cam=(q)=>{g.viewport(0,0,c.width,c.height);g.clearColor(...q);g.clear(g.COLOR_BUFFER_BIT);R.camera.position.x=(V[0]+V[2])/2;R.camera.position.y=(V[1]+V[3])/2;R.camera.setViewport(V[2]-V[0],V[3]-V[1]);R.camera.update()};
const geo=sl=>{const a=sl.getAttachment();if(!a)return null;
  if(a instanceof spine.RegionAttachment){const v=[];a.computeWorldVertices(sl,v,0,2);return{v,t:[0,1,2,2,3,0]}}
  if(a instanceof spine.MeshAttachment){const v=[];a.computeWorldVertices(sl,0,a.worldVerticesLength,v,0,2);return{v,t:a.triangles}}return null};
if(C.mode=='bounds'){let b=[1e9,1e9,-1e9,-1e9];
  for(const f of C.frames){go(f);for(const{sk}of K)for(const s of sk.slots){const q=s.color.a>0&&geo(s);if(q)for(let i=0;i<q.v.length;i+=2){b=[Math.min(b[0],q.v[i]),Math.min(b[1],q.v[i+1]),Math.max(b[2],q.v[i]),Math.max(b[3],q.v[i+1])]}}}
  await post('/data?'+J+'&n=bounds',JSON.stringify(b))}
else if(C.mode=='geo'){for(const f of C.frames){go(f);await post('/data?'+J+'&n=geo_'+f,JSON.stringify(K[0].sk.drawOrder.map(s=>{const q=s.color.a>0&&geo(s);return q?{slot:s.data.name,att:s.getAttachment().name,v:Array.from(q.v)}:null}).filter(Boolean)))}}
else if(C.mode=='probe'){const n=c.width*c.height,px=new Uint8Array(n*4),{sk,k}=K[0];
  for(const f of C.frames){go(f);const own=new Uint16Array(n),cov=new Uint8Array(n),list=[];
    sk.drawOrder.forEach((s,z)=>{const q=geo(s),add=s.data.blendMode==spine.BlendMode.Additive;if(!q||s.color.a<=0)return;
      list.push({slot:s.data.name,i:s.data.index+1,z,add,att:s.getAttachment().name,v:Array.from(q.v),t:Array.from(q.t)});if(add)return;
      cam([0,0,0,0]);R.begin();R.drawSkeleton(sk,k.pma,s.data.index,s.data.index);R.end();g.readPixels(0,0,c.width,c.height,g.RGBA,g.UNSIGNED_BYTE,px);
      const id=s.data.index+1;for(let p=0,a=3;p<n;p++,a+=4){const v=px[a];if(v){if(v>127)own[p]=id;cov[p]=255-(255-cov[p])*(255-v)/255}}});
    await post('/data?'+J+'&n=own_'+f,own.buffer);await post('/data?'+J+'&n=cov_'+f,cov.buffer);await post('/data?'+J+'&n=geo_'+f,JSON.stringify(list))}}
else for(const f of C.frames){go(f);cam(bg);R.begin();for(const{sk,k}of K)R.drawSkeleton(sk,!!k.pma);R.end();
  await post('/data?'+J+'&n=f_'+f,c.toDataURL('image/png'))}   // không dùng toBlob: lúc máy bận nó chờ rảnh mới chạy, chậm 10 lần
await post('/done?'+J,'')}catch(e){post('/err?'+J,''+(e.stack||e))}})()</script>"""


def anim_frames(sk, name, fps=30):
    """số frame của anim (key cuối)."""
    t = 0.0

    def walk(o):
        nonlocal t
        if isinstance(o, dict):
            if isinstance(o.get("time"), (int, float)):
                t = max(t, o["time"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    a = sk.get("animations", {})
    if name not in a:
        raise SystemExit("Không có anim %s (file có: %s)" % (name, ", ".join(a)))
    walk(a[name])
    return round(t * fps)


def frames_of(spec, n):
    if spec in (None, "all"):
        return list(range(n))
    out = []
    for p in str(spec).split(","):
        m = re.fullmatch(r"\s*(\d+)-(\d+)\s*", p)
        out += list(range(int(m[1]), int(m[2]) + 1)) if m else [int(p)]
    return out


def color(s):
    """'#rrggbb' hoặc 'r,g,b' (0..1) -> [r,g,b,1]; none -> None (nền trong)."""
    if s in (None, "none", ""):
        return None
    if isinstance(s, (list, tuple)):
        return [float(x) for x in s][:3] + [1]
    if "," in s:
        return [float(x) for x in s.split(",")][:3] + [1]
    s = s.lstrip("#")
    return [int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)] + [1]


def _names(sk):
    """đường dẫn ảnh mà skeleton dùng; None nếu có sequence (khi đó nạp cả thư mục)."""
    o = set()
    for s in sk.get("skins", []):
        for sl in s.get("attachments", {}).values():
            for k, a in sl.items():
                if a.get("type", "region") not in ("region", "mesh", "linkedmesh"):
                    continue
                if "sequence" in a:
                    return None
                o.add(a.get("path") or a.get("name") or k)
    return o


def _prepare(k, base):
    """điền atlas (chữ), thư mục ảnh và pma cho một skeleton của scene."""
    k = dict(k)
    p = lambda x: os.path.normpath(os.path.join(base, os.path.expanduser(x)))
    k["json"] = p(k["json"])
    if not os.path.isfile(k["json"]):
        raise SystemExit("Không thấy " + k["json"])
    d, n = os.path.split(k["json"])
    raw = json.load(open(k["json"], encoding="utf-8"))
    stem = os.path.join(d, re.sub(r"\.(spine-)?json$", "", n))
    atlas = p(k["atlas"]) if k.get("atlas") else None if k.get("images") else next((stem + e for e in (".atlas.txt", ".atlas") if os.path.isfile(stem + e)), None)
    if atlas:
        k["_atlas"], k["_dir"] = open(atlas, encoding="utf-8-sig").read(), os.path.dirname(atlas)
        k.setdefault("pma", bool(re.search(r"^\s*pma\s*:\s*true", k["_atlas"], re.M)))
    else:
        im = p(k["images"]) if k.get("images") else os.path.normpath(os.path.join(d, raw["skeleton"].get("images") or "./images/"))
        if not os.path.isdir(im):
            im = os.path.join(d, "images")
        if not os.path.isdir(im):
            raise SystemExit("Không thấy atlas hay thư mục images cạnh %s (dùng --atlas / --images)" % k["json"])
        want, t = _names(raw), ""
        if want is None:
            want = {os.path.relpath(f, im).replace(os.sep, "/")[:-4] for f in glob.glob(im + "/**/*.png", recursive=True)}
        miss = [x for x in sorted(want) if not os.path.isfile(os.path.join(im, x + ".png"))]
        if miss:
            raise SystemExit("Thiếu ảnh trong %s: %s" % (im, ", ".join(miss[:12])))
        for x in sorted(want):
            w, h = Image.open(os.path.join(im, x + ".png")).size
            t += "%s.png\nsize:%d,%d\nfilter:Linear,Linear\n%s\nbounds:0,0,%d,%d\n\n" % (x, w, h, x, w, h)
        k["_atlas"], k["_dir"], k["pma"] = t, im, False
    k["_raw"] = raw
    return k


def scene_of(js, anim=None, *, seq=None, once=False, fps=30, **kw):
    """scene một skeleton. anim: 'a' hoặc 'a+b' (nhiều track); seq: 'idle*2,attack:0-40'. kw: skin, hide, only, atlas, images, size, view, bg."""
    js = os.path.abspath(js)
    raw = json.load(open(js, encoding="utf-8"))
    tr = []
    if seq:
        cur = 0
        for p in seq.split(","):
            m = re.fullmatch(r"\s*([^:*]+?)(?::(\d+)-(\d+))?(?:\*(\d+))?\s*", p) or sys.exit("Không hiểu đoạn: " + p)
            n = int(m[3]) - int(m[2]) + 1 if m[2] else anim_frames(raw, m[1], fps)
            t = dict(anim=m[1], start=cur, end=cur + n * int(m[4] or 1))
            if m[2]:
                t["range"] = [int(m[2]), int(m[3])]
            cur = t["end"]
            tr.append(t)
        n = cur
    else:
        names = (anim or next(iter(raw.get("animations") or {}), "")).split("+") if anim != "" else []
        tr = [dict(anim=x, loop=not once) for x in names if x]
        n = max([anim_frames(raw, t["anim"], fps) for t in tr] or [0]) + (1 if once or not tr else 0)
    k = {x: kw.pop(x) for x in ("skin", "hide", "only", "atlas", "images") if kw.get(x)}
    return dict(kw, fps=fps, frames=max(n, 1), skeletons=[dict(k, json=js, tracks=tr)])


def _chrome():
    for p in [os.environ.get("CHROME")] + [shutil.which(x) for x in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge")] + \
            [os.path.join(os.environ.get(e, ""), x) for e in ("ProgramFiles", "ProgramFiles(x86)", "LocalAppData") for x in (r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe")] + \
            ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]:
        if p and os.path.isfile(p):
            return p
    raise SystemExit("Máy này chưa có Chrome / Edge (hoặc đặt biến CHROME=<đường dẫn>).")


class Stage:
    """server cục bộ + Chrome ẩn; run(mode, frames, jobs) -> {tên: bytes}."""

    def __init__(self, scene, base="."):
        s = self.scene = dict(scene)
        s.setdefault("fps", 30)
        s["skeletons"] = [_prepare(k, base) for k in s["skeletons"]]
        need = s.get("frames")
        for k in s["skeletons"]:
            for t in k.get("tracks", []):
                if t.get("map"):
                    from scipy.interpolate import PchipInterpolator
                    x, y = zip(*t["map"])
                    n = int(max(need or 0, x[-1] + 1))
                    f = np.clip(np.arange(n), x[0], x[-1])
                    v = PchipInterpolator(x, y)(f) if len(x) > 1 else np.full(n, y[0])
                    t["times"] = [round(float(q) / s["fps"], 6) for q in v]
        if not need:
            s["frames"] = max([t["end"] if t.get("end") else t.get("start", 0) + (t["map"][-1][0] if t.get("map") else anim_frames(k["_raw"], t["anim"], s["fps"]))
                               for k in s["skeletons"] for t in k.get("tracks", [])] or [1])
        if s.get("bg"):
            s["bg"] = color(s["bg"])
        self.box = {}
        st = self

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def send(self, b, ct="text/plain; charset=utf-8", code=200):
                self.send_response(code)
                self.send_header("Content-Type", ct)
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                self.wfile.write(b)

            def do_GET(self):
                p, _, q = self.path.partition("?")
                p = urllib.parse.unquote(p)
                m = re.fullmatch(r"/(\d+)/([aj])/(.+)", p)
                try:
                    if p == "/":
                        return self.send(PAGE.encode(), "text/html; charset=utf-8")
                    if p == "/spine.js":
                        return self.send(open(VENDOR, "rb").read(), "text/javascript")
                    if p == "/cfg":
                        return self.send(json.dumps(st.box[q]["cfg"]).encode())
                    if m:
                        k = st.scene["skeletons"][int(m[1])]
                        if m[2] == "j":
                            return self.send(open(k["json"], "rb").read())
                        if m[3] == "skeleton.atlas":
                            return self.send(k["_atlas"].encode())
                        f = os.path.normpath(os.path.join(k["_dir"], m[3]))
                        if f.startswith(os.path.normpath(k["_dir"]) + os.sep):
                            return self.send(open(f, "rb").read(), "image/png")
                except (OSError, KeyError, IndexError):
                    pass
                self.send(b"", code=404)

            def do_POST(self):
                b = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                p, _, q = self.path.partition("?")
                j, _, n = q.partition("&n=")
                o = st.box.get(j)
                if o:
                    o["last"] = time.time()
                    if p == "/data":
                        o["out"][n] = b
                    elif p == "/err":
                        o["err"] = b.decode("utf-8", "replace")
                        o["done"].set()
                    elif p == "/done":
                        o["done"].set()
                self.send(b"")
        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        jt = os.path.join(os.environ.get("CLAUDE_JOB_DIR", ""), "tmp")
        self.tmp = tempfile.mkdtemp(prefix="rr_", dir=jt if os.path.isdir(jt) else None)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.srv.shutdown()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _one(self, j, mode, frames):
        s = self.scene
        cfg = {k: s.get(k) for k in ("size", "view", "bg", "fps")}
        cfg.update(mode=mode, frames=frames, skeletons=[{a: b for a, b in k.items() if a[0] != "_"} for k in s["skeletons"]])
        cfg["size"], cfg["view"] = cfg["size"] or [64, 64], cfg["view"] or [0, 0, 1, 1]
        o = self.box[j] = dict(cfg=cfg, out={}, err=None, done=threading.Event(), last=time.time())
        w, h = cfg["size"]
        c = subprocess.Popen([_chrome(), "--headless=new", "--no-sandbox", "--no-first-run", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist",
                              "--window-size=%d,%d" % (w, h), "--user-data-dir=" + os.path.join(self.tmp, "chr_" + j), "http://127.0.0.1:%d/?%s" % (self.srv.server_port, j)],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        while not o["done"].wait(1):
            if time.time() - o["last"] > QUIET:
                o["err"] = "Chrome không trả frame nào trong %d giây" % QUIET
                break
            if c.poll() is not None and time.time() - o["last"] > 5:
                o["err"] = "Chrome tự thoát (mã %s)" % c.returncode
                break
        c.terminate()
        c.wait()

    def run(self, mode, frames, jobs=4):
        n = max(1, min(jobs, -(-len(frames) // 12)))
        size = -(-len(frames) // n)
        ids = ["%s%d_%d" % (mode, time.time_ns() % 10 ** 9, i) for i in range(n)]
        th = [threading.Thread(target=self._one, args=(j, mode, frames[i * size:(i + 1) * size])) for i, j in enumerate(ids)]
        [t.start() for t in th]
        [t.join() for t in th]
        out = {}
        for j in ids:
            o = self.box.pop(j)
            if o["err"]:
                raise SystemExit("LỖI vẽ: " + o["err"][:800])
            out.update(o["out"])
        return out

    def frame_view(self, frames, pad=.04):
        """khung bao mọi frame (thử tối đa 60 frame trải đều), thêm lề."""
        f = sorted(set(frames))
        b = json.loads(self.run("bounds", f[::max(1, len(f) // 60)], 1)["bounds"])
        if b[0] > b[2]:
            raise SystemExit("Không có gì để vẽ (mọi slot trống).")
        m = pad * max(b[2] - b[0], b[3] - b[1])
        return [b[0] - m, b[1] - m, b[2] + m, b[3] + m]

    def fit(self, frames, longest=1080):
        s = self.scene
        if not s.get("view"):
            s["view"] = self.frame_view(frames)
        v = s["view"]
        if not s.get("size"):
            z = longest / max(v[2] - v[0], v[3] - v[1])
            s["size"] = [max(2, round((v[i + 2] - v[i]) * z / 2) * 2) for i in (0, 1)]
        else:   # khung hình khác tỉ lệ ảnh: nới khung cho khỏi méo
            w, h = s["size"]
            x, y = v[2] - v[0], v[3] - v[1]
            z = max(x / w, y / h)
            dx, dy = (w * z - x) / 2, (h * z - y) / 2
            s["view"] = [v[0] - dx, v[1] - dy, v[2] + dx, v[3] + dy]


def render_bytes(scene, frames=None, base=".", jobs=4):
    """-> [(frame, PNG bytes)] theo đúng thứ tự xin, và scene đã điền khung."""
    with Stage(scene, base) as st:
        fr = frames_of(frames, st.scene["frames"]) if not isinstance(frames, (list, tuple, range)) else list(frames)
        st.fit(fr)
        out = {k: base64.b64decode(b.split(b",", 1)[1]) for k, b in st.run("draw", sorted(set(fr)), jobs).items()}
        return [(f, out["f_%d" % f]) for f in fr], st.scene


def render(scene, frames=None, base=".", jobs=4):
    """-> list ảnh PIL (RGB, hoặc RGBA khi nền trong)."""
    import io
    r, s = render_bytes(scene, frames, base, jobs)
    return [Image.open(io.BytesIO(b)).convert("RGB" if s.get("bg") else "RGBA") for _, b in r]


def sheet(ims, frames, out, cols):
    w, h = ims[0].size
    S = Image.new("RGB", (w * cols, h * -(-len(ims) // cols)))
    for i, m in enumerate(ims):
        m = m.convert("RGB")
        ImageDraw.Draw(m).text((6, 6), "F%d" % frames[i], fill=(255, 255, 0), stroke_width=1, stroke_fill=(0, 0, 0))
        S.paste(m, (i % cols * w, i // cols * h))
    S.save(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("json", nargs="?")
    ap.add_argument("--scene")
    ap.add_argument("--anim")
    ap.add_argument("--seq")
    ap.add_argument("--frames")
    ap.add_argument("--out")
    ap.add_argument("--sheet")
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--size")
    ap.add_argument("--view")
    ap.add_argument("--bg")
    for x in ("hide", "only", "skin", "atlas", "images"):
        ap.add_argument("--" + x)
    ap.add_argument("--fps", type=int)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--burn", action="store_true")
    a = ap.parse_args()
    if bool(a.json) == bool(a.scene) or not (a.out or a.sheet):
        ap.error("cần một skeleton JSON hoặc --scene, và --out hoặc --sheet")
    if a.scene:
        sc, base = json.load(open(a.scene, encoding="utf-8")), os.path.dirname(os.path.abspath(a.scene))
        if a.fps:
            sc["fps"] = a.fps
    else:
        ls = {x: getattr(a, x).split(",") for x in ("hide", "only") if getattr(a, x)}
        sc = scene_of(a.json, a.anim, seq=a.seq, once=a.once, fps=a.fps or 30, skin=a.skin,
                      atlas=a.atlas and os.path.abspath(a.atlas), images=a.images and os.path.abspath(a.images), **ls)
        base = "."
    if a.size:
        sc["size"] = [int(x) for x in a.size.lower().split("x")]
    if a.view:
        sc["view"] = [float(x) for x in a.view.split(",")]
    if a.bg or "bg" not in sc:
        sc["bg"] = color(a.bg or "#9cc7d4")
    video = bool(a.out) and a.out.lower().endswith(".mp4")
    if video and not sc["bg"]:
        ap.error("MP4 không có nền trong: chọn --bg màu, hoặc xuất ảnh")
    t0 = time.time()
    r, s = render_bytes(sc, a.frames, base, a.jobs)
    for p in (a.out, a.sheet):
        if p:
            os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    if a.sheet:
        import io
        sheet([Image.open(io.BytesIO(b)) for _, b in r], [f for f, _ in r], a.sheet, min(a.cols, len(r)))
    if video:
        raw = a.out if not a.burn else a.out[:-4] + "_raw.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "png", "-framerate", str(s["fps"]), "-i", "-",
                              "-vf", "crop=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", raw], stdin=subprocess.PIPE)
        for _, b in r:
            p.stdin.write(b)
        p.stdin.close()
        if p.wait():
            sys.exit("ffmpeg lỗi")
        if a.burn:
            subprocess.run([sys.executable, "-I", os.path.join(ROOT, "tools", "frame_burn.py"), raw, a.out, "--fps", str(s["fps"])], check=True)
            os.remove(raw)
    elif a.out:
        for f, b in r:
            open("%s_%03d.png" % (a.out, f), "wb").write(b)
    print("xong %d frame, %dx%d, khung %s, %.0f giây -> %s" % (len(r), *s["size"], ",".join("%g" % round(x, 1) for x in s["view"]), time.time() - t0, a.out or a.sheet))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
