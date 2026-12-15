import time
NS='Hero_Rig_V3:'; C=NS+'CTL_HandSp_R'
print('constraints',api.constraints(NS+'CTL_HandSp_R_grp'), 'range',api.frame_range())
print('keys tx',api.list_keys(C+'.tx'))
api.set_playback_speed(0.1)
try:
    for f in range(0,41,2):
        for _ in range(60):
            api.set_frame(f)
            if api.current_frame()==f:
                v=[round(api.get_attr(C+'.'+c),1) for c in ('tx','ty','tz','rx','ry','rz')]
                if api.current_frame()==f: break
        print(f,v)
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
