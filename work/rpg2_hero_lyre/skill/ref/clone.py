
import json, math, itertools
NS='Hero_Rig_V3:'
D=json.load(open('/tmp/src_vals.json')); CH=D['chans']; V0=D['V']['0']
IDLE={c:v for c,v in zip(CH,V0)}
REF=json.load(open('/tmp/ma_sampled.json'))
def mm(A,B): return [[sum(A[i][k]*B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def T(A): return [[A[j][i] for j in range(3)] for i in range(3)]
def Rx(a):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); return [[1,0,0],[0,c,-s],[0,s,c]]
def Ry(a):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); return [[c,0,s],[0,1,0],[-s,0,c]]
def Rz(a):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); return [[c,-s,0],[s,c,0],[0,0,1]]
def euler(rx,ry,rz): return mm(Rz(rz),mm(Ry(ry),Rx(rx)))
def unE(M,prev=None):
    sy=-M[2][0]; sy=max(-1,min(1,sy)); ry=math.degrees(math.asin(sy))
    if abs(sy)<0.99999:
        rx=math.degrees(math.atan2(M[2][1],M[2][2])); rz=math.degrees(math.atan2(M[1][0],M[0][0]))
    else:
        rx=math.degrees(math.atan2(-M[1][2],M[1][1])); rz=0.0
    out=[rx,ry,rz]
    if prev is not None:
        for i in range(3):
            out[i]+=360*round((prev[i]-out[i])/360.0)
    return out
def refrot(c,n):
    return euler(REF['%s_rotateX'%c][n],REF['%s_rotateY'%c][n],REF['%s_rotateZ'%c][n])
def oursrot(ctl,vals): return euler(vals[NS+ctl+'.rx'],vals[NS+ctl+'.ry'],vals[NS+ctl+'.rz'])
def Qroll(deg): return Rx(deg)
def Qbody(phi):
    # ref X -> ours Y(up); then roll about ours Y by phi
    P=[[0,1,0],[1,0,0],[0,0,-1]]   # maps ex->ey, ey->ex, ez->-ez  (det +1)
    return mm(Ry(phi),P)
RJ=['Scapula','Shoulder','Elbow','Wrist']
def targets(n,cfg,prev=None):
    """cfg: {'body':phi,'R':{joint:deg},'L':{joint:deg}} -> dict full chan name -> value (rotations only for FK, + root/legs)"""
    out={}
    def rotjoint(ctl,refc,Q):
        Mr0=refrot(refc,0); Mrn=refrot(refc,n)
        dP=mm(Mrn,T(Mr0))
        Mo0=oursrot(ctl,IDLE)
        dO=mm(Q,mm(dP,T(Q)))
        Mo=mm(dO,Mo0)
        pv=None if prev is None else [prev[NS+ctl+'.'+a] for a in ('rx','ry','rz')]
        e=unE(Mo,pv)
        for a,v in zip(('rx','ry','rz'),e): out[NS+ctl+'.'+a]=v
    Qb=Qbody(cfg.get('body',0))
    for ctl,refc in (('CTL_Spine1_M','FKSpine1_M'),('CTL_Chest_M','FKChest_M'),('CTL_Neck_M','FKNeck_M'),('CTL_Head_M','FKHead_M')):
        rotjoint(ctl,refc,Qb)
    # root: direct
    for a,ra in (('rx','rotateX'),('ry','rotateY'),('rz','rotateZ')):
        out[NS+'CTL_RootX_M.'+a]=IDLE[NS+'CTL_RootX_M.'+a]+REF['RootX_M_'+ra][n]-REF['RootX_M_'+ra][0]
    for a,ra in (('tx','translateX'),('ty','translateY'),('tz','translateZ')):
        out[NS+'CTL_RootX_M.'+a]=IDLE[NS+'CTL_RootX_M.'+a]+(REF['RootX_M_'+ra][n]-REF['RootX_M_'+ra][0])*cfg.get('tscale',1.0)
    for side in 'RL':
        for j in RJ:
            deg=cfg.get(side,{}).get(j,0)
            rotjoint('CTL_%s_%s'%(j,side),'FK%s_%s'%(j,side),Qroll(deg))
    return out
def apply_frame(n,cfg,names=None,prev=None):
    api.set_frame(n)
    t=targets(n,cfg,prev)
    for c in CH:
        if c.endswith('.autoSnap'): continue
        v=t.get(c,IDLE[c])
        api.move_key(c,n,n,v)
    api.set_frame(n)
    return t
