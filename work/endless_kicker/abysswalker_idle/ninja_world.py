import sys, numpy as np
sys.path.insert(0,'tools'); import fbxanim
f=sys.argv[1]; fr=float(sys.argv[2]) if len(sys.argv)>2 else 0
models,par=fbxanim.load(f)
by={m['name']:(i,m) for i,m in models.items()}
ts=fbxanim.key_times(models); print('keys',ts[:5],ts[-3:])
def W(i,sec):
    M=fbxanim.local(models[i],sec)
    return (W(par[i],sec)@M) if i in par and par[i] in models else M
sec=(ts[0] if fr<0 else fr)/30
out={}
for n,(i,m) in by.items():
    if m['type']=='LimbNode':
        out[n]=W(i,sec)
for n in ['Root_M','Spine1_M','Chest_M','Neck_M','Head_M','HeadEnd_M','Scapula_R','Shoulder_R','Elbow_R','Wrist_R','Scapula_L','Shoulder_L','Elbow_L','Wrist_L','Hip_R','Knee_R','Ankle_R','Toes_R','Hip_L','Knee_L','Ankle_L','Toes_L']:
    if n in out: print(n,np.round(out[n][:3,3],1))
print(sorted(out)[:80])
