"""Frolvy ASCII FBX + FBX gốc -> chép vật liệu (tên, màu, gán theo mặt) từ FBX gốc sang FBX xuất.
Frolvy bỏ vật liệu khi nhập FBX, nên bản xuất không còn LayerElementMaterial / Material (Abysswalker 2026-12-16:
gốc có 'body' + 'clothes', bản xuất 0). Unity map material theo TÊN nên phải có đúng tên.

Frolvy xuất tam giác (mỗi n-giác gốc -> n-2 tam giác, đúng thứ tự). Công cụ nhân chỉ số vật liệu theo số tam giác và
kiểm tâm tam giác nằm trong hộp của mặt gốc (đơn vị gốc nhân scale), không khớp thì dừng.

usage: python3 -I tools/fbx_add_materials.py exported.fbx original.fbx out.fbx [--scale 100] [--skip-check Model,...]
  --scale: bản xuất / bản gốc theo đơn vị (gốc mét, xuất cm = 100).
  --skip-check: mesh đã bị dời/xoay sau khi nhập (không kiểm hình học được), vd Abysswalker_Sword.
Mesh ghép theo TÊN Model (body, Abysswalker_Sword). Chỉ cần thư viện chuẩn; đọc FBX nhị phân gốc bằng fbx_bin.py."""
import argparse, importlib.util, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FBXBIN = os.path.join(HERE, "..", "work", "rpg2_hero_lyre", "attack", "fbx_bin.py")


