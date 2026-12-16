"""Chạy TRONG Frolvy: áp key vải ĐÃ DUYỆT (dữ liệu thu từ file team: work/rpg2_hero/cloth_ref/<Nhóm>__<file>.json) lên scene đang mở.
    exec(open('<repo>/tools/cloth_batch.py').read(), globals()); exec(open('<repo>/tools/cloth_ref_apply.py').read(), globals())
    apply_ref(api, 'Hero_Rig_V2', '<repo>/work/rpg2_hero/cloth_ref/Book__anim_hero_book_hit.json', f0=0, f1=15, gain=1.0)
Co giãn thời gian tuyến tính nếu số frame khác; gain nhân độ lệch quanh frame đầu (1 = nguyên bản). Xoá key vải cũ ở mọi layer trước khi ghi."""
import json

def apply_ref(api, ns, ref_path, f0=None, f1=None, gain=1.0, log=print):
    ref = json.load(open(ref_path))
    cl = [c for c in ref['ctl'] if c.startswith(('CTL_Scarf', 'CTL_Skirt'))]
    n = len(ref['ctl'][cl[0]])
    if f0 is None: f0, f1 = [int(x) for x in api.frame_range()]
    T = f1 - f0 + 1
    clear_keys_cloth(api, ns, log)
    api.set_active_layer(0)
    def val(c, k, u):
        s = ref['ctl'][c]; i = int(u); j = min(n - 1, i + 1); w = u - i
        return s[i][k] * (1 - w) + s[j][k] * w
    for ci in range(T):
        u = ci * (n - 1) / float(max(1, T - 1))
        api.set_frame(f0 + ci)
        for c in cl:
            for k, ch in ((3, 'rx'), (4, 'ry'), (5, 'rz')):
                v0 = ref['ctl'][c][0][k]
                api.set_attr('%s:%s.%s' % (ns, c, ch), v0 + gain * (val(c, k, u) - v0))
        api.select(['%s:%s' % (ns, c) for c in cl]); api.set_key()
    api.select([])
    log('đã áp %d control vải từ %s (%d -> %d frame, gain %.2f)' % (len(cl), ref_path.split('/')[-1], n, T, gain))
