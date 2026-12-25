"""Đo vải physics ĐÁNG TIN trên một file .fv (chạy ngoài Frolvy, 1 lệnh): mở file ở cổng riêng, dump mesh đã skin + xoay control vải ra /tmp, tắt cửa sổ, rồi đo bằng numpy:
  - xuyên THẬT: đỉnh vải nằm trong mesh thân (winding number, chịu được lưới hở) cm sâu hơn lúc f0, mọi frame (không chặn 8 cm, không dùng dấu pháp tuyến)
  - tương quan với phản ứng tự do (lò xo không va chạm, cùng luật mọi chuỗi): 1 = vải bám đúng chuyển động thân, thấp = va chạm / kẹp góc làm lệch
  - tốc độ xoay lớn nhất (độ/frame, Euler đã bỏ nhảy 360) và góc lớn nhất, nhóm ScarfA / ScarfB / Skirt; lệch f_cuối - f0 (cm) cho clip loop
    ~/.venvs/ai_anim/bin/python -I tools/cloth/cloth_eval.py <cổng 9921-9929> "<file .fv>" [--step 2]
Không sửa file. Skill clothphysics mục 10.
"""
import json, math, os, pickle, subprocess, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PY = os.path.expanduser('~/.venvs/ai_anim/bin/python')

def tris_core(data):
    core=set(data['core']); fs=data['face_sizes']; fc=data['face_corners']; tr=[]; k=0
    for sz in fs:
        idx=fc[k:k+sz]; k+=sz
        if all(i in core for i in idx):
            for j in range(1,sz-1): tr.append((idx[0],idx[j],idx[j+1]))
    return np.array(tr)
def ptri_dist(Q,A,B,C):
    """Q (m,3); A,B,C (n,3) -> (m,n) khoảng cách tới tam giác (Ericson)"""
    Q=Q[:,None,:]; A=A[None]; B=B[None]; C=C[None]
    ab=B-A; ac=C-A; ap=Q-A
    d1=(ab*ap).sum(-1); d2=(ac*ap).sum(-1)
    bp=Q-B; d3=(ab*bp).sum(-1); d4=(ac*bp).sum(-1)
    cp=Q-C; d5=(ab*cp).sum(-1); d6=(ac*cp).sum(-1)
    vc=d1*d4-d3*d2; vb=d5*d2-d1*d6; va=d3*d6-d5*d4
    # mặc định: trong mặt
    den=1.0/np.maximum(va+vb+vc,1e-12)
    v=vb*den; w=vc*den
    P=A+ab*v[...,None]+ac*w[...,None]
    def sel(cond,val):
        nonlocal P
        P=np.where(cond[...,None],val,P)
    # cạnh BC
    t=np.clip((d4-d3)/np.maximum((d4-d3)+(d5-d6),1e-12),0,1); sel((va<=0)&((d4-d3)>=0)&((d5-d6)>=0), B+(C-B)*t[...,None])
    # cạnh AC
    t=np.clip(d2/np.maximum(d2-d6,1e-12),0,1); sel((vb<=0)&(d2>=0)&(d6<=0), A+ac*t[...,None])
    # cạnh AB
    t=np.clip(d1/np.maximum(d1-d3,1e-12),0,1); sel((vc<=0)&(d1>=0)&(d3<=0), A+ab*t[...,None])
    sel((d6>=0)&(d5<=d6), np.broadcast_to(C,P.shape))
    sel((d3>=0)&(d4<=d3), np.broadcast_to(B,P.shape))
    sel((d1<=0)&(d2<=0), np.broadcast_to(A,P.shape))
    return np.sqrt(((Q-P)**2).sum(-1))
def winding(Q,A,B,C):
    a=A[None]-Q[:,None]; b=B[None]-Q[:,None]; c=C[None]-Q[:,None]
    la=np.linalg.norm(a,axis=-1); lb=np.linalg.norm(b,axis=-1); lc=np.linalg.norm(c,axis=-1)
    num=(a*np.cross(b,c)).sum(-1)
    den=la*lb*lc+(a*b).sum(-1)*lc+(a*c).sum(-1)*lb+(b*c).sum(-1)*la
    return (2*np.arctan2(num,den)).sum(1)/(4*math.pi)
