import json, math
C=json.load(open('ma_curves.json'))
def pchip(ks,x):
    xs=[k[0] for k in ks]; ys=[k[1] for k in ks]; n=len(xs)
    if n==1: return ys[0]
    if x<=xs[0]: return ys[0]
    if x>=xs[-1]: return ys[-1]
    h=[xs[i+1]-xs[i] for i in range(n-1)]; d=[(ys[i+1]-ys[i])/h[i] for i in range(n-1)]
    m=[0]*n
    if n==2: m=[d[0],d[0]]
    else:
        for i in range(1,n-1):
            if d[i-1]*d[i]<=0: m[i]=0
            else:
                w1=2*h[i]+h[i-1]; w2=h[i]+2*h[i-1]; m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
        m[0]=d[0]; m[-1]=d[-1]
    i=max(j for j in range(n-1) if xs[j]<=x)
    t=(x-xs[i])/h[i]
    h00=2*t**3-3*t**2+1; h10=t**3-2*t**2+t; h01=-2*t**3+3*t**2; h11=t**3-t**2
    return h00*ys[i]+h10*h[i]*m[i]+h01*ys[i+1]+h11*h[i]*m[i+1]
R={}
for name,(t,ks) in C.items():
    if not ks: continue
    ks=sorted(ks)
    R[name]=[pchip(ks,n) for n in range(59)]
json.dump(R,open('ma_sampled.json','w'))
rows=[]
for name,v in R.items():
    if name.endswith(('_scaleX','_scaleY','_scaleZ','_visibility')): continue
    amp=max(v)-min(v)
    if amp>0.5: rows.append((amp,name,round(v[0],1)))
rows.sort(reverse=True)
for a,n,v0 in rows: print(round(a,1),n,'idle',v0)
