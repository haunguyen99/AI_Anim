import math,time
NS='Hero_Rig_V3:'
api.set_playback_speed(0.1)
def rd(f,fn):
    for _ in range(80):
        api.set_frame(f)
        if api.current_frame()==f:
            v=fn()
            if api.current_frame()==f: return v
        time.sleep(0.02)
    raise RuntimeError('frame')
def pts(o,posed):
    d=api.mesh_data(NS+o,posed=posed)['positions']; return [(d[i],d[i+1],d[i+2]) for i in range(0,len(d),3)]
prev=None; rows=[]
try:
    for f in range(0,41):
        L,Hd,wl,hd=rd(f,lambda:(pts('Vk_t2_Lyre_lv1',False)[::5],pts('char_main_t2_hood',True)[::4],api.world_matrix(NS+'Wrist_L')[12:15],api.world_matrix(NS+'Head_M')[12:15]))
        c=[sum(p[i] for p in L)/len(L) for i in range(3)]
        m=min((a[0]-b[0])**2+(a[1]-b[1])**2+(a[2]-b[2])**2 for a in L for b in Hd)**0.5
        sp=math.dist(c,prev) if prev else 0; prev=c
        rows.append((f,[round(x) for x in c],round(sp,1),round(math.dist(c,wl)),round(m,1)))
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
for r in rows: print(r)
print('min hood clearance',min(r[4] for r in rows))
