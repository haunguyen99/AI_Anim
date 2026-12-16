for a in dir(api):
    if 'constr' in a.lower() or 'weight' in a.lower() and 'skin' not in a.lower():
        print(a)
