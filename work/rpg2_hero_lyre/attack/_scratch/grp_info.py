NS='Hero_Rig_V3:'
g=NS+'CTL_HandSp_R_grp'; c=NS+'CTL_HandSp_R'
for n in (g,c):
    print(n, api.node_type(n))
    try: print(' connections',api.node_connections(n))
    except Exception as e: print(' conn err',e)
    try: print(' parent',api.parent.__doc__)
    except Exception as e: pass
print([n for n in api.ls() if 'onstraint' in n and ('HandSp' in n or 'Weapon' in n)][:20])
print([n for n in dir(api) if 'constrain' in n.lower() or 'enabled' in n.lower() or 'unparent' in n.lower() or n=='parent' or 'get_parent' in n])