def inside_depth(Q,P,tris):
    """Q (m,3) điểm; P (nv,3) đỉnh thân; trả (inside bool, depth cm)"""
    A=P[tris[:,0]];B=P[tris[:,1]];C=P[tris[:,2]]
    ins=np.zeros(len(Q),bool); dep=np.zeros(len(Q))
    for s in range(0,len(Q),48):
        q=Q[s:s+48]
        w=winding(q,A,B,C); ins[s:s+48]=w>0.5
        d=ptri_dist(q,A,B,C).min(1); dep[s:s+48]=np.where(w>0.5,d,0)
    return ins,dep
def evalreal(data,pos_of,chains=None,step=1,thr=1.0):
    """pos_of(t)-> dict (mesh,i)->xyz cho đỉnh vải. Trả {chuỗi: (cm lớn nhất tăng so với f0, frame, số đỉnh >thr ở frame xấu nhất)}"""
    tris=tris_core(data); frames=data['frames']; ck=data['cloth_keys']
    ids=[k for k,(cn,_) in ck.items() if (chains is None or cn in chains)]
    cn_of=[ck[k][0] for k in ids]
    P0=np.array(data['meshes'][data['body_name']][0])
    Q0=np.array([data['meshes'][m][0][i] for (m,i) in ids])
    ins0,dep0=inside_depth(Q0,P0,tris)
    out={}
    for t in range(0,len(frames),step):
        Pt=np.array(data['meshes'][data['body_name']][t]); pos=pos_of(t)
        Q=np.array([pos[k] for k in ids]); ins,dep=inside_depth(Q,Pt,tris)
        ex=np.where(ins,np.maximum(dep-np.where(ins0,dep0,0),0),0)
        for cn in set(cn_of):
            m=np.array([c==cn for c in cn_of]); e=ex[m]
            cur=out.get(cn,(0.0,0,0))
            if e.max()>cur[0]: out[cn]=(round(float(e.max()),1),frames[t],int((e>thr).sum()))
            elif cn not in out: out[cn]=(0.0,frames[t],0)
    return out


DUMP = r"""
import pickle, time, math
exec(open(%r).read(), globals())
load_sim()
ns = [r for r in api.list_references() if r in RIG_NS][0]
NS = ns + ':'; globals()['NS'] = NS
rng = api.frame_range(); f0, f1 = int(rng[0]), int(rng[1]); frames = list(range(f0, f1 + 1))
api.set_active_layer(0)
fin = {}
for m in ('char_main_t2_body', 'char_main_t2_scarf_1', 'char_main_t2_scarf_2', 'char_main_t2_hood'):
    if api.node_type(NS + m):
        fin[m] = []
        for f in frames:
            api.set_frame(f); fin[m].append(_flat(api.mesh_data(NS + m, posed=True)['positions']))
ctl_rot = {c.split(':')[-1]: [] for c in _cloth_ctls(api, ns)}
for f in frames:
    api.set_frame(f)
    for c in _cloth_ctls(api, ns): ctl_rot[c.split(':')[-1]].append(tuple(api.transform(c)[3:6]))
clear_keys_cloth(api, ns)      # chỉ trong bộ nhớ, KHÔNG lưu
loop, dif = is_loop(api, ns, f0, f1)
data = collect(api, CHAINS_HAMMER, frames)
add_weights(api, data, CHAINS_HAMMER)
collect_extra(api, data); fit_leg_caps(data); collect_upper(api, data)
data['final_meshes'] = fin; data['ctl_rot'] = ctl_rot; data['loop'] = loop; data['ns'] = ns
pickle.dump(data, open(%r, 'wb'), protocol=4)
print('dump ok', loop)
"""


