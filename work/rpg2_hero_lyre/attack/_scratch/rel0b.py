import time
NS='Hero_Rig_V3:'; g=NS+'CTL_HandSp_R_grp'; C=NS+'CTL_HandSp_R'
def gw(f,n=g):
    for _ in range(60):
        api.set_frame(f)
        if api.current_frame()==f: return [round(x,1) for x in api.world_matrix(n)[12:15]]
api.set_playback_speed(0.1)
try:
    for a in ('tx','ty','tz','rx','ry','rz'): api.delete_key(g+'.'+a,1)
    for a in ('tx','ty','tz','rx','ry','rz'): print(a,api.list_keys(g+'.'+a),end=' | ')
    print()
    print('grp world f0,1,2,10,20,35,36,40',[gw(f) for f in (0,1,2,10,20,35,36,40)])
    print('lyre world f0..4,36,40',[gw(f,C) for f in (0,1,2,3,4,36,40)])
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
