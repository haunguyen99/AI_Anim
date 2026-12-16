for n in ('blend_weight','set_blend_weight','set_weight','release_constraint'):
    f=getattr(api,n); print(n, f.__doc__)
    try:
        import inspect; print(inspect.signature(f))
    except Exception as e: print(e)
NS='Hero_Rig_V3:'
g=NS+'CTL_HandSp_R_grp'
try: print('bw', api.blend_weight(g))
except Exception as e: print('bw err',e)
