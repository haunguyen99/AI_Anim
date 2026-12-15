import time
NS='Hero_Rig_V3:'
sp=api.get_playback_speed() if hasattr(api,'get_playback_speed') else 1.0
api.set_playback_speed(0.1)
def sf(f):
    for _ in range(80):
        api.set_frame(f)
        if api.current_frame()==f: return
        time.sleep(0.05)
try:
    for f in (0,6,10,14,20,24,30,40):
        sf(f)
        g=api.world_matrix(NS+'CTL_HandSp_R_grp')[12:15]
        l=api.world_matrix(NS+'CTL_HandSp_R')[12:15]
        w=api.world_matrix(NS+'Wrist_R')[12:15]
        if api.current_frame()==f:
            print(f,'grp',[round(x,1) for x in g],'lyre',[round(x,1) for x in l],'wrist',[round(x,1) for x in w])
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
