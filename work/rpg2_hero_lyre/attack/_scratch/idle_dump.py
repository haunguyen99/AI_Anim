import json
NS='Hero_Rig_V3:'
api.set_frame(0)
out={}
for n in api.ls('Curve'):
    s=n.split(':')[1]
    if not s.startswith('CTL_'): continue
    d={}
    for a in ('tx','ty','tz','rx','ry','rz'):
        d[a]=api.get_attr(n+'.'+a)
    out[s]=d
print('JSON'+json.dumps(out))
