"""Asset Split: trang tách asset kiểu Photoshop (server riêng, cùng kiểu Spine Live).

Chạy:  .venv/bin/python -I tools/asset_split/server.py   rồi mở http://127.0.0.1:8782/asset
       (Windows: tools\\asset_split\\start.bat; thêm --lan cho máy khác cùng mạng, không mật khẩu)
Cổng: ASSET_PORT (mặc định 8782). Dữ liệu: work/asset_split/<tên doc>/ (doc.json, layers/*.png, gen_mask.png, export/)

API:
  GET  /api/asset/info                  {codex: bool (có công cụ tạo ảnh), gen: gpt-image|codex|lama|fake|null, docs: n}
  GET  /api/asset/docs                  danh sách doc đã lưu
  POST /api/asset/save   {name, w, h, layers:[{id,name,x,y,vis,opacity,png}], gen(png|null), view?}
  GET  /api/asset/load?doc=             {doc.json + layers[].png (dataURL) + gen}
  POST /api/asset/seg    {mode: region|grabcut|part|matte, image(png), x?, y?, tol?, edge?, mask?(png)}  -> {mask(png alpha)}
  POST /api/asset/segment {image(png layer đã xoá nền), regs:[{raw(png alpha nét thô), force?(png)}]} -> {label(png xám: 0 ngoài, k+1 vùng k, n+1 thân còn lại), info[], rest_px}
  POST /api/asset/gen    {name, image(png layer cỡ doc), mask(png alpha), prompt, n}          -> {job}
  GET  /api/asset/job?id=               {status: run|done|error, results:[{png,x,y,w,h}], msg, t}
  POST /api/asset/complete {name, image(png layer gốc đã xoá nền), prompt, parts:[{name, vis, occ, hid?, note?, occ_names}]} -> {job}  (bù phần khuất từng phần)
  POST /api/asset/qa {ref, parts:[{name, png, vis?}] (sau→trước), shift?}  -> báo cáo ghép lại / lộ khuyết khi dời
  POST /api/asset/export {name, w, h, layers:[...như save]}                                  -> {psd, dir}
  POST /api/asset/doc/delete {name}      chuyển doc vào work/asset_split/_trash/
  GET  /api/asset/doc/thumb?doc=         ảnh nhỏ của doc (lưu kèm mỗi lần Save)
  GET  /asset/f/<doc>/<rel>             tải file (PSD, PNG đã xuất)
"""
import base64
import io
import json
import os
import re
import sys
import threading
import time
import traceback
import uuid
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, unquote, parse_qs

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import engine  # noqa: E402

PORT = int(os.environ.get("ASSET_PORT") or "8782")
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
DATA = os.path.join(ROOT, "work", "asset_split")
JOBS = {}


def safe(name):
    n = re.sub(r"[^\w\-. ]+", "_", str(name or "doc"), flags=re.U).strip(" .")
    return n or "doc"


def doc_dir(name):
    d = os.path.join(DATA, safe(name))
    os.makedirs(d, exist_ok=True)
    return d


def codex_ok():
    return engine.gen_backend() is not None


