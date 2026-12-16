print(api.layers(), 'active', api.active_layer())
for n in ('layer_mode','layer_weight','layer_info','layer_is_muted','layer_nodes','layer_keys'):
    print(n, hasattr(api,n))
print([a for a in dir(api) if 'layer' in a.lower()])
print(api.list_keys.__doc__)
