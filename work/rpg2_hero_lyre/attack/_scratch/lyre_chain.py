NS='Hero_Rig_V3:'
def chain(n):
    out=[n]
    for _ in range(15):
        try: p=api.parent(out[-1]) if callable(getattr(api,'parent',None)) and False else None
        except Exception: p=None
        break
    return out
import inspect
print([a for a in dir(api) if a in ('get_parent','parent_of','list_relatives','get_children','children','node_parent','hierarchy','get_hierarchy')])
for n in ('VK_t2_Lyre','Vk_t2_Lyre_lv1','CTL_HandSp_R_grp','CTL_HandSp_R','DEF_Weapon_R'):
    full=NS+n
    for fn in ('get_parent','node_parent','parent_of'):
        if hasattr(api,fn):
            try: print(n,fn,getattr(api,fn)(full)); break
            except Exception as e: print(n,fn,'err',e)
    try: print(n,'skin?',api.skin_clusters(full) if hasattr(api,'skin_clusters') else 'n/a')
    except Exception as e: print('skin err',e)
print(api.get_connections(NS+'VK_t2_Lyre') if hasattr(api,'get_connections') else 'noconn')
