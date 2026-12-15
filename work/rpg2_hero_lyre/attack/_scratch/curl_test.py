import time
NS='Hero_Rig_V3:'; sw=NS+'CTL_ArmSwitch_L'
js=['DEF_MiddleFinger1_L','DEF_MiddleFinger2_L','DEF_MiddleFinger3_L','DEF_ThumbFinger1_L','DEF_ThumbFinger2_L']
def rd(f):
    for _ in range(60):
        api.set_frame(f)
        if api.current_frame()==f:
            return [round(api.get_attr(NS+j+'.rz'),1) for j in js]
api.set_playback_speed(0.1)
try:
    print('pose1 (f18)',rd(18),'pose0 (f19)',rd(19))
    api.set_frame(20); old=(api.get_attr(sw+'.curl'),api.get_attr(sw+'.handPose'))
    for c in (2.5,5,10):
        api.set_frame(20); api.set_attr(sw+'.curl',c); print('curl',c,rd(20))
    api.set_frame(20); api.set_attr(sw+'.curl',old[0])
    print('restored',api.get_attr(sw+'.curl'),api.get_attr(sw+'.handPose'))
    # the middle-finger FK controls themselves
    print('FK ctl rz f18/f19',[round(api.get_attr(NS+'CTL_MiddleFinger%d_L.rz'%i),1) for i in (1,2,3)])
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
