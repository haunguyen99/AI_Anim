import time
NS='Hero_Rig_V3:'; g=NS+'CTL_HandSp_R_grp'; C=NS+'CTL_HandSp_R'; pc=NS+'parentConstraint62'
print('off ->', api.set_node_enabled(pc, False))
api.set_playback_speed(0.1)
try:
    gs=[];lw=[]
    for f in range(0,41):
        for _ in range(60):
            api.set_frame(f)
            if api.current_frame()==f:
                a=api.world_matrix(g)[12:15]; b=api.world_matrix(C)[12:15]
                if api.current_frame()==f: break
        gs.append([round(x,1) for x in a]); lw.append([round(x,1) for x in b])
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
import math
print('grp lệch lớn nhất so với f0:',round(max(math.dist(x,gs[0]) for x in gs),2),'cm; grp f0',gs[0])
print('lyre world', {f:lw[f] for f in (0,1,2,6,10,16,20,30,35,36,38,40)})
