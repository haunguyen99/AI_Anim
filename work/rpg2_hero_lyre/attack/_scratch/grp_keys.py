NS='Hero_Rig_V3:'; g=NS+'CTL_HandSp_R_grp'; pc=NS+'parentConstraint62'
print('grp attrs',api.list_attrs(g))
for a in ('tx','ty','tz','rx','ry','rz'): print(a,api.list_keys(g+'.'+a))
print('pc attrs',api.list_attrs(pc))
for a in api.list_attrs(pc):
    ks=api.list_keys(pc+'.'+a)
    if ks: print('pc key',a,ks,[round(api.get_attr(pc+'.'+a),2)])
print(api.get_attr(g+'.tx'))
