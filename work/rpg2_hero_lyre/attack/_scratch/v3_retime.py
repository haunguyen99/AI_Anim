import time
NS='Hero_Rig_V3:'
V3='/home/ngocvb/Desktop/DataHDD/Ngoc/RPG2/Dan/Hero_Lyre_attack_V3.fv'
print('scene before', api.frame_range())
import os
if os.path.exists(V3): raise RuntimeError('V3 file already exists: '+V3)
print('save_scene', api.save_scene(V3))
nodes=[n for n in api.ls() if api.node_type(n) in ('Curve','Joint','Object','Group')]
ctl=[n for n in api.ls('Curve')]
# count keyed nodes first
keyed=[]
for n in ctl:
    for a in ('tx','ty','tz','rx','ry','rz'):
        if api.list_keys(n+'.'+a): keyed.append(n); break
print('keyed controls',len(keyed))
ok=api.retime_keys(keyed,0,48,40.0/48.0,0)
print('retime',ok)
print(api.set_frame_range(0,40))
print('range',api.frame_range())
n=keyed[0]
print([ (c,len(api.list_keys(NS+'CTL_Root_M.'+c))) for c in ('tx','ty','tz')], api.list_keys(NS+'CTL_Wrist_R.rx'))
