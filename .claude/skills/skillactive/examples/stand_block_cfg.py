"""Mẫu active ĐỠ ĐÒN bằng khiên, nhân vật đứng quay 3/4 (duyệt bản 3, 2026-12-23). Chép cùng _act.py: _act.py đặt ở thư mục cha của thư mục anim.
Đỡ đòn bằng khiên, 56F: thấy đòn F0-5, khiên che người F9, trúng đòn F14 (bị đẩy lùi, chân trượt), ghìm F18-29, hất khiên F33, về thế.
Tay khiên giải IK bằng mã theo đường cổ tay (concept px) nên khiên đi đúng chỗ, tay khuất sau khiên."""
import math,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.dirname(HERE),HERE]
import _act;from _act import K,spl
import idle_cfg as IDLE
from anim_kit import Chain,ss
from idle_engine import IdleModel
ANIM='block';L=56;K_SCALE=L/72;HIT=14;E=(L,0);Z=spl([(0,0),E]);OX,OY=640,1262
BLEND=dict(base=(16,56),env=(900,901),phys=(0,5,54,72),stiff=(0,8,52,68))
sk=K.load(IDLE.PATH);B={b['name']:b for b in sk['bones']};m=IdleModel(IDLE,sk);rig=m.rig
sh=lambda a,p,d:(lambda f:0. if f<HIT else a*math.exp(-(f-HIT)/d)*math.sin(2*math.pi*(f-HIT)/p)*(1-ss(30,36,f)))      # rung tắt dần sau va chạm
S=lambda k,*r:(lambda g:(lambda f:g(f)+sum(x(f) for x in r)))(spl(k))
CORE={'spine':S([(0,0),(5,1.5),(9,-3),(13,-4),(16.5,4),(21,1.5),(29,1),(33,-4),(42,.5),E]),'chest':S([(0,0),(5,2),(9,-4),(13,-5),(17,6),(22,2.5),(29,1.5),(33.5,-5),(43,.6),E],sh(1.2,5,6))}
HIPX=S([(0,0),(5,-10),(10,10),(13,14),(17,-44),(22,-38),(29,-34),(34,2),(43,-3),E]);HIPY=S([(0,0),(5,-6),(10,-30),(13,-32),(16.5,-46),(22,-38),(29,-40),(34,-24),(43,1),E])
ACT_ROT={**CORE,'neck':S([(0,0),(9,-3),(13,-3),(17,3),(29,0),E]),'head':S([(0,0),(5,3),(10,-5),(13,-6),(17,8),(22,-2),(29,-3),(34,4),(44,-1),E],sh(1.4,5,6)),
 'pauldron_R':S([(0,0),(12,4),(18,-2),(28,2),(38,-1),E])}
# v3: tay kiếm đặt theo góc THẾ GIỚI (trừ phần thân xoay): hạ kiếm một nhịp, giữ, va chạm chỉ nhún nhẹ, về một nhịp. Không để tay ăn cú giật của ngực
_core=lambda f:sum(spl(k)(f) for k in([(0,0),(5,1.5),(9,-3),(13,-4),(16.5,4),(21,1.5),(29,1),(33,-4),(42,.5),E],[(0,0),(5,2),(9,-4),(13,-5),(17,6),(22,2.5),(29,1.5),(33.5,-5),(43,.6),E]))+sh(1.2,5,6)(f)
_A=spl([(0,0),(12,7),(18,9),(28,7),(43,-1.5),E]);_F=spl([(0,0),(13,15),(19,18),(29,14),(44,-2),E]);_K=spl([(0,0),(14,21),(20,26),(30,20),(45,-3),E])      # bắp, cẳng, bàn tay + kiếm (đốt sau trễ 1F)
ACT_ROT.update({'arm_R1':lambda f:_A(f)-_core(f)*.8,'arm_R2':lambda f:_F(f)-_A(f),'hand_R':lambda f:_K(f)-_F(f)})
FS=S([(0,0),(HIT,0),(18,-24),(37,-24),(44,0),E]);FS2=S([(0,0),(HIT,0),(18,-24),(43,-24),(50,0),E])
ACT_TR={'hip':(HIPX,HIPY),'foot_R_ctrl':(FS,S([(0,0),(37,0),(40.5,9),(44,0),E])),'foot_L_ctrl':(FS2,S([(0,0),(43,0),(46.5,9),(50,0),E])),'chest':(S([(0,0),(10,-4),(17,-7),(29,-4),(35,2),E]),Z)}
bz=spl([(0,0),(10,-5),(14,-8),(26,-7),(36,-3),E]);ACT_TR.update({'brow_R':(bz,Z),'brow_L':(bz,Z)})
# --- tay khiên: cổ tay (concept) trong hệ toạ độ thế giới, cộng theo thân
WX=spl([(0,922),(5,930),(9.5,848),(13,852),(15.5,800),(19,806),(29,812),(33,905),(38,935),(46,924),(L,922)]);WY=spl([(0,646),(5,640),(9.5,560),(13,556),(15.5,574),(19,570),(29,572),(33,566),(38,610),(46,642),(L,646)])
SR=spl([(0,0),(5,-3),(9.5,8),(13,9),(15.5,18),(19,11),(29,10),(33,-7),(41,-2),E]);JR=sh(2.2,4,5);JX=sh(-5,4,5)
setup=lambda b:rig.fk(lambda n,f:0,lambda n,f:(0,0))(b,0,{})
base=lambda f:(lambda w:w)(ss(16*K_SCALE,56*K_SCALE,f))
def idle_rot(b,f):w=base(f);return m.rot(b,f)*(1-w)+m.rot(b,f-L)*w
def idle_tr(b,f):w=base(f);return tuple(m.translate(b,f)[i]*(1-w)+m.translate(b,f-L)[i]*w for i in(0,1))
def fk(b,f):
    return rig.fk(lambda n,x:idle_rot(n,x)+(CORE[n](x) if n in CORE else 0),lambda n,x:tuple(idle_tr(n,x)[i]+(ACT_TR[n][i](x) if n in ACT_TR else 0) for i in(0,1)))(b,f,{})
