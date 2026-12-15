# V3: đưa nhịp thân dưới (root, chân, hông, cột sống, ngực) về nhịp ref: bước chân/ngả người f2-6, giữ f6-25, thu f25-31, về idle f31-36.
import time,json
NS='Hero_Rig_V3:'
CT=['CTL_Root_M','CTL_RootX_M','CTL_Spine1_M','CTL_Chest_M','CTL_IKAnkle_L','CTL_IKAnkle_R','CTL_PoleLeg_L','CTL_PoleLeg_R',
    'CTL_LegSwitch_L','CTL_LegSwitch_R','CTL_Hip_R','CTL_Hip_L','CTL_Knee_R','CTL_Knee_L','CTL_HipSwinger_M','CTL_IKMid_M','CTL_IKChest_M',
    'CTL_Ankle_R','CTL_Ankle_L','CTL_Toes_R','CTL_Toes_L','CTL_Main']
MAP=[(0,0),(2,10),(6,16),(25,22),(31,28),(36,34),(40,40)]
F0,F1=0,40
api.set_playback_speed(0.1)
def sf(f):
    for _ in range(80):
        api.set_frame(f)
        if api.current_frame()==f: return
        time.sleep(0.02)
    raise RuntimeError('frame keeps moving')
def rd(f,fn):
    for _ in range(80):
        api.set_frame(f)
        if api.current_frame()==f:
            v=fn()
            if api.current_frame()==f: return v
        time.sleep(0.02)
    raise RuntimeError('frame')
def old_t(f):
    for (a,b),(c,d) in zip(MAP,MAP[1:]):
        if a<=f<=c: return b+(d-b)*(f-a)/float(c-a)
    return f
try:
    paths=[]
    for c in CT:
        n=NS+c
        for a in ('tx','ty','tz','rx','ry','rz','fkIk'):
            try:
                if api.list_keys(n+'.'+a): paths.append(n+'.'+a)
            except Exception: pass
    S={p:{} for p in paths}
    for f in range(F0,F1+1):
        vals=rd(f,lambda:[api.get_attr(p) for p in paths])
        for p,v in zip(paths,vals): S[p][f]=v
    # only channels that vary
    var=[p for p in paths if max(S[p].values())-min(S[p].values())>1e-4]
    print('channels',len(paths),'varying',len(var))
    new={}
    for p in var:
        arr=[]
        for f in range(F0,F1+1):
            t=old_t(f); i=int(t); j=min(F1,i+1); w=t-i
            arr.append(S[p][i]*(1-w)+S[p][j]*w)
        new[p]=arr
    nodes=sorted(set(p.rsplit('.',1)[0] for p in var))
    api.select(nodes)
    for f in range(F0,F1+1):
        for _ in range(60):
            sf(f); api.set_key()
            if api.current_frame()==f: break
    t0=time.time()
    for rnd in range(8):
        bad=[]
        for f in range(F0,F1+1):
            ok=False
            for _ in range(40):
                sf(f); cur=[api.get_attr(p) for p in var]
                if api.current_frame()!=f: continue
                diff=[i for i,(p,c) in enumerate(zip(var,cur)) if abs(c-new[p][f-F0])>0.02]
                if not diff: ok=True; break
                for i in diff:
                    if api.current_frame()==f: api.set_attr(var[i],new[var[i]][f-F0])
            if not ok: bad.append(f)
        print('round',rnd,'bad',bad,round(time.time()-t0))
        if not bad or time.time()-t0>85: break
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
