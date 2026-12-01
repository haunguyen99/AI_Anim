"""Spine Live: Sửa xương kiểu phím D của Maya (Edit pivot cho joint): dời đầu xương mà xương con, ảnh, lưới, weight, anim không đổi.

POST /api/spine/joint {json, moves: {tên xương: [dx, dy] hoặc {dx, dy, rot}}}   dx, dy = độ dời của ĐẦU xương trong hệ THẾ GIỚI (setup pose),
  rot = xoay trục xương (độ, thế giới) quanh đầu xương MỚI; xương con / ảnh / weight / anim vẫn đứng nguyên (pivot có cả dời và xoay như Maya)

Ý tưởng: dời đầu xương b một vector d_b (tính trong hệ local của chính b) là phép tịnh tiến, nên
  - setup của b: x, y += q (q = d_b đổi sang hệ xương cha); xương con trực tiếp: x, y -= d_b -> thế giới của con giữ nguyên;
  - ảnh gắn vào b (region x, y; mesh không weight; path / bbox / clipping / point) và đỉnh weight của b: toạ độ local -= d_b
    -> hình ở setup pose giữ nguyên (weight giữ nguyên giá trị, chỉ đổi toạ độ local của đỉnh theo vị trí xương mới);
  - anim: key translate là độ lệch so với setup nên của xương con không đổi; riêng xương b: nếu anim có xoay / scale / shear xương b
    thì đầu xương mới quay quanh gốc cũ => cộng (A(t) - A0) * d_b vào key translate của b (lấy mẫu từng frame, rồi giảm key thừa),
    A(t) = phần tuyến tính (xoay, scale, shear) của b tại thời điểm t. Kết quả: hình ở mọi frame giống hệt trước khi sửa.
Có xoay (rot != 0): D = tịnh tiến d rồi xoay dr quanh đầu mới (hệ local của xương): setup xương rotation += dr; xương con x, y = R(-dr)(x, y - d),
rotation -= dr, key translate của con xoay R(-dr); ảnh: x, y, rotation, đỉnh = R(-dr)(v - d); offset deform của xương cũng xoay R(-dr).
Chính xác khi xương "đồng dạng" (scaleX = scaleY, shearX = shearY, cả trong key scale / shear); không thì báo lỗi, chỉ dời được.
Giới hạn (báo trong "warnings"): xương nằm trong constraint (IK / transform / path / physics) thì anim có thể lệch;
xương hoặc con có inherit khác normal / onlyTranslation / noScale / noRotationOrReflection (đã xử lý gần đúng).
"""
import copy, math, os

DEG = math.pi / 180


def _bd(bn):
    return (bn.get("x", 0.0), bn.get("y", 0.0), bn.get("rotation", 0.0), bn.get("scaleX", 1.0), bn.get("scaleY", 1.0),
            bn.get("shearX", 0.0), bn.get("shearY", 0.0))


def lin(rot, sx, sy, shx, shy):
    """phần tuyến tính (a, b, c, d) của transform local như Spine."""
    return (math.cos((rot + shx) * DEG) * sx, math.cos((rot + 90 + shy) * DEG) * sy,
            math.sin((rot + shx) * DEG) * sx, math.sin((rot + 90 + shy) * DEG) * sy)


def mul2(m, n):
    return (m[0] * n[0] + m[1] * n[2], m[0] * n[1] + m[1] * n[3], m[2] * n[0] + m[3] * n[2], m[2] * n[1] + m[3] * n[3])


def inv2(m):
    det = m[0] * m[3] - m[1] * m[2]
    if abs(det) < 1e-12:
        raise ValueError("xương bị scale về 0, không dời đầu xương được")
    return (m[3] / det, -m[1] / det, -m[2] / det, m[0] / det)


def ap2(m, x, y):
    return m[0] * x + m[1] * y, m[2] * x + m[3] * y


