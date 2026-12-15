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
P=lambda n:api.world_matrix(NS+n)[12:15]
rows=[]
try:
    for f in range(0,9):
        rows.append(rd(f,lambda:{k:P(n) for k,n in (('lyre','CTL_HandSp_R'),('wrR','Wrist_R'),('wrL','Wrist_L'),('head','Head_M'),('root','Root_M'),('chest','Chest_M'))}))
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
for k in rows[0]:
    print(k,[round(math.dist(rows[f][k],rows[f-1][k]),1) for f in range(1,9)])
