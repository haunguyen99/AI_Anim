import time,math
NS='Hero_Rig_V3:'; sw=NS+'CTL_ArmSwitch_L'
fj=[n for n in api.ls('Joint') if 'Finger' in n and n.endswith('_L')]
print(fj)
def rd(f):
    for _ in range(60):
        api.set_frame(f)
        if api.current_frame()==f:
            return {j:[round(api.get_attr(j+'.'+a),1) for a in ('rx','ry','rz')] for j in fj}
api.set_playback_speed(0.1)
try:
    a=rd(18); b=rd(19)
    diff={j:[round(y-x,1) for x,y in zip(a[j],b[j])] for j in fj}
    print('f18->f19 joint rotation change',{j:d for j,d in diff.items() if max(abs(x) for x in d)>0.5})
    # test whether handPose accepts fractions: set 0.5 at f20 (keyed), read, restore
    api.set_frame(20)
    old=api.get_attr(sw+'.handPose')
    api.set_attr(sw+'.handPose',0.5); mid=rd(20)
    api.set_attr(sw+'.handPose',old); chk=api.get_attr(sw+'.handPose')
    print('handPose at f20 restored to',chk,'(was',old,')')
    print('change at handPose 0.5 vs 0 (f20):',{j:[round(m-z,1) for m,z in zip(mid[j],rd(20)[j])] for j in fj if j in mid}) if False else None
    print('mid(0.5)',{j:mid[j] for j in fj if any(abs(x)>0.05 for x in mid[j])})
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