def world_of(bn, parent_w, local=None):
    """ma trận thế giới (a, b, c, d, tx, ty) của xương bn khi cha có parent_w (None = gốc). local = (x, y, rot, sx, sy, shx, shy)."""
    x, y, rot, sx, sy, shx, shy = local or _bd(bn)
    if not parent_w:
        a, b, c, d = lin(rot, sx, sy, shx, shy)
        return (a, b, c, d, x, y)
    pa, pb, pc, pd, px, py = parent_w
    tx, ty = pa * x + pb * y + px, pc * x + pd * y + py
    mode = bn.get("inherit", "normal")
    if mode == "onlyTranslation":
        a, b, c, d = lin(rot, sx, sy, shx, shy)
    elif mode == "noRotationOrReflection":
        s = pa * pa + pc * pc
        if s > 1e-4:
            s = abs(pa * pd - pb * pc) / s
            qa, qc = pa, pc
            qb, qd = qc * s, qa * s
            prx = math.atan2(qc, qa) / DEG
        else:
            qa = qc = 0.0
            qb = qd = 0.0
            prx = 90 - math.atan2(pd, pb) / DEG
        rx, ry = rot + shx - prx, rot + shy - prx + 90
        la, lb, lc, ld = math.cos(rx * DEG) * sx, math.cos(ry * DEG) * sy, math.sin(rx * DEG) * sx, math.sin(ry * DEG) * sy
        a, b, c, d = qa * la + qb * lc, qa * lb + qb * ld, qc * la + qd * lc, qc * lb + qd * ld
    elif mode in ("noScale", "noScaleOrReflection"):
        cs, sn = math.cos(rot * DEG), math.sin(rot * DEG)
        za, zc = pa * cs + pb * sn, pc * cs + pd * sn
        s = math.hypot(za, zc)
        if s > 1e-5:
            s = 1 / s
        za, zc = za * s, zc * s
        s = math.hypot(za, zc)
        if mode == "noScale" and (pa * pd - pb * pc < 0):
            s = -s
        r2 = math.pi / 2 + math.atan2(zc, za)
        zb, zd = math.cos(r2) * s, math.sin(r2) * s
        la, lb, lc, ld = math.cos(shx * DEG) * sx, math.cos((90 + shy) * DEG) * sy, math.sin(shx * DEG) * sx, math.sin((90 + shy) * DEG) * sy
        a, b, c, d = za * la + zb * lc, za * lb + zb * ld, zc * la + zd * lc, zc * lb + zd * ld
    else:
        a, b, c, d = mul2((pa, pb, pc, pd), lin(rot, sx, sy, shx, shy))
    return (a, b, c, d, tx, ty)


def setup_worlds(data):
    W = {}
    for bn in data.get("bones", []):
        W[bn["name"]] = world_of(bn, W.get(bn.get("parent")))
    return W


# ---------------- timeline ----------------
def _kt(k):
    return float(k.get("time", 0.0))


def _bez(t, t1, v1, c, t2, v2):
    cx1, cy1, cx2, cy2 = c
    lo, hi = 0.0, 1.0
    for _ in range(40):
        s = (lo + hi) / 2
        u = 1 - s
        x = u * u * u * t1 + 3 * u * u * s * cx1 + 3 * u * s * s * cx2 + s * s * s * t2
        if x < t:
            lo = s
        else:
            hi = s
    s = (lo + hi) / 2
    u = 1 - s
    return u * u * u * v1 + 3 * u * u * s * cy1 + 3 * u * s * s * cy2 + s * s * s * v2


def chan(keys, t, field, ch, dflt):
    """giá trị kênh `field` (ch = số thứ tự kênh trong key, cho curve) của timeline keys tại thời điểm t; keys rỗng -> None."""
    if not keys:
        return None
    if t <= _kt(keys[0]):
        return keys[0].get(field, dflt)
    if t >= _kt(keys[-1]):
        return keys[-1].get(field, dflt)
    lo, hi = 0, len(keys) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if _kt(keys[mid]) <= t:
            lo = mid
        else:
            hi = mid
    k0, k1 = keys[lo], keys[hi]
    v0, v1 = k0.get(field, dflt), k1.get(field, dflt)
    cv = k0.get("curve")
    if cv == "stepped":
        return v0
    t0, t1 = _kt(k0), _kt(k1)
    if isinstance(cv, list) and len(cv) >= 4 * (ch + 1):
        return _bez(t, t0, v0, cv[4 * ch:4 * ch + 4], t1, v1)
    return v0 + (v1 - v0) * (t - t0) / ((t1 - t0) or 1)


def _tl(tls, name):
    return tls.get(name) or []


