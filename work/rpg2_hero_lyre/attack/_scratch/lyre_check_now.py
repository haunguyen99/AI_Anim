import time
NS='Hero_Rig_V3:'; g=NS+'CTL_HandSp_R_grp'; C=NS+'CTL_HandSp_R'
print('constraints',api.constraints(g),'range',api.frame_range())
for a in ('tx','rx'): print('grp',a,api.list_keys(g+'.'+a))
print('lyre keys tx',api.list_keys(C+'.tx'))
api.set_playback_speed(0.1)
try:
    for f in (0,1,2,6,10,16,20,30,35,36,38,40):
        for _ in range(60):
            api.set_frame(f)
            if api.current_frame()==f:
                gw=[round(x,1) for x in api.world_matrix(g)[12:15]]; lw=[round(x,1) for x in api.world_matrix(C)[12:15]]
                loc=[round(api.get_attr(C+'.'+c),1) for c in ('tx','ty','tz','rx','ry','rz')]
                if api.current_frame()==f: break
        print(f,'grp',gw,'lyre world',lw,'local',loc)
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
