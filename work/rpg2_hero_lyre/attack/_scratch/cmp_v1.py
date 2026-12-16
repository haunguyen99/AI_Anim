import json, math, sys
sys.argv=['x']
src=open('fix_arms.py').read().split("res = {}\nfor side in 'LR':")[0].split("LAMBDA")[0]
exec(src)
V=json.load(open('ref_sw/v3_joints_s2.json'))
def fmt(v): return [round(x) for x in v]
print('So với v1 (K=1,R_H=0.8 ref nguyên bản): vị trí cổ tay TRÁI so với hông, và tốc độ; hiện tại | v1')
prevA=prevC=None
for f in range(0,41):
    WA,PA=fk(A,f,'L'); rA=root_pos(A,f)
    c=V[str(f)]; rC=c['Root_M']
    wa=sub(PA['Wrist_L'],rA); wc=sub(c['Wrist_L'],rC)
    sa=norm(sub(wa,prevA)) if prevA else 0; sc_=norm(sub(wc,prevC)) if prevC else 0; prevA,prevC=wa,wc
    # góc khuỷu
    ea=math.degrees(math.acos(max(-1,min(1,dot(unit(sub(PA['Shoulder_L'],PA['Elbow_L'])),unit(sub(PA['Wrist_L'],PA['Elbow_L'])))))))
    ec=math.degrees(math.acos(max(-1,min(1,dot(unit(sub(c['Shoulder_L'],c['Elbow_L'])),unit(sub(c['Wrist_L'],c['Elbow_L'])))))))
    if f%2==0 or 12<=f<=17: print(f,'hiện',fmt(wc),'v1',fmt(wa),'| tốc độ',round(sc_),round(sa),'| khuỷu',round(ec),round(ea))
