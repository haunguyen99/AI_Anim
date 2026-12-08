# -*- coding: utf-8 -*-
"""
Straighten UV for Maya (2022 - 2026, Python 3)
================================================

CAI DAT: keo tha file nay vao viewport Maya. Tool tu chep vao thu muc scripts,
them nut "SUV" len shelf dang mo va mo cua so.

Mo lai bang tay:   import straighten_uv; straighten_uv.show()

1. Rectify (Grid): chon face / shell / object (UV da cat tay) -> moi canh thanh ngang
   hoac doc, cot / hang thang tuyet doi, do dai theo 3D (khong gian), giu dien tich shell.
   Shell cong (dai uon quanh goc) van duoc duoi thang. Vung quanh goc / diem sao khong
   the thang thi giu dang unfold, khong lat o.
2. Align shell (chon nhieu shell, click 1 face moi shell la du):
   - Xoay theo flow mesh: huong len cua mesh (Y the gioi) -> huong +V cua moi shell.
   - Xoay thang shell theo canh (canh dai doc / ngang).
   - Noi theo mesh: shell cat ra nhung chung seam -> xoay + dat sat canh nhau nhu tren mesh.
   - Can trai / phai / tren / duoi / giua, xep sat thanh hang / cot, cung density.
Moi lenh la mot buoc Undo (Ctrl+Z).
"""
from __future__ import print_function

import math
import os
import shutil
from collections import defaultdict, deque

import maya.cmds as cmds
import maya.mel as mel
import maya.api.OpenMaya as om

TOOL_NAME = "Straighten UV"
VERSION = "1.3.0"
WIN = "straightenUV_win"
OPT = "straightenUV_"
SHELF_LABEL = "SUV"
MODULE = "straighten_uv"


# --------------------------------------------------------------------------- utils
def _warn(msg):
    om.MGlobal.displayWarning("[Straighten UV] " + msg)


def _info(msg):
    om.MGlobal.displayInfo("[Straighten UV] " + msg)


def _undoable(fn):
    def wrap(*a, **k):
        cmds.undoInfo(openChunk=True, chunkName=fn.__name__)
        try:
            return fn(*a, **k)
        finally:
            cmds.undoInfo(closeChunk=True)
    wrap.__name__ = fn.__name__
    wrap.__doc__ = fn.__doc__
    return wrap


def _selected_faces():
    """[(MDagPath, set(face ids))] theo thu tu chon (tu cmds.ls orderedSelection)."""
    sel = cmds.ls(orderedSelection=True, l=True) or cmds.ls(sl=True, l=True) or []
    out = {}
    order = []
    for item in sel:
        conv = cmds.polyListComponentConversion(item, toFace=True) or []
        sl = om.MSelectionList()
        for c in conv:
            try:
                sl.add(c)
            except Exception:
                pass
        for i in range(sl.length()):
            try:
                dag, comp = sl.getComponent(i)
            except Exception:
                continue
            if comp.isNull():
                continue
            try:
                dag.extendToShape()
            except Exception:
                pass
            key = dag.fullPathName()
            if key not in out:
                out[key] = (dag, set(), [])
                order.append(key)
            ids = om.MFnSingleIndexedComponent(comp).getElements()
            out[key][1].update(ids)
            out[key][2].append(ids[0] if len(ids) else None)
    return [(out[k][0], out[k][1], out[k][2]) for k in order]


def _dist(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def _mean(xs, default=0.0):
    return sum(xs) / len(xs) if xs else default


def _signed_area(pts):
    s = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        s += x0 * y1 - x1 * y0
    return 0.5 * s


def _ek(a, b):
    return (a, b) if a < b else (b, a)


def _rot(p, c, ang, s=1.0):
    ca, sa = math.cos(ang), math.sin(ang)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + s * (ca * x - sa * y), c[1] + s * (sa * x + ca * y))


class MeshUV(object):
    """UV cua mot mesh (UV set hien hanh): doc bang API, ghi bang polyEditUV (undo duoc)."""

    def __init__(self, dag):
        self.dag = om.MDagPath(dag)
        self.path = self.dag.fullPathName()
        self.fn = om.MFnMesh(self.dag)
        self.uvset = self.fn.currentUVSetName()
        counts, verts = self.fn.getVertices()
        verts = list(verts)
        self.face_verts = []
        k = 0
        for c in counts:
            self.face_verts.append(verts[k:k + c])
            k += c
        self._pts = None
        self.reload()

    def reload(self):
        us, vs = self.fn.getUVs(self.uvset)
        self.u = list(us)
        self.v = list(vs)
        counts, ids = self.fn.getAssignedUVs(self.uvset)
        ids = list(ids)
        self.face_uvs = []
        k = 0
        for c in counts:
            self.face_uvs.append(ids[k:k + c])
            k += c

    @property
    def pts(self):
        if self._pts is None:
            self._pts = [(p.x, p.y, p.z) for p in self.fn.getPoints(om.MSpace.kWorld)]
        return self._pts

    def pos(self, i):
        return (self.u[i], self.v[i])

    def apply(self, newpos):
        n = 0
        for i, (nu, nv) in newpos.items():
            du = nu - self.u[i]
            dv = nv - self.v[i]
            if abs(du) < 1e-9 and abs(dv) < 1e-9:
                continue
            cmds.polyEditUV("%s.map[%d]" % (self.path, i), u=du, v=dv,
                            relative=True, uvSetName=self.uvset)
            self.u[i] = nu
            self.v[i] = nv
            n += 1
        return n

    def comp(self, kind, ids):
        return ["%s.%s[%d]" % (self.path, kind, i) for i in sorted(ids)]


def _shells(mesh, faces):
    faces = [f for f in faces if mesh.face_uvs[f]]
    parent = dict((f, f) for f in faces)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    owner = {}
    for f in faces:
        for uv in mesh.face_uvs[f]:
            if uv in owner:
                a, b = find(f), find(owner[uv])
                if a != b:
                    parent[a] = b
            else:
                owner[uv] = f
    groups = defaultdict(list)
    for f in faces:
        groups[find(f)].append(f)
    return list(groups.values())


class Shell(object):
    def __init__(self, mesh, faces):
        self.mesh = mesh
        self.faces = list(faces)
        self.uvs = sorted(set(uv for f in self.faces for uv in mesh.face_uvs[f]))

    def bbox(self):
        us = [self.mesh.u[i] for i in self.uvs]
        vs = [self.mesh.v[i] for i in self.uvs]
        return min(us), min(vs), max(us), max(vs)

    def center(self):
        b = self.bbox()
        return (0.5 * (b[0] + b[2]), 0.5 * (b[1] + b[3]))

    def area(self):
        return sum(abs(_signed_area([self.mesh.pos(i) for i in self.mesh.face_uvs[f]]))
                   for f in self.faces)

    def winding(self):
        s = sum(_signed_area([self.mesh.pos(i) for i in self.mesh.face_uvs[f]])
                for f in self.faces)
        return 1 if s >= 0 else -1

    def transform(self, fn):
        return self.mesh.apply(dict((i, fn(self.mesh.pos(i))) for i in self.uvs))

    def move(self, du, dv):
        return self.transform(lambda p: (p[0] + du, p[1] + dv))

    def rotate(self, ang, pivot=None, scale=1.0):
        c = pivot or self.center()
        return self.transform(lambda p: _rot(p, c, ang, scale))


def _get_shells(expand=True):
    """Shell dang chon, shell dau = shell chon dau tien."""
    out = []
    for dag, faces, firsts in _selected_faces():
        mesh = MeshUV(dag)
        if expand:
            allf = _shells(mesh, range(len(mesh.face_uvs)))
            shells = [Shell(mesh, s) for s in allf if faces.intersection(s)]
        else:
            shells = [Shell(mesh, s) for s in _shells(mesh, faces)]
        first = firsts[0] if firsts else None
        shells.sort(key=lambda s: 0 if first in s.faces else 1)
        out.extend(shells)
    return out


