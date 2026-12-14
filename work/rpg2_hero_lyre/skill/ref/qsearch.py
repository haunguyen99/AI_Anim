import json, math, itertools
R=json.load(open('ma_sampled.json'))
def mm(A,B): return [[sum(A[i][k]*B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def T(A): return [[A[j][i] for j in range(3)] for i in range(3)]
def Rx(a):
    c,s=math.cos(a),math.sin(a); return [[1,0,0],[0,c,-s],[0,s,c]]
def Ry(a):
    c,s=math.cos(a),math.sin(a); return [[c,0,s],[0,1,0],[-s,0,c]]
def Rz(a):
    c,s=math.cos(a),math.sin(a); return [[c,-s,0],[s,c,0],[0,0,1]]
def euler(rx,ry,rz): return mm(Rz(math.radians(rz)),mm(Ry(math.radians(ry)),Rx(math.radians(rx))))
def dist(A,B):
    D=mm(T(A),B); return math.degrees(math.acos(max(-1,min(1,(D[0][0]+D[1][1]+D[2][2]-1)/2))))
# 24 proper axis permutation matrices
Qs=[]
for p in itertools.permutations(range(3)):
    for s in itertools.product([1,-1],repeat=3):
        M=[[0]*3 for _ in range(3)]
        for i in range(3): M[i][p[i]]=s[i]
        det=(M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1])-M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0])+M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0]))
        if det>0: Qs.append(M)
ours={'R':{'Shoulder':(35,13,-45),'Elbow':(21,59,33),'Wrist':(107,-13,1)},
      'L':{'Shoulder':(9,21,46),'Elbow':(-3,-32,10),'Wrist':(-19,-1,-1)}}
for side in 'RL':
    for j in ('Shoulder','Elbow','Wrist'):
        r=[R['FK%s_%s_rotate%s'%(j,side,a)][0] for a in 'XYZ']
        Mr=euler(*r); Mo=euler(*ours[side][j])
        res=sorted([(dist(mm(T(Q),mm(Mr,Q)),Mo),i) for i,Q in enumerate(Qs)])
        print(side,j,'ref',[round(x) for x in r],'ours',ours[side][j],[(round(e),i,[[int(v) for v in row] for row in Qs[i]]) for e,i in res[:3]],'identity err',round(dist(Mr,Mo)))
print('---fixed Q per side')
Q5=Qs[5]; Q4=Qs[4]
for side,Q in (('R',Q5),('L',Q4)):
    for j in ('Shoulder','Elbow','Wrist'):
        r=[R['FK%s_%s_rotate%s'%(j,side,a)][0] for a in 'XYZ']
        Mr=euler(*r); Mo=euler(*ours[side][j])
        print(side,j,round(dist(mm(T(Q),mm(Mr,Q)),Mo)),'identity',round(dist(Mr,Mo)))
