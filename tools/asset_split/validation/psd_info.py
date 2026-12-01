import sys, json, os
from psd_tools import PSDImage
path, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
psd = PSDImage.open(path)
print("size", psd.size, "depth", psd.depth, "layers(top)", len(psd))
rows = []
def walk(layers, depth=0):
    for l in layers:
        info = dict(name=l.name, kind=l.kind, vis=l.visible, bbox=list(l.bbox), depth=depth, opacity=l.opacity)
        rows.append(info)
        print("  " * depth + "-", l.kind, repr(l.name), l.bbox, "vis" if l.visible else "hidden")
        if l.is_group():
            walk(l, depth + 1)
walk(psd)
json.dump(rows, open(os.path.join(out, "psd_layers.json"), "w"), ensure_ascii=False, indent=1)
psd.composite().save(os.path.join(out, "psd_composite.png"))
i = 0
for l in psd.descendants():
    if l.is_group():
        continue
    try:
        im = l.composite()
        if im is not None:
            im.save(os.path.join(out, "L%02d_%s.png" % (i, "".join(c if c.isalnum() else "_" for c in l.name)[:30])))
    except Exception as e:
        print("lỗi layer", l.name, e)
    i += 1