def load_fbx_bin():
    spec = importlib.util.spec_from_file_location("fbx_bin", FBXBIN)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def orig_info(path):
    """{model name: {'mats': [(name, {prop: values})], 'mapping':..., 'idx': [...], 'polys': [[vertex ids]], 'verts': [[x,y,z]]}}"""
    ver, tree = load_fbx_bin().parse(path)
    top = {n[0]: n for n in tree}
    objs = top["Objects"][2]
    kind = {}
    for o in objs:
        kind[o[1][0]] = (o[0], o[1][1].split("\x00")[0], o)
    geom_of, mats_of = {}, {}
    for c in top["Connections"][2]:
        if c[0] != "C" or c[1][0] != "OO":
            continue
        a, b = c[1][1], c[1][2]
        if a in kind and b in kind:
            if kind[a][0] == "Geometry" and kind[b][0] == "Model":
                geom_of[kind[b][1]] = a
            if kind[a][0] == "Material" and kind[b][0] == "Model":
                mats_of.setdefault(kind[b][1], []).append(a)
    out = {}
    for model, gid in geom_of.items():
        g = kind[gid][2]
        v = [k for k in g[2] if k[0] == "Vertices"][0][1][0]
        pv = [k for k in g[2] if k[0] == "PolygonVertexIndex"][0][1][0]
        verts = [v[i:i + 3] for i in range(0, len(v), 3)]
        polys, cur = [], []
        for x in pv:
            if x < 0:
                cur.append(~x); polys.append(cur); cur = []
            else:
                cur.append(x)
        lem = [k for k in g[2] if k[0] == "LayerElementMaterial"]
        mapping, idx = "AllSame", [0]
        if lem:
            d = {k[0]: (k[1][0] if k[1] else None) for k in lem[0][2]}
            mapping = d.get("MappingInformationType", "AllSame")
            idx = [k for k in lem[0][2] if k[0] == "Materials"][0][1][0]
        mats = []
        for mid in mats_of.get(model, []):
            m = kind[mid][2]; props = {}
            for p in m[2]:
                if p[0] == "Properties70":
                    for q in p[2]:
                        props[q[1][0]] = [x for x in q[1][4:] if isinstance(x, (int, float))]
            mats.append((kind[mid][1], props))
        out[model] = dict(mats=mats, mapping=mapping, idx=idx, polys=polys, verts=verts)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("exported"); ap.add_argument("original"); ap.add_argument("out")
    ap.add_argument("--scale", type=float, default=100.0)
    ap.add_argument("--skip-check", default="")
    a = ap.parse_args()
    skip = set(x for x in a.skip_check.split(",") if x)
    info = orig_info(a.original)
    t = open(a.exported, encoding="utf-8").read()
    models = {int(m.group(1)): m.group(2) for m in re.finditer(r'\n\tModel: (\d+), "Model::([^"]*)", "Mesh"', t)}
    geom_of = {}
    for m in re.finditer(r'\n\tC: "OO",(\d+),(\d+)', t):
        g, mo = int(m.group(1)), int(m.group(2))
        if mo in models and re.search(r'\n\tGeometry: %d, ' % g, t):
            geom_of[models[mo]] = (g, mo)
    next_id = 1999100
    mat_objs, mat_conns, mat_ids = [], [], {}
    n_total = 0
    for model, (gid, mid) in geom_of.items():
        if model not in info:
            print("no original mesh for", model); continue
        o = info[model]
        # per-triangle material index
        tri = []
        if o["mapping"] == "ByPolygon":
            for pi, p in enumerate(o["polys"]):
                tri += [o["idx"][pi]] * (len(p) - 2)
            mapping = "ByPolygon"
        else:
            tri = [o["idx"][0]]; mapping = "AllSame"
        m = re.search(r'\n\tGeometry: %d, "Geometry::[^"]*", "Mesh" \{.*?\n\t\}' % gid, t, re.S)
        blk = m.group(0)
        pv = re.search(r'PolygonVertexIndex: \*\d+ \{\s*a: ([^\n]*)', blk).group(1)
        arr = [int(x) for x in pv.split(",")]
        ntri = sum(1 for x in arr if x < 0)
        if mapping == "ByPolygon" and ntri != len(tri):
            raise SystemExit("%s: %d exported triangles but %d expected from the original faces" % (model, ntri, len(tri)))
        if mapping == "ByPolygon" and model not in skip:   # same face order? triangle centroid must sit inside its source face's box
            v = [float(x) for x in re.search(r'Vertices: \*\d+ \{\s*a: ([^\n]*)', blk).group(1).split(",")]
            P = [v[i:i + 3] for i in range(0, len(v), 3)]
            tris, cur = [], []
            for x in arr:
                if x < 0:
                    cur.append(~x); tris.append(cur); cur = []
                else:
                    cur.append(x)
            k, bad = 0, 0
            for p in o["polys"]:
                xs = [[c * a.scale for c in o["verts"][i]] for i in p]
                lo = [min(q[d] for q in xs) for d in range(3)]; hi = [max(q[d] for q in xs) for d in range(3)]
                for _ in range(len(p) - 2):
                    C = [sum(P[i][d] for i in tris[k]) / 3 for d in range(3)]
                    if not all(lo[d] - 0.1 <= C[d] <= hi[d] + 0.1 for d in range(3)):
                        bad += 1
                    k += 1
            if bad:
                raise SystemExit("%s: %d triangles do not sit on their source face (face order changed?)" % (model, bad))
        # LayerElementMaterial + Layer entry
        lem = ('\t\tLayerElementMaterial: 0 {\n\t\t\tVersion: 101\n\t\t\tName: ""\n\t\t\tMappingInformationType: "%s"\n'
               '\t\t\tReferenceInformationType: "IndexToDirect"\n\t\t\tMaterials: *%d {\n\t\t\t\ta: %s\n\t\t\t}\n\t\t}\n'
               % (mapping, len(tri), ",".join(str(x) for x in tri)))
        new = blk.replace("\t\tLayer: 0 {", lem + "\t\tLayer: 0 {", 1)
        new = new.replace('\t\t\tLayerElement:  {\n\t\t\t\tType: "LayerElementUV"\n\t\t\t\tTypedIndex: 0\n\t\t\t}\n',
                          '\t\t\tLayerElement:  {\n\t\t\t\tType: "LayerElementUV"\n\t\t\t\tTypedIndex: 0\n\t\t\t}\n'
                          '\t\t\tLayerElement:  {\n\t\t\t\tType: "LayerElementMaterial"\n\t\t\t\tTypedIndex: 0\n\t\t\t}\n', 1)
        t = t.replace(blk, new, 1)
        # materials of this model, in the original order (the index above points into this order)
        for name, props in o["mats"]:
            if name not in mat_ids:
                mid_ = next_id; next_id += 1; mat_ids[name] = mid_
                keep = [("DiffuseColor", "Color", "A"), ("SpecularColor", "Color", "A"), ("Shininess", "Number", "A"), ("AmbientColor", "Color", "A")]
                ps = "".join('\t\t\tP: "%s", "%s", "", "%s",%s\n' % (k, ty, an, ",".join(repr(float(x)) for x in props[k]))
                             for k, ty, an in keep if k in props)
                mat_objs.append('\tMaterial: %d, "Material::%s", "" {\n\t\tVersion: 102\n\t\tShadingModel: "phong"\n\t\tMultiLayer: 0\n'
                                '\t\tProperties70:  {\n%s\t\t}\n\t}\n' % (mid_, name, ps))
            mat_conns.append('\tC: "OO",%d,%d\n' % (mat_ids[name], mid))
        n_total += 1
        print("%s: %s, %d triangle entries, materials %s" % (model, mapping, len(tri), [n for n, _ in o["mats"]]))
    if not mat_objs:
        raise SystemExit("nothing to add")
    t = re.sub(r'(\nObjects:  \{\n)', lambda m: m.group(1) + "".join(mat_objs), t, count=1)
    t = re.sub(r'(\nConnections:  \{\n)', lambda m: m.group(1) + "".join(mat_conns), t, count=1)
    t = re.sub(r'(\tObjectType: "GlobalSettings" \{\s*\n\t\tCount: 1\n\t\})',
               lambda m: m.group(1) + '\n\tObjectType: "Material" {\n\t\tCount: %d\n\t}' % len(mat_objs), t, count=1)
    mm = re.search(r'Definitions:  \{\n\tVersion: 100\n\tCount: (\d+)', t)
    t = t.replace(mm.group(0), mm.group(0).replace("Count: " + mm.group(1), "Count: %d" % (int(mm.group(1)) + len(mat_objs))), 1)
    open(a.out, "w", encoding="utf-8", newline="\n").write(t)
    print("materials added:", sorted(mat_ids), "->", a.out)


if __name__ == "__main__":
    sys.exit(main())