l1,l2=B['arm_L1']['length'],B['shield']['x'];S0,E0,W0=setup('arm_L1'),setup('arm_L2'),setup('shield');sg=1 if (W0[0]-S0[0])*(E0[1]-S0[1])-(W0[1]-S0[1])*(E0[0]-S0[0])>0 else -1
D={};last={}
un=lambda v,p:v+360*round((p-v)/360)
for f in range(L+1):
    a=fk('arm_L1',f);x=WX(f)-OX+HIPX(f)*.55+JX(f);y=OY-WY(f)+HIPY(f)*.7;w=ss(0,4,f)*(1-ss(48,L,f))
    dx,dy=x-a[0],y-a[1];d0=math.hypot(dx,dy);d=min(max(d0,abs(l1-l2)+8),l1+l2-.5);A=math.acos((l1*l1+d*d-l2*l2)/(2*l1*d));w1=math.atan2(dy,dx)+sg*A;ex,ey=a[0]+l1*math.cos(w1),a[1]+l1*math.sin(w1);w2=math.atan2(a[1]+dy*d/d0-ey,a[0]+dx*d/d0-ex);w1,w2=math.degrees(w1),math.degrees(w2)
    pc=a[2]-B['arm_L1'].get('rotation',0)-idle_rot('arm_L1',f);v={'arm_L1':w1-pc-B['arm_L1'].get('rotation',0)-idle_rot('arm_L1',f),'arm_L2':w2-w1-B['arm_L2'].get('rotation',0)-idle_rot('arm_L2',f)}
    v['shield']=W0[2]+SR(f)+JR(f)-w2-B['shield'].get('rotation',0)-idle_rot('shield',f)
    for k in v:last[k]=v[k]=un(v[k],last.get(k,0));v[k]=v[k]*w
    D[f]=v;D[f]['_w']=(x,y)
tab=lambda k:(lambda f:(lambda i,u:D[i][k]*(1-u)+D[min(L,i+1)][k]*u)(int(min(max(f,0),L)),min(max(f,0),L)%1))
ACT_ROT.update({k:tab(k) for k in('arm_L1','arm_L2','shield')})
ACT_SCALE={'mouth':lambda f,a,b:(a*(1+spl([(0,0),(9,-.45),(14,-.62),(28,-.5),(33,.25),(40,.1),E])(f)),b),'shield':lambda f,a,b:(lambda k:(a*k,b*k))(1+spl([(0,0),(9.5,.07),(14,.07),(29,.06),(33,.12),(42,0),E])(f))}
# gối: nhân vật quay phải nên gối phải phải gập về PHẢI (trước mặt); dáng đứng gối hơi lệch trái -23 px. KX = độ lệch gối muốn có, đi mượt qua 0
# (chân duỗi thẳng) rồi mới đảo chiều IK, nên không nhảy. Độ chùng ~ bình phương độ lệch; scaleX đùi (ống ăn theo) = co ngắn phối cảnh.
KX={'R':spl([(0,-23),(9,44),(17,52),(29,46),(40,30),(L,-23)]),'L':spl([(0,23),(10,48),(17,54),(30,50),(L,23)])}
def leg(s):
    a,b=B[f'thigh_{s}']['length'],B[f'shin_{s}']['length'];sl=a+b-math.dist(setup(f'thigh_{s}')[:2],setup(f'foot_{s}_ctrl')[:2])
    return [(math.dist(fk(f'thigh_{s}',f)[:2],fk(f'foot_{s}_ctrl',f)[:2])+max(sl*(KX[s](f)/23)**2,.02))/(a+b) for f in range(L+1)]