# --------------------------------------------------------------------------- rectify
def _area3d(mesh, faces):
    P = mesh.pts
    a3 = 0.0
    for f in faces:
        vs = mesh.face_verts[f]
        for k in range(1, len(vs) - 1):
            p0, p1, p2 = P[vs[0]], P[vs[k]], P[vs[k + 1]]
            ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
            vx, vy, vz = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
            a3 += 0.5 * math.sqrt((uy * vz - uz * vy) ** 2 + (uz * vx - ux * vz) ** 2 +
                                  (ux * vy - uy * vx) ** 2)
    return a3


def _star_count(mesh, faces):
    """So diem sao: UV trong shell co so face quanh no khac 4 (o bien: hon 3)."""
    nface = defaultdict(int)
    edge_cnt = defaultdict(int)
    for f in faces:
        c = mesh.face_uvs[f]
        n = len(c)
        for k in range(n):
            nface[c[k]] += 1
            edge_cnt[_ek(c[k], c[(k + 1) % n])] += 1
    border = set()
    for (a, b), n in edge_cnt.items():
        if n == 1:
            border.add(a)
            border.add(b)
    return sum(1 for uv, n in nface.items()
               if (uv not in border and n != 4) or (uv in border and n > 3))


def _solve_axis(uvs, x0, zero_edges, len_edges, free_edges):
    """Giai mot truc (u hoac v).
    zero_edges: [(a, b, dev)] canh phai thang hang tren truc nay (cung toa do)
    len_edges / free_edges: [(a, b, d, w)] muon x_b - x_a = d voi trong so w.
    UV noi bang zero_edges gop thanh mot bien (thang tuyet doi), tru khi gop lam
    sap mot canh khac (quanh diem sao) -> canh do thanh rang buoc mem."""
    parent = dict((i, i) for i in uvs)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    conf = defaultdict(set)
    for a, b, d, w in len_edges + free_edges:
        if abs(d) > 1e-12:
            conf[a].add(b)
            conf[b].add(a)
    members = dict((i, [i]) for i in uvs)
    cset = dict((i, set(conf[i])) for i in uvs)
    soft = []
    skipped = 0
    for a, b, dev in sorted(zero_edges, key=lambda e: e[2]):
        ra, rb = find(a), find(b)
        if ra == rb:
            continue
        if len(cset[ra]) > len(cset[rb]):
            ra, rb = rb, ra
        if any(find(x) == rb for x in cset[ra]):
            soft.append((a, b, 0.0, 1.0))
            skipped += 1
            continue
        parent[ra] = rb
        members[rb].extend(members.pop(ra))
        cset[rb] |= cset.pop(ra)
    roots = list(members.keys())
    idx = dict((r, k) for k, r in enumerate(roots))
    n = len(roots)
    var = dict((i, idx[find(i)]) for i in uvs)
    X0 = [_mean([x0[i] for i in members[r]]) for r in roots]
    E = []
    for a, b, d, w in len_edges + free_edges + soft:
        ca, cb = var[a], var[b]
        if ca != cb:
            E.append((ca, cb, d, w))
    eps = 1e-6
    diag = [eps] * n
    rhs = [eps * X0[k] for k in range(n)]
    for ca, cb, d, w in E:
        diag[ca] += w
        diag[cb] += w
        rhs[cb] += w * d
        rhs[ca] -= w * d

    def mul(x):
        y = [eps * val for val in x]
        for ca, cb, d, w in E:
            t = w * (x[cb] - x[ca])
            y[cb] += t
            y[ca] -= t
        return y

    x = list(X0)
    Ax = mul(x)
    r = [rhs[k] - Ax[k] for k in range(n)]
    z = [r[k] / diag[k] for k in range(n)]
    p = list(z)
    rz = sum(r[k] * z[k] for k in range(n))
    tol = 1e-24 * max(1.0, sum(val * val for val in rhs))
    for _ in range(max(200, 4 * n)):
        if sum(val * val for val in r) < tol:
            break
        Ap = mul(p)
        pAp = sum(p[k] * Ap[k] for k in range(n))
        if abs(pAp) < 1e-30:
            break
        al = rz / pAp
        for k in range(n):
            x[k] += al * p[k]
            r[k] -= al * Ap[k]
        z = [r[k] / diag[k] for k in range(n)]
        rz2 = sum(r[k] * z[k] for k in range(n))
        be = rz2 / rz if rz else 0.0
        rz = rz2
        p = [z[k] + be * p[k] for k in range(n)]
    return dict((i, x[var[i]]) for i in uvs), skipped


