"""Mẫu rig người đứng cầm kiếm + khiên (55 xương, 8 lưới, IK hai chân), rig của idle được duyệt 2026-12-23.
Bộ máy: tools/spine/rig_kit.py. Chép sang thư mục anim (đặt tên rig_cfg.py), sửa ROOT cho đúng số cấp thư mục, đổi LAYERS + toạ độ khớp
theo concept mới (toạ độ pixel concept, y xuống), rồi chạy:  .venv/Scripts/python.exe -I <thư mục anim>/rig_cfg.py
Tên layer theo skill /tachlayer. Thứ tự slot = thứ tự layer trong PSD."""
import os,sys
ROOT=os.environ.get('AI_ANIM_ROOT') or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),*['..']*4))
sys.path.insert(0,os.path.join(ROOT,'tools','spine'))
from rig_kit import Rig,build,mix,smoothstep as sm
PATH=os.environ.get('ANIM_KIT_PATH') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'skeleton.json')
LAYERS=os.environ.get('RIG_LAYERS') or os.path.join(ROOT,'work/asset_split/<doc>/export/<ten>_layers')
SIZE,ORIGIN=(1226,1283),(640,1262)
BONES=[('root',None,ORIGIN,None,None),
('foot_R_ctrl','root',(424,1092),None,None),('foot_L_ctrl','root',(802,1098),None,None),
('hip','root',(676,735),None,None),
('thigh_R','hip',(628,768),(506,926),None),('shin_R','thigh_R',(506,926),(424,1092),None),
('thigh_L','hip',(732,770),(790,932),None),('shin_L','thigh_L',(790,932),(802,1098),None),
('skirt_R','hip',(560,770),(480,890),None),('skirt_L','hip',(800,775),(840,890),None),('skirt_M','hip',(690,790),(690,985),None),
('tabard1','hip',(685,745),(688,850),None),('tabard2','tabard1',(688,850),(690,950),None),
('spine','hip',(676,735),(672,610),None),('chest','spine',(672,610),(655,435),None),
('cape_M1','chest',(660,470),(645,650),'noScale'),('cape_M2','cape_M1',(645,650),(620,860),None),('cape_M3','cape_M2',(620,860),(600,1090),None),
('cape_R1','chest',(590,480),(440,640),'noScale'),('cape_R2','cape_R1',(440,640),(290,790),None),('cape_R3','cape_R2',(290,790),(160,980),None),
('cape_L1','chest',(740,480),(830,680),'noScale'),('cape_L2','cape_L1',(830,680),(900,880),None),('cape_L3','cape_L2',(900,880),(955,1110),None),
('arm_L1','chest',(766,486),(812,592),'noScale'),('arm_L2','arm_L1',(812,592),(922,646),None),('shield','arm_L2',(922,646),None,None),
('arm_R1','chest',(570,480),(503,582),'noScale'),('arm_R2','arm_R1',(503,582),(350,580),None),('hand_R','arm_R2',(350,580),(297,562),None),('sword','hand_R',(297,562),(110,40),None),
('pauldron_R','chest',(590,460),(480,520),'noScale'),
('neck','chest',(655,435),(652,412),'noScale'),
('head','neck',(652,412),None,None),
('braid1','head',(490,405),(413,520),None),('braid2','braid1',(413,520),(376,655),None),('braid3','braid2',(376,655),(334,782),None),('braid4','braid3',(334,782),(300,930),None),
('hair_R1','head',(385,285),(325,345),None),('hair_R2','hair_R1',(325,345),(352,388),None),
('hair_S1','head',(425,310),(372,385),None),('hair_S2','hair_S1',(372,385),(400,440),None),
('hair_E1','head',(480,315),(518,375),None),('hair_E2','hair_E1',(518,375),(480,434),None),
('hair_L1','head',(808,295),(862,340),None),('hair_L2','hair_L1',(862,340),(822,385),None),
('side_L1','head',(768,285),(790,365),None),('side_L2','side_L1',(790,365),(772,435),None),
('eye_R','head',(566,304),None,None),('iris_R','eye_R',(571,304),None,None),('eye_L','head',(721,287),None,None),('iris_L','eye_L',(717,282),None,None),
('brow_R','head',(556,245),None,None),('brow_L','head',(721,224),None,None),('mouth','head',(664,347),None,None)]
FACE=98.5   # góc dọc mặt = vuông góc đường nối hai mắt
ANGLE={n:FACE for n in('head','eye_R','iris_R','eye_L','iris_L','brow_R','brow_L','mouth')}
RIG=Rig(BONES,ORIGIN,ANGLE,{'head':300})
chain=RIG.chain
# ---- weight: hàm(điểm concept) -> {xương: w}
def w_cape(p):return RIG.chains(p,[[f'cape_{c}{i}' for i in(1,2,3)] for c in'RML'],'chest')
def w_braid(p):return mix([(1,chain(p,['braid1','braid2','braid3','braid4'],'head')[0])])
def w_side(p):return mix([(1,chain(p,['side_L1','side_L2'],'head')[0])])
def w_hair(p):   # mỗi lọn đuôi một vùng, ngoài vùng = cứng theo đầu
    x,y=p
    for c,ok in(('R',x<362 and y>255 or(x<385 and y>300)),('S',352<=x<452 and y>300),('E',452<=x<570 and y>315),('L',x>800 and y>280)):
        if ok:
            w,d=chain(p,[f'hair_{c}1',f'hair_{c}2'],'head');k=1-sm(24,46,d);return mix([(k,w),(1-k,{'head':1})])
    return {'head':1.}
