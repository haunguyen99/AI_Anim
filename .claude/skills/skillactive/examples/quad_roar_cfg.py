"""Mẫu active THÚ BỐN CHÂN gầm (duyệt bản 3, 2026-12-23). Chép cùng _act.py: _act.py đặt ở thư mục cha của thư mục anim; IDLE = idle_cfg.py của nhân vật.
Gầm đe doạ, 62F: thu người im lặng F0-15, há miệng F18, gầm rung F20-40, ngậm F43, lắc đầu, về thế."""
import math,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.dirname(HERE),HERE]
import _act;from _act import K,spl
import idle_cfg as IDLE
from anim_kit import Chain,ss
ANIM='roar';L=62;K_SCALE=L/72;IDLE.L_OVL=1.
BLEND=dict(base=(16,56),env=(66,72),phys=(0,5,54,72),stiff=(0,8,52,68))
rung=lambda a,d=0:(lambda f:a*math.sin(2*math.pi*(f-d)/5.)*ss(19,22,f)*(1-ss(35,42,f)))
P=lambda k,r=None:(lambda g:(lambda f:g(f)+(r(f) if r else 0)))(spl(k))
ACT_ROT={'chest':P([(0,0),(13,-3),(20,5),(38,4),(52,-.5),(62,0)]),'hip':P([(0,0),(13,2.5),(20,-3),(38,-2.4),(54,.3),(62,0)]),
 'neck':P([(0,0),(9,-6),(14,-10),(22,14),(38,11),(47,-2.5),(62,0)],rung(.3)),
 'head':P([(0,0),(9,8),(15,15),(20.5,-17),(38,-13),(44,7),(48,-5),(52,4),(62,0)],rung(1.0,1)),
 'ear_L':P([(0,0),(10,-16),(16,-30),(22,-34),(40,-28),(46,8),(62,0)]),'ear_R':P([(0,0),(10,-14),(17,-26),(23,-30),(40,-24),(47,7),(62,0)]),
 'pauldron':P([(0,0),(14,-3),(21,5),(38,3),(62,0)],rung(.6,2)),'pauldron_low':P([(0,0),(15,-4),(22,7),(39,3),(62,0)])}
ACT_TR={'body':(spl([(0,0),(14,24),(20,-27),(38,-24),(54,2),(62,0)]),spl([(0,0),(14,-24),(20,-12),(24,-17),(38,-14),(54,-2),(62,0)])),
 'chest':(spl([(0,0),(14,-5),(20,9),(38,7),(62,0)]),spl([(0,0),(62,0)])),'neck':(spl([(0,0),(15,-7),(20.5,12),(38,9),(62,0)]),spl([(0,0),(62,0)]))}
ACT_SCALE={'belly':lambda f,a,b:(a*(1+spl([(0,0),(14,.035),(22,-.02),(38,-.03),(54,0),(62,0)])(f)),b*(1+spl([(0,0),(14,.09),(22,-.04),(38,-.07),(54,.01),(62,0)])(f)))}
REST_TGT={f'mane_{k}':spl([(0,0),(12,0),(24+i,g*.6),(38,g*.51),(54,0),(62,0)]) for i,(k,g) in enumerate((('A',20),('B',17),('C',14),('D',12),('E',9)))}   # dựng dần, lọn sau trễ 1F
REST_TGT['tail1']=spl([(0,0),(14,-5),(22,9),(38,7),(54,0),(62,0)])
# v3: bờm dưới KHÔNG chạy physics riêng lúc gầm (hai chuỗi ruff / ruffF văng ngược chiều nhau, xé lưới F30-40): cả mảng theo MỘT tín hiệu trễ từ cổ
_w=lambda f:spl([(0,0),(13,-3),(20,5),(38,4),(52,-.5),(62,0)])(f)+spl([(0,0),(9,-6),(14,-10),(22,14),(38,11),(47,-2.5),(62,0)])(f)
_h=[1/9]*9;_lag=lambda f,d:sum(k*_w(f-d-4+i) for i,k in enumerate(_h))      # làm mượt 9F
_end=lambda f:1-ss(54,62,f)
def _ruff(st,dr,d):return lambda f:(st*_lag(f,d)+dr*(_lag(f,d+4)-_lag(f,d)))*ss(0,6,f)*_end(f)   # st: bù cho lông rủ xuống; dr: kéo lê phía sau
ACT_ROT.update({'ruff1':_ruff(-.30,.30,1),'ruff2':_ruff(-.10,.30,3),'ruff3':_ruff(-.04,.32,5),'ruffF1':_ruff(-.34,.42,1.5),'ruffF2':_ruff(-.08,.38,4)})
CHAINS=[]
for c in IDLE.CHAINS:
    if c.bones[0].startswith('ruff'):continue
    n=c.bones[0];hz,z,lim=(1.2,.6,9) if n.startswith('tail') else (1.2,1.,16) if n.startswith('mane') else (.9,1.,18)   # v2: bờm giảm chấn tới hạn, không chạm mức chặn góc (v1 đập vào lim 10 độ rồi bật lại)
    CHAINS.append(Chain(c.bones,c.hz,c.zeta,c.amp,c.ph,c.wdir,hz_act=hz,zeta_act=z,lim=lim))
if __name__=='__main__':
    t=lambda f:K.ktime(f/30)
    _act.finish(sys.modules[__name__],extra_slots={'head':{'attachment':[dict(time=t(18),name='head_open'),dict(time=t(43),name='head')]},'eye_L':{'attachment':[dict(time=t(18),name=None),dict(time=t(43),name='eye_L')]}})