def _rectify_shell(mesh, faces, spacing, snap, keep_area):
    uvs = sorted(set(uv for f in faces for uv in mesh.face_uvs[f]))
    a_uv = sum(abs(_signed_area([mesh.pos(i) for i in mesh.face_uvs[f]])) for f in faces)
    a_3d = _area3d(mesh, faces)
    k3 = math.sqrt(a_uv / a_3d) if a_3d > 1e-12 and a_uv > 1e-12 else 1.0
    c0 = (_mean([mesh.u[i] for i in uvs]), _mean([mesh.v[i] for i in uvs]))

    # khung huong cuc bo tung face (mod 90 do), go lien mach theo shell -> shell cong van dung
    P = mesh.pts
    edges = {}
    face_edges = {}
    phi = {}
    for f in faces:
        c = mesh.face_uvs[f]
        vs = mesh.face_verts[f]
        n = len(c)
        sx = sy = 0.0
        fe = []
        for k in range(n):
            a, b = c[k], c[(k + 1) % n]
            if a == b:
                continue
            key = _ek(a, b)
            fe.append(key)
            pa, pb = P[vs[k]], P[vs[(k + 1) % n]]
            L3 = math.sqrt(sum((pb[t] - pa[t]) ** 2 for t in range(3)))
            A, B = mesh.pos(a), mesh.pos(b)
            L = _dist(A, B)
            t = math.atan2(B[1] - A[1], B[0] - A[0])
            sx += L * math.cos(4 * t)
            sy += L * math.sin(4 * t)
            if key in edges:
                edges[key][2].append(L3)
                edges[key][3].append(f)
            else:
                edges[key] = (a, b, [L3], [f])
        face_edges[f] = fe
        phi[f] = math.atan2(sy, sx) / 4.0

    def quadness(f):
        return 0 if len(mesh.face_uvs[f]) == 4 else 1

    order = sorted(faces, key=quadness)
    Phi = {}
    quarter = math.pi / 2
    for seed in order:
        if seed in Phi:
            continue
        Phi[seed] = phi[seed]
        q = deque([seed])
        while q:
            f = q.popleft()
            for key in face_edges[f]:
                for g in edges[key][3]:
                    if g in Phi:
                        continue
                    k = round((Phi[f] - phi[g]) / quarter)
                    Phi[g] = phi[g] + k * quarter
                    q.append(g)
    start = order[0]
    theta = Phi[start]
    cur = dict((i, _rot(mesh.pos(i), c0, -theta)) for i in uvs)

    lim = math.radians(30)
    wsign = 1 if sum(_signed_area([mesh.pos(i) for i in mesh.face_uvs[f]]) for f in faces) >= 0 else -1
    uv_faces = defaultdict(list)
    for f in faces:
        for uv in mesh.face_uvs[f]:
            uv_faces[uv].append(f)

    def zone_frames(soft_faces):
        """Khung huong chung cho tung cum o giu dang (median Phi) -> giu dang cung khoi."""
        fr = {}
        left = set(soft_faces)
        while left:
            seed = left.pop()
            comp = [seed]
            q = deque([seed])
            while q:
                f = q.popleft()
                for key in face_edges[f]:
                    for g in edges[key][3]:
                        if g in left:
                            left.discard(g)
                            comp.append(g)
                            q.append(g)
            vals = sorted(Phi[f] for f in comp)
            m = vals[len(vals) // 2]
            for f in comp:
                fr[f] = m
        return fr

    # hang o (edge ring): canh doi dien trong moi quad noi lai, kem chieu (parity)
    rp = {}
    rpar = {}

    def rfind(e):
        par = 1
        while rp[e] != e:
            par *= rpar[e]
            e = rp[e]
        return e, par

    broken = set()
    for f in faces:
        c = mesh.face_uvs[f]
        if len(c) != 4 or len(set(c)) != 4:
            continue
        for (p0, p1), (q0, q1) in (((c[0], c[1]), (c[3], c[2])), ((c[1], c[2]), (c[0], c[3]))):
            e1, e2 = _ek(p0, p1), _ek(q0, q1)
            s1 = 1 if p0 < p1 else -1
            s2 = 1 if q0 < q1 else -1
            for e in (e1, e2):
                if e not in rp:
                    rp[e] = e
                    rpar[e] = 1
            r1, a1 = rfind(e1)
            r2, a2 = rfind(e2)
            want = s1 * s2  # chieu chuan e1 so voi e2
            if r1 == r2:
                if a1 * a2 != want:
                    broken.add(r1)
                continue
            rp[r2] = r1
            rpar[r2] = a1 * a2 * want
    votes = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0])  # H, V, chieu H, chieu V
    strong = defaultdict(lambda: [0.0, 0.0])
    for key, (a, b, L3s, fs) in edges.items():
        if key not in rp:
            continue
        fr = [Phi[f] for f in fs]
        if len(fr) == 2 and abs(fr[0] - fr[1]) > lim:
            continue
        A, B = mesh.pos(a), mesh.pos(b)
        if a > b:
            A, B = B, A  # chieu chuan (min -> max)
        rel = math.atan2(B[1] - A[1], B[0] - A[0]) - _mean(fr)
        Lr = _dist(A, B)
        w = Lr * abs(math.cos(2 * rel))
        r, par = rfind(key)
        if math.cos(2 * rel) > 0:
            votes[r][0] += w
        else:
            votes[r][1] += w
        if abs(math.cos(2 * rel)) > 0.7:
            strong[r][0 if math.cos(2 * rel) > 0 else 1] += Lr
        votes[r][2] += Lr * par * math.cos(rel)
        votes[r][3] += Lr * par * math.sin(rel)
    # hang chac chan (lech ro rang) quyet dinh; hang mo ho (vd hang cat qua goc vat 45 do)
    # lay nguoc loai voi cac hang ke ben trong cung quad
    rlab = {}
    weak = set()
    for r, (vh, vv, oh, ov) in votes.items():
        sh_, sv_ = strong[r]
        if min(sh_, sv_) > 0.2 * (sh_ + sv_):
            broken.add(r)  # hang vong quanh diem sao: vua ngang vua doc -> xet tung canh
        if r in broken:
            continue
        rlab[r] = "H" if vh >= vv else "V"
        if abs(vh - vv) < 0.3 * (vh + vv) or vh + vv <= 1e-12:
            weak.add(r)
    nb = defaultdict(set)
    for f in faces:
        c = mesh.face_uvs[f]
        if len(c) != 4 or len(set(c)) != 4:
            continue
        r0 = rfind(_ek(c[0], c[1]))[0]
        r1 = rfind(_ek(c[1], c[2]))[0]
        nb[r0].add(r1)
        nb[r1].add(r0)
    for _ in range(3):
        for r in list(weak):
            sure = [rlab[x] for x in nb[r] if x in rlab and x not in weak]
            if sure:
                h = sum(1 for x in sure if x == "H")
                rlab[r] = "V" if h * 2 >= len(sure) else "H"
                weak.discard(r)
    ring_label = {}
    for key in rp:
        r, par = rfind(key)
        if r not in rlab:
            continue
        vh, vv, oh, ov = votes[r]
        o = oh if rlab[r] == "H" else ov
        ring_label[key] = (rlab[r], (1 if o >= 0 else -1) * par)

    def solve(soft_uvs):
        soft_faces = set(f for uv in soft_uvs for f in uv_faces[uv])
        zf = zone_frames(soft_faces)
        H, V, F = [], [], []
        for a, b, L3s, fs in edges.values():
            fr = [Phi[f] for f in fs]
            L = k3 * _mean(L3s)
            A, B = mesh.pos(a), mesh.pos(b)
            dx, dy = B[0] - A[0], B[1] - A[1]
            Lc = _dist(A, B)
            if a in soft_uvs or b in soft_uvs:
                zs = [zf[f] for f in fs if f in zf]
                rel = math.atan2(dy, dx) - (zs[0] if zs else _mean(fr))
                F.append((a, b, math.cos(rel) * Lc, math.sin(rel) * Lc, 1.0))
                continue
            frame = None if (len(fr) == 2 and abs(fr[0] - fr[1]) > lim) else _mean(fr)
            rel = math.atan2(dy, dx) - (frame if frame is not None else _mean(fr))
            rel = (rel + math.pi) % (2 * math.pi) - math.pi
            ldx, ldy = math.cos(rel) * Lc, math.sin(rel) * Lc
            rl = ring_label.get(_ek(a, b))
            if rl is not None:
                # theo hang o: ca hang canh doi dien cung loai + cung chieu (goc vat cung dung)
                lab, sg = rl
                dirsign = 1.0 if a < b else -1.0
                dev = abs(math.sin(rel)) if lab == "H" else abs(math.cos(rel))
                (H if lab == "H" else V).append((a, b, sg * dirsign, L, dev))
                continue
            if frame is not None:
                if abs(rel) < lim or abs(abs(rel) - math.pi) < lim:
                    H.append((a, b, math.copysign(1.0, ldx), L, abs(math.sin(rel))))
                    continue
                if abs(abs(rel) - quarter) < lim:
                    V.append((a, b, math.copysign(1.0, ldy), L, abs(math.cos(rel))))
                    continue
            F.append((a, b, ldx, ldy, 0.3))
        if spacing in ("even", "square"):
            mh = _mean([e[3] for e in H], 0.0)
            mv = _mean([e[3] for e in V], mh)
            mh = mh or mv
            if spacing == "square":
                mh = mv = _mean([e[3] for e in H + V], 0.0)
            H = [e[:3] + (mh,) + e[4:] for e in H]
            V = [e[:3] + (mv,) + e[4:] for e in V]
        u, _ = _solve_axis(
            uvs, dict((i, cur[i][0]) for i in uvs),
            [(a, b, dev) for a, b, sg, L, dev in V],
            [(a, b, sg * L, 1.0) for a, b, sg, L, dev in H],
            [(a, b, dx, w) for a, b, dx, dy, w in F])
        v, _ = _solve_axis(
            uvs, dict((i, cur[i][1]) for i in uvs),
            [(a, b, dev) for a, b, sg, L, dev in H],
            [(a, b, sg * L, 1.0) for a, b, sg, L, dev in V],
            [(a, b, dy, w) for a, b, dx, dy, w in F])
        return dict((i, (u[i], v[i])) for i in uvs)

    # o bi lat / dep -> vung quanh giu dang unfold, lam lai (toi da 6 vong, moi vong noi rong 1 vong o)
    # o da lat / dep san trong UV goc: khong tinh la loi cua lan rectify nay
    fa3 = dict((f, _area3d(mesh, [f])) for f in faces)
    orig_bad = _bad_faces(None, mesh, faces, fa3, wsign, dict((i, mesh.pos(i)) for i in uvs))
    soft = set()
    first_bad = None
    for _ in range(8):
        new = solve(soft)
        bad = [f for f in _bad_faces(None, mesh, faces, fa3, wsign, new) if f not in orig_bad]
        if not bad:
            break
        if first_bad is None:
            first_bad = bad
        grow = set(uv for f in bad for uv in mesh.face_uvs[f])
        ring = set(uv for x in grow for f in uv_faces[x] for uv in mesh.face_uvs[f])
        soft |= ring
    else:
        # khong ra ket qua sach -> khong dong vao shell, tra ve o loi de chon cho nguoi dung xem
        return None, set(first_bad), orig_bad
    soft_faces = set(f for uv in soft for f in uv_faces[uv])

    nc = (_mean([p[0] for p in new.values()]), _mean([p[1] for p in new.values()]))
    scale = 1.0
    if keep_area:
        a_new = sum(abs(_signed_area([new[i] for i in mesh.face_uvs[f]])) for f in faces)
        if a_new > 1e-12:
            scale = math.sqrt(a_uv / a_new)
    ang = 0.0 if snap else theta
    out = {}
    for i, p in new.items():
        r = _rot(p, nc, ang, scale)
        out[i] = (r[0] - nc[0] + c0[0], r[1] - nc[1] + c0[1])
    return out, soft_faces, orig_bad


