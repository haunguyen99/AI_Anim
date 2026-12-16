# Bake đàn: constraint của CTL_HandSp_R_grp (theo DEF_Weapon_R) tự bật lại mỗi lần mở file, gỡ không lưu được.
# Nên ghi key CTL_HandSp_R từng frame trong không gian của grp (đang bám tay) sao cho đàn đứng đúng vị trí thế giới mong muốn.
# Bước 1 (constraint BẬT): đọc thế giới của grp mỗi frame. Bước 2: gỡ constraint, đọc thế giới đàn (vị trí mong muốn = key hiện có).
# Bước 3: local = inv(grp) * đàn, ghi key từng frame. Chạy: python3 -I tools/frolvy_port.py <cổng> file này (timeline phải dừng).
import math, time, json
NS = 'Hero_Rig_V3:'; GRP = NS + 'CTL_HandSp_R_grp'; CTL = NS + 'CTL_HandSp_R'
CH = ('tx', 'ty', 'tz', 'rx', 'ry', 'rz'); F0, F1 = 0, 40
IDLE = [-32.24159240722656, -40.11790466308594, 11.439847946166992, 171.02613830566406, 17.68509864807129, -11.465888023376465]
api.set_playback_speed(0.1)
def sf(f):
    for _ in range(80):
        api.set_frame(f)
        if api.current_frame() == f: return
        time.sleep(0.05)
    raise RuntimeError('frame trôi')
def rd(n, f):
    for _ in range(80):
        sf(f); w = list(api.world_matrix(n))
        if api.current_frame() == f: return w
    raise RuntimeError('đọc lỗi')
def R(w): return [[w[c*4+r] for c in range(3)] for r in range(3)]
def mul3(a,b): return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def T(a): return [[a[j][i] for j in range(3)] for i in range(3)]
def mv(a,v): return [sum(a[i][k]*v[k] for k in range(3)) for i in range(3)]
def rotE(ax,ay,az):
    a,b,c=[math.radians(x) for x in (ax,ay,az)]
    Rx=[[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]
    Ry=[[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]
    Rz=[[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]]
    return mul3(Rz,mul3(Ry,Rx))
def eul(Rm, prev):
    ry=-math.asin(max(-1,min(1,Rm[2][0]))); rx=math.atan2(Rm[2][1],Rm[2][2]); rz=math.atan2(Rm[1][0],Rm[0][0])
    cands=[(math.degrees(rx),math.degrees(ry),math.degrees(rz)),(math.degrees(rx)+180,180-math.degrees(ry),math.degrees(rz)+180)]
    best=None
    for c in cands:
        v=[a+360*round((p-a)/360.0) for a,p in zip(c,prev)]
        d=sum(abs(a-p) for a,p in zip(v,prev))
        if best is None or d<best[0]: best=(d,v)
    return best[1]
try:
    assert api.constraints(GRP), 'constraint không bật: dừng'
    G = {f: rd(GRP, f) for f in range(F0, F1+1)}
    api.select([GRP]); api.remove_constraints()
    assert not api.constraints(GRP)
    W = {f: rd(CTL, f) for f in range(F0, F1+1)}
    out = {}; prev = IDLE[3:]
    for f in range(F0, F1+1):
        Gr, Wr = R(G[f]), R(W[f])
        t = mv(T(Gr), [W[f][12+i]-G[f][12+i] for i in range(3)])
        e = eul(mul3(T(Gr), Wr), prev); prev = e
        out[f] = t + e
    print('f0 local', [round(x,2) for x in out[0]], 'idle', [round(x,2) for x in IDLE])
    print('f40 local', [round(x,2) for x in out[40]])
    api.select([CTL])
    for f in range(F0, F1+1):
        for _ in range(60):
            sf(f); api.set_key()
            if api.current_frame()==f: break
    for rnd in range(8):
        bad=[]
        for f in range(F0, F1+1):
            ok=False
            for _ in range(60):
                sf(f)
                cur=[api.get_attr(CTL+'.'+c) for c in CH]
                if api.current_frame()!=f: continue
                if max(abs(a-b) for a,b in zip(cur,out[f]))<=0.02: ok=True; break
                for c,v in zip(CH,out[f]):
                    if api.current_frame()!=f: break
                    api.set_attr(CTL+'.'+c, v)
            if not ok: bad.append(f)
        print('vòng',rnd,'sai:',bad)
        if not bad: break
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
