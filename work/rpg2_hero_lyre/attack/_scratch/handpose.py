import time
NS='Hero_Rig_V3:'; n=NS+'CTL_ArmSwitch_L'
print(api.list_attrs(n))
at=[a for a in api.list_attrs(n)]
for a in at: print(a,'keys',api.list_keys(n+'.'+a))
api.set_playback_speed(0.1)
try:
    for f in range(10,25):
        for _ in range(60):
            api.set_frame(f)
            if api.current_frame()==f:
                v={a:round(api.get_attr(n+'.'+a),2) for a in at}
                m=round(api.get_attr(NS+'CTL_MiddleFinger1_L.rz'),1)
                if api.current_frame()==f: break
        print(f,v,'midFinger1_L.rz',m)
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
