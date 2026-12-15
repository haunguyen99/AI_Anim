
import json, math, time
NS='Hero_Rig_V3:'
def P(n): return api.world_matrix(NS+n)[12:15]
def _solve(A,b):
    n=len(b); M=[A[i][:]+[b[i]] for i in range(n)]
    for i in range(n):
        p=max(range(i,n),key=lambda r:abs(M[r][i])); M[i],M[p]=M[p],M[i]
        d=M[i][i] or 1e-12
        for j in range(i,n+1): M[i][j]/=d
        for r in range(n):
            if r!=i:
                f=M[r][i]
                for j in range(i,n+1): M[r][j]-=f*M[i][j]
    return [M[i][n] for i in range(n)]
def solve_side(side,wpos,epos,wtarget,start,w_e=0.5,w_w=0.2,reg=0.04,iters=6):
    LC=[NS+'CTL_%s_%s'%(j,side) for j in ('Shoulder','Elbow','Wrist')]
    AT=[c+'.'+a for c in LC for a in ('rx','ry','rz')]
    cache={}
    def put(x):
        for n,v in zip(AT,x):
            if cache.get(n)!=v: api.set_attr(n,v); cache[n]=v
    x0=start[:]
    def resid(x):
        put(x); w=P('Wrist_'+side); e=P('Elbow_'+side)
        r=[w[i]-wpos[i] for i in range(3)]+[w_e*(e[i]-epos[i]) for i in range(3)]
        r+=[w_w*(x[6+i]-wtarget[i]) for i in range(3)]
        r+=[reg*(x[i]-x0[i]) for i in range(6)]
        return r
    x=x0[:]; r=resid(x); cost=sum(v*v for v in r); lam=1.0; n=9
    for _ in range(iters):
        J=[]
        for k in range(n):
            xp=x[:]; xp[k]+=0.7; rp=resid(xp); J.append([(rp[i]-r[i])/0.7 for i in range(len(r))])
        JTJ=[[sum(J[a][i]*J[b][i] for i in range(len(r))) for b in range(n)] for a in range(n)]
        JTr=[sum(J[a][i]*r[i] for i in range(len(r))) for a in range(n)]
        ok=False
        for _t in range(4):
            A=[[JTJ[a][b]+(lam if a==b else 0) for b in range(n)] for a in range(n)]
            dx=_solve(A,[-v for v in JTr]); xn=[x[i]+dx[i] for i in range(n)]
            rn=resid(xn); cn=sum(v*v for v in rn)
            if cn<cost: x,r,cost,lam,ok=xn,rn,cn,lam*0.3,True; break
            lam*=4
        if not ok or cost<0.2: break
    put(x)
    return x,AT
def elbow_target(side,S,W,pole,a=26.0):
    u=[W[i]-S[i] for i in range(3)]; L=math.sqrt(sum(x*x for x in u)); u=[x/L for x in u]
    d=sum(pole[i]*u[i] for i in range(3)); nperp=[pole[i]-d*u[i] for i in range(3)]; nl=math.sqrt(sum(x*x for x in nperp)) or 1
    nperp=[x/nl for x in nperp]; h=math.sqrt(max(a*a-(L/2)**2,0.0))
    return [ (S[i]+W[i])/2+nperp[i]*h for i in range(3)]
