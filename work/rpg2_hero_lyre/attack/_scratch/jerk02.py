import math,time
NS='Hero_Rig_V3:'; C=NS+'CTL_HandSp_R'; g=NS+'CTL_HandSp_R_grp'
api.set_playback_speed(0.1)
try:
    for f in range(0,9):
        for _ in range(60):
            api.set_frame(f)
            if api.current_frame()==f:
                loc=[round(api.get_attr(C+'.'+c),1) for c in ('tx','ty','tz','rx','ry','rz')]; w=[round(x,1) for x in api.world_matrix(C)[12:15]]; gw=[round(x,1) for x in api.world_matrix(g)[12:15]]
                d=api.mesh_data(NS+'Vk_t2_Lyre_lv1')['positions']; cen=[round((min(a)+max(a))/2,1) for a in (d[0::3],d[1::3],d[2::3])]
                if api.current_frame()==f: break
        print(f,'local',loc,'ctl world',w,'grp world',gw,'mesh centre',cen)
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
