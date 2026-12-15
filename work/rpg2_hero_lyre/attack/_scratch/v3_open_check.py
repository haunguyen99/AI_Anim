NS='Hero_Rig_V3:'
print('scene', api.scene_path() if hasattr(api,'scene_path') else '')
print('range', api.get_frame_range() if hasattr(api,'get_frame_range') else '')
for n in ('CTL_HandSp_R_grp','CTL_HandSp_R','R_hand_sp','VK_t2_Lyre'):
    try: print(n,'constraints',api.constraints(NS+n))
    except Exception as e: print(n,'err',e)
for c in ('tx','ty','tz','rx','ry','rz'):
    try:
        k=api.list_keys(NS+'CTL_HandSp_R_grp.'+c); print('grp',c,len(k), [x[0] if isinstance(x,(list,tuple)) else x for x in k][:12])
    except Exception as e: print('grp',c,'err',e)
for c in ('tx','ty','tz','rx','ry','rz'):
    k=api.list_keys(NS+'CTL_HandSp_R.'+c); print('ctl',c,len(k))
print('layers', api.list_layers() if hasattr(api,'list_layers') else '')
