# Picker "Hero_Simple" cho Hero_Rig_V2 (hero búa RPG2). Chạy trong Frolvy: exec(open(path).read()).
# Quy ước (skill frolvy_auto_rig mục 7): khung 420x640, x,y là TÂM nút, bên phải nhân vật nằm bên trái trang,
# phải đỏ / trái xanh / giữa vàng / vải-đạo cụ xanh lá / IK-FK tím / All xám. FK chữ nhật, IK tròn.
NS = 'Hero_Rig_V2:'
W = 420
PK = 'Hero_Simple'

RED = (0.92, 0.32, 0.32); RED_L = (0.97, 0.62, 0.62)
BLUE = (0.30, 0.55, 0.95); BLUE_L = (0.62, 0.78, 0.98)
YEL = (0.95, 0.80, 0.25); GRN = (0.45, 0.80, 0.45); GRN_L = (0.70, 0.88, 0.70)
PUR = (0.72, 0.48, 0.92); GRY = (0.70, 0.70, 0.72)

btn = []  # (label, x, y, w, h, shape, color, nodes)


def add(label, x, y, w, h, shape, col, nodes):
    btn.append((label, x, y, w, h, shape, col, [NS + n for n in nodes]))


def side(label, x, y, w, h, shape, colR, colL, ctl, mirror=True):
    """Định nghĩa bên phải (trái trang); bên trái lật x."""
    add(label, x, y, w, h, shape, colR, [ctl + '_R'])
    if mirror:
        add(label, W - x, y, w, h, shape, colL, [ctl + '_L'])


# --- thân (giữa) ---
add('Head', 210, 50, 64, 22, 'rect', YEL, ['CTL_Head_M'])
add('Neck', 210, 78, 52, 20, 'rect', YEL, ['CTL_Neck_M'])
add('Chest', 210, 106, 64, 22, 'rect', YEL, ['CTL_Chest_M'])
add('Spine', 210, 134, 64, 22, 'rect', YEL, ['CTL_Spine1_M'])
add('Hip', 210, 162, 64, 22, 'rect', YEL, ['CTL_RootX_M'])
add('Root', 210, 190, 84, 22, 'rect', YEL, ['CTL_Root_M'])
add('Main', 210, 616, 120, 24, 'rect', GRY, ['CTL_Main'])

# --- tay: FK chéo xuống, IK tròn to, pole, switch ---
side('Clav', 148, 98, 44, 20, 'rect', RED, BLUE, 'CTL_Scapula')
side('Sh', 112, 122, 44, 20, 'rect', RED, BLUE, 'CTL_Shoulder')
side('El', 80, 150, 44, 20, 'rect', RED, BLUE, 'CTL_Elbow')
side('Wr', 52, 178, 44, 20, 'rect', RED, BLUE, 'CTL_Wrist')
side('IK Hand', 40, 236, 52, 52, 'circle', RED, BLUE, 'CTL_IKWrist')
side('Pole', 98, 212, 28, 28, 'circle', RED_L, BLUE_L, 'CTL_PoleArm')
side('IK/FK', 100, 262, 48, 20, 'rect', PUR, PUR, 'CTL_ArmSwitch')
add('Búa', 44, 296, 56, 22, 'rect', GRN, ['CTL_HandSp_R'])
add('Weapon', 44, 322, 56, 22, 'rect', GRN, ['CTL_Weapon_R'])
add('Grip', W - 44, 296, 56, 22, 'rect', GRN_L, ['CTL_HandSp_L'])

# --- vải: váy hai bên, váy trước / sau giữa hai chân ---
for i in (1, 2):
    y = 224 + (i - 1) * 22
    add('Váy %d' % i, 150, y, 40, 18, 'rect', GRN, ['CTL_SkirtSide%d_R' % i])
    add('Váy %d' % i, W - 150, y, 40, 18, 'rect', GRN, ['CTL_SkirtSide%d_L' % i])
    add('Trước %d' % i, 191, 244 + (i - 1) * 22, 38, 18, 'rect', GRN, ['CTL_SkirtFront%d_M' % i])
    add('Sau %d' % i, 229, 244 + (i - 1) * 22, 38, 18, 'rect', GRN_L, ['CTL_SkirtBack%d_M' % i])

# --- khăn (góc trên trái trang) ---
for i in range(1, 5):
    add('KA%d' % i, 26 + (i - 1) * 34, 26, 30, 18, 'rect', GRN, ['CTL_ScarfA%d_R' % i])
for i in range(1, 4):
    add('KB%d' % i, 26 + (i - 1) * 34, 48, 30, 18, 'rect', GRN_L, ['CTL_ScarfB%d_R' % i])

# --- chân: IK to ở giữa mỗi chân, FK nhỏ nhạt ở cột ngoài ---
side('Thigh', 90, 350, 40, 20, 'rect', RED_L, BLUE_L, 'CTL_Hip')
side('Knee', 90, 400, 40, 20, 'rect', RED_L, BLUE_L, 'CTL_Knee')
side('Ankle', 90, 450, 40, 20, 'rect', RED_L, BLUE_L, 'CTL_Ankle')
side('Pole', 150, 392, 30, 30, 'circle', RED, BLUE, 'CTL_PoleLeg')
side('IK Foot', 150, 478, 64, 46, 'circle', RED, BLUE, 'CTL_IKAnkle')
side('Toes', 150, 524, 50, 20, 'rect', RED_L, BLUE_L, 'CTL_Toes')
side('IK/FK', 90, 500, 48, 20, 'rect', PUR, PUR, 'CTL_LegSwitch')

# --- All ---
allc = [n for n in api.ls('Curve') if n.startswith(NS + 'CTL_')]
add('All', 382, 28, 48, 24, 'rect', GRY, [n[len(NS):] for n in allc])

# --- dựng ---
if PK in api.pickers():
    api.delete_picker(PK)
api.create_picker(PK)
for i, (label, x, y, w, h, shape, col, nodes) in enumerate(btn):
    idx = api.add_picker_button(PK, label, x, y, w, h, nodes)
    api.set_picker_button_look(PK, idx, label, shape, col[0], col[1], col[2])

# --- kiểm ---
bad = []
covered = set()
for i, b in enumerate(btn):
    api.select([])
    if not api.select_picker_button(PK, i):
        bad.append(b[0])
    if b[0] != 'All':
        covered.update(api.picker_button_nodes(PK, i))
over = []
for i in range(len(btn)):
    for j in range(i + 1, len(btn)):
        a, c = btn[i], btn[j]
        if abs(a[1] - c[1]) < (a[3] + c[3]) / 2 and abs(a[2] - c[2]) < (a[4] + c[4]) / 2:
            over.append((a[0], a[1], a[2], c[0], c[1], c[2]))
api.select([])
missing = sorted(n[len(NS):] for n in allc if n not in covered)
print('nut', len(btn), 'nut rong/khong chon duoc', bad)
print('de nhau', over)
print('control chua co nut (trong All)', missing)