for _s in 'RL':
    _t=leg(_s);_t=[x/_t[0] for x in _t];ACT_SCALE['thigh_'+_s]=(lambda t:lambda f,x,y:(x*(t[int(f)]*(1-f%1)+t[min(L,int(f)+1)]*(f%1)),y))(_t)
FLIP=[f for f in range(1,L+1) if (KX['R'](f)>0)!=(KX['R'](f-1)>0)]
CHAINS=[]
for c in IDLE.CHAINS:
    n=c.bones[0];hz,z,lim=(1.2,.7,34) if n.startswith('cape') else (1.5,.7,32) if n.startswith('braid') else (2.0,1.,9) if n.startswith(('hair','side')) else (1.8,.8,22)
    CHAINS.append(Chain(c.bones,c.hz,c.zeta,c.amp,c.ph,c.wdir,hz_act=hz,zeta_act=z,lim=lim))
EYES_CLOSED=dict(e0=HIT,e1=20,eyes=IDLE.EYES,brows=[],dx=-3.)
def fx_image():
    from PIL import Image,ImageDraw,ImageFilter
    p=HERE+'/images/hit_flash.png';N=480;q=2;g=Image.new('L',(N*q,N*q));d=ImageDraw.Draw(g);c=N*q/2
    for i in range(12):
        a=math.radians(i*30+(7 if i%2 else 0));r=(225 if i%3==0 else 150 if i%2 else 190)*q;w=(15 if i%3==0 else 9)*q;d.polygon([(c+math.cos(a)*r,c-math.sin(a)*r),(c+math.cos(a+1.57)*w,c-math.sin(a+1.57)*w),(c+math.cos(a-1.57)*w,c-math.sin(a-1.57)*w)],fill=255)
    d.ellipse([c-52*q,c-52*q,c+52*q,c+52*q],fill=255);core=g.resize((N,N));gl=core.filter(ImageFilter.GaussianBlur(16)).point(lambda v:min(255,int(v*1.5)));im=Image.composite(Image.new('RGB',(N,N),(255,250,225)),Image.new('RGB',(N,N),(255,190,80)),core);im.putalpha(Image.composite(core,gl.point(lambda v:int(v*.7)),core));im.save(p);return N
def main():
    if 'fx_hit' not in B:sk['bones'].append(dict(name='fx_hit',parent='root'));sk['slots'].append(dict(name='fx_hit',bone='fx_hit',blend='additive'))
    N=fx_image();sk['skins'][0]['attachments']['fx_hit']={'hit_flash':dict(width=N,height=N)}
    from active_engine import build_active
    an=build_active(sys.modules[__name__],write=False);t=lambda f:K.ktime(f/30);x,y=D[HIT]['_w'];x+=95;y+=70
    kk=lambda f,**v:dict(time=t(f),**v);an['bones']['fx_hit']=dict(translate=[dict(x=round(x),y=round(y))]+[kk(HIT+i,x=round(D[HIT+i]['_w'][0]+95-4*i),y=round(D[HIT+i]['_w'][1]+70)) for i in range(7)],scale=[kk(HIT,x=.5,y=.5),kk(HIT+1,x=1.05,y=1.05),kk(HIT+5,x=1.2,y=1.2)],rotate=[kk(HIT,value=0),kk(HIT+5,value=14)])
    an['slots']['fx_hit']={'attachment':[kk(HIT,name='hit_flash'),kk(HIT+5,name=None)],'rgba':[kk(HIT,color='ffffffff'),kk(HIT+1,color='ffffffff'),kk(HIT+5,color='ffffff00')]}
    for s_ in 'RL':   # giảm key mặc định (sai số 0,003 ~ 1 px) đủ làm gối nhảy 34 px lúc chân gần duỗi thẳng: dùng sai số nhỏ, đoạn đảo gối key từng frame
        q=[ACT_SCALE['thigh_'+s_](f,1.,1.)[0] for f in range(L+1)];ex=set(range(0,9))|set(range(FLIP[1]-3,FLIP[1]+4))
        ks=K.curve_keys([q,[1.]*(L+1)],['x','y'],.0004);have={round(k.get('time',0)*30) for k in ks};keep=[(round(k.get('time',0)*30),k) for k in ks if round(k.get('time',0)*30) not in ex]
        keep+=[(f,dict(**({'time':t(f)} if f else {}),x=round(q[f],5),y=1)) for f in ex];keep.sort(key=lambda z:z[0])
        for (f0,k0),(f1,_) in zip(keep,keep[1:]):
            if f0 not in ex and f1 in ex:k0.pop('curve',None)
        an['bones']['thigh_'+s_]['scale']=[k for _,k in keep]
    an['ik']={'leg_R_ik':[dict(bendPositive=True),dict(time=t(FLIP[0]),bendPositive=False),dict(time=t(FLIP[1]),bendPositive=True)]};print('đảo gối ở F',FLIP)
    K.write_anim(IDLE.PATH,ANIM,an,skel=sk);print(ANIM,L)
if __name__=='__main__':main()
