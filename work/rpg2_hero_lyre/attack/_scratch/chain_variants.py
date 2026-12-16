import json, math
exec(open('clone_ma_sw.py').read().split('# ---------- FK ----------')[0])
# Droot
q=Q['Root_M']; L0r=refL('Root_M',0)
Droot={f: mm(T(L0r), refL('Root_M',f)) for f in range(0,41)}
chain=['Root_M','Spine1_M','Chest_M','Neck_M','Head_M','HeadEnd_M']
par_={'Spine1_M':'Root_M','Chest_M':'Spine1_M','Neck_M':'Chest_M','Head_M':'Neck_M'}
POS0=json.load(open('ref_sw/v3_joints_s2.json'))['0']
def pos0(j): return POS0[j]
def ang(a,b):
    a,b=unit(a),unit(b); return math.degrees(math.acos(max(-1,min(1,dot(a,b)))))
def run(mode):   # mode[j] in 'w' or 'l'
    res={}
    for f in (6,16,25,31):
        W={'Root_M': mm(Rm(JW['Root_M']),Droot[f])}
        P={'Root_M': Pm(JW['Root_M'])}
        for j in chain[1:5]:
            p=par_[j]; Wv0=Rm(JW[j]); Wr0=refW(j,0)[0]
            if mode[j]=='w':
                Dw=mm(refW(j,f)[0],T(Wr0)); W[j]=mm(Dw,Wv0)
            else:
                D=mm(T(refL(j,0)),refL(j,f)); L0=mm(T(Rm(JW[p])),Wv0)   # L_v3(t)=L0*D  (khớp cha idle -> local idle)
                W[j]=mm(W[p],mm(L0,D))
        # vị trí
        for j in chain[1:]:
            p=chain[chain.index(j)-1]; off=mv(T(Rm(JW[p])),sub(pos0(j),pos0(p))); P[j]=add(P[p],mv(W[p],off))
        out=[]
        for a,b in zip(chain,chain[1:]):
            r0=sub(refW(b,0)[1],refW(a,0)[1]); rt=sub(refW(b,f)[1],refW(a,f)[1])
            v0=sub(pos0(b),pos0(a)); vt=sub(P[b],P[a])
            out.append('%s %d/%d'%(a[:5],round(ang(r0,rt)),round(ang(v0,vt))))
        res[f]=' | '.join(out)
    return res
for name,mode in (('all world',{j:'w' for j in chain[1:5]}),('spine1 local',{'Spine1_M':'l','Chest_M':'w','Neck_M':'w','Head_M':'w'}),('spine1+chest local',{'Spine1_M':'l','Chest_M':'l','Neck_M':'w','Head_M':'w'}),('all local',{j:'l' for j in chain[1:5]})):
    print(name)
    for f,s in run(mode).items(): print(' ',f,s)
