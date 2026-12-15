NS='Hero_Rig_V3:'
for c in ('CTL_Main','CTL_RootX_M','CTL_Root_M','CTL_IKAnkle_L','CTL_IKAnkle_R','CTL_PoleLeg_L','CTL_PoleLeg_R','CTL_LegSwitch_L','CTL_LegSwitch_R','CTL_Hip_R','CTL_Knee_R','CTL_HipSwinger_M','CTL_IKMid_M','CTL_IKChest_M'):
    print(c,{a:api.list_keys(NS+c+'.'+a)[:14] for a in ('tx','ty','tz','ry','fkIk') if api.list_keys(NS+c+'.'+a)})
api.set_frame(0)
