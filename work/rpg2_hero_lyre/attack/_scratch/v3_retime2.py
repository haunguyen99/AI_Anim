NS='Hero_Rig_V3:'
print('before',api.frame_range())
keyed=[]
for n in api.ls('Curve'):
    for a in ('tx','ty','tz','rx','ry','rz'):
        if api.list_keys(n+'.'+a): keyed.append(n); break
print('keyed controls',len(keyed))
print('retime',api.retime_keys(keyed,0,48,40.0/48.0,0))
print(api.set_frame_range(0,40),api.frame_range())
