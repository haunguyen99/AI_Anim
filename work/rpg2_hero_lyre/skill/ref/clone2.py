
KH=0.272
def proj(p,sc=None):
    x,y,z=p
    return (447-0.389*x+0.36*z, 312-0.297*x-0.343*z-KH*y)
def hoodc():
    P=api.mesh_data(NS+'char_main_t2_hood',posed=True)['positions']
    n=len(P)//3
    return (sum(P[0::3])/n,sum(P[1::3])/n,sum(P[2::3])/n)
def J(n): return api.world_matrix(NS+n)[12:15]
HAIR=json.load(open('/tmp/lyre_ref2/hair.json')); PARTS=json.load(open('/tmp/lyre_ref2/parts.json'))
def feats(sc=None):
    h=proj(hoodc())
    pts=[proj(J(n)) for n in ('Wrist_L','Wrist_R','MiddleFinger3_L','MiddleFinger3_R')]
    return h,pts