def bone_local_at(bn, tls, t):
    """(x, y, rot, sx, sy, shx, shy) của xương tại thời điểm t với timelines tls (dict timeline của xương trong anim)."""
    x0, y0, r0, sx0, sy0, shx0, shy0 = _bd(bn)
    rot = chan(_tl(tls, "rotate"), t, "value", 0, 0.0)
    rot = r0 + (rot or 0.0)
    tr = _tl(tls, "translate")
    dx = chan(tr, t, "x", 0, 0.0) if tr else chan(_tl(tls, "translatex"), t, "value", 0, 0.0)
    dy = chan(tr, t, "y", 1, 0.0) if tr else chan(_tl(tls, "translatey"), t, "value", 0, 0.0)
    sc = _tl(tls, "scale")
    ssx = chan(sc, t, "x", 0, 1.0) if sc else chan(_tl(tls, "scalex"), t, "value", 0, 1.0)
    ssy = chan(sc, t, "y", 1, 1.0) if sc else chan(_tl(tls, "scaley"), t, "value", 0, 1.0)
    sh = _tl(tls, "shear")
    shx = chan(sh, t, "x", 0, 0.0) if sh else chan(_tl(tls, "shearx"), t, "value", 0, 0.0)
    shy = chan(sh, t, "y", 1, 0.0) if sh else chan(_tl(tls, "sheary"), t, "value", 0, 0.0)
    return (x0 + (dx or 0.0), y0 + (dy or 0.0), rot, sx0 * (1.0 if ssx is None else ssx), sy0 * (1.0 if ssy is None else ssy),
            shx0 + (shx or 0.0), shy0 + (shy or 0.0))


def pose_worlds(data, anim, t):
    """thế giới của mọi xương trong anim (tên anim hoặc None = setup) tại thời điểm t."""
    tl = ((data.get("animations") or {}).get(anim) or {}).get("bones", {}) if anim else {}
    W = {}
    for bn in data.get("bones", []):
        W[bn["name"]] = world_of(bn, W.get(bn.get("parent")), bone_local_at(bn, tl.get(bn["name"], {}), t))
    return W


def _rdp(pts, keep, tol):
    """giảm điểm (t, x, y) bằng Douglas-Peucker theo sai số tol; điểm chỉ số trong `keep` luôn giữ."""
    n = len(pts)
    if n <= 2:
        return list(range(n))
    out = [0]

    def seg(i, j):
        t0, x0, y0 = pts[i]
        t1, x1, y1 = pts[j]
        worst, wi = 0.0, -1
        for m in range(i + 1, j):
            f = (pts[m][0] - t0) / ((t1 - t0) or 1)
            e = max(abs(pts[m][1] - (x0 + (x1 - x0) * f)), abs(pts[m][2] - (y0 + (y1 - y0) * f)))
            if m in keep:
                e = max(e, tol * 2)
            if e > worst:
                worst, wi = e, m
        if wi >= 0 and worst > tol:
            seg(i, wi)
            out.append(wi)
            seg(wi, j)
    seg(0, n - 1)
    out.append(n - 1)
    return sorted(set(out))


def _r(v):
    return round(v, 4)


def _ancestors(data, bn):
    B = {b["name"]: b for b in data.get("bones", [])}
    out, p = [], B.get(bn.get("parent"))
    while p:
        out.append(p)
        p = B.get(p.get("parent"))
    return out


