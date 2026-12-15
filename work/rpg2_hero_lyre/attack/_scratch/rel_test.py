import time
NS='Hero_Rig_V3:'; g=NS+'CTL_HandSp_R_grp'; C=NS+'CTL_HandSp_R'
cs=api.constraints(g); print('constraint',cs)
print([a for a in api.list_attrs(cs[0])][:20])
def gp(f):
    for _ in range(60):
        api.set_frame(f)
        if api.current_frame()==f: return [round(x,1) for x in api.world_matrix(g)[12:15]]
print('before', {f:gp(f) for f in (0,1,10,20,36)})
