try:
    import fv
    print([a for a in dir(fv) if any(k in a.lower() for k in ('play','speed','fps','every','free','real','time'))])
except Exception as e: print('no fv', e)
print([a for a in dir(api) if not a.startswith('_') and any(k in a.lower() for k in ('start','pause','toggle','timeline','anim_'))])