def fix_anim_translate(data, bn, d_b, fps, tol=0.05):
    """cộng độ dời đầu xương (q(t) - q0) vào key translate của xương bn ở mọi anim mà nó đổi theo thời gian. Trả số anim đã sửa.
    q(t) = dời của đầu xương trong hệ xương cha = P(t)^-1 * W_lin(t) * d_b. Xương inherit normal: = A(t) * d_b (chỉ cần xoay / scale / shear
    của chính nó); inherit khác: phụ thuộc cả xương cha nên lấy cả key của xương cha và dựng pose đầy đủ."""
    name = bn["name"]
    normal = bn.get("inherit", "normal") == "normal"
    chain = [bn] if normal else [bn] + _ancestors(data, bn)
    A0 = lin(*_bd(bn)[2:])
    par = bn.get("parent")
    kinds = ("rotate", "scale", "shear", "scalex", "scaley", "shearx", "sheary") if normal else \
            ("rotate", "scale", "shear", "scalex", "scaley", "shearx", "sheary", "translate", "translatex", "translatey")
    n = 0
    for aname, anim in (data.get("animations") or {}).items():
        btl = anim.get("bones") or {}
        aff = [tl[k] for c in chain for tl in [btl.get(c["name"]) or {}] for k in kinds if tl.get(k)]
        if not aff:
            continue
        tls = btl.setdefault(name, {})
        tr_names = [k for k in ("translate", "translatex", "translatey") if tls.get(k)]
        times = {_kt(k) for keys in aff for k in keys} | {_kt(k) for kk in tr_names for k in tls[kk]}
        t0, t1 = min(_kt(keys[0]) for keys in aff), max(_kt(keys[-1]) for keys in aff)
        f = 0
        while t0 + f / fps < t1 - 1e-9:
            times.add(round(t0 + f / fps, 6)); f += 1
        pre = set()   # key stepped: giá trị đổi đột ngột -> thêm mẫu ngay trước mốc đổi để key translate cũng nhảy tại đó (không nội suy xuyên bậc)
        for keys in aff:
            for k0, k1 in zip(keys, keys[1:]):
                if k0.get("curve") == "stepped":
                    pre.add(round(_kt(k1) - 1e-5, 6))
        times = sorted(times | pre)
        pts, W0 = [], None
        for t in times:
            loc = bone_local_at(bn, tls, t)
            if normal:
                A = lin(*loc[2:])
                q = ap2(A, d_b[0], d_b[1])
                q0 = ap2(A0, d_b[0], d_b[1])
            else:
                Wt = pose_worlds(data, aname, t)
                P = Wt[par][:4] if par else (1, 0, 0, 1)
                q = ap2(inv2(P), *ap2(Wt[name][:4], d_b[0], d_b[1]))
                if W0 is None:
                    W00 = setup_worlds(data)
                    P0 = W00[par][:4] if par else (1, 0, 0, 1)
                    W0 = ap2(inv2(P0), *ap2(W00[name][:4], d_b[0], d_b[1]))
                q0 = W0
            pts.append((t, loc[0] - bn.get("x", 0.0) + q[0] - q0[0], loc[1] - bn.get("y", 0.0) + q[1] - q0[1]))   # độ lệch so với setup (setup chưa đổi ở bước này)
        orig = {round(_kt(k), 6) for keys in aff for k in keys} | {round(_kt(k), 6) for kk in tr_names for k in tls[kk]}
        keep = {i for i, p in enumerate(pts) if round(p[0], 6) in orig or round(p[0], 6) in pre}
        idx = _rdp(pts, keep, tol)
        keys = []
        for i in idx:
            t, x, y = pts[i]
            k = {"x": _r(x), "y": _r(y)}
            if t > 0:
                k = {"time": round(t, 5), **k}
            if round(t, 6) in pre:
                k["curve"] = "stepped"   # giữ giá trị tới đúng mốc key đổi (không nội suy xuyên bậc, kể cả frame rơi sát mốc)
            keys.append(k)
        if keys:
            keys[-1].pop("curve", None)
        for k in tr_names:
            tls.pop(k, None)
        tls["translate"] = keys
        n += 1
    return n


# ---------------- áp dụng ----------------
def _rot(x, y, deg):
    c, sn = math.cos(deg * DEG), math.sin(deg * DEG)
    return c * x - sn * y, sn * x + c * y


def _xf(x, y, d, dr):
    """toạ độ local cũ (x, y) -> toạ độ trong hệ mới của xương: R(-dr)(v - d)."""
    return _rot(x - d[0], y - d[1], -dr)


def _shift_vertices(a, d, dr):
    """đỉnh không weight (x, y xen kẽ)."""
    v = a["vertices"]
    for i in range(0, len(v), 2):
        v[i], v[i + 1] = (_r(u) for u in _xf(v[i], v[i + 1], d, dr))


def _weighted(a, n_verts):
    return len(a["vertices"]) != n_verts * 2


def _shift_weighted(a, bidx, d, dr):
    """đỉnh có weight: [n, (bone, vx, vy, w) * n, ...]; ảnh hưởng của xương bidx đổi sang hệ mới."""
    v, i, c = a["vertices"], 0, 0
    while i < len(v):
        n = int(v[i]); i += 1
        for _ in range(n):
            if int(v[i]) == bidx:
                v[i + 1], v[i + 2] = (_r(u) for u in _xf(v[i + 1], v[i + 2], d, dr)); c += 1
            i += 4
    return c


