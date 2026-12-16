import re, json, math
txt=open('/tmp/hero_lyre_attack_v4.fbx').read()
TICK=46186158000
ORD=["XYZ","XZY","YZX","YXZ","ZXY","ZYX"]
def mm(a,b): return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def tr(a): return [[a[j][i] for j in range(3)] for i in range(3)]
def eul(r,order=0):
    rx,ry,rz=[math.radians(x) for x in r]
    cx,sx,cy,sy,cz,sz=math.cos(rx),math.sin(rx),math.cos(ry),math.sin(ry),math.cos(rz),math.sin(rz)
    M={"X":[[1,0,0],[0,cx,-sx],[0,sx,cx]],"Y":[[cy,0,sy],[0,1,0],[-sy,0,cy]],"Z":[[cz,-sz,0],[sz,cz,0],[0,0,1]]}
    o=ORD[int(order)]; return mm(M[o[2]],mm(M[o[1]],M[o[0]]))
def interp(t,v,x):
    if x<=t[0]: return v[0]
    if x>=t[-1]: return v[-1]
    import bisect
    i=bisect.bisect_right(t,x)-1; return v[i]+(v[i+1]-v[i])*(x-t[i])/(t[i+1]-t[i])
models={}
for m in re.finditer(r'\n\tModel: (-?\d+), "Model::([^"]*)", "(\w+)" \{(.*?)\n\t\}', txt, re.S):
    mid,name,body=int(m.group(1)),m.group(2),m.group(4)
    props={}
    for p in re.finditer(r'P: "([^"]+)", "[^"]*", "[^"]*", "[^"]*",([^\n]*)', body):
        try: props[p.group(1)]=[float(x) for x in p.group(2).split(',') if x.strip()]
        except: pass
    models.setdefault(name,[]).append(dict(id=mid,name=name,props=props))
idname={m['id']:m for l in models.values() for m in l}
cn=set(int(m.group(1)) for m in re.finditer(r'\n\tAnimationCurveNode: (-?\d+), "AnimCurveNode::[^"]*", ""', txt))
cv={}
for m in re.finditer(r'\n\tAnimationCurve: (-?\d+), "AnimCurve::", "" \{(.*?)\n\t\}', txt, re.S):
    b=m.group(2)
    kt=re.search(r'KeyTime: \*\d+ \{\s*a: ([^}]*)\}',b).group(1); kv=re.search(r'KeyValueFloat: \*\d+ \{\s*a: ([^}]*)\}',b).group(1)
    cv[int(m.group(1))]=([float(x)/TICK for x in kt.split(',')],[float(x) for x in kv.split(',')])
par={}; node_prop={}; curve_of={}
for c in re.finditer(r'\n\tC: "(OO|OP)",(-?\d+),(-?\d+)(?:, ?"([^"]*)")?', txt):
    t,a,b,p=c.group(1),int(c.group(2)),int(c.group(3)),c.group(4)
    if t=='OO' and a in idname and b in idname: par[a]=b
    if t=='OP' and a in cn and b in idname: node_prop[a]=(b,p)
    if t=='OP' and a in cv and b in cn: curve_of.setdefault(b,{})[p]=a
for nid,(mid,prop) in node_prop.items():
    ch=curve_of.get(nid,{})
    if all(k in ch for k in ('d|X','d|Y','d|Z')): idname[mid].setdefault('anim',{})[prop]=[cv[ch[k]] for k in ('d|X','d|Y','d|Z')]
def val(m,prop,sec,d):
    v=list(m['props'].get(prop,d))[:3]
    a=m.get('anim',{}).get(prop)
    if a:
        for i in range(3): v[i]=interp(a[i][0],a[i][1],sec)
    return v
def local(m,sec):
    T=val(m,'Lcl Translation',sec,[0,0,0]);R=val(m,'Lcl Rotation',sec,[0,0,0]);S=val(m,'Lcl Scaling',sec,[1,1,1])
    pre=eul(m['props'].get('PreRotation',[0,0,0])[:3]);post=eul(m['props'].get('PostRotation',[0,0,0])[:3])
    Rm=mm(pre,mm(eul(R,m['props'].get('RotationOrder',[0])[0]),tr(post)))
    Rm=[[Rm[i][j]*S[j] for j in range(3)] for i in range(3)]
    return Rm,T
def world(m,sec):
    R,T=local(m,sec)
    if m['id'] in par:
        Rp,Tp=world(idname[par[m['id']]],sec)
        return mm(Rp,R),[sum(Rp[i][k]*T[k] for k in range(3))+Tp[i] for i in range(3)]
    return R,T
ref={str(f):d for f,d in json.load(open('../ref_sw/anat_world42.json')).items() if int(f) in (0,3,6,10,14,15,16,18,21,24,30,36,40,42)}
worst={}
for f,nodes in ref.items():
    for n,w in nodes.items():
        if n not in models: continue
        Rw=[[w[c*4+r] for c in range(3)] for r in range(3)]; tw=w[12:15]
        R,T=world(models[n][-1],int(f)/30.0)
        dp=math.dist(tw,T)
        # bỏ scale khi so xoay
        def un(M):
            cols=[[M[i][j] for i in range(3)] for j in range(3)]
            cols=[[x/ (math.sqrt(sum(y*y for y in c)) or 1) for x in c] for c in cols]
            return [[cols[j][i] for j in range(3)] for i in range(3)]
        Q=mm(un(Rw),tr(un(R))); ang=math.degrees(math.acos(max(-1,min(1,(Q[0][0]+Q[1][1]+Q[2][2]-1)/2))))
        o=worst.get(n,(0,0)); worst[n]=(max(o[0],dp),max(o[1],ang))
print({n:(round(a,3),round(b,3)) for n,(a,b) in worst.items()})
print('R_hand_sp anim props:', list(models['R_hand_sp'][-1].get('anim',{}).keys()))
