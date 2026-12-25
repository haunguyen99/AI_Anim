"""Chạy TRONG Frolvy (qua frolvy_port, cổng 9921-9923): thu chuyển động NỀN của chuỗi vải (control vải = 0) của file đang mở,
ghi JSON nhẹ ra /tmp/cfit/<tag>.json. Không save file. Dùng bởi tools/cloth/research/cloth_fit.py."""
import json, os
exec(open('/media/tungtq/New Volume/Claude2Danim/AI_Anim/tools/frolvy_cloth_sim.py').read(), globals())
RIG = '/home/tungtq/Projects/tvc_source/3D ANIM/RPG2/Hero/Hero_Base/Hero_Rig_V2.fv'
RIG_NS = ('Hero_Rig_V2', 'Hero_Rig_Lyre', 'Hero_Rig_V3_Anim', 'Hero_Rig_V3')

def r5(m): return [[round(x, 5) for x in row] for row in m]

def lite(api, tag, a, b, out):
    global NS
    ns = None
    for r in list(api.list_references()):
        if r in RIG_NS:
            api.replace_reference(r, RIG); ns = r
    assert ns, 'no rig'
    NS = ns + ':'
    api.set_active_layer(0)
    for j in api.jiggles(): api.set_jiggle(j, enabled=False)
    ctls = [n for n in api.ls() if n.startswith(NS) and n.split(':')[-1].startswith(('CTL_Scarf', 'CTL_Skirt')) and not n.endswith(('_grp', '_follow')) and api.node_type(n) == 'Curve']
    nl = max(1, len(api.layers())); ndel = 0
    for li in range(nl):
        api.set_active_layer(li)
        for c in ctls:
            for ch in ('tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz'):
                try: fr = api.list_keys(c + '.' + ch)
                except Exception: continue
                for f in fr:
                    if api.delete_key(c + '.' + ch, int(round(f))): ndel += 1
    api.set_active_layer(0)
    for c in ctls: api.set_transform(c, [0, 0, 0], [0, 0, 0], [1, 1, 1])
    res = dict(tag=tag, ns=ns, frames=list(range(a, b + 1)), chains={})
    for cn, c in CHAINS_HAMMER.items():
        res['chains'][cn] = dict(ctl=c['ctl'], end=c['end'], pos=[], W=[], Wg=[])
    for f in range(a, b + 1):
        api.set_frame(f)
        for cn, c in CHAINS_HAMMER.items():
            pos = []; W = []; Wg = []
            for n in c['ctl']:
                w, p = W_of(api, n); W.append(r5(w)); pos.append([round(x, 4) for x in p])
                Wg.append(r5(W_of(api, n + '_grp')[0]))
            pos.append([round(x, 4) for x in W_of(api, c['end'])[1]])
            d = res['chains'][cn]; d['pos'].append(pos); d['W'].append(W); d['Wg'].append(Wg)
    open(out, 'w').write(json.dumps(res))
    return dict(tag=tag, deleted=ndel, frames=len(res['frames']))