def evaluate(pk, step=1):
    exec(open(os.path.join(HERE, 'frolvy_cloth_sim.py')).read(), globals())
    d = pickle.load(open(pk, 'rb')); fit_hands2(d); fit_leg_caps(d)
    d['body_name'] = 'char_main_t2_body'; loop = d['loop']; fm = d['final_meshes']; ck = d['cloth_keys']
    r = evalreal(d, lambda t: {(m, i): fm[m][t][i] for (m, i) in ck}, step=step)
    P = {cn: dict(p, settle=(0 if loop else 8)) for cn, p in PARAMS_LOOP.items()}
    stB = ('ScarfB', 'SkirtBack', 'SkirtSide_R', 'SkirtSide_L', 'SkirtFront')
    def sub(names):
        x = dict(d); x['chains'] = {k: v for k, v in d['chains'].items() if k in names}; x['cloth_keys'] = {k: v for k, v in ck.items() if v[0] in names}; return x
    free = free_response(sub(stB), P, loop); free.update(free_response(sub(('ScarfA',)), P, loop, amp={'ScarfA': 0.5}))
    cor = {}
    for cn, ch in d['chains'].items():
        a = []; b = []
        for t in range(len(d['frames'])):
            p = free[cn][t]; kin = ch['pos'][t]; Qs = [rot_arc(vnorm(vsub(kin[j+1], kin[j])), vnorm(vsub(p[j+1], p[j]))) for j in range(len(ch['ctl']))]
            for (m, i), (c2, k) in ck.items():
                if c2 != cn or i % 3: continue
                v0 = d['meshes'][m][t][i]; vf = blend_pos(d['cloth_w'][(m, i)], v0, Qs, p, kin)
                for q in range(3): a.append(fm[m][t][i][q]-v0[q]); b.append(vf[q]-v0[q])
        ma = sum(a)/len(a); mb = sum(b)/len(b); sa = math.sqrt(sum((x-ma)**2 for x in a)); sb = math.sqrt(sum((x-mb)**2 for x in b))
        cor[cn] = round(sum((x-ma)*(y-mb) for x, y in zip(a, b))/(sa*sb), 2) if sa > 1e-9 and sb > 1e-9 else None
    rate = {}; mx = {}
    for c, seq in d['ctl_rot'].items():
        g = 'ScarfA' if 'ScarfA' in c else 'ScarfB' if 'ScarfB' in c else 'Skirt'
        for i in range(3):
            v = [x[i] for x in seq]
            rate[g] = max(rate.get(g, 0), max(abs((v[t]-v[t-1]+180) % 360-180) for t in range(1, len(v))) if len(v) > 1 else 0)
            mx[g] = max(mx.get(g, 0), max(abs(x) for x in v))
    seam = max(math.dist(fm[m][-1][i], fm[m][0][i]) for (m, i) in ck) if loop else None
    return dict(loop=loop, frames=len(d['frames']), xuyen_that_cm_frame_dinh=r, tuong_quan_voi_phan_ung_tu_do=cor,
                do_moi_frame_max={k: round(v, 1) for k, v in rate.items()}, goc_max={k: round(v) for k, v in mx.items()}, lech_cuoi_dau_cm=None if seam is None else round(seam, 2))


def main(a):
    port, fv = a[0], os.path.abspath(a[1]); step = int(a[a.index('--step')+1]) if '--step' in a else 1
    if port == '9877' or not port.isdigit(): print('dùng cổng riêng 9921-9929'); return 2
    pk = '/tmp/cloth_eval_%s.pkl' % port; code = '/tmp/cloth_eval_%s.py' % port
    open(code, 'w').write(DUMP % (os.path.join(HERE, 'cloth_batch.py'), pk))
    launch = os.path.join(HERE, 'cloth_launch.sh')
    subprocess.call([launch, 'kill', port], stderr=subprocess.DEVNULL); time.sleep(2)
    r = subprocess.run([launch, port, fv], capture_output=True, text=True)
    if 'sẵn sàng' not in r.stdout: print(r.stdout, r.stderr); return 2
    open('/tmp/cloth_ping.py', 'w').write('print("PING")')
    for _ in range(60):
        if 'PING' in subprocess.run([PY, '-I', os.path.join(HERE, 'frolvy_port.py'), port, '/tmp/cloth_ping.py', '--timeout', '30'], capture_output=True, text=True).stdout: break
        time.sleep(3)
    o = subprocess.run([PY, '-I', os.path.join(HERE, 'frolvy_port.py'), port, code, '--timeout', '900'], capture_output=True, text=True).stdout
    subprocess.call([launch, 'kill', port], stderr=subprocess.DEVNULL)
    if 'dump ok' not in o: print(o[-600:]); return 1
    res = evaluate(pk, step)
    for k, v in res.items(): print(k, json.dumps(v, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
