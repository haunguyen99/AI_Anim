print([a for a in dir(api) if 'layer' in a.lower() or 'merge' in a.lower() or 'bake' in a.lower()])
for n in ('layers','list_layers','get_layers'):
    if hasattr(api,n):
        try: print(n, getattr(api,n)())
        except Exception as e: print(n,'err',e)
for n in ('merge_layers','merge_layer','merge_down'):
    if hasattr(api,n): print(n, getattr(api,n).__doc__)
