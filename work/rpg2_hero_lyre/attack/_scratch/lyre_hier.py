NS='Hero_Rig_V3:'
for n in ('VK_t2_Lyre','Vk_t2_Lyre_lv1','VK_T2_Stick','CTL_HandSp_R_grp','CTL_HandSp_R','DEF_Weapon_R','Weapon','VK_t1_Hammer'):
    full=NS+n
    try:
        t=api.node_type(full)
    except Exception as e:
        t='?'
    try: par=api.get_parent(full) if hasattr(api,'get_parent') else None
    except Exception: par=None
    try: con=api.constraints(full)
    except Exception: con=[]
    print(n,t,'constraints',con)
# parent chain via get_hierarchy-like: try node info through MCP style
print([a for a in dir(api) if 'hier' in a.lower() or 'child' in a.lower() or 'parent' in a.lower()])
