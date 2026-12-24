"""Mẫu idle ĐỨNG THỦ THẾ (kiếm + khiên, áo choàng, bím tóc), 90F, duyệt lượt đầu 2026-12-23. Rig mẫu: skill spine2d, examples/stand_rig_cfg.py.
Bộ máy: tools/spine/idle_engine.py. Chép sang thư mục anim, đổi tên file skeleton trong PATH + tên xương, chạy:
  .venv/Scripts/python.exe -I <thư mục anim>/idle_cfg.py"""
import math,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.environ.get('AI_ANIM_ROOT') or os.path.abspath(os.path.join(HERE,*['..']*4))
sys.path.insert(0,os.path.join(ROOT,'tools','spine'));sys.path.insert(0,os.path.join(ROOT,'tools'))
import anim_kit as K
from anim_kit import Chain,FPS
from anim_params import Params
PATH=os.environ.get('ANIM_KIT_PATH') or os.path.join(HERE,'skeleton.json');ANIM='idle'
P=Params(HERE,'idle','Idle',anim='idle',run=['idle_cfg.py'])
END=P.num('end',90,60,150,6,'Độ dài loop (frame)')
BR=P.num('breath',1.0,0,2.5,.1,'Thở: nhún + phồng ngực (x)')
HD=P.num('head',1.0,0,3,.1,'Đầu gật (x)')
AR=P.num('arm',1.0,0,3,.1,'Hai tay, kiếm, khiên (x)')
CP=P.num('cape',1.0,0,3,.1,'Áo choàng bay (x)')
HR=P.num('hair',1.0,0,3,.1,'Tóc, bím tóc (x)')
SK=P.num('skirt',1.0,0,3,.1,'Váy, dải vải (x)')
BLINK_F=P.num('blink',60,5,130,1,'Chớp mắt bắt đầu (frame)')
if not os.environ.get('ANIM_KIT_PATH'):P.save()
T=END/FPS;s=lambda a,f=1,ph=0.:K.wave(a,f,ph,T)
c=lambda t,d=0.:math.cos(2*math.pi*(t-d/FPS)/T)      # 1 ở F0 (hít đầy), -1 giữa vòng (thở ra); d = trễ frame
OWN={'spine':s(.35*BR,1,.05),'chest':s(.45*BR,1,.12),'neck':s(.3*HD,1,.2),'head':s(.9*HD,1,.27),
 'arm_R1':s(.6*AR,1,.16),'arm_R2':s(.8*AR,1,.24),'hand_R':s(.7*AR,1,.32),
 'arm_L1':s(-.9*AR,1,.18),'arm_L2':s(-1.1*AR,1,.27),'shield':s(-.8*AR,1,.34),'pauldron_R':s(.7*AR,1,.2)}
INERTIA={'head':(.4,5),'arm_R1':(.4,5),'arm_L1':(.4,5)}
TRANSLATE={'hip':lambda t:(0.,-1.6*BR*(1-c(t))),                 # chỉ nhún xuống: chân gần duỗi thẳng, nhấc lên là IK với không tới
 'spine':lambda t:(.8*BR*(c(t,2)-1),0.),'chest':lambda t:(1.3*BR*(c(t,4)-1),0.),'neck':lambda t:(.8*BR*(c(t,7)-1),0.),
 'arm_R1':lambda t:(.9*AR*(c(t,7)-1),0.),'arm_L1':lambda t:(.9*AR*(c(t,7)-1),0.)}
SCALE={'chest':lambda t:(1+.006*BR*(c(t,3)-1),1+.008*BR*(c(t,3)-1)),'spine':lambda t:(1+.005*BR*(c(t,1)-1),1.),
 'mouth':lambda t:(1+.05*(1-c(t,20)),1.)}
W=(1.,.12)
CHAINS=[Chain([f'cape_{k}{i}' for i in(1,2,3)],.72,.42,a*CP,ph,W) for k,a,ph in(('R',95,0.),('M',60,-.35),('L',75,-.7))]
CHAINS+=[Chain(['braid1','braid2','braid3','braid4'],.95,.42,42*HR,-.3,W),Chain(['side_L1','side_L2'],.95,.38,42*HR,-.7,W)]
CHAINS+=[Chain([f'hair_{k}1',f'hair_{k}2'],1.0,.38,a*HR,ph,W) for k,a,ph in(('R',36,0.),('S',34,-.2),('E',26,-.4),('L',36,-.8))]
CHAINS+=[Chain(['tabard1','tabard2'],.9,.42,40*SK,-.5,W)]+[Chain([f'skirt_{k}'],.9,.42,a*SK,ph,W) for k,a,ph in(('R',45,-.2),('M',30,-.5),('L',45,-.7))]
EYES=[(f'lash_{e}',f'eye_closed_{e}',f'lash_{e}',f'eye_{e}') for e in'RL']+[(f'{n}_{e}',None,f'{n}_{e}',f'eye_{e}') for e in'RL' for n in('eye_white','iris')]
BLINK=dict(frame=BLINK_F,eyes=EYES,brows=['brow_R','brow_L'],dx=-3.)
if __name__=='__main__':
    from idle_engine import build_idle
    build_idle(sys.modules[__name__])
