# Bước 2: đàn (CTL_HandSp_R) cho clone SoundWaves. Chạy ngoài Frolvy: PYTHONPATH=. python3 -I -c "exec(open('clone_ma_sw_lyre.py').read())"
# Vào : ref_sw/sw.json, ref_sw/v3_idle.json, ref_sw/v3_pose_stage1.json (thế giới V3 từng frame sau bước 1: Chest_M, grp đàn...)
# Ra  : ref_sw/targets2.json {CTL_HandSp_R: {frame: [tx,ty,tz,rx,ry,rz]}} (không gian cục bộ của CTL_HandSp_R_grp, grp bám tay)
# Đàn ref = joint112 (bay tự do). Vị trí đàn theo khung ngực (ref -> V3 nhân S_L, bù lệch idle dần về 0 lúc vào/ra tư thế), xoay = delta thế giới của ref đặt lên idle V3.
import json, math
exec(open('clone_ma_sw.py').read().split('# ---------- FK ----------')[0])   # lấy helper + dữ liệu

S_L = 1.3
P = json.load(open('ref_sw/v3_pose_stage1.json'))
Rl_v0 = Rm(ND['CTL_HandSp_R']); Pl_v0 = Pm(ND['CTL_HandSp_R'])
IDLE = [VAL['CTL_HandSp_R'][a] for a in ('tx', 'ty', 'tz', 'rx', 'ry', 'rz')]
rl0 = refW('joint112', 0); rc0 = refW('Chest_M', 0)
Lrel0 = mv(T(rc0[0]), sub(rl0[1], rc0[1]))
c0R = Rm(P['0']['Chest_M']); c0P = Pm(P['0']['Chest_M'])
Lrel0_v3 = mv(T(c0R), sub(Pl_v0, c0P))          # đàn idle của V3 trong khung ngực
rw0 = refW('Wrist_L', 0)
W_BLEND = lambda f: smooth(4, 10, f) * (1 - smooth(26, 31, f))   # giữa clip đàn đứng yên trong thế giới tại chỗ tay trái lúc giữ (f12); không theo nhịp tay trái
HOLD_F = 12
def _posB_at(f):
    rl_ = refW('joint112', f); rw_ = refW('Wrist_L', f); wl_ = Pm(P[str(f)]['Wrist_L'])
    return add(wl_, sc(sub(rl_[1], rw_[1]), S_L))
_cR = Rm(P[str(HOLD_F)]['Chest_M']); _cP = Pm(P[str(HOLD_F)]['Chest_M'])
POS_HOLD_W = _posB_at(HOLD_F)      # vị trí đàn khi tay trái giữ (f12), cố định trong thế giới
# kéo đàn lại gần bàn tay trái lúc hất ra (f20) để cách ~63 cm như v1 (tay ném thẳng trước vai nên đàn phải dịch sang gần tay)
_w20 = Pm(P['20']['Wrist_L']); _dy = POS_HOLD_W[1] - _w20[1]; _dz = POS_HOLD_W[2] - _w20[2]
POS_HOLD_W = [_w20[0] - math.sqrt(max(63.0 ** 2 - _dy ** 2 - _dz ** 2, 0.0)), POS_HOLD_W[1], POS_HOLD_W[2]]
out = {}; WT = {}; prev = IDLE[3:]
for f in range(0, 41):
    rl = refW('joint112', f); rc = refW('Chest_M', f); rw = refW('Wrist_L', f)
    Lrel = mv(T(rc[0]), sub(rl[1], rc[1]))
    cR = Rm(P[str(f)]['Chest_M']); cP = Pm(P[str(f)]['Chest_M'])
    # (a) theo khung ngực, tính theo delta so với idle ref (nhân S_L) rồi đặt lên đàn idle V3 -> f0/f40 đúng idle
    posA = add(cP, mv(cR, add(Lrel0_v3, sc(sub(Lrel, Lrel0), S_L))))
    # (b) neo theo cổ tay trái: vị trí đàn so với tay trái giống ref (nhân S_L)
    posB = POS_HOLD_W                    # đàn ĐỨNG YÊN trong thế giới giữa clip (như ref: weapon_CTL cố định), không theo tay / ngực
    w = W_BLEND(f)
    pos = add(sc(posA, 1 - w), sc(posB, w))
    Dl = powrot(mm(rl[0], T(rl0[0])), K_ROT)
    Rw = mm(Dl, Rl_v0)
    G = P[str(f)]['CTL_HandSp_R_grp']; Rg = Rm(G); Pg = Pm(G)
    t = mv(T(Rg), sub(pos, Pg)); e = unE(mm(T(Rg), Rw), prev); prev = e
    out[f] = t + e
    WT[f] = pos
out[40] = IDLE[:]
out[0] = IDLE[:]
json.dump({'CTL_HandSp_R': {str(f): v for f, v in out.items()}}, open('ref_sw/targets2.json', 'w'))
print('S_L', S_L)
for f in (0, 3, 6, 14, 16, 25, 31, 36, 40):
    G = P[str(f)]['CTL_HandSp_R_grp']
    print(f, [round(x, 1) for x in out[f]])

json.dump({str(f): WT[f] for f in WT}, open('ref_sw/lyre_world_target.json', 'w'))
