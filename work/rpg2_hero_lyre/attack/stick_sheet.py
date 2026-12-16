# Ảnh que so ref (FBX bake SoundWaves) | V3 (clone) theo frame, 3 hình chiếu: trước (x,y), trên (x,z), bên (z,y). Thuần Python (không PIL).
# PYTHONPATH=. python3 -I stick_sheet.py <v3_joints.json> <out.png> f1,f2,...
import sys, json, zlib, struct, math
import fbx_eval as FE
models, par, by = FE.load('ref_sw/sw.json')
V3 = json.load(open(sys.argv[1])); OUT = sys.argv[2]; FR = [int(x) for x in sys.argv[3].split(',')]
BONES = [('Root_M', 'Spine1_M', 'w'), ('Spine1_M', 'Chest_M', 'w'), ('Chest_M', 'Neck_M', 'w'), ('Neck_M', 'Head_M', 'w'), ('Head_M', 'HeadEnd_M', 'y'),
         ('Chest_M', 'Shoulder_R', 'r'), ('Shoulder_R', 'Elbow_R', 'r'), ('Elbow_R', 'Wrist_R', 'r'), ('Chest_M', 'Shoulder_L', 'b'), ('Shoulder_L', 'Elbow_L', 'b'), ('Elbow_L', 'Wrist_L', 'b'),
         ('Root_M', 'Hip_R', 'r'), ('Hip_R', 'Knee_R', 'r'), ('Knee_R', 'Ankle_R', 'r'), ('Ankle_R', 'Toes_R', 'r'),
         ('Root_M', 'Hip_L', 'b'), ('Hip_L', 'Knee_L', 'b'), ('Knee_L', 'Ankle_L', 'b'), ('Ankle_L', 'Toes_L', 'b')]
COL = {'w': (230, 230, 230), 'r': (255, 90, 90), 'b': (90, 150, 255), 'y': (230, 200, 60), 'g': (80, 255, 120)}
def refpos(f):
    d = {}
    for j in set(x for b in BONES for x in b[:2]):
        d[j] = FE.world(models, par, by[j], f / 30.0)[1]
    d['lyre'] = FE.world(models, par, by['joint112'], f / 30.0)[1]
    return d
def v3pos(f):
    d = {k: v for k, v in V3[str(f)].items()}; d['lyre'] = d['R_hand_sp']; return d
CELL = 260; ncol = 6; nrow = len(FR)
W, H = CELL * ncol, CELL * nrow
img = [[(18, 20, 28)] * W for _ in range(H)]
def line(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx, dy = abs(x1 - x0), -abs(y1 - y0); sx = 1 if x0 < x1 else -1; sy = 1 if y0 < y1 else -1; err = dx + dy
    while True:
        if 0 <= x0 < W and 0 <= y0 < H: img[y0][x0] = c
        if x0 == x1 and y0 == y1: break
        e2 = 2 * err
        if e2 >= dy: err += dy; x0 += sx
        if e2 <= dx: err += dx; y0 += sy
def dot(x, y, c, r=2):
    for i in range(-r, r + 1):
        for j in range(-r, r + 1):
            if 0 <= int(x) + i < W and 0 <= int(y) + j < H: img[int(y) + j][int(x) + i] = c
def proj(view, p, ox, oy, s):
    x, y, z = p
    if view == 0: u, v = x, y          # trước: x trái của nhân vật = +x thế giới, vẽ sang trái => lật để thân trái nằm bên trái ảnh? (giữ x thế giới, y lên)
    elif view == 1: u, v = x, -z       # trên
    else: u, v = z, y                  # bên
    return ox + u * s, oy - v * s
def box(c0, r0, w):
    for i in range(CELL):
        img[r0 * CELL][c0 * CELL + i] = (50, 52, 64)
        img[r0 * CELL + i][c0 * CELL] = (50, 52, 64)
for ri, f in enumerate(FR):
    for ci, (who, getp) in enumerate((('ref', refpos), ('v3', v3pos))):
        P = getp(f)
        for view in range(3):
            col = (0 if who == 'ref' else 3) + view
            # tỉ lệ theo chiều cao thân (Root->HeadEnd) để hai rig cùng cỡ
            P0 = getp(0); hgt = abs(P0['HeadEnd_M'][1] - min(P0['Ankle_L'][1], P0['Ankle_R'][1])) or 1
            s = CELL * 0.62 / hgt
            ox0, oy0 = P0['Root_M'][0], P0['Root_M'][2]
            # tâm ô: root idle (cố định), để thấy cả dịch chuyển
            cx = col * CELL + CELL / 2; cy = ri * CELL + CELL * 0.6
            if view == 0: ref_pt = (P0['Root_M'][0], P0['Root_M'][1], P0['Root_M'][2]); cy = ri * CELL + CELL * 0.55
            def pp(p):
                x, y, z = p
                if view == 0: u, v = x - ref_pt[0], y - ref_pt[1]
                elif view == 1: u, v = x - P0['Root_M'][0], -(z - P0['Root_M'][2])
                else: u, v = z - P0['Root_M'][2], y - P0['Root_M'][1]
                return cx + u * s, cy - v * s
            ref_pt = P0['Root_M']
            if view != 0: cy = ri * CELL + CELL * (0.5 if view == 1 else 0.55)
            for a, b, c in BONES:
                x0, y0 = pp(P[a]); x1, y1 = pp(P[b]); line(x0, y0, x1, y1, COL[c])
            lx, ly = pp(P['lyre']); dot(lx, ly, COL['g'], 3)
            if view == 1: dot(*pp(P0['Root_M']), (255, 255, 255), 1)
            box(col, ri, CELL)
raw = b''.join(b'\x00' + bytes(v for px in row for v in px) for row in img)
def chunk(t, d): c = struct.pack('>I', len(d)) + t + d; return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
open(OUT, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b''))
print('ok', OUT, W, H)
