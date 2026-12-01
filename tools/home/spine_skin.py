"""Spine Live: làm nhiều skin trong một file (2026-12-01, người dùng: "thêm mục skin để làm nhiều skin trong 1 file như Spine").

POST /api/spine/skin {json, op, ...}:
  new        {name, from?, cur?}                skin mới: trống, hoặc chép từ skin `from` (attachment + xương riêng). Skin default trống thì không
                                                tạo được skin trống (player không đo được khung anim): tự chép từ `cur` / skin đầu tiên có ảnh
  rename     {name, to}                         đổi tên (cập nhật cả khoá skin trong anim: deform / attachments)
  delete     {name}                             xoá skin (không xoá được default)
  att_copy   {skin, slot, attachment, from}     chép một attachment từ skin khác (mặc định: default) vào skin
  att_remove {skin, slot, attachment}           bỏ attachment khỏi skin
  att_image  {skin, slot, attachment, path}     đổi ảnh của attachment trong skin: path = ảnh trong thư mục images (không đuôi .png);
                                                ảnh thường: width / height theo ảnh mới (giữ tỉ lệ scale cũ), mesh: giữ lưới + uv
GET /api/spine/skin/images?json=  -> [{path, w, h}] ảnh trong thư mục images của file (cho ô chọn ảnh)
Mỗi lệnh = một bước Hoàn tác (backup trước khi ghi)."""
import copy, json, os, re, struct

NAME = re.compile(r"^[^\s/\\][^/\\]*$")


def _skins(data):
    sk = data.get("skins")
    if isinstance(sk, dict):   # định dạng cũ {tên: {slot: {...}}}
        sk = [{"name": k, "attachments": v} for k, v in sk.items()]
        data["skins"] = sk
    if sk is None:
        sk = data["skins"] = [{"name": "default", "attachments": {}}]
    return sk


def _find(data, name):
    for s in _skins(data):
        if s.get("name") == name:
            return s
    raise ValueError("không có skin " + str(name))


def _png_size(p):
    with open(p, "rb") as f:
        h = f.read(24)
    return struct.unpack(">II", h[16:24]) if h[:8] == b"\x89PNG\r\n\x1a\n" else (0, 0)


def list_images(js, images_dir):
    d = images_dir(js)
    out = []
    if not d:
        return out
    for root, _, files in os.walk(d):
        for f in sorted(files):
            if f.lower().endswith(".png"):
                p = os.path.join(root, f)
                w, h = _png_size(p)
                out.append({"path": os.path.relpath(p, d).replace("\\", "/")[:-4], "w": w, "h": h})
    return sorted(out, key=lambda x: x["path"])


def skin_op(b, safe, backup, save, images_dir):
    js = safe(b.get("json", ""))
    if not js or not os.path.isfile(js):
        raise ValueError("không thấy file " + str(b.get("json")))
    data = json.load(open(js, encoding="utf8"))
    op = b.get("op")
    skins = _skins(data)
    names = [s["name"] for s in skins]
    label = None
    if op in ("new", "copy"):
        name = (b.get("name") or "").strip()
        if not NAME.match(name):
            raise ValueError("tên skin không hợp lệ (không để trống, không có / hoặc \\)")
        if name in names:
            raise ValueError("đã có skin " + name)
        src = b.get("from")
        if not src:
            # skin default trống (rig nhiều skin: mọi hình nằm trong skin riêng): skin trống hoàn toàn làm player không đo được khung anim
            # ("Animation bounds are invalid") -> chép từ skin đang xem (b.cur) / skin đầu tiên có ảnh
            dflt = next((x for x in skins if x["name"] == "default"), None)
            if not dflt or not any((m or {}) for m in (dflt.get("attachments") or {}).values()):
                pool = [x for x in skins if x["name"] != "default" and any((x.get("attachments") or {}).values())]
                pick = next((x for x in pool if x["name"] == b.get("cur")), pool[0] if pool else None)
                src = pick["name"] if pick else None
        if src:
            new = copy.deepcopy(_find(data, src))
            new["name"] = name
            # xương skin riêng (bones[].skin = true) chỉ chép tên: dùng chung xương của skin nguồn, không nhân đôi xương
        else:
            new = {"name": name, "attachments": {}}
        skins.append(new)
        label = f"Skin mới {name}" + (f" (chép từ {src})" if src else "")
    elif op == "rename":
        name, to = b.get("name"), (b.get("to") or "").strip()
        if name == "default":
            raise ValueError("không đổi tên skin default")
        if not NAME.match(to):
            raise ValueError("tên skin không hợp lệ")
        if to in names:
            raise ValueError("đã có skin " + to)
        sk = _find(data, name)
        sk["name"] = to
        for an in (data.get("animations") or {}).values():
            for key in ("attachments", "deform"):
                dct = an.get(key)
                if isinstance(dct, dict) and name in dct:
                    dct[to] = dct.pop(name)
        label = f"Đổi tên skin {name} → {to}"
    elif op == "delete":
        name = b.get("name")
        if name == "default":
            raise ValueError("không xoá skin default")
        sk = _find(data, name)
        skins.remove(sk)
        for an in (data.get("animations") or {}).values():
            for key in ("attachments", "deform"):
                dct = an.get(key)
                if isinstance(dct, dict):
                    dct.pop(name, None)
        label = f"Xoá skin {name}"
    elif op in ("att_copy", "att_remove", "att_image"):
        sk = _find(data, b.get("skin"))
        slot, att = b.get("slot"), b.get("attachment")
        if not any(s["name"] == slot for s in data.get("slots", [])):
            raise ValueError("không có slot " + str(slot))
        mine = sk.setdefault("attachments", {}).setdefault(slot, {})
        if op == "att_copy":
            src = _find(data, b.get("from") or "default")
            a = ((src.get("attachments") or {}).get(slot) or {}).get(att)
            if a is None:
                raise ValueError(f"skin {src['name']} không có ảnh {slot}/{att}")
            mine[att] = copy.deepcopy(a)
            label = f"Skin {sk['name']}: thêm ảnh {slot}/{att} (từ {src['name']})"
        elif op == "att_remove":
            if att not in mine:
                raise ValueError(f"skin {sk['name']} không có ảnh {slot}/{att}")
            del mine[att]
            if not mine:
                sk["attachments"].pop(slot, None)
            label = f"Skin {sk['name']}: bỏ ảnh {slot}/{att}"
        else:
            a = mine.get(att)
            if a is None:
                raise ValueError(f"skin {sk['name']} không có ảnh {slot}/{att}")
            path = (b.get("path") or "").strip()
            d = images_dir(js)
            p = os.path.join(d, path + ".png") if d and path else None
            if not p or not os.path.isfile(p):
                raise ValueError("không thấy ảnh " + path)
            nw, nh = _png_size(p)
            if (a.get("type") or "region") == "region":
                ow, oh = a.get("width") or nw, a.get("height") or nh
                op_ = os.path.join(d, (a.get("path") or att) + ".png")
                iw, ih = _png_size(op_) if os.path.isfile(op_) else (ow, oh)
                fx, fy = (ow / iw if iw else 1), (oh / ih if ih else 1)
                a["width"], a["height"] = round(nw * fx), round(nh * fy)
            a["path"] = path
            label = f"Skin {sk['name']}: đổi ảnh {slot}/{att} → {path}"
    else:
        raise ValueError("op skin không hợp lệ: " + str(op))
    backup(js, label)
    save(js, data)
    return {"skins": [s["name"] for s in _skins(data)], "label": label}
