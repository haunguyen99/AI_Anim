import json, math
exec(open('clone_ma_sw.py').read().split('# ---------- FK ----------')[0])
d=json.load(open('ref_sw/targets_arms.json'))
def ang(A,B):
    D=mm(T(A),B); return math.degrees(math.acos(max(-1,min(1,(D[0][0]+D[1][1]+D[2][2]-1)/2))))
for k in ('CTL_Shoulder_L','CTL_Elbow_L','CTL_Wrist_L','CTL_Shoulder_R','CTL_Elbow_R','CTL_Wrist_R'):
    v=d[k]; js=[(round(ang(Eul(v[str(f)]),Eul(v[str(f+1)]))),f) for f in range(40)]
    print(k,'max real rotation/frame',max(js), [j for j in js if j[0]>40])
