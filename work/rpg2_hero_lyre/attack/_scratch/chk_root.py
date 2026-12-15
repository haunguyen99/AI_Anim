NS='Hero_Rig_V3:'
import time
for f in (4,6,14):
    for _ in range(40):
        api.set_frame(f)
        if api.current_frame()==f: break
    print(f,[round(x,1) for x in api.world_matrix(NS+'Root_M')[12:15]],[round(x,1) for x in api.world_matrix(NS+'Ankle_L')[12:15]], 'list_keys root tz',api.list_keys(NS+'CTL_Root_M.tz')[:8])
api.set_frame(0); print(api.frame_range())
