for n in ('merge_layer_down','flatten_layers','active_layer','set_layer_weight','set_layer_mute'):
    print(n, getattr(api,n).__doc__)
print('active', api.active_layer())
for l in api.layers():
    for fn in ('layer_weight','get_layer_weight','is_layer_muted','layer_muted','layer_info'):
        if hasattr(api,fn):
            try: print(l,fn,getattr(api,fn)(l))
            except Exception as e: print(l,fn,'err',str(e)[:80])
