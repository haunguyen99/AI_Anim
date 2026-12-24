"""Mẫu active LƠ LỬNG niệm phép (duyệt lượt đầu 2026-12-23). Chép cùng _act.py: _act.py đặt ở thư mục cha của thư mục anim. Đổi tên xương, IDLE = idle_cfg.py của nhân vật.
Niệm phép, 74F: co người ngọc tối F16, vươn gậy F30, bùng sáng F33, ba rune bay trọn một vòng quanh người, trôi về."""
import math,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.dirname(HERE),HERE]
import _act;from _act import K,spl
import idle_cfg as IDLE
from anim_kit import Chain
ANIM='cast';L=74;K_SCALE=L/72
BLEND=dict(base=(14,54),env=(900,901),phys=(0,6,54,72),stiff=(0,10,50,68))
E=(L,0);Z=spl([(0,0),E])
ACT_ROT={'ctrl':spl([(0,0),(16,4),(30,-3.5),(44,-1.5),(60,.5),E]),'spine':spl([(0,0),(16,-5),(30,4),(44,2.5),E]),'chest':spl([(0,0),(17,-5),(31,5),(45,3),E]),
 'head':spl([(0,0),(17,-11),(32,9),(46,5),(62,-.5),E]),
 'arm_R1':spl([(0,0),(16,13),(30,-24),(46,-19),(64,1),E]),'arm_R2':spl([(0,0),(17,16),(31,-16),(47,-12),E]),'hand_R':spl([(0,0),(17,-8),(31,16),(47,12),E]),'staff':spl([(0,0),(17,-6),(31,11),(47,8),E]),
 'arm_L1':spl([(0,0),(16,-15),(30,27),(47,21),(64,-1),E]),'arm_L2':spl([(0,0),(17,-15),(32,20),(48,15),E]),'hand_L':spl([(0,0),(18,-16),(33,22),(49,14),E])}
ACT_TR={'ctrl':(spl([(0,0),(16,8),(32,-6),E]),spl([(0,0),(15,-40),(19,-38),(32,78),(44,70),(58,22),(68,3),E]))}
PHI=spl([(0,0),(9,6),(20,75),(34,215),(48,330),(58,357),(64,360),(L,360)])
sk=K.load(IDLE.PATH);B={b['name']:b for b in sk['bones']};CX=B['ctrl']['x'];ACT_SCALE={}
for i in(1,2,3):
    b=B[f'rune_{i}'];dx=b['x']-CX;r=dx*1.0
    ACT_TR[f'rune_{i}']=((lambda dx:lambda f:dx*(math.cos(math.radians(PHI(f)))-1))(dx),(lambda dx:lambda f:-.30*dx*math.sin(math.radians(PHI(f)))+spl([(0,0),(32,40),(50,20),E])(f))(dx))
    ACT_ROT[f'rune_{i}']=spl([(0,0),(20,-14 if i==2 else 14),(34,10),(50,-6),E])
    ACT_SCALE[f'rune_{i}']=(lambda sg:lambda f,a,c:(a*(1+.2*sg*math.sin(math.radians(PHI(f)))),c*(1+.2*sg*math.sin(math.radians(PHI(f))))))(1 if dx>0 else -1)
ACT_SCALE['orb']=lambda f,a,c:(lambda k:(a*k,c*k))(1+spl([(0,0),(16,-.22),(28,.02),(33,.5),(37,.28),(48,.16),(66,0),E])(f))
CHAINS=[]
for c in IDLE.CHAINS:
    n=c.bones[0];hz,z,lim=(1.1,.5,22) if n.startswith('smoke') else (1.6,.6,15) if n.startswith('sleeve') else (2.,.6,9)
    CHAINS.append(Chain(c.bones,c.hz,c.zeta,c.amp,c.ph,c.wdir,hz_act=hz,zeta_act=z,lim=lim))
def keys(g,k):   # alpha: idle F0 + lớp hành động, về đúng idle F0
    a0=g(0);return {'rgba':[dict(**({'time':K.ktime(f/30)} if f else {}),color='ffffff%02x'%round(255*min(1,max(0,a0+v)))) for f,v in k]}
if __name__=='__main__':
    G={'orb_halo':keys(IDLE.GLOW['orb_halo'],[(0,0),(8,-.25),(16,-.55),(24,-.3),(32,.3),(48,.3),(62,.08),E])}
    for i in(1,2,3):d=(i-1)*3;G[f'rune_{i}_glow']=keys(IDLE.GLOW[f'rune_{i}_glow'],[(0,0),(10+d,.0),(18+d,.4),(52,.4),(66,.1),E])
    R=lambda i:[f'rune_{i}',f'rune_{i}_glow'];ri=[i for i in(1,2,3) if B[f'rune_{i}']['x']>CX];le=[i for i in(1,2,3) if i not in ri];A=sum(map(R,ri),[]);C=sum(map(R,le),[])
    m=next(f for f in range(L) if PHI(f)>=180);e=next(f for f in range(L) if PHI(f)>=358)
    _act.finish(sys.modules[__name__],extra_slots=G,draw=[(0,None),(10,_act.order(sk,front=A,back=C)),(m,_act.order(sk,front=C,back=A)),(e,None)])
