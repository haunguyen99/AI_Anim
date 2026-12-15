import time,math
NS='Hero_Rig_V3:'; g=NS+'CTL_HandSp_R_grp'; C=NS+'CTL_HandSp_R'
before=api.constraints()
print('constraints before',len(before))
api.select([g])
print('remove', api.remove_constraints())
after=api.constraints()
print('constraints after',len(after),'removed',[c for c in before if c not in after])
print('grp constraints now',api.constraints(g))
