"""Mẫu active QUÁI TO nhìn thẳng, bước lên và gầm (duyệt bản 2, 2026-12-23). Chép cùng _act.py: _act.py đặt ở thư mục cha của thư mục anim.
Bước chân trái lên trước và GẦM ĐÚNG LÚC CHẠM ĐẤT, hạ trọng tâm, lùi chân về idle. v2, 70F: hít vào khi nhấc F6-13, chạm đất + gầm F17,
lún sâu nhất F19, gầm F17-41, nhấc lùi F44-52, chạm F55. Nhân vật nhìn thẳng: "lên trước" = bàn chân xuống thấp trên màn hình + to lên."""
import math,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.dirname(HERE),HERE]
import _act;from _act import K,spl
import idle_cfg as IDLE
from anim_kit import Chain,ss
ANIM='roar_step';L=70;K_SCALE=L/72;BLEND=dict(base=(16,56),env=(900,901),phys=(0,5,56,72),stiff=(0,8,54,68));E=(L,0);Z=spl([(0,0),E])
DX,DY,DROP,SC=float(os.environ.get('DX','34')),float(os.environ.get('DY','-52')),float(os.environ.get('DROP','-74')),float(os.environ.get('SC','.055'))
hit=lambda a,p,d,f0=17:(lambda f:0. if f<f0 else a*math.exp(-(f-f0)/d)*math.sin(2*math.pi*(f-f0)/p)*(1-ss(min(f0+28,60),min(f0+36,69),f)))
rung=lambda a,p,d=0:(lambda f:a*math.sin(2*math.pi*(f-d)/p)*ss(18,21,f)*(1-ss(36,41,f)))
S=lambda k,*r:(lambda g:(lambda f:g(f)+sum(x(f) for x in r)))(spl(k))
ACT_ROT={'hip':S([(0,0),(6,2),(12,8),(14,7.5),(17.5,-3.5),(22,-2.5),(40,-2),(45,1),(50,5),(55,-1),(61,0),E]),
 'spine':S([(0,0),(12,-3.5),(17.5,1.5),(40,1.2),(50,-2.5),(56,.5),E]),'chest':S([(0,0),(12,-2.5),(18,1.5),(40,.8),(50,-1.5),(57,.5),E]),
 'head':S([(0,0),(12,-6),(14.5,-6),(18.5,2.5),(23,0),(41,0),(47,2),(54,-1.5),(62,0),E],rung(.8,4,1)),'hammer':S([(0,0),(12,3),(18,-4.5),(23,1),(40,1),(50,2),(56,-1.5),(63,0),E]),
 'pauldron':S([(0,0),(13,-4),(18.5,8),(23,3),(40,3),(51,-2),(57,2),E],rung(.5,4,1))}
ACT_TR={'hip':(S([(0,0),(8,-34),(13,-26),(17.5,24),(23,22),(40,20),(46,-14),(50,-20),(56,-4),(62,0),E]),S([(0,0),(5,-10),(12,20),(14,18),(19,DROP-10),(23,DROP+3),(28,DROP),(40,DROP+3),(46,-26),(50,6),(56,-14),(62,0),E])),
 'foot_L_ctrl':(S([(0,0),(5,0),(12,22),(17,DX),(44,DX),(50,12),(55,0),E]),S([(0,0),(5,0),(12,66),(14,44),(17,DY),(44,DY),(50,22),(55,0),E])),
 'chest':(S([(0,0),(12,15),(14,14),(18.5,-28),(23,-23),(28,-26),(40,-23),(48,4),(56,-5),E]),Z),'head':(S([(0,0),(12,12),(14,11),(18.5,-46),(23,-39),(28,-44),(40,-40),(48,6),(57,-6),E]),Z),
 'hammer':(S([(0,0),(12,-6),(18,6),(28,0),E]),S([(0,0),(12,14),(18.5,-18),(23,-2),(28,-5),(40,-4),(50,6),(56,-8),(63,0),E])),
 'shoulder_R':(S([(0,0),(12,9),(18.5,-11),(23,-7),(40,-7),(50,3),(57,-3),E]),Z),'shoulder_L':(S([(0,0),(12,12),(18.5,-11),(23,-7),(40,-7),(50,4),(57,-3),E]),Z),
 'belly':(S([(0,0),(12,8),(17,0),(28,-10),(40,-9),E],hit(-26,8,9),hit(-9,7,6,55)),S([(0,0),(12,8),(17,-4),E],hit(6,11,8))),
 'brow_R':(S([(0,0),(12,-3),(18,-7),(40,-6),E]),Z),'brow_L':(S([(0,0),(12,-3),(18,-7),(40,-6),E]),Z)}
g1=S([(0,0),(12,.055),(17,-.02),E],hit(.055,8,9),hit(.02,7,6,55),rung(.008,4));g2=S([(0,0),(12,.05),(17,.04),(28,.045),(40,.04),(47,-.03),E],hit(-.05,8,9,19),rung(.01,4,1))
kz=spl([(0,0),(10,0),(18,SC),(40,SC),(51,0),E]);fz=spl([(0,0),(9,0),(17,.13),(44,.13),(53,0),E])
sR=spl([(0,0),(8,-.03),(13,0),(19,-.26),(23,-.215),(28,-.23),(40,-.22),(46,-.08),(51,0),(56,-.05),(62,0),E]);sL=spl([(0,0),(6,-.02),(12,-.12),(15,-.02),(19,-.11),(23,-.06),(28,-.075),(40,-.07),(45,-.10),(50,-.10),(56,-.05),(62,0),E])   # chân co ngắn theo phối cảnh thay vì gập gối gắt
ACT_SCALE={'thigh_R':lambda f,a,b:(a*(1+sR(f)),b),'thigh_L':lambda f,a,b:(a*(1+sL(f)),b),'hip':lambda f,a,b:(a*(1+kz(f)),b*(1+kz(f))),'foot_L_ctrl':lambda f,a,b:(a*(1+fz(f)),b*(1+fz(f))),
 'belly':lambda f,a,b:(a*(1+g1(f)),b*(1+g2(f))),'chest':lambda f,a,b:(a*(1+spl([(0,0),(12,.02),(18.5,-.03),(40,-.028),(50,0),E])(f)),b*(1+spl([(0,0),(12,.02),(18.5,.045),(40,.04),(50,0),E])(f))),
 'head':lambda f,a,b:(lambda k:(a*k,b*k))(1+spl([(0,0),(13,-.03),(18.5,.19),(23,.155),(40,.15),(49,0),E])(f))}
CHAINS=[Chain(c.bones,c.hz,c.zeta,c.amp,c.ph,c.wdir,hz_act=1.6,zeta_act=.6,lim=26) for c in IDLE.CHAINS]
if __name__=='__main__':
    t=lambda f:K.ktime(f/30);_act.finish(sys.modules[__name__],extra_slots={'head':{'attachment':[dict(time=t(17),name='head_roar'),dict(time=t(42),name='head')]}})