def _conformal(bn, tls_list):
    """xương đồng dạng: scaleX = scaleY, shearX = shearY (setup và mọi key) -> xoay local giao hoán với phần scale / shear."""
    if abs(bn.get("scaleX", 1.0) - bn.get("scaleY", 1.0)) > 1e-3 * max(1.0, abs(bn.get("scaleX", 1.0))):
        return False
    if abs(bn.get("shearX", 0.0) - bn.get("shearY", 0.0)) > 1e-3:
        return False
    for tls in tls_list:
        for k in ("scale", "shear"):
            for key in tls.get(k) or []:
                if abs(key.get("x", 1.0 if k == "scale" else 0.0) - key.get("y", 1.0 if k == "scale" else 0.0)) > 1e-3:
                    return False
        if tls.get("scalex") or tls.get("scaley") or tls.get("shearx") or tls.get("sheary"):
            return False
    return True


def _rot_translate(tls, ang):
    """key translate của một xương con: xoay vector độ lệch bởi ang độ (hệ xương cha vừa xoay -ang... truyền ang = -dr)."""
    if tls.get("translatex") or tls.get("translatey"):
        times = sorted({_kt(k) for kk in ("translatex", "translatey") for k in tls.get(kk) or []})
        keys = []
        for t in times:
            k = {"x": chan(tls.get("translatex"), t, "value", 0, 0.0) or 0.0, "y": chan(tls.get("translatey"), t, "value", 0, 0.0) or 0.0}
            if t > 0:
                k = {"time": t, **k}
            if any(kk[i].get("curve") == "stepped" for kk in (tls.get("translatex") or [], tls.get("translatey") or []) for i in range(len(kk)) if abs(_kt(kk[i]) - t) < 1e-9):
                k["curve"] = "stepped"
            keys.append(k)
        tls.pop("translatex", None); tls.pop("translatey", None)
        tls["translate"] = keys
    keys = tls.get("translate")
    if not keys:
        return False
    c, sn = math.cos(ang * DEG), math.sin(ang * DEG)
    for k in keys:
        x, y = k.get("x", 0.0), k.get("y", 0.0)
        k["x"], k["y"] = _r(c * x - sn * y), _r(sn * x + c * y)
        cv = k.get("curve")
        if isinstance(cv, list) and len(cv) == 8:
            k["curve"] = [cv[0], _r(c * cv[1] - sn * cv[5]), cv[2], _r(c * cv[3] - sn * cv[7]),
                          cv[4], _r(sn * cv[1] + c * cv[5]), cv[6], _r(sn * cv[3] + c * cv[7])]
    return True


