import math, time, builtins
exec(open('/media/tungtq/New Volume/Claude2Danim/AI_Anim/tools/frolvy_cloth_sim.py').read(), globals())
FLOOR=0.5
NEAR=14.0
COLK={'ScarfB':('torso','pelvis','legs'),'ScarfA':('torso','pelvis','legs'),'SkirtBack':('legs','pelvis','torso'),
      'SkirtSide_R':('legs','pelvis','torso'),'SkirtSide_L':('legs','pelvis','torso'),'SkirtFront':('legs','pelvis','torso')}
def prep(data):
    data['_tv']={key:_tris(data,key) for key in data['core_sets']}
    if 'legprof' not in data: fit_leg_caps(data)
    f0={k:make_field(data,k,0) for k in ('legs','pelvis','torso')}
    allow={}
    for (mesh,i),(cn,k) in data['cloth_keys'].items():
        q=pick(f0,COLK[cn]).query(data['meshes'][mesh][0][i]); allow[(mesh,i)]=max(0.0,-q[0]) if q else 0.0
    data['allow']=allow
    # đỉnh mẫu mỗi chuỗi
    samp={}
    for (mesh,i),(cn,k) in data['cloth_keys'].items(): samp.setdefault(cn,[]).append((mesh,i))
    for cn in samp:
        p0=data['chains'][cn]['pos'][0][0]
        lst=[(m,i) for (m,i) in samp[cn] if vlen(vsub(data['meshes'][m][0][i],p0))>NEAR]
        step=max(1,len(lst)//28); samp[cn]=lst[::step]
    data['samp']=samp
def angd(a,b): return math.acos(max(-1.0,min(1.0,vdot(a,b))))
def chain_cost(data,cn,t,p,flds,dsim,dprev,margin,wdev,wcont,detail=False):
    d=data['chains'][cn]; kin=d['pos'][t]; n=len(d['ctl'])
    Qs=[rot_arc(vnorm(vsub(kin[j+1],kin[j])),vnorm(vsub(p[j+1],p[j]))) for j in range(n)]
    fld=pick(flds,COLK[cn]); pen2=0.0; mx=0.0
    for (mesh,i) in data['samp'][cn]:
        vq=blend_pos(data['cloth_w'][(mesh,i)],data['meshes'][mesh][t][i],Qs,p,kin)
        q=fld.query(vq); e=0.0
        if q is not None and -q[0]<25: e=max(0.0,-q[0]-data['allow'][(mesh,i)]-margin)
        ef=max(0.0,FLOOR-vq[1]); e=max(e,ef)
        pen2+=e*e; mx=max(mx,e)
    dev=0.0
    for k in range(n):
        dk=vnorm(vsub(p[k+1],p[k]))
        dev+=angd(dk,dsim[k])**2*wdev
        if dprev is not None: dev+=angd(dk,dprev[k])**2*wcont
    c=pen2*1.0+dev
    return (c,mx) if detail else c
def rotate_from(p,k,R):
    q=list(p)
    for j in range(k+1,len(p)): q[j]=vadd(p[k],mv(R,vsub(p[j],p[k])))
    return q
def fib(n):
    out=[]; ga=math.pi*(3-math.sqrt(5))
    for i in range(n):
        y=1-2*(i+0.5)/n; r=math.sqrt(max(0,1-y*y)); th=ga*i
        out.append((math.cos(th)*r,y,math.sin(th)*r))
    return out
DIRS=fib(72)
def set_seg_dir(p,k,newdir):
    old=vnorm(vsub(p[k+1],p[k])); R=rot_arc(old,newdir)
    return rotate_from(p,k,R)
AXES=[(1,0,0),(0,1,0),(0,0,1),(0.707,0.707,0),(0.707,-0.707,0),(0,0.707,0.707),(0,0.707,-0.707),(0.707,0,0.707),(0.707,0,-0.707)]
def resolve(data,res,margin=0.3,wdev=60.0,wcont=120.0,iters=10,only=None,log=print):
    T=len(data['frames']); out={}
    for cn,d in data['chains'].items():
        if only and cn not in only: continue
        n=len(d['ctl']); t0=time.time(); seq=[]; dprev=None; worst=0
        for t in range(T):
            p=list(res[cn][t])
            dsim=[vnorm(vsub(p[k+1],p[k])) for k in range(n)]
            flds={k:make_field(data,k,t) for k in ('legs','pelvis','torso')}
            c,mx=chain_cost(data,cn,t,p,flds,dsim,dprev,margin,wdev,wcont,True)
            if mx>1.0:
                for k in range(n):
                    bestg=(chain_cost(data,cn,t,p,flds,dsim,dprev,margin,wdev,wcont),p)
                    cands=list(DIRS)+([dprev[k]] if dprev is not None else [])+[dsim[k]]
                    for dd in cands:
                        q=set_seg_dir(p,k,dd)
                        cc=chain_cost(data,cn,t,q,flds,dsim,dprev,margin,wdev,wcont)
                        if cc<bestg[0]-1e-9: bestg=(cc,q)
                    p=bestg[1]
                c,mx=chain_cost(data,cn,t,p,flds,dsim,dprev,margin,wdev,wcont,True)
            for it in range(iters):
                if mx<=0.01 and c<1e-6: break
                best=(c,None)
                for k in range(n):
                    for ax in AXES:
                        ax_=vnorm(ax)
                        for ang in (3,6,12,24,-3,-6,-12,-24):
                            q=rotate_from(p,k,rot_axis(ax_,math.radians(ang)))
                            cc=chain_cost(data,cn,t,q,flds,dsim,dprev,margin,wdev,wcont)
                            if cc<best[0]-1e-9: best=(cc,q)
                if best[1] is None: break
                p=best[1]; c,mx=chain_cost(data,cn,t,p,flds,dsim,dprev,margin,wdev,wcont,True)
            seq.append(p); dprev=[vnorm(vsub(p[k+1],p[k])) for k in range(n)]; worst=max(worst,mx)
        out[cn]=seq; log('%s resolve xong %.0fs, xuyên còn lớn nhất %.1f cm'%(cn,time.time()-t0,worst))
    return out
