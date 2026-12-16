# Đọc FBX nhị phân (thuần Python, không numpy): trả về cây node. Dùng: python3 -I fbx_bin.py <fbx> <out.json>
import struct, zlib, sys, json
def read_prop(f, t):
    if t == b'Y': return struct.unpack('<h', f.read(2))[0]
    if t == b'C': return bool(f.read(1)[0] & 1)
    if t == b'I': return struct.unpack('<i', f.read(4))[0]
    if t == b'F': return struct.unpack('<f', f.read(4))[0]
    if t == b'D': return struct.unpack('<d', f.read(8))[0]
    if t == b'L': return struct.unpack('<q', f.read(8))[0]
    if t in b'fdlib':
        n, enc, clen = struct.unpack('<III', f.read(12))
        raw = f.read(clen)
        if enc: raw = zlib.decompress(raw)
        c = {b'f': 'f', b'd': 'd', b'l': 'q', b'i': 'i', b'b': 'b'}[t]
        return list(struct.unpack('<%d%s' % (n, c), raw))
    if t == b'S':
        n = struct.unpack('<I', f.read(4))[0]; return f.read(n).decode('latin-1')
    if t == b'R':
        n = struct.unpack('<I', f.read(4))[0]; f.read(n); return None
    raise ValueError(t)
def read_node(f, ver):
    hdr = 24 if ver >= 7500 else 12
    fmt = '<QQQ' if ver >= 7500 else '<III'
    end, npr, plen = struct.unpack(fmt, f.read(hdr))
    nl = f.read(1)[0]
    if end == 0: return None
    name = f.read(nl).decode('latin-1')
    props = [read_prop(f, f.read(1)) for _ in range(npr)]
    kids = []
    while f.tell() < end:
        k = read_node(f, ver)
        if k is None: break
        kids.append(k)
    f.seek(end)
    return [name, props, kids]
def parse(path):
    f = open(path, 'rb'); f.read(23); ver = struct.unpack('<I', f.read(4))[0]
    out = []
    while True:
        n = read_node(f, ver)
        if n is None: break
        out.append(n)
    return ver, out
if __name__ == '__main__':
    ver, t = parse(sys.argv[1])
    json.dump([ver, t], open(sys.argv[2], 'w'))
    print('ver', ver, 'top', [n[0] for n in t])
