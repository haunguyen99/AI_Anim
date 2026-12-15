import time
NS='Hero_Rig_V3:'
names=[n for n in api.ls('Curve') if any(k in n for k in ('Finger','ArmSwitch','Hand','Fingers'))]
print([n.split(':')[1] for n in names])
paths=[]
for n in names:
    for a in list(('tx','ty','tz','rx','ry','rz'))+list(api.list_attrs(n)):
        try:
            if api.list_keys(n+'.'+a): paths.append(n+'.'+a)
        except Exception: pass
print(len(paths),'keyed channels')
api.set_playback_speed(0.1)
S={p:{} for p in paths}
try:
    for f in range(12,24):
        for _ in range(60):
            api.set_frame(f)
            if api.current_frame()==f:
                vals=[api.get_attr(p) for p in paths]
                if api.current_frame()==f: break
        for p,v in zip(paths,vals): S[p][f]=v
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
rows=[]
for p in paths:
    v=S[p]; d=[abs(v[f]-v[f-1]) for f in range(13,24)]
    # jitter = direction reversals of notable size
    sign=[1 if v[f]-v[f-1]>0.5 else (-1 if v[f]-v[f-1]<-0.5 else 0) for f in range(13,24)]
    rev=sum(1 for a,b in zip(sign,sign[1:]) if a*b<0)
    rows.append((max(d),rev,p.split(':')[1],[round(v[f],1) for f in range(15,21)]))
rows.sort(reverse=True)
for r in rows[:14]: print(r)
print('keys of top:',[ (r[2], api.list_keys(NS+r[2])) for r in rows[:3]])
