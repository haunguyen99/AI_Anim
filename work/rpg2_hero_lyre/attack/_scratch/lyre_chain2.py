NS='Hero_Rig_V3:'
names=[a for a in dir(api) if any(k in a.lower() for k in ('relativ','children','hierarch','get_parent','ancest','descend','skin','connect'))]
print(names)
