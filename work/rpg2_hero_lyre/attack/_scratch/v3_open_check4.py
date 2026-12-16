NS='Hero_Rig_V3:'
for n in ('CTL_HandSp_R_grp','CTL_HandSp_R','R_hand_sp','VK_t2_Lyre'):
    print(n,api.constraints(NS+n))
for c in ('tx','ty','tz','rx','ry','rz'):
    print('grp',c,api.list_keys(NS+'CTL_HandSp_R_grp.'+c), 'ctl',len(api.list_keys(NS+'CTL_HandSp_R.'+c)))
