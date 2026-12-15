NS='Hero_Rig_V3:'
g=NS+'CTL_HandSp_R_grp'
print(api.constraints.__doc__)
print(api.release_constraint.__doc__); print(api.attach_constraint.__doc__); print(api.remove_constraints.__doc__); print(api.set_node_enabled.__doc__)
try: print('constraints',api.constraints(g))
except Exception as e: print('err',e)
for n in api.ls('Group'):
    if 'HandSp_R' in n or 'Weapon_R' in n: print('group',n)
try: print([c for c in api.constraints() if 'HandSp' in str(c) or 'Weapon' in str(c)])
except Exception as e: print('err2',e)
