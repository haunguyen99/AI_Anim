NS='Hero_Rig_V3:'
for n in ('VK_t2_Lyre','CTL_HandSp_R_grp','CTL_HandSp_R'):
    try:
        c=api.node_connections(NS+n)
        print(n, str(c)[:600])
    except Exception as e: print(n,'err',e)
print([a for a in dir(api) if a.startswith('get_') and ('node' in a or 'tree' in a or 'scene' in a)])