def _bad_faces(_unused, mesh, faces, fa3, wsign, pos):
    """O lat (nguoc chieu shell) hoac dep (UV/3D < 2% trung vi cua shell)."""
    ratio = {}
    for f in faces:
        a = wsign * _signed_area([pos[i] for i in mesh.face_uvs[f]])
        ratio[f] = a / fa3[f] if fa3[f] > 1e-12 else None
    vals = sorted(abs(r) for r in ratio.values() if r is not None)
    med = vals[len(vals) // 2] if vals else 0.0
    return set(f for f, r in ratio.items() if r is not None and r < 0.02 * med)


def _shell_border(mesh, faces):
    cnt = defaultdict(int)
    for f in faces:
        c = mesh.face_uvs[f]
        for k in range(len(c)):
            cnt[_ek(c[k], c[(k + 1) % len(c)])] += 1
    return cnt


def _star_uvs(mesh, faces):
    """UV diem sao ben trong shell: so o quanh no khac 4 (khong tinh o bien)."""
    cnt = _shell_border(mesh, faces)
    border = set()
    for (a, b), n in cnt.items():
        if n == 1:
            border.update((a, b))
    nface = defaultdict(int)
    for f in faces:
        for uv in mesh.face_uvs[f]:
            nface[uv] += 1
    return set(uv for uv, n in nface.items() if uv not in border and n != 4), border


def _diagnose(mesh, faces):
    """{loai loi: set(face)} cho mot shell."""
    out = {}
    fa3 = dict((f, _area3d(mesh, [f])) for f in faces)
    pos = dict((i, mesh.pos(i)) for f in faces for i in mesh.face_uvs[f])
    wsign = 1 if sum(_signed_area([pos[i] for i in mesh.face_uvs[f]]) for f in faces) >= 0 else -1
    ratio = {}
    for f in faces:
        a = wsign * _signed_area([pos[i] for i in mesh.face_uvs[f]])
        ratio[f] = a / fa3[f] if fa3[f] > 1e-12 else None
    vals = sorted(abs(r) for r in ratio.values() if r is not None)
    med = vals[len(vals) // 2] if vals else 0.0
    out["lat"] = set(f for f, r in ratio.items() if r is not None and r < 0)
    out["dep"] = set(f for f, r in ratio.items() if r is not None and 0 <= r < 0.02 * med)
    out["gian"] = set(f for f, r in ratio.items()
                      if r is not None and r > 0 and (r > 4 * med or r < 0.25 * med)) - out["dep"]
    cnt = _shell_border(mesh, faces)
    nm = set(e for e, n in cnt.items() if n > 2)
    out["nonmanifold"] = set(f for f in faces if any(
        _ek(mesh.face_uvs[f][k], mesh.face_uvs[f][(k + 1) % len(mesh.face_uvs[f])]) in nm
        for k in range(len(mesh.face_uvs[f]))))
    stars, _ = _star_uvs(mesh, faces)
    out["sao"] = set(f for f in faces if stars & set(mesh.face_uvs[f]))
    out["ngon"] = set(f for f in faces if len(mesh.face_uvs[f]) != 4)
    return out


FIX_NOTE = {
    "lat": (u"Ô bị lật (UV ngược chiều cả shell)",
            u"Thường do unfold sai hoặc shell bị gập. Sửa: chọn shell > Unfold lại "
            u"(tick 'Tự sửa lỗi UV' để tool tự làm). Nếu vẫn lật: cắt thêm seam ở chỗ gập."),
    "dep": (u"Ô bị dẹp (diện tích UV gần bằng 0)",
            u"UV chồng lên nhau / co về một điểm. Sửa: Unfold lại shell; nếu vẫn dẹp thì thiếu "
            u"seam, cắt thêm seam quanh vùng đã chọn rồi Unfold."),
    "nonmanifold": (u"Cạnh UV dùng chung hơn 2 ô",
                    u"Unfold không chạy được. Sửa: Mesh > Cleanup (Nonmanifold geometry) hoặc "
                    u"Cut UV ở các cạnh đã chọn."),
    "sao": (u"Điểm sao trong shell (đỉnh nối 3 hoặc 5 ô)",
            u"Không thể ra lưới thẳng quanh đó: tool giữ dáng unfold vùng này. Muốn thẳng hết: "
            u"cắt seam từ điểm sao ra mép shell theo một edge loop rồi Unfold, Rectify lại "
            u"(hoặc tick 'Tự cắt seam qua điểm sao')."),
    "gian": (u"Ô giãn / co mạnh so với 3D (unfold chưa tốt)",
             u"Không chặn Rectify (Rectify dùng độ dài 3D). Nếu chỉ unfold thì nên Unfold lại."),
    "ngon": (u"Tam giác / n-gon",
             u"Không thẳng hàng được, tool giữ dáng. Muốn thẳng: sửa topo thành quad."),
    "skip": (u"Shell KHÔNG sửa: làm thẳng sẽ lật ô",
             u"Vùng đã chọn không ra lưới được (điểm sao / tam giác giữa shell). Cắt seam qua "
             u"vùng đó (hoặc tick 'Tự cắt seam qua điểm sao') rồi Rectify lại."),
    "mem": (u"Ô giữ dáng unfold (quanh góc / điểm sao / tam giác)",
            u"Bình thường: phần còn lại vẫn thẳng. Cắt seam qua đó nếu muốn thẳng hết."),
    "unfold": (u"Đã tự Unfold lại shell có ô lật / dẹp", u""),
    "cut": (u"Đã tự cắt seam qua điểm sao", u"Seam mới nằm trên các cạnh đã cắt; Undo để bỏ."),
}

# loai loi chan Rectify / chi de biet
BLOCK = ("lat", "dep", "nonmanifold", "skip")
_last_report = []


class _Report(object):
    def __init__(self):
        self.items = defaultdict(list)   # kind -> [face comp strings]
        self.counts = defaultdict(int)

    def add(self, kind, mesh, faces):
        if faces:
            self.items[kind] += mesh.comp("f", faces)
            self.counts[kind] += len(faces)

    def note(self, kind, n=1):
        self.counts[kind] += n

    def text(self, head):
        lines = [head]
        order = ["skip", "lat", "dep", "nonmanifold", "sao", "ngon", "gian", "mem", "unfold", "cut"]
        for k in order:
            if not self.counts.get(k):
                continue
            title, fix = FIX_NOTE[k]
            lines.append(u"- %s: %d" % (title, self.counts[k]))
            if fix:
                lines.append(u"    Cách sửa: " + fix)
        return u"\n".join(lines)

    def finish(self, head, select_kinds=None, fallback=None):
        global _last_report
        txt = self.text(head)
        sel = []
        for k in (select_kinds or BLOCK):
            sel += self.items.get(k, [])
        soft_only = False
        if not sel and fallback:
            for k in fallback:
                sel += self.items.get(k, [])
            soft_only = bool(sel)
        if soft_only:
            cmds.select(sel)
            txt += u"\n=> Đã chọn %d ô chưa thẳng (giữ dáng) để xem." % len(sel)
            sel = []
        elif sel:
            cmds.select(sel)
            txt += u"\n=> Đã chọn %d ô lỗi trong viewport / UV Editor." % len(sel)
        print(u"[Straighten UV] " + txt.replace(u"\n", u"\n    "))
        _last_report = [txt]
        _ui_report(txt)
        msg = txt.split(u"\n")[0]
        if sel:
            om.MGlobal.displayWarning(u"[Straighten UV] " + msg + u" Có lỗi, xem bảng kết quả.")
        else:
            om.MGlobal.displayInfo(u"[Straighten UV] " + msg)
        return txt


def _ui_report(txt):
    try:
        if cmds.scrollField(WIN + "_report", exists=True):
            cmds.scrollField(WIN + "_report", e=True, text=txt)
    except Exception:
        pass


def _edge_map(mesh):
    em = {}
    it = om.MItMeshEdge(mesh.dag)
    while not it.isDone():
        em[_ek(it.vertexId(0), it.vertexId(1))] = it.index()
        it.next()
    return em


def _unfold(mesh, faces):
    try:
        if not cmds.pluginInfo("Unfold3D", q=True, loaded=True):
            cmds.loadPlugin("Unfold3D", quiet=True)
        cmds.u3dUnfold(mesh.comp("f", faces), ite=1, p=0, bi=1, tf=1, ms=1024, rs=0)
        return True
    except Exception as e:
        _warn(u"Unfold không chạy được: %s" % str(e).strip())
        return False


def _cut_star_seams(mesh, faces):
    """Cat seam tu moi diem sao ra mep shell gan nhat (duong ngan nhat theo canh UV)."""
    import heapq
    stars, border = _star_uvs(mesh, faces)
    if not stars:
        return []
    adj = defaultdict(list)
    uv_vert = {}
    for f in faces:
        c, vs = mesh.face_uvs[f], mesh.face_verts[f]
        n = len(c)
        for k in range(n):
            a, b = c[k], c[(k + 1) % n]
            uv_vert[a] = vs[k]
            L = _dist(mesh.pos(a), mesh.pos(b))
            adj[a].append((b, L))
            adj[b].append((a, L))
    em = _edge_map(mesh)
    cut = set()
    cut_uvs = set()
    for s0 in stars:
        dist = {s0: 0.0}
        prev = {}
        h = [(0.0, s0)]
        hit = None
        while h:
            d, x = heapq.heappop(h)
            if d > dist.get(x, 1e30):
                continue
            if x != s0 and (x in border or x in cut_uvs):
                hit = x
                break
            for y, L in adj[x]:
                nd = d + L
                if nd < dist.get(y, 1e30):
                    dist[y] = nd
                    prev[y] = x
                    heapq.heappush(h, (nd, y))
        x = hit
        while x is not None and x in prev:
            y = prev[x]
            e = em.get(_ek(uv_vert[x], uv_vert[y]))
            if e is not None:
                cut.add(e)
            cut_uvs.update((x, y))
            x = y
    if cut:
        cmds.polyMapCut(["%s.e[%d]" % (mesh.path, e) for e in sorted(cut)])
    return sorted(cut)


@_undoable
def check_uv():
    """Chi kiem loi UV cua shell dang chon, chon o loi va ghi cach sua. Khong sua UV."""
    shells = _get_shells(expand=True)
    if not shells:
        _warn(u"Chọn shell / object trước.")
        return None
    rep_ = _Report()
    for sh in shells:
        d = _diagnose(sh.mesh, sh.faces)
        for k, fs in d.items():
            rep_.add(k, sh.mesh, fs)
    sel_kinds = list(BLOCK) + ["sao"]
    return rep_.finish(u"Kiểm tra %d shell." % len(shells), sel_kinds)


@_undoable
def rectify(spacing="proportional", snap=True, keep_area=True, auto_fix=True, cut_stars=False):
    """Lam thang shell UV da cat tay: moi canh thanh ngang hoac doc, cot / hang thang tuyet doi.

    spacing  : 'proportional' (do dai theo 3D, khong gian) | 'even' | 'square'
    snap     : xoay ve truc U/V gan nhat (False = giu goc xoay cua shell)
    keep_area: giu dien tich UV cua shell (giu texel density)
    auto_fix : shell co o lat / dep -> Unfold lai truoc khi lam thang
    cut_stars: tu cat seam tu diem sao ra mep shell, Unfold, roi lam thang
    Loi khong tu sua duoc: chon o loi + ghi cach sua vao bang ket qua.
    """
    sel = _selected_faces()
    if not sel:
        _warn(u"Chọn face, UV, shell hoặc object có UV trước.")
        return 0
    rep_ = _Report()
    n_shell = n_uv = 0
    for dag, faces, _ in sel:
        mesh = MeshUV(dag)
        faces = set(f for f in faces if mesh.face_uvs[f])
        if auto_fix or cut_stars:
            changed = False
            for shell in _shells(mesh, faces):
                d = _diagnose(mesh, shell)
                if auto_fix and (d["lat"] or d["dep"]) and not d["nonmanifold"]:
                    if _unfold(mesh, shell):
                        rep_.note("unfold")
                        changed = True
            if changed:
                mesh = MeshUV(dag)
            if cut_stars:
                for shell in _shells(mesh, faces):
                    cut = _cut_star_seams(mesh, shell)
                    if cut:
                        rep_.note("cut", len(cut))
                        mesh = MeshUV(dag)
                        for sub in _shells(mesh, shell):
                            _unfold(mesh, sub)
                        mesh = MeshUV(dag)
        for shell in _shells(mesh, faces):
            d = _diagnose(mesh, shell)
            block = d["lat"] | d["dep"] | d["nonmanifold"]
            if block:
                for k in ("lat", "dep", "nonmanifold"):
                    rep_.add(k, mesh, d[k])
                continue
            rep_.add("sao", mesh, d["sao"])
            rep_.add("ngon", mesh, d["ngon"])
            pos, soft_f, bad = _rectify_shell(mesh, shell, spacing, snap, keep_area)
            if pos is None:
                rep_.add("skip", mesh, soft_f)
                continue
            n_uv += mesh.apply(pos)
            rep_.add("mem", mesh, soft_f)
            n_shell += 1
    rep_.finish(u"Rectify %d shell, %d UV." % (n_shell, n_uv), fallback=["mem"])
    return n_shell


# --------------------------------------------------------------------------- align shell
def _flow_angle_3d(shell, axis):
    """Huong trong UV ma truc the gioi (axis 0/1/2) tang len, theo tung tam giac."""
    m = shell.mesh
    P = m.pts
    gx = gy = 0.0
    for f in shell.faces:
        vs = m.face_verts[f]
        us = m.face_uvs[f]
        for k in range(1, len(vs) - 1):
            ids = (0, k, k + 1)
            p = [P[vs[i]] for i in ids]
            t = [m.pos(us[i]) for i in ids]
            du1, dv1 = t[1][0] - t[0][0], t[1][1] - t[0][1]
            du2, dv2 = t[2][0] - t[0][0], t[2][1] - t[0][1]
            det = du1 * dv2 - du2 * dv1
            if abs(det) < 1e-14:
                continue
            h1 = p[1][axis] - p[0][axis]
            h2 = p[2][axis] - p[0][axis]
            # grad h trong UV: [du1 dv1; du2 dv2] g = [h1; h2]
            g0 = (h1 * dv2 - h2 * dv1) / det
            g1 = (du1 * h2 - du2 * h1) / det
            w = abs(det) * 0.5
            gx += g0 * w
            gy += g1 * w
    if math.hypot(gx, gy) < 1e-12:
        return None
    return math.atan2(gy, gx)


def _edge_flow_angle(shell):
    """Goc lech cua cac canh UV so voi truc (trung binh theo 4*goc), trong khoang +-45 do."""
    m = shell.mesh
    sx = sy = 0.0
    for f in shell.faces:
        c = m.face_uvs[f]
        for k in range(len(c)):
            a, b = m.pos(c[k]), m.pos(c[(k + 1) % len(c)])
            L = _dist(a, b)
            if L < 1e-12:
                continue
            t = math.atan2(b[1] - a[1], b[0] - a[0])
            sx += L * math.cos(4 * t)
            sy += L * math.sin(4 * t)
    return math.atan2(sy, sx) / 4.0


def _snap90(a):
    return round(a / (math.pi / 2)) * (math.pi / 2)


@_undoable
def orient_flow(axis=1, snap=True):
    """Xoay moi shell de huong len cua mesh (truc the gioi axis: 0 X, 1 Y, 2 Z) thanh +V."""
    shells = _get_shells()
    if not shells:
        _warn("Chon shell truoc.")
        return 0
    n = flat = 0
    for s in shells:
        a = _flow_angle_3d(s, axis)
        if a is None:
            flat += 1
            continue
        rot = math.pi / 2 - a
        if snap:
            # buoc 1: thang canh theo truc, buoc 2: chon goc 90 do gan huong 3D nhat
            e = _edge_flow_angle(s)
            rot = -e + _snap90(rot + e)
        if abs(rot) > 1e-7:
            s.rotate(rot)
        n += 1
    msg = "Xoay theo flow mesh %d shell." % n
    if flat:
        msg += " %d shell nam ngang (khong co huong len), giu nguyen." % flat
    _info(msg)
    return n


@_undoable
def orient_edges(long_side="v"):
    """Xoay moi shell cho canh thang theo truc; long_side 'u' | 'v' | 'keep'."""
    shells = _get_shells()
    if not shells:
        _warn("Chon shell truoc.")
        return 0
    for s in shells:
        s.rotate(-_edge_flow_angle(s))
        if long_side in ("u", "v"):
            b = s.bbox()
            w, h = b[2] - b[0], b[3] - b[1]
            if (long_side == "u" and h > w * 1.001) or (long_side == "v" and w > h * 1.001):
                s.rotate(math.pi / 2)
    _info("Xoay thang %d shell." % len(shells))
    return len(shells)


def _seam_pairs(shells):
    """{(i, j): [(uv_i, uv_j), ...]} cho cac shell i < j chung canh mesh (seam)."""
    owner = {}
    for si, s in enumerate(shells):
        for f in s.faces:
            owner[(s.mesh.path, f)] = si
    edges = defaultdict(list)
    for si, s in enumerate(shells):
        m = s.mesh
        for f in s.faces:
            vs, us = m.face_verts[f], m.face_uvs[f]
            n = len(vs)
            for k in range(n):
                va, vb = vs[k], vs[(k + 1) % n]
                edges[(m.path, _ek(va, vb))].append((si, {va: us[k], vb: us[(k + 1) % n]}))
    pairs = defaultdict(set)
    for (path, (va, vb)), lst in edges.items():
        if len(lst) != 2 or lst[0][0] == lst[1][0]:
            continue
        (si, ma), (sj, mb) = lst
        if si > sj:
            si, sj, ma, mb = sj, si, mb, ma
        for v in (va, vb):
            pairs[(si, sj)].add((ma[v], mb[v]))
    return dict((k, list(v)) for k, v in pairs.items())


@_undoable
def stitch_layout(gap=0.005, snap=True, match_scale=False, allow_flip=False):
    """Shell cat ra nhung chung seam: xoay + dat sat canh nhau nhu tren mesh (khong may).
    Shell chon dau tien (hoac lon nhat) dung yen lam goc."""
    shells = _get_shells()
    if len(shells) < 2:
        _warn("Chon it nhat 2 shell cua cung mot mesh.")
        return 0
    first_sel = cmds.ls(orderedSelection=True) or []
    ref = 0 if first_sel else max(range(len(shells)), key=lambda i: shells[i].area())
    pairs = _seam_pairs(shells)
    nbr = defaultdict(list)
    for (i, j), lst in pairs.items():
        nbr[i].append((j, lst, False))
        nbr[j].append((i, lst, True))
    placed = set([ref])
    q = deque([ref])
    n = flips = 0
    while q:
        x = q.popleft()
        # canh dai truoc: shell noi nhieu seam nhat dat truoc
        for y, lst, swap in sorted(nbr[x], key=lambda t: -len(t[1])):
            if y in placed:
                continue
            sx, sy = shells[x], shells[y]
            pts = [((b, a) if swap else (a, b)) for a, b in lst]  # (uv_x, uv_y)
            X = [sx.mesh.pos(a) for a, b in pts]
            Y = [sy.mesh.pos(b) for a, b in pts]
            flip = allow_flip and sx.winding() != sy.winding()
            if flip:
                cy0 = sy.center()
                sy.transform(lambda p: (2 * cy0[0] - p[0], p[1]))
                Y = [sy.mesh.pos(b) for a, b in pts]
                flips += 1
            cxp = (_mean([p[0] for p in X]), _mean([p[1] for p in X]))
            cyp = (_mean([p[0] for p in Y]), _mean([p[1] for p in Y]))
            s1 = s2 = 0.0
            nx = ny = 0.0
            for p, r in zip(X, Y):
                px, py = r[0] - cyp[0], r[1] - cyp[1]
                qx, qy = p[0] - cxp[0], p[1] - cxp[1]
                s1 += px * qx + py * qy
                s2 += px * qy - py * qx
                nx += px * px + py * py
                ny += qx * qx + qy * qy
            ang = math.atan2(s2, s1) if (abs(s1) + abs(s2)) > 1e-14 else 0.0
            if snap and abs(ang - _snap90(ang)) < math.radians(10):
                ang = _snap90(ang)
            scale = math.sqrt(ny / nx) if (match_scale and nx > 1e-14) else 1.0

            def tf(p, c0=cyp, c1=cxp, a=ang, k=scale):
                r = _rot(p, c0, a, k)
                return (r[0] - c0[0] + c1[0], r[1] - c0[1] + c1[1])
            sy.transform(tf)
            # day ra khoi shell goc mot khoang gap, vuong goc voi seam
            if gap > 0:
                if len(X) >= 2:
                    _, d = _pca_dir(X)
                    nrm = (-d[1], d[0])
                else:
                    nrm = (1.0, 0.0)
                cy1 = sy.center()
                side = (cy1[0] - cxp[0]) * nrm[0] + (cy1[1] - cxp[1]) * nrm[1]
                if side < 0:
                    nrm = (-nrm[0], -nrm[1])
                sy.move(nrm[0] * gap, nrm[1] * gap)
            placed.add(y)
            q.append(y)
            n += 1
    left = len(shells) - len(placed)
    msg = "Noi theo mesh %d shell vao shell goc." % n
    if flips:
        msg += " Lat %d shell nguoc chieu." % flips
    if left:
        msg += " %d shell khong chung seam voi nhom, giu nguyen." % left
    _info(msg)
    return n


def _pca_dir(pts):
    cx = _mean([p[0] for p in pts])
    cy = _mean([p[1] for p in pts])
    sxx = sum((p[0] - cx) ** 2 for p in pts)
    syy = sum((p[1] - cy) ** 2 for p in pts)
    sxy = sum((p[0] - cx) * (p[1] - cy) for p in pts)
    ang = 0.5 * math.atan2(2 * sxy, sxx - syy)
    return (cx, cy), (math.cos(ang), math.sin(ang))


@_undoable
def align_shells(mode="left"):
    """Can shell theo khung bao cua ca vung chon: left|right|top|bottom|hcenter|vcenter."""
    shells = _get_shells()
    if len(shells) < 2:
        _warn("Chon it nhat 2 shell.")
        return 0
    boxes = [s.bbox() for s in shells]
    U0 = min(b[0] for b in boxes)
    V0 = min(b[1] for b in boxes)
    U1 = max(b[2] for b in boxes)
    V1 = max(b[3] for b in boxes)
    for s, b in zip(shells, boxes):
        du = dv = 0.0
        if mode == "left":
            du = U0 - b[0]
        elif mode == "right":
            du = U1 - b[2]
        elif mode == "bottom":
            dv = V0 - b[1]
        elif mode == "top":
            dv = V1 - b[3]
        elif mode == "hcenter":
            du = 0.5 * (U0 + U1) - 0.5 * (b[0] + b[2])
        elif mode == "vcenter":
            dv = 0.5 * (V0 + V1) - 0.5 * (b[1] + b[3])
        s.move(du, dv)
    _info("Can %s %d shell." % (mode, len(shells)))
    return len(shells)


@_undoable
def stack_shells(direction="row", gap=0.005):
    """Xep sat: row = hang ngang (trai -> phai, can duoi), col = cot doc (tren -> duoi, can trai)."""
    shells = _get_shells()
    if len(shells) < 2:
        _warn("Chon it nhat 2 shell.")
        return 0
    boxes = [s.bbox() for s in shells]
    if direction == "row":
        order = sorted(range(len(shells)), key=lambda i: boxes[i][0])
        x = boxes[order[0]][0]
        base = min(b[1] for b in boxes)
        for i in order:
            b = boxes[i]
            shells[i].move(x - b[0], base - b[1])
            x += (b[2] - b[0]) + gap
    else:
        order = sorted(range(len(shells)), key=lambda i: -boxes[i][3])
        y = boxes[order[0]][3]
        base = min(b[0] for b in boxes)
        for i in order:
            b = boxes[i]
            shells[i].move(base - b[0], y - b[3])
            y -= (b[3] - b[1]) + gap
    _info("Xep %s %d shell." % ("hang" if direction == "row" else "cot", len(shells)))
    return len(shells)


@_undoable
def match_density():
    """Cung texel density voi shell chon dau tien (dien tich UV / dien tich 3D)."""
    shells = _get_shells()
    if len(shells) < 2:
        _warn("Chon it nhat 2 shell.")
        return 0

    def dens(s):
        a3 = _area3d(s.mesh, s.faces)
        return math.sqrt(s.area() / a3) if a3 > 1e-12 else None

    ref = dens(shells[0])
    if not ref:
        return 0
    for s in shells[1:]:
        d = dens(s)
        if d:
            s.rotate(0.0, scale=ref / d)
    _info("Cung density %d shell theo shell dau." % (len(shells) - 1))
    return len(shells) - 1


# --------------------------------------------------------------------------- lenh goc Maya
@_undoable
def maya_straighten_shell():
    sel = cmds.ls(sl=True) or []
    uvs = cmds.polyListComponentConversion(sel, toUV=True) or []
    if not uvs:
        _warn("Chon UV / canh / shell truoc.")
        return
    cmds.select(uvs)
    try:
        mel.eval("texStraightenShell")
    except RuntimeError as e:
        _warn("Straighten Shell cua Maya bao loi: %s" % str(e).strip())


@_undoable
def maya_straighten_border(curvature=0.0, preserve=0.0, gap=0):
    sel = cmds.ls(sl=True) or []
    uvs = cmds.polyListComponentConversion(sel, toUV=True) or []
    if not uvs:
        _warn("Chon UV / shell truoc.")
        return
    cmds.polyStraightenUVBorder(uvs, c=curvature, pl=preserve, gt=int(gap), bo=0.0)


# --------------------------------------------------------------------------- UI
def _ov(name, default):
    key = OPT + name
    if cmds.optionVar(exists=key):
        return cmds.optionVar(q=key)
    return default


def _set_ov(name, value):
    key = OPT + name
    if isinstance(value, float):
        cmds.optionVar(fv=(key, value))
    elif isinstance(value, int):
        cmds.optionVar(iv=(key, value))
    else:
        cmds.optionVar(sv=(key, value))


_SPACING_G = ["proportional", "even", "square"]
_LONG = ["v", "u", "keep"]


class _UI(object):
    def __init__(self):
        if cmds.window(WIN, exists=True):
            cmds.deleteUI(WIN)
        try:
            cmds.selectPref(trackSelectionOrder=True)
        except Exception:
            pass
        cmds.window(WIN, title="%s %s" % (TOOL_NAME, VERSION), widthHeight=(330, 820),
                    sizeable=True)
        cmds.scrollLayout(childResizable=True)
        root = cmds.columnLayout(adjustableColumn=True, rowSpacing=4)

        # ---- Rectify
        cmds.frameLayout(label="1. Rectify shell thanh luoi (chon face / shell)",
                         collapsable=True, marginWidth=6, marginHeight=6)
        cmds.columnLayout(adjustableColumn=True, rowSpacing=3)
        cmds.text(label="Khoang cach o luoi:", align="left")
        self.g_sp = cmds.radioButtonGrp(numberOfRadioButtons=3,
                                        labelArray3=["Theo 3D", "Deu", "Vuong"],
                                        columnWidth3=(85, 60, 60),
                                        select=_SPACING_G.index(_ov("gsp", "proportional")) + 1)
        self.g_snap = cmds.checkBox(label="Xoay ve truc U/V gan nhat",
                                    value=bool(_ov("gsnap", 1)))
        self.g_area = cmds.checkBox(label="Giu dien tich shell (giu texel density)",
                                    value=bool(_ov("garea", 1)))
        self.g_fix = cmds.checkBox(label=u"Tự sửa lỗi UV (Unfold lại shell có ô lật / dẹp)",
                                   value=bool(_ov("gfix", 1)))
        self.g_cut = cmds.checkBox(label=u"Tự cắt seam qua điểm sao (thêm seam)",
                                   value=bool(_ov("gcut", 0)))
        cmds.button(label="RECTIFY (GRID)", height=34, backgroundColor=(0.33, 0.52, 0.38),
                    command=lambda *_: self.do_rectify())
        cmds.button(label=u"Kiểm tra UV (chỉ chọn ô lỗi, không sửa)",
                    command=lambda *_: check_uv())
        cmds.text(label=u"Kết quả / cách sửa:", align="left")
        cmds.scrollField(WIN + "_report", editable=False, wordWrap=True, height=130,
                         text=(_last_report[0] if _last_report else u""))
        cmds.setParent(root)

        # ---- Align
        cmds.frameLayout(label="2. Align shell (chon nhieu shell)", collapsable=True,
                         marginWidth=6, marginHeight=6)
        cmds.columnLayout(adjustableColumn=True, rowSpacing=3)
        self.a_gap = cmds.floatFieldGrp(label="Khoang ho", numberOfFields=1,
                                        value1=float(_ov("agap", 0.005)), precision=4,
                                        columnWidth2=(70, 80))
        cmds.separator(style="in")
        cmds.text(label="Xoay theo huong len cua mesh (truc the gioi):", align="left")
        self.a_axis = cmds.radioButtonGrp(numberOfRadioButtons=3, labelArray3=["X", "Y", "Z"],
                                          columnWidth3=(45, 45, 45),
                                          select=int(_ov("aaxis", 1)) + 1)
        self.a_snap = cmds.checkBox(label="Giu shell thang (buoc 90 do)",
                                    value=bool(_ov("asnap", 1)))
        cmds.button(label="XOAY THEO FLOW MESH", height=28, backgroundColor=(0.33, 0.45, 0.6),
                    command=lambda *_: self.do_flow())
        cmds.separator(style="in")
        cmds.text(label="Xoay thang theo canh, canh dai nam:", align="left")
        self.a_long = cmds.radioButtonGrp(numberOfRadioButtons=3,
                                          labelArray3=["Doc (V)", "Ngang (U)", "Giu"],
                                          columnWidth3=(70, 80, 50),
                                          select=_LONG.index(_ov("along", "v")) + 1)
        cmds.button(label="Xoay thang shell", command=lambda *_: self.do_edges())
        cmds.separator(style="in")
        cmds.text(label="Noi theo mesh: shell chung seam dat sat nhau, dung huong.\n"
                        "Shell chon dau tien dung yen.", align="left")
        self.a_scale = cmds.checkBox(label="Khop kich thuoc theo seam",
                                     value=bool(_ov("ascale", 0)))
        self.a_flip = cmds.checkBox(label="Cho lat shell nguoc chieu (mirror)",
                                    value=bool(_ov("aflip", 0)))
        cmds.button(label="NOI THEO MESH", height=28, backgroundColor=(0.33, 0.45, 0.6),
                    command=lambda *_: self.do_stitch())
        cmds.separator(style="in")
        cmds.gridLayout(numberOfColumns=3, cellWidthHeight=(96, 24))
        cmds.button(label="Can trai", command=lambda *_: align_shells("left"))
        cmds.button(label="Giua U", command=lambda *_: align_shells("hcenter"))
        cmds.button(label="Can phai", command=lambda *_: align_shells("right"))
        cmds.button(label="Can tren", command=lambda *_: align_shells("top"))
        cmds.button(label="Giua V", command=lambda *_: align_shells("vcenter"))
        cmds.button(label="Can duoi", command=lambda *_: align_shells("bottom"))
        cmds.button(label="Xep hang ngang", command=lambda *_: stack_shells("row", self.gap()))
        cmds.button(label="Xep cot doc", command=lambda *_: stack_shells("col", self.gap()))
        cmds.button(label="Cung density", command=lambda *_: match_density())
        cmds.setParent(root)

        # ---- Maya native
        cmds.frameLayout(label="3. Lenh goc Maya", collapsable=True, collapse=True,
                         marginWidth=6, marginHeight=6)
        cmds.columnLayout(adjustableColumn=True, rowSpacing=3)
        cmds.button(label="Straighten Shell", command=lambda *_: maya_straighten_shell())
        cmds.button(label="Straighten Border", command=lambda *_: maya_straighten_border())
        cmds.setParent(root)

        cmds.separator(height=6, style="none")
        cmds.text(label="Moi lenh = 1 buoc Undo.", align="left", font="smallObliqueLabelFont")
        cmds.showWindow(WIN)

    def gap(self):
        g = cmds.floatFieldGrp(self.a_gap, q=True, value1=True)
        _set_ov("agap", float(g))
        return g

    def do_rectify(self):
        sp = _SPACING_G[cmds.radioButtonGrp(self.g_sp, q=True, select=True) - 1]
        snap = cmds.checkBox(self.g_snap, q=True, value=True)
        area = cmds.checkBox(self.g_area, q=True, value=True)
        _set_ov("gsp", sp)
        _set_ov("gsnap", int(snap))
        fix = cmds.checkBox(self.g_fix, q=True, value=True)
        cut = cmds.checkBox(self.g_cut, q=True, value=True)
        _set_ov("garea", int(area))
        _set_ov("gfix", int(fix))
        _set_ov("gcut", int(cut))
        rectify(sp, snap, area, fix, cut)

    def do_flow(self):
        ax = cmds.radioButtonGrp(self.a_axis, q=True, select=True) - 1
        snap = cmds.checkBox(self.a_snap, q=True, value=True)
        _set_ov("aaxis", int(ax))
        _set_ov("asnap", int(snap))
        orient_flow(ax, snap)

    def do_edges(self):
        lg = _LONG[cmds.radioButtonGrp(self.a_long, q=True, select=True) - 1]
        _set_ov("along", lg)
        orient_edges(lg)

    def do_stitch(self):
        sc = cmds.checkBox(self.a_scale, q=True, value=True)
        fl = cmds.checkBox(self.a_flip, q=True, value=True)
        snap = cmds.checkBox(self.a_snap, q=True, value=True)
        _set_ov("ascale", int(sc))
        _set_ov("aflip", int(fl))
        stitch_layout(self.gap(), snap, sc, fl)


def show():
    return _UI()


# --------------------------------------------------------------------------- cai dat keo-tha
def install(src=None):
    src = src or os.path.abspath(__file__)
    if src.endswith(".pyc"):
        src = src[:-1]
    dst_dir = cmds.internalVar(userScriptDir=True)
    if not os.path.isdir(dst_dir):
        os.makedirs(dst_dir)
    dst = os.path.join(dst_dir, MODULE + ".py")
    if os.path.normcase(os.path.abspath(src)) != os.path.normcase(os.path.abspath(dst)):
        shutil.copy2(src, dst)

    shelf_top = mel.eval("$_tmp = $gShelfTopLevel")
    shelf = cmds.tabLayout(shelf_top, q=True, selectTab=True)
    for b in cmds.shelfLayout(shelf, q=True, childArray=True) or []:
        try:
            if (cmds.objectTypeUI(b) == "shelfButton"
                    and cmds.shelfButton(b, q=True, label=True) == TOOL_NAME):
                cmds.deleteUI(b)
        except Exception:
            pass
    cmd = ("import importlib, %s\nimportlib.reload(%s)\n%s.show()" % (MODULE, MODULE, MODULE))
    cmds.shelfButton(parent=shelf, label=TOOL_NAME, annotation="%s %s" % (TOOL_NAME, VERSION),
                     image="pythonFamily.png", imageOverlayLabel=SHELF_LABEL,
                     overlayLabelColor=(1, 1, 1), overlayLabelBackColor=(0.2, 0.45, 0.3, 0.9),
                     sourceType="python", command=cmd)
    try:
        cmds.saveAllShelves(shelf_top)
    except Exception:
        pass
    _info("Da cai vao %s, nut '%s' tren shelf '%s'." % (dst, SHELF_LABEL, shelf))
    return dst


def onMayaDroppedPythonFile(*args):
    """Maya goi ham nay khi keo tha file .py vao viewport."""
    import sys
    import importlib
    dst = install(os.path.abspath(__file__))
    d = os.path.dirname(dst)
    if d not in sys.path:
        sys.path.insert(0, d)
    if MODULE in sys.modules:
        mod = importlib.reload(sys.modules[MODULE])
    else:
        mod = importlib.import_module(MODULE)
    mod.show()