def _rot_deform(data, bidx, slot_bone, name, ang):
    """offset deform là vector trong hệ xương: xương bidx xoay -> xoay offset của đỉnh gắn xương đó (ang = -dr). Trả số key sửa."""
    n = 0
    names = [b["name"] for b in data.get("bones", [])]
    for anim in (data.get("animations") or {}).values():
        for skin, slots in (anim.get("deform") or {}).items():
            sk = next((x for x in data.get("skins", []) if x.get("name") == skin), None)
            for slot, atts in slots.items():
                for an, keys in atts.items():
                    a = ((sk or {}).get("attachments") or {}).get(slot, {}).get(an)
                    if not a or a.get("type") != "mesh" or not a.get("vertices"):
                        continue
                    nv = len(a["uvs"]) // 2
                    pair_bone = None
                    if _weighted(a, nv):
                        pair_bone, v, i = [], a["vertices"], 0
                        while i < len(v):
                            c = int(v[i]); i += 1
                            for _ in range(c):
                                pair_bone.append(int(v[i])); i += 4
                    elif slot_bone.get(slot) != name:
                        continue
                    for key in keys:
                        vv = key.get("vertices")
                        if not vv:
                            continue
                        off = int(key.get("offset", 0)) // 2
                        for q in range(len(vv) // 2):
                            if pair_bone is None or (off + q < len(pair_bone) and pair_bone[off + q] == bidx):
                                vv[2 * q], vv[2 * q + 1] = (_r(u) for u in _rot(vv[2 * q], vv[2 * q + 1], ang)); n += 1
    return n


def _move_one(data, name, dw, om, out, cons, fps, aim_len=None):
    """dời đầu xương `name` dw (thế giới), xoay trục om độ (thế giới) quanh đầu mới; aim_len = độ dài thế giới đặt lại cho xương (None = giữ)."""
    bones = data.get("bones", [])
    names = [b["name"] for b in bones]
    B = dict(zip(names, bones))
    W = setup_worlds(data)
    bn = B[name]
    par = W.get(bn.get("parent"))
    Pl = par[:4] if par else (1, 0, 0, 1)
    qx, qy = ap2(inv2(Pl), dw[0], dw[1])                      # dời của đầu xương trong hệ xương cha
    M = W[name][:4]
    d_b = ap2(inv2(M), dw[0], dw[1])                          # trong hệ local của chính xương (con, ảnh, đỉnh tính theo hệ này)
    dr = 0.0
    if abs(om) > 1e-6:   # xoay trục xương om độ (thế giới): tìm dr local sao cho trục X của xương quay đúng om
        u = ap2(M, 1.0, 0.0); t = _rot(u[0], u[1], om); v = ap2(inv2(M), t[0], t[1])
        dr = math.degrees(math.atan2(v[1], v[0]))
        tl = [(anim.get("bones") or {}).get(name) or {} for anim in (data.get("animations") or {}).values()]
        odd = [c["name"] for c in [bn] + [k for k in bones if k.get("parent") == name] if c.get("inherit", "normal") != "normal"]
        if odd:
            raise ValueError(f"{name}: xương hoặc xương con ({', '.join(odd)}) dùng inherit đặc biệt nên chưa xoay pivot được, chỉ dời được")
        if not _conformal(bn, tl):
            raise ValueError(f"{name}: xương có scale / shear lệch (x khác y) nên chưa xoay pivot được, chỉ dời được")
    # 1) anim của xương này (cần setup cũ nên làm trước khi đổi setup)
    out["anims"] += fix_anim_translate(data, bn, d_b, fps)
    # 2) setup của xương và xương con trực tiếp
    bn["x"] = _r(bn.get("x", 0.0) + qx); bn["y"] = _r(bn.get("y", 0.0) + qy)
    if dr:
        bn["rotation"] = _r(bn.get("rotation", 0.0) + dr)
    if aim_len is not None:
        sc = math.hypot(*ap2(M, math.cos(dr * DEG), math.sin(dr * DEG)))
        if sc > 1e-9:
            bn["length"] = _r(aim_len / sc)
    kid_names = []
    for c in bones:
        if c.get("parent") == name:
            kid_names.append(c["name"])
            x, y = _xf(c.get("x", 0.0), c.get("y", 0.0), d_b, dr)
            c["x"] = _r(x); c["y"] = _r(y)
            if dr:
                c["rotation"] = _r(c.get("rotation", 0.0) - dr)
    if dr:
        for anim in (data.get("animations") or {}).values():
            for kn in kid_names:
                tls = (anim.get("bones") or {}).get(kn)
                if tls:
                    _rot_translate(tls, -dr)
    # 3) ảnh gắn vào xương + đỉnh weight
    bidx = names.index(name)
    slot_bone = {s["name"]: s.get("bone") for s in data.get("slots", [])}
    for skin in data.get("skins", []):
        for slot, atts in (skin.get("attachments") or {}).items():
            for a in atts.values():
                t = a.get("type", "region")
                if t == "linkedmesh":
                    continue
                nv = len(a.get("uvs", [])) // 2 if t == "mesh" else a.get("vertexCount", 0)
                if t in ("mesh", "path", "boundingbox", "clipping") and a.get("vertices"):
                    if _weighted(a, nv):
                        out["weights"] += _shift_weighted(a, bidx, d_b, dr)
                    elif slot_bone.get(slot) == name:
                        _shift_vertices(a, d_b, dr); out["attachments"] += 1
                elif t in ("region", "point") and slot_bone.get(slot) == name:
                    x, y = _xf(a.get("x", 0.0), a.get("y", 0.0), d_b, dr)
                    a["x"], a["y"] = _r(x), _r(y)
                    if dr:
                        a["rotation"] = _r(a.get("rotation", 0.0) - dr)
                    out["attachments"] += 1
    if dr:
        _rot_deform(data, bidx, slot_bone, name, -dr)
    out["moved"] += 1
    if name in cons:
        out["warnings"].append(f"{name} nằm trong constraint (IK / transform / path / physics): anim có thể lệch, hãy xem lại")
    mode = bn.get("inherit", "normal")
    kids = [c["name"] for c in bones if c.get("parent") == name and c.get("inherit", "normal") not in ("normal", "onlyTranslation")]
    if mode not in ("normal", "onlyTranslation") or kids:
        out["warnings"].append(f"{name}: xương hoặc xương con dùng inherit đặc biệt ({mode}{', con: ' + ', '.join(kids) if kids else ''}): anim có thể lệch nhẹ khi xương quay")


def linked_child(data, W, name, bones=None):
    """xương con 'nối tiếp' của xương name (đầu xương con nằm ở ngọn xương): con gần ngọn nhất, trong ngưỡng 0,2 * length + 3. Không có -> None."""
    bones = bones or data.get("bones", [])
    bn = next(b for b in bones if b["name"] == name)
    Wm, ln = W[name], bn.get("length", 0.0)
    tip = (Wm[4] + ln * Wm[0], Wm[5] + ln * Wm[2])
    best = None
    for c in bones:
        if c.get("parent") == name:
            h = W[c["name"]]
            d = math.hypot(h[4] - tip[0], h[5] - tip[1])
            if best is None or d < best[0]:
                best = (d, c["name"])
    return best[1] if best and best[0] <= 0.2 * ln + 3 else None


def _wrap(a):
    while a > 180:
        a -= 360
    while a <= -180:
        a += 360
    return a


def move_joints_data(data, moves, aim_child=True, aim_parent=True):
    """sửa data tại chỗ. moves {tên: [dx, dy] hoặc {dx, dy, rot}} (thế giới, setup pose).
    aim_child: ngọn xương luôn hướng về xương con nối tiếp (như Maya; xoay tay rot != 0 thì theo tay); aim_parent: xương cha cũng hướng ngọn về đầu xương vừa dời.
    Trả {moved, attachments, weights, anims, warnings}."""
    bones = data.get("bones", [])
    B = {b["name"]: b for b in bones}
    fps = float((data.get("skeleton") or {}).get("fps") or 30)
    cons = set()
    for key in ("ik", "transform", "path", "physics"):
        for c in data.get(key, []) or []:
            cons.update(c.get("bones", []) or [])
            for k in ("target", "bone"):
                if c.get(k):
                    cons.add(c[k])
    out = {"moved": 0, "attachments": 0, "weights": 0, "anims": 0, "warnings": []}
    for name, dw in moves.items():
        if name not in B:
            raise ValueError("không có xương " + name)
        if isinstance(dw, dict):
            om = float(dw.get("rot", 0.0)); dw = (float(dw.get("dx", 0.0)), float(dw.get("dy", 0.0)))
        else:
            om = 0.0; dw = (float(dw[0]), float(dw[1]))
        if abs(dw[0]) < 1e-6 and abs(dw[1]) < 1e-6 and abs(om) < 1e-6:
            continue
        W = setup_worlds(data)
        bn = B[name]
        child = linked_child(data, W, name)
        parent = bn.get("parent")
        parent_linked = bool(parent) and linked_child(data, W, parent) == name
        new_head = (W[name][4] + dw[0], W[name][5] + dw[1])
        aim_len = None
        if aim_child and child and abs(om) < 1e-6:
            ch = W[child]
            vx, vy = ch[4] - new_head[0], ch[5] - new_head[1]
            dist = math.hypot(vx, vy)
            if dist > 1e-3:
                om_aim = _wrap(math.degrees(math.atan2(vy, vx)) - math.degrees(math.atan2(W[name][2], W[name][0])))
                try:
                    _move_one(copy_for_check(data), name, dw, om_aim, {"moved": 0, "anims": 0, "attachments": 0, "weights": 0, "warnings": []}, cons, fps, dist)
                    om, aim_len = om_aim, dist
                except ValueError as e:
                    out["warnings"].append(f"{name}: không hướng ngọn về {child} được ({str(e).split(': ', 1)[-1]})")
        _move_one(data, name, dw, om, out, cons, fps, aim_len)
        out["moved"] += 1
        if aim_parent and parent_linked:
            W2 = setup_worlds(data)
            pw, hw = W2[parent], W2[name]
            vx, vy = hw[4] - pw[4], hw[5] - pw[5]
            dist = math.hypot(vx, vy)
            if dist > 1e-3:
                om_p = _wrap(math.degrees(math.atan2(vy, vx)) - math.degrees(math.atan2(pw[2], pw[0])))
                try:
                    _move_one(copy_for_check(data), parent, (0.0, 0.0), om_p, {"moved": 0, "anims": 0, "attachments": 0, "weights": 0, "warnings": []}, cons, fps, dist)
                    _move_one(data, parent, (0.0, 0.0), om_p, out, cons, fps, dist)
                except ValueError as e:
                    out["warnings"].append(f"{parent}: không hướng ngọn theo {name} được ({str(e).split(': ', 1)[-1]})")
    out["warnings"] = list(dict.fromkeys(out["warnings"]))
    return out


def copy_for_check(data):
    """bản sao nhẹ để thử xem phép xoay có hợp lệ không (chỉ cần bones + animations của xương)."""
    import copy
    return copy.deepcopy(data)


def move_joints(b, safe, backup, save):
    import json
    js = safe(b.get("json", ""))
    if not js or not os.path.isfile(js):
        raise ValueError("không thấy file")
    moves = b.get("moves") or {}
    if not moves:
        raise ValueError("chưa dời xương nào")
    data = json.load(open(js, encoding="utf8"))
    res = move_joints_data(data, moves, bool(b.get("aim_child", True)), bool(b.get("aim_parent", True)))
    if not res["moved"]:
        raise ValueError("độ dời bằng 0")
    backup(js)
    save(js, data)
    return res


def max_diff(before, after, step=1 / 30, anims=None):
    """kiểm: sai lệch lớn nhất (đơn vị Spine) của vị trí thế giới mọi đỉnh ảnh / lưới giữa hai bản skeleton, ở setup và mọi frame anim."""
    worst, where = 0.0, ""
    for tag, d in (("setup", None),) + tuple((a, a) for a in (anims or list((before.get("animations") or {}).keys()))):
        dur = 0.0
        if d:
            for tl in (before["animations"][d].get("bones") or {}).values():
                for kk in tl.values():
                    dur = max(dur, _kt(kk[-1]))
        t = 0.0
        while True:
            ts = t + 1e-6   # lệch nhẹ khỏi đúng mốc key stepped (đúng mốc, số học float rơi vào bên nào cũng được)
            Wa, Wb = pose_worlds(before, d, ts), pose_worlds(after, d, ts)
            pa, pb = _points(before, Wa), _points(after, Wb)
            for key in pa:
                if key not in pb or len(pa[key]) != len(pb[key]):
                    return 1e9, "khác cấu trúc " + str(key)
                for i, (p, q) in enumerate(zip(pa[key], pb[key])):
                    e = math.hypot(p[0] - q[0], p[1] - q[1])
                    if e > worst:
                        worst, where = e, f"{tag} t={t:.3f} {key} #{i}"
            if t >= dur:
                break
            t = min(dur, t + step)
    return worst, where


def _points(data, W):
    names = [b["name"] for b in data.get("bones", [])]
    slot_bone = {s["name"]: s.get("bone") for s in data.get("slots", [])}
    out = {}
    for skin in data.get("skins", []):
        for slot, atts in (skin.get("attachments") or {}).items():
            for an, a in atts.items():
                t = a.get("type", "region")
                if t in ("region", "point"):
                    w = W[slot_bone[slot]]
                    out[(skin.get("name"), slot, an)] = [(w[0] * a.get("x", 0) + w[1] * a.get("y", 0) + w[4], w[2] * a.get("x", 0) + w[3] * a.get("y", 0) + w[5])]
                elif t == "mesh" and a.get("vertices"):
                    nv = len(a["uvs"]) // 2
                    v, pts = a["vertices"], []
                    if len(v) == nv * 2:
                        w = W[slot_bone[slot]]
                        pts = [(w[0] * v[i] + w[1] * v[i + 1] + w[4], w[2] * v[i] + w[3] * v[i + 1] + w[5]) for i in range(0, len(v), 2)]
                    else:
                        i = 0
                        while i < len(v):
                            n = int(v[i]); i += 1; x = y = 0.0
                            for _ in range(n):
                                w = W[names[int(v[i])]]
                                vx, vy, wt = v[i + 1], v[i + 2], v[i + 3]
                                x += (w[0] * vx + w[1] * vy + w[4]) * wt; y += (w[2] * vx + w[3] * vy + w[5]) * wt
                                i += 4
                            pts.append((x, y))
                    out[(skin.get("name"), slot, an)] = pts
    return out
