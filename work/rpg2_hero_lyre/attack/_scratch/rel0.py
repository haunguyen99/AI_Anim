import time
NS='Hero_Rig_V3:'; g=NS+'CTL_HandSp_R_grp'
def gw(f):
    for _ in range(60):
        api.set_frame(f)
        if api.current_frame()==f: return [round(x,1) for x in api.world_matrix(g)[12:15]]
api.set_playback_speed(0.1)
try:
    print('before',[gw(f) for f in (0,1,2,10)])
    print('release@0',api.release_constraint([g],0))
    print('after ',[gw(f) for f in (0,1,2,10)])
    for a in ('tx','ty','tz','rx','ry','rz'): print(a,api.list_keys(g+'.'+a))
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
