import time
NS='Hero_Rig_V3:'
js=['DEF_MiddleFinger1_L','DEF_MiddleFinger2_L','DEF_MiddleFinger3_L','DEF_ThumbFinger1_L','DEF_ThumbFinger2_L','DEF_ThumbFinger3_L','DEF_Wrist_L','DEF_Elbow_L']
api.set_playback_speed(0.1)
try:
    for f in range(12,27):
        for _ in range(60):
            api.set_frame(f)
            if api.current_frame()==f:
                v={j:[round(api.get_attr(NS+j+'.'+a),1) for a in ('rx','ry','rz')] for j in js}
                w=[round(x,1) for x in api.world_matrix(NS+'Wrist_L')[12:15]]
                if api.current_frame()==f: break
        print(f,'M1',v[js[0]],'M2',v[js[1]][2],'M3',v[js[2]][2],'T1',v[js[3]],'wrist rot',v['DEF_Wrist_L'],'wristpos',w)
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
