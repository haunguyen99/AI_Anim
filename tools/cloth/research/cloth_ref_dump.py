"""Chạy TRONG Frolvy: đọc chuyển động vải + thân của một file anim (gốc, không lưu) và ghi JSON ra /tmp/cloth_ref/<tên>.json
(để phân tích ngoài Frolvy: biên độ, tần số, trễ so với thân, giật, khép loop). Dùng: tools/cloth/research/cloth_ref_run.py."""
import json, os

RIG = '/home/tungtq/Projects/tvc_source/3D ANIM/RPG2/Hero/Hero_Base/Hero_Rig_V2.fv'
RIG_NS = ('Hero_Rig_V2', 'Hero_Rig_Lyre', 'Hero_Rig_V3_Anim', 'Hero_Rig_V3')
TIPS = ['DEF_ScarfAEnd_R', 'DEF_ScarfBEnd_R', 'DEF_SkirtBackEnd_M', 'DEF_SkirtSideEnd_R', 'DEF_SkirtSideEnd_L', 'DEF_SkirtFrontEnd_M']


def dump(api, tag, out):
    refs = list(api.list_references())
    ns = None
    for r in refs:
        if r in RIG_NS:
            api.replace_reference(r, RIG); ns = r
    if ns is None:
        return dict(tag=tag, error='no rig ref %s' % refs)
    api.set_active_layer(0)
    f0, f1 = api.frame_range()
    f0 = int(f0); f1 = int(f1)
    pre = ns + ':'
    ctl = [n for n in api.ls() if n.startswith(pre + 'CTL_') and not n.endswith(('_grp', '_follow')) and api.node_type(n) == 'Curve']
    cloth = [n for n in ctl if n.split(':')[-1].startswith(('CTL_Scarf', 'CTL_Skirt'))]
    # khoảng frame có key + mật độ key
    kinfo = {}; kmin = 10**6; kmax = -10**6
    for n in ctl:
        fr = set()
        for ch in ('tx', 'ty', 'tz', 'rx', 'ry', 'rz'):
            try:
                for f in api.list_keys(n + '.' + ch): fr.add(round(float(f), 2))
            except Exception:
                pass
        if fr:
            kinfo[n.split(':')[-1]] = sorted(fr)
            kmin = min(kmin, min(fr)); kmax = max(kmax, max(fr))
    res = dict(tag=tag, ns=ns, fps=api.get_fps() if hasattr(api, 'get_fps') else 30, f0=f0, f1=f1, key_min=kmin, key_max=kmax, layers=list(api.layers()), ctl={}, keys={}, tips={}, mats={})
    for n, fr in kinfo.items():
        if n.startswith(('CTL_Scarf', 'CTL_Skirt')): res['keys'][n] = fr
    # dải phân tích: frame scene (cắt theo key nếu scene dài hơn)
    a, b = f0, f1
    if kmax > kmin: a = max(f0, int(kmin)); b = min(f1, int(kmax)) if kmax <= f1 else f1
    res['range'] = [a, b]
    for n in ctl: res['ctl'][n.split(':')[-1]] = []
    for t in TIPS: res['tips'][t] = []
    for k in ('DEF_Root_M', 'DEF_Chest_M', 'DEF_Head_M'): res['mats'][k] = []
    for f in range(a, b + 1):
        api.set_frame(f)
        for n in ctl:
            t = api.transform(n)
            res['ctl'][n.split(':')[-1]].append([round(x, 4) for x in t[:6]] if t else [0] * 6)
        for k in res['mats']:
            try: res['mats'][k].append([round(x, 3) for x in api.world_matrix(pre + k)])
            except Exception: res['mats'][k].append(None)
        for t in TIPS:
            try:
                m = api.world_matrix(pre + t); res['tips'][t].append([round(m[12], 3), round(m[13], 3), round(m[14], 3)])
            except Exception:
                res['tips'][t].append(None)
    open(out, 'w').write(json.dumps(res))
    return dict(tag=tag, ns=ns, range=res['range'], cloth_keyed=len(res['keys']), ctl=len(ctl))
