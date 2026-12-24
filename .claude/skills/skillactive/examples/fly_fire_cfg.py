"""Mẫu active BAY phun lửa, lửa là các slot fx* bắn theo miệng (duyệt lượt đầu 2026-12-23). Chép cùng _act.py: _act.py đặt ở thư mục cha của thư mục anim.
Phun lửa, 72F (= 1 vòng idle nên cánh vẫn vỗ liền): hít F0-18, phun F21-43, giật lùi, ngậm F46, ho khói F52, chớp mắt."""
import math,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.dirname(HERE),HERE]
import _act;from _act import K,spl
import idle_cfg as IDLE
from anim_kit import ss
ANIM='fire';L=72;K_SCALE=1.;BLEND=dict(base=(16,56),env=(900,901));E=(72,0);Z=spl([(0,0),E]);CHAINS=[]
rung=lambda a,p,d=0:(lambda f:a*math.sin(2*math.pi*(f-d)/p)*ss(21,24,f)*(1-ss(38,44,f)))
P=lambda k,r=None:(lambda g:(lambda f:g(f)+(r(f) if r else 0)))(spl(k))
cough=lambda a:[(47,0),(51,a),(55,-a*.35),(60,0)]
ACT_ROT={'body':P([(0,0),(17,-5),(23,6),(40,5),(56,-1),E]),'chest':P([(0,0),(17,-5),(23,5),(41,4),(56,0),E]),
 'neck1':P([(0,0),(15,-7),(18,-8),(23,9),(41,8),(48,-2),(51,5),(57,0),E]),'neck2':P([(0,0),(16,-8),(19,-9),(24,10),(41,8),(48,-2),(52,5),(58,0),E]),'neck3':P([(0,0),(17,-7),(20,-8),(24,8),(42,6),(49,-2),(52,5),(58,0),E]),
 'head':P([(0,0),(10,8),(18,15),(23,-15),(41,-12),(47,5),(50,9),(54,-5),(60,1),E],rung(1.6,4)),
 'ear':P([(0,0),(16,14),(23,-26),(41,-20),(48,8),(52,-10),(60,3),E],rung(3,5,1)),
 'wn_arm1':P([(0,0),(17,10),(24,-14),(40,-9),E]),'wf_arm':P([(0,0),(17,-10),(24,14),(40,9),E]),
 'leg_nf':P([(0,0),(17,16),(24,-18),(42,-12),(56,3),E]),'leg_ff':P([(0,0),(18,14),(25,-16),(43,-10),(57,3),E]),'leg_nh':P([(0,0),(18,-10),(25,14),(43,9),E]),'leg_fh':P([(0,0),(19,-9),(26,13),(44,8),E])}
for i,b in enumerate([f'tail{i}' for i in range(1,8)]+['leaf']):ACT_ROT[b]=P([(0,0),(17+i*.8,2+.5*i),(25+i,-3-.7*i),(42+i,-1),(54+i*.6,.8),E])
ACT_TR={'body':(spl([(0,0),(17,34),(22,-20),(30,48),(42,58),(58,10),E]),spl([(0,0),(17,26),(23,-16),(34,4),(50,-8),(60,0),E]))}
ACT_SCALE={}
def main():
    from idle_engine import IdleModel
    sk=K.load(IDLE.PATH);m=IdleModel(IDLE,sk);rot=lambda b,f:m.rot(b,f)+(ACT_ROT[b](f) if b in ACT_ROT else 0)
    tr=lambda b,f:tuple(m.translate(b,f)[i]+(ACT_TR[b][i](f) if b in ACT_TR else 0) for i in(0,1));fk=m.rig.fk(rot,tr);t=lambda f:K.ktime(f/30)
    B={b['name']:b for b in sk['bones']};h0=m.rig.fk(lambda b,f:0,lambda b,f:(0,0))('head',0,{});mx,my=MOUTH;a=math.radians(-h0[2]);dx,dy=mx-h0[0],my-h0[1];ml=(dx*math.cos(a)-dy*math.sin(a),dx*math.sin(a)+dy*math.cos(a))
    def mouth(f):x,y,r=fk('head',f,{});c,s=math.cos(math.radians(r)),math.sin(math.radians(r));return x+c*ml[0]-s*ml[1],y+s*ml[0]+c*ml[1],r-h0[2]
    bones,slots={},{}
    def puff(i,f0,life,dist,s0,s1,ang,stages,rise=0,spin=0):
        n=f'fx{i}';x,y,r=mouth(f0);d=math.radians(r+ang);tr_,sc,ro=[],[],[];N=5
        for k in range(N+1):
            u=k/N;e=1-(1-u)**1.7;f=f0+life*u;q=t(f)
            tr_.append(dict(time=q,x=round(x+math.cos(d)*dist*e,1),y=round(y+math.sin(d)*dist*e+rise*u*u,1)));z=s0+(s1-s0)*(1-(1-u)**1.4);sc.append(dict(time=q,x=round(z,3),y=round(z*(1-.15*u),3)));ro.append(dict(time=q,value=round(r+ang-180+spin*u,1)))
        tr_.append(dict(time=t(L),x=0,y=0));tr_[-2]['curve']='stepped';bones[n]=dict(translate=tr_,scale=sc,rotate=ro);g=len(stages)
        slots[n]=dict(attachment=[dict(time=t(f0),name=stages[0])]+[dict(time=t(f0+life*j/g),name=stages[j]) for j in range(1,g)]+[dict(time=t(f0+life),name=None)],rgba=[dict(time=t(f0),color='ffffffff'),dict(time=t(f0+life*.62),color='ffffffff'),dict(time=t(f0+life),color='ffffff00')])
    for i in range(11):puff(i+1,23.6+i*1.8,15,470+40*math.sin(i*2.1),.34,1.25+.2*math.sin(i*1.7),190+9*math.sin(i*2.6),['fire_1','fire_2','fire_3'],rise=35,spin=14*math.sin(i*1.3))
    puff(12,49,17,150,.18,.55,196,['smoke_1'],rise=70,spin=-25);puff(13,53,16,95,.12,.38,186,['smoke_1'],rise=85,spin=20)
    slots['head']={'attachment':[dict(time=t(20),name='head_open'),dict(time=t(46),name='head'),dict(time=t(49),name='head_open'),dict(time=t(53),name='head')]}
    bl,bs=K.blink(55,IDLE.BLINK['eyes']);bones.update(bl);slots.update(bs)
    from active_engine import build_active
    an=build_active(sys.modules[__name__],write=False);an['bones'].update(bones);an['slots'].update(slots);K.write_anim(IDLE.PATH,ANIM,an,skel=sk);print(ANIM,L,'miệng',[round(v) for v in mouth(30)])
MOUTH=(263-640,705-286)   # concept (263, 286), gốc skeleton (640, 705)
if __name__=='__main__':main()
