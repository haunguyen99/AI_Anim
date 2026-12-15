import json
NS='Hero_Rig_V3:'
api.set_frame(0)
out={}
for n in api.ls('Curve'):
    s=n.split(':')[1]
    if not s.startswith('CTL_'): continue
    ch={}
    for a in ('tx','ty','tz','rx','ry','rz')+tuple(api.list_attrs(n)):
        try:
            ks=api.list_keys(n+'.'+a)
        except Exception: continue
        if ks: ch[a]=[len(ks), round(api.get_attr(n+'.'+a),2)]
    if ch: out[s]=ch
print(len(out))
for s,ch in out.items():
    if any(k in s for k in ('Scarf','Skirt','Hair','Cape','Cloth')): continue
    print(s,{k:v[1] for k,v in ch.items() if k in ('tx','ty','tz','rx','ry','rz','fkIk')})
