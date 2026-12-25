"""Phân tích dữ liệu vải thu bởi tools/cloth/research/cloth_ref_run.py (work/rpg2_hero/cloth_ref/*.json): biên độ, độ/frame, đảo chiều/giây, lệch đầu vải trong khung ngực, trễ so với thân, mật độ key.
   python3 tools/cloth/research/cloth_ref_analyze.py [__sim]   (không cần numpy). a=biên độ độ, s=độ/frame lớn nhất, r=đảo chiều/giây, e=đầu vải lệch cm trong khung ngực, l=trễ frame, k=key/frame"""
import json,glob,math,sys,statistics as st
D='/media/tungtq/New Volume/Claude2Danim/AI_Anim/work/rpg2_hero/cloth_ref/'
CH={'ScarfA':['CTL_ScarfA%d_R'%i for i in range(1,5)],'ScarfB':['CTL_ScarfB%d_R'%i for i in range(1,4)],
    'SkirtBack':['CTL_SkirtBack1_M','CTL_SkirtBack2_M'],'SideR':['CTL_SkirtSide1_R','CTL_SkirtSide2_R'],'SideL':['CTL_SkirtSide1_L','CTL_SkirtSide2_L'],'Front':['CTL_SkirtFront1_M','CTL_SkirtFront2_M']}
TIP={'ScarfA':'DEF_ScarfAEnd_R','ScarfB':'DEF_ScarfBEnd_R','SkirtBack':'DEF_SkirtBackEnd_M','SideR':'DEF_SkirtSideEnd_R','SideL':'DEF_SkirtSideEnd_L','Front':'DEF_SkirtFrontEnd_M'}
def sub(a,b): return [x-y for x,y in zip(a,b)]
def norm(a): return math.sqrt(sum(x*x for x in a))
def local(M,p):  # Chest^T (p - origin)
    o=M[12:15]; d=sub(p,o)
    return [M[0]*d[0]+M[1]*d[1]+M[2]*d[2], M[4]*d[0]+M[5]*d[1]+M[6]*d[2], M[8]*d[0]+M[9]*d[1]+M[10]*d[2]]
def diffs(s): return [sub(s[i],s[i-1]) for i in range(1,len(s))]
def xcorr_lag(a,b,maxlag=8):
    n=len(a); ma=sum(a)/n; mb=sum(b)/n; best=(-9,0)
    for L in range(0,maxlag+1):
        c=sum((a[(t-L)%n]-ma)*(b[t]-mb) for t in range(n))
        d=math.sqrt(sum((x-ma)**2 for x in a)*sum((x-mb)**2 for x in b)) or 1
        if c/d>best[0]: best=(c/d,L)
    return best
def analyse(f):
    d=json.load(open(f)); n=len(d['ctl']['CTL_ScarfA1_R']); fps=d.get('fps',30) or 30
    out={}
    chest=d['mats']['DEF_Chest_M']; root=d['mats']['DEF_Root_M']
    if any(m is None for m in chest): return None
    drive=[norm(sub(root[t][12:15],root[t-1][12:15])) for t in range(1,n)]
    drive_acc=[abs(drive[i]-drive[i-1]) for i in range(1,len(drive))]
    for cn,ctls in CH.items():
        amps=[];steps=[];rev=[]
        for c in ctls:
            s=d['ctl'][c]
            for k in (3,4,5):
                v=[x[k] for x in s]; amps.append(max(v)-min(v))
                dv=[v[i]-v[i-1] for i in range(1,n)]; steps.append(max(abs(x) for x in dv) if dv else 0)
                r=0
                for i in range(1,len(dv)):
                    if dv[i]*dv[i-1]<0 and abs(dv[i]-dv[i-1])>0.3: r+=1
                rev.append(r*fps/n)
        tp=d['tips'][TIP[cn]]
        if any(x is None for x in tp): continue
        loc=[local(chest[t],tp[t]) for t in range(n)]
        mean=[sum(x[i] for x in loc)/n for i in range(3)]
        exc=max(norm(sub(x,mean)) for x in loc)
        sp=[norm(sub(loc[t],loc[t-1])) for t in range(1,n)]
        acc=[norm(sub(sub(loc[t],loc[t-1]),sub(loc[t-1],loc[t-2]))) for t in range(2,n)]
        loop=norm(sub(tp[-1],tp[0]))
        cc,lag=xcorr_lag(drive_acc,acc,6) if len(acc)>6 and len(drive_acc)==len(acc) else (0,0)
        out[cn]=dict(amp=max(amps),ampavg=sum(amps)/len(amps),step=max(steps),rev=sum(rev)/len(rev),exc=exc,spd=max(sp),acc=max(acc),lag=lag,cc=cc,loop=loop,
                     keys=sum(len(d['keys'].get(c,[])) for c in ctls)/len(ctls)/n)
    return n,fps,out
if __name__=='__main__':
    suf=sys.argv[1] if len(sys.argv)>1 else ''
    for f in sorted(glob.glob(D+'*%s.json'%suf)):
        if suf=='' and f.endswith('__sim.json'): continue
        r=analyse(f)
        if not r: continue
        n,fps,o=r; nm=f.split('/')[-1][:-5]
        print('%-44s n=%3d '%(nm[:44],n)+' | '.join('%s a%3.0f s%3.0f r%3.1f e%4.1f l%d k%.1f'%(k[:5],v['amp'],v['step'],v['rev'],v['exc'],v['lag'],v['keys']) for k,v in o.items()))