def save_doc(b):
    d = doc_dir(b["name"])
    ld = os.path.join(d, "layers")
    os.makedirs(ld, exist_ok=True)
    keep = set()
    meta = []
    for L in b["layers"]:
        fn = "%s.png" % L["id"]
        keep.add(fn)
        if L.get("png"):
            engine.from_dataurl(L["png"]).save(os.path.join(ld, fn))
        meta.append({k: L[k] for k in ("id", "name", "x", "y", "vis", "opacity") if k in L})
    for f in os.listdir(ld):
        if f not in keep:
            os.remove(os.path.join(ld, f))
    gp = os.path.join(d, "gen_mask.png")
    if b.get("gen"):
        engine.from_dataurl(b["gen"]).save(gp)
    elif os.path.exists(gp):
        os.remove(gp)
    if b.get("thumb"):   # ảnh nhỏ cho danh sách phiên làm việc
        try:
            engine.from_dataurl(b["thumb"]).convert("RGB").save(os.path.join(d, "thumb.jpg"), quality=82)
        except Exception:
            pass
    rd = os.path.join(d, "regs")   # vùng tách (tool N): raw = nét thô, mask = vùng đã bám asset
    os.makedirs(rd, exist_ok=True)
    rkeep, rmeta = set(), []
    for R in b.get("regs") or []:
        for k in ("raw", "mask", "hid", "force"):
            if R.get(k):
                fn = "%s_%s.png" % (R["id"], k)
                rkeep.add(fn)
                engine.from_dataurl(R[k]).save(os.path.join(rd, fn))
        rmeta.append({k: R[k] for k in ("id", "name", "color", "vis", "note") if k in R})
    for f in os.listdir(rd):
        if f not in rkeep:
            os.remove(os.path.join(rd, f))
    doc = dict(name=b["name"], w=b["w"], h=b["h"], layers=meta, saved=time.strftime("%Y-%m-%d %H:%M:%S"),
               next=b.get("next"), active=b.get("active"), regs=rmeta, regNext=b.get("regNext"))
    with open(os.path.join(d, "doc.json"), "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    return d


def load_doc(name):
    d = doc_dir(name)
    with open(os.path.join(d, "doc.json"), encoding="utf-8") as f:
        doc = json.load(f)
    for L in doc["layers"]:
        L["png"] = engine.to_dataurl(Image.open(os.path.join(d, "layers", "%s.png" % L["id"])).convert("RGBA"))
    gp = os.path.join(d, "gen_mask.png")
    doc["gen"] = engine.to_dataurl(Image.open(gp).convert("RGBA")) if os.path.exists(gp) else None
    for R in doc.get("regs") or []:
        for k in ("raw", "mask", "hid", "force"):
            fp = os.path.join(d, "regs", "%s_%s.png" % (R["id"], k))
            R[k] = engine.to_dataurl(Image.open(fp).convert("RGBA")) if os.path.exists(fp) else None
    return doc


def delete_doc(name):
    """Xoá doc = chuyển cả thư mục sang work/asset_split/_trash/<tên>_<giờ> (còn lấy lại được bằng tay, không mất file PSD đã xuất)."""
    import shutil
    d = os.path.join(DATA, safe(name))
    if not os.path.isdir(d) or not os.path.exists(os.path.join(d, "doc.json")):
        raise ValueError("không có doc " + str(name))
    tr = os.path.join(DATA, "_trash")
    os.makedirs(tr, exist_ok=True)
    dst = os.path.join(tr, "%s_%s" % (safe(name), time.strftime("%Y%m%d_%H%M%S")))
    shutil.move(d, dst)
    return {"trash": dst}


def list_docs():
    out = []
    if os.path.isdir(DATA):
        for n in sorted(os.listdir(DATA)):
            p = os.path.join(DATA, n, "doc.json")
            if os.path.exists(p):
                try:
                    with open(p, encoding="utf-8") as f:
                        j = json.load(f)
                    out.append(dict(name=j.get("name", n), w=j.get("w"), h=j.get("h"), layers=len(j.get("layers", [])),
                                    saved=j.get("saved"), t=os.path.getmtime(p),
                                    thumb=os.path.exists(os.path.join(DATA, n, "thumb.jpg")),
                                    export=any(f.lower().endswith(".psd") for f in (os.listdir(os.path.join(DATA, n, "export"))
                                                                                    if os.path.isdir(os.path.join(DATA, n, "export")) else []))))
                except Exception:
                    pass
    out.sort(key=lambda r: -r["t"])
    return out


def mask_of(durl):
    return np.asarray(engine.from_dataurl(durl))[..., 3]


def gen_job(job, b):
    try:
        d = doc_dir(b.get("name") or "doc")
        gd = os.path.join(d, "gen")
        os.makedirs(gd, exist_ok=True)
        layer = np.asarray(engine.from_dataurl(b["image"]))
        mask = mask_of(b["mask"])
        if engine.gen_backend() == "lama":
            job["msg"] = "Đang lấp bằng LaMa trên máy (lần đầu tải mô hình ~208 MB)"
            m = mask > 127
            solid = layer[..., 3] > 127
            r = engine.lama_part(layer, solid & ~m, m, m, patch=bool(solid[~m].mean() > 0.98))   # layer đặc kín = vá nền
            if r[0] is None:
                raise RuntimeError("LaMa không lấp được chỗ này: " + r[1])
            job["results"].append(dict(png=r[0], x=r[1], y=r[2], w=r[3], h=r[4]))
            job["status"], job["msg"] = "done", "Đã lấp bằng LaMa" + (". Xem kỹ: " + r[5]["why"] if r[5]["why"] else "")
            job["t"] = time.time() - job["t0"]
            return
        prep = engine.gen_prepare(layer, mask)
        prompt = engine.build_prompt(b.get("prompt"), prep["key"])
        stamp = time.strftime("%H%M%S")
        inp = os.path.join(gd, "in_%s.png" % stamp)
        prep["img"].save(inp)
        n = max(1, min(3, int(b.get("n") or 1)))
        for i in range(n):
            job["msg"] = "Đang gen %d/%d (khoảng 1 phút mỗi ảnh)" % (i + 1, n)
            out = engine.run_gen(prompt, inp, os.path.join(gd, "out_%s_%d.png" % (stamp, i + 1)), prep["key"])
            png, x, y, w, h = engine.gen_finish(prep, out)
            job["results"].append(dict(png=png, x=x, y=y, w=w, h=h))
        job["status"] = "done"
        job["msg"] = "Xong %d phương án" % n
    except BaseException as e:   # SystemExit từ find_codex cũng phải báo lên trang
        job["status"] = "error"
        job["msg"] = str(e) or e.__class__.__name__
        sys.stderr.write(traceback.format_exc())
    job["t"] = time.time() - job["t0"]


def complete_job(job, b):
    """Bù phần khuất THEO TỪNG PHẦN (không gen layer gốc). Mỗi phần một lần gen; kết quả đến dần: {part, png, x, y, w, h, cov, added, warn}
    hoặc {part, skip: lý do}."""
    try:
        d = doc_dir(b.get("name") or "doc")
        gd = os.path.join(d, "gen")
        os.makedirs(gd, exist_ok=True)
        rgba = np.asarray(engine.from_dataurl(b["image"]))
        H, W = rgba.shape[:2]
        parts = b["parts"]
        stamp = time.strftime("%H%M%S")
        job["total"] = len(parts)
        for i, pt in enumerate(parts):
            name = pt.get("name") or ("Phần %d" % (i + 1))
            job["msg"] = "Bù phần khuất %d/%d: %s (khoảng 1 phút mỗi phần)" % (i + 1, len(parts), name)
            try:
                V = (mask_of(pt["vis"]) > 127) & (rgba[..., 3] > 8)
                occ = (mask_of(pt["occ"]) > 127) if pt.get("occ") else np.zeros((H, W), bool)
                hid = (mask_of(pt["hid"]) > 127) if pt.get("hid") else None
                n = int(V.sum())
                if n < 300:
                    job["results"].append(dict(part=i, skip="phần quá nhỏ (< 300 px), không đủ ngữ cảnh để bù"))
                    continue
                ys, xs = np.where(V)
                L = max(xs.max() - xs.min(), ys.max() - ys.min())
                m = int(np.clip(0.12 * L, 12, 100))   # dải sát mép che (cộng bao lồi phần nhìn thấy)
                V, occ = engine.trim_seam(V, occ)
                Hc = engine.hidden_candidates(V, occ, hid, m)
                if int(Hc.sum()) < max(40, 0.01 * n):
                    job["results"].append(dict(part=i, skip="không có phần nào nằm trước nó che nó (và chưa vẽ Vùng bù) nên không cần bù"))
                    continue
                backend = engine.gen_backend()
                if backend == "lama" or backend != "fake" and engine.lama_small():
                    r = engine.lama_part(rgba, V, Hc, hid, name)
                    if r[0] is not None and (backend == "lama" or r[5]["lama"] == "được"):
                        w = [r[5]["why"]] if r[5]["why"] else []
                        if hid is None or not hid.any():
                            w.append("chưa tô ▨ Vùng bù nên chỉ lấp khe và dải mép mỏng")
                        item = dict(part=i, png=r[0], x=r[1], y=r[2], w=r[3], h=r[4], cov=1.0, added=r[5]["added"])
                        if w:
                            item["warn"] = "lấp bằng LaMa, phóng to xem kỹ: " + "; ".join(w)
                        job["results"].append(item)
                        continue
                    if backend == "lama":
                        job["results"].append(dict(part=i, skip=r[1]))
                        continue
                objm = (b.get("mode") == "object")
                if objm:   # "vẽ cả vật": phần được phép nhận = sau các phần che (dải rộng hơn) + nét Vùng bù
                    Hc2 = engine.hidden_candidates(V, occ, hid, int(np.clip(0.4 * L, 20, 220)))
                    prep = engine.object_prepare(rgba, V, Hc2 | (hid if hid is not None else False), hid)
                else:
                    prep = engine.complete_prepare(rgba, V, Hc, hid)
                pin = os.path.join(gd, "cp_%s_%d_part.png" % (stamp, i + 1))
                pref = os.path.join(gd, "cp_%s_%d_ref.png" % (stamp, i + 1))
                prep["img"].save(pin)
                prep["ref"].save(pref)
                extra = ""
                res = None
                err = None
                strict = False
                note = ((pt.get("note") or "") + " " + (b.get("prompt") or "")).strip()
                for attempt in range(3):   # tối đa 3 lần: lệch phần nhìn thấy, model để nền không bù, hoặc Codex lỗi / bị từ chối an toàn (hay gặp ngẫu nhiên)
                    try:
                        if objm:
                            pr = engine.build_object_prompt(name, pt.get("occ_names") or [], note, prep["key"], bool(hid is not None and hid.any()))
                        else:
                            pr = engine.build_complete_prompt(name, pt.get("occ_names") or [], note, prep["key"], prep["shape"], strict)
                        out = engine.run_gen(pr + extra, [pin, pref], os.path.join(gd, "cp_%s_%d_out%d.png" % (stamp, i + 1, attempt + 1)), prep["key"])
                    except RuntimeError as e:
                        err = e
                        job["msg"] = "Phần %d/%d (%s): tạo ảnh lỗi, thử lại (%d/3)…" % (i + 1, len(parts), name, attempt + 2)
                        continue
                    r2 = (engine.object_whole(prep, out, occ) or engine.object_finish(prep, out)) if objm else engine.complete_finish(prep, out)
                    if res is None or (r2[5]["cov"] >= 0.85 and r2[5]["fill"] > res[5]["fill"]) or res[5]["cov"] < 0.85 and r2[5]["cov"] > res[5]["cov"]:
                        res = r2
                    if r2[5]["cov"] < 0.85:
                        extra += " IMPORTANT: your previous attempt moved, scaled or redrew the visible part. Keep the visible pixels exactly where they are. "
                        continue
                    if r2[5]["fill"] < 0.3:   # model không bù gì: thử lại với lệnh chặt hơn
                        strict = True
                        extra += " IMPORTANT: your previous attempt did not paint the hidden parts. Paint the whole object including everything that was hidden. "
                        job["msg"] = "Phần %d/%d (%s): GPT chưa bù, thử lại với lệnh chặt hơn (%d/3)…" % (i + 1, len(parts), name, attempt + 2)
                        continue
                    break
                if res is None:
                    raise err or RuntimeError("Không nhận được ảnh")
                if res[5]["cov"] >= 0.7 and res[5]["fill"] < 0.3:   # vẫn không bù: vá tạm bằng kéo dài màu mép, báo rõ
                    res = engine.complete_fallback(prep, int(np.clip(0.05 * prep["side"], 8, 40)))
                png, x, y, w, h, st = res
                item = dict(part=i, png=png, x=x, y=y, w=w, h=h, cov=st["cov"], added=st["added"])
                if st.get("fallback"):
                    item["warn"] = "GPT không bù được: đã vá tạm bằng cách kéo dài màu mép (dải mỏng), đủ che khớp khi dời nhẹ; tô ▨ Vùng bù + ghi chú ✎ rồi Gen lại nếu cần phần khuất thật"
                elif st["cov"] < 0.7:
                    item["warn"] = "model vẽ lệch phần nhìn thấy (khớp %d%%): kiểm tay hoặc gen lại" % round(st["cov"] * 100)
                job["results"].append(item)
            except BaseException as e:   # một phần lỗi thì báo và làm tiếp phần sau
                job["results"].append(dict(part=i, skip="lỗi: " + (str(e) or e.__class__.__name__)))
                sys.stderr.write(traceback.format_exc())
        job["status"] = "done"
        ok = len([r for r in job["results"] if r.get("png")])
        job["msg"] = "Xong: bù %d/%d phần" % (ok, len(parts))
    except BaseException as e:
        job["status"] = "error"
        job["msg"] = str(e) or e.__class__.__name__
        sys.stderr.write(traceback.format_exc())
    job["t"] = time.time() - job["t0"]


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_file(self, path, download=False):
        if not os.path.isfile(path):
            return self.send_json({"error": "not found"}, 404)
        ext = os.path.splitext(path)[1].lower()
        ct = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css",
              ".png": "image/png", ".jpg": "image/jpeg", ".json": "application/json", ".psd": "application/octet-stream"}.get(ext, "application/octet-stream")
        with open(path, "rb") as f:
            data = f.read()
        self.send_response(200)
        self.send_header("Content-Type", ct)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        if download:
            self.send_header("Content-Disposition", 'attachment; filename="%s"' % os.path.basename(path))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        p, q = u.path, {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            if p in ("/", "/asset", "/asset/"):
                return self.send_file(os.path.join(HERE, "index.html"))
            if p.startswith("/asset/f/"):
                rel = unquote(p[len("/asset/f/"):])
                full = os.path.normpath(os.path.join(DATA, rel))
                if not full.startswith(DATA + os.sep):
                    return self.send_json({"error": "forbidden"}, 403)
                return self.send_file(full, download=full.endswith(".psd"))
            if p.startswith("/asset/") and p.count("/") == 2:
                full = os.path.join(HERE, os.path.basename(p))
                if os.path.splitext(full)[1] in (".js", ".css", ".html"):
                    return self.send_file(full)
            if p == "/api/asset/info":
                return self.send_json({"codex": codex_ok(), "gen": engine.gen_backend(), "sam": engine.sam_available(), "docs": len(list_docs())})
            if p == "/api/asset/docs":
                return self.send_json({"docs": list_docs()})
            if p == "/api/asset/load":
                return self.send_json(load_doc(q["doc"]))
            if p == "/api/asset/doc/thumb":
                return self.send_file(os.path.join(DATA, safe(q["doc"]), "thumb.jpg"))
            if p == "/api/asset/job":
                j = JOBS.get(q.get("id"))
                if not j:
                    return self.send_json({"error": "no job"}, 404)
                if j["status"] == "run":
                    j["t"] = time.time() - j["t0"]
                return self.send_json(j)
            return self.send_json({"error": "not found"}, 404)
        except Exception as e:
            sys.stderr.write(traceback.format_exc())
            return self.send_json({"error": str(e)}, 500)

    def do_POST(self):
        u = urlparse(self.path)
        try:
            n = int(self.headers.get("Content-Length") or 0)
            b = json.loads(self.rfile.read(n) or b"{}")
            p = u.path
            if p == "/api/asset/save":
                return self.send_json({"ok": True, "dir": save_doc(b)})
            if p == "/api/asset/seg":
                img = np.asarray(engine.from_dataurl(b["image"]))
                if b["mode"] == "matte":   # xoá nền tự động cả layer (matte mềm)
                    out, removed = engine.remove_bg(img)
                    return self.send_json({"image": engine.to_dataurl(Image.fromarray(out, "RGBA")), "removed": round(removed, 4)})
                if b["mode"] == "region":
                    m = engine.region(img, b["x"], b["y"], int(b.get("tol", 14)), bool(b.get("edge", True)))
                elif b["mode"] == "part":
                    m = engine.part_region(img, mask_of(b["mask"]))
                else:
                    m = engine.grabcut(img, mask_of(b["mask"]))
                return self.send_json({"mask": engine.mask_png(m), "area": int((m > 127).sum())})
            if p == "/api/asset/segment":   # phân vùng đa nhãn (bước ① xem trước): nét khoanh → mỗi pixel asset thuộc đúng một phần
                img = np.asarray(engine.from_dataurl(b["image"]))
                regs = [dict(raw=mask_of(r["raw"]) > 40, force=(mask_of(r["force"]) > 127) if r.get("force") else None) for r in b["regs"]]
                label, info, rest_px = engine.segment_regions(img, regs, float(b.get("merge") or 0.08))
                lab = Image.fromarray((label + 1).astype(np.uint8), "L")   # 0 = ngoài asset, k+1 = vùng k, n+1 = Thân còn lại
                buf = io.BytesIO()
                lab.save(buf, "PNG")
                return self.send_json({"label": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode(), "info": info, "rest_px": rest_px, "n": len(regs)})
            if p == "/api/asset/gen":
                job = dict(status="run", results=[], msg="Chuẩn bị…", t0=time.time(), t=0)
                jid = uuid.uuid4().hex[:8]
                JOBS[jid] = job
                threading.Thread(target=gen_job, args=(job, b), daemon=True).start()
                return self.send_json({"job": jid})
            if p == "/api/asset/doc/delete":
                return self.send_json(delete_doc(b["name"]))
            if p == "/api/asset/complete":
                job = dict(status="run", results=[], msg="Chuẩn bị…", t0=time.time(), t=0)
                jid = uuid.uuid4().hex[:8]
                JOBS[jid] = job
                threading.Thread(target=complete_job, args=(job, b), daemon=True).start()
                return self.send_json({"job": jid})
            if p == "/api/asset/qa":
                ref = np.asarray(engine.from_dataurl(b["ref"]))
                parts = []
                for q in b["parts"]:
                    parts.append(dict(name=q["name"], rgba=np.asarray(engine.from_dataurl(q["png"])),
                                      vis=(mask_of(q["vis"]) > 127) if q.get("vis") else None))
                return self.send_json(engine.qa_report(ref, parts, int(b.get("shift") or 8)))
            if p == "/api/asset/export":
                d = doc_dir(b["name"])
                layers = []
                for L in b["layers"]:
                    im = engine.from_dataurl(L["png"])
                    layers.append(dict(L, img=im))
                path, pngs = engine.export_psd(d, safe(b["name"]), int(b["w"]), int(b["h"]), layers)
                rel = os.path.relpath(path, DATA).replace(os.sep, "/")
                return self.send_json({"psd": path, "dir": pngs, "url": "/asset/f/" + rel})
            return self.send_json({"error": "not found"}, 404)
        except Exception as e:
            sys.stderr.write(traceback.format_exc())
            return self.send_json({"error": str(e)}, 500)


def main():
    host = "0.0.0.0" if "--lan" in sys.argv else "127.0.0.1"
    os.makedirs(DATA, exist_ok=True)
    srv = ThreadingHTTPServer((host, PORT), H)
    print("Asset Split: http://%s:%d/asset" % ("127.0.0.1" if host == "127.0.0.1" else "<IP máy này>", PORT), flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