def w_skirt(p):
    x,y=p;v=sm(765,890,y);g={'skirt_R':1-sm(530,640,x),'skirt_L':sm(740,820,x)};g['skirt_M']=max(0,1-g['skirt_R']-g['skirt_L']);return mix([(1-v,{'hip':1}),(v,g)])
def w_tab(p):return mix([(1,chain(p,['tabard1','tabard2'],'hip')[0])])
def w_waist(p):v=1-sm(640,745,p[1]);return mix([(1-v,{'hip':1}),(v,{'spine':1})])
MESH=dict(cape=(w_cape,3.5,95,85,'chest'),braid=(w_braid,3,60,46,'head'),hair_front=(w_hair,3,48,60,'head'),hair_side_L=(w_side,2.2,34,26,'head'),
 skirt_front=(w_skirt,3,70,55,'hip'),skirt_back=(w_skirt,3.5,80,65,'hip'),tabard=(w_tab,2.5,60,48,'hip'),waist=(w_waist,3,70,55,'hip'))
BIND=dict(hair_back='head',arm_L_upper='arm_L1',arm_L_fore='arm_L2',boot_R_back='foot_R_ctrl',boot_L_back='foot_L_ctrl',boot_R='foot_R_ctrl',boot_L='foot_L_ctrl',shin_R='shin_R',shin_L='shin_L',thigh_R='thigh_R',thigh_L='thigh_L',torso_back='chest',upper_arm_R='arm_R1',torso='chest',belt='hip',tasset='hip',pouch='hip',cape_collar='chest',pauldron_R='pauldron_R',button='chest',hand_R_palm='hand_R',sword='sword',grip_shadow='hand_R',hand_R_fingers='hand_R',forearm_R='arm_R2',head='head',eye_white_R='eye_R',iris_R='iris_R',lash_R='eye_R',eye_white_L='eye_L',iris_L='iris_L',lash_L='eye_L',mouth_open='mouth',brow_R='brow_R',brow_L='brow_L',shield='shield')
SWAP=dict(lash_R=['eye_closed_R'],lash_L=['eye_closed_L'])
IK=[('leg_R_ik','thigh_R','shin_R','foot_R_ctrl'),('leg_L_ik','thigh_L','shin_L','foot_L_ctrl')]
if __name__=='__main__':build(sys.modules[__name__])
