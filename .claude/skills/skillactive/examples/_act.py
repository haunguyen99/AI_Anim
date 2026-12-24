"""dùng chung cho 6 active: thứ tự lớp theo thời gian, ghép kênh slot, ghi anim."""
import os,sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),*['..']*3));sys.path[:0]=[os.path.join(ROOT,'tools','spine'),os.path.join(ROOT,'tools')]
import anim_kit as K
from anim_kit import spl
def order(sk,front=None,back=None,before=None):
    """offsets drawOrder: đưa nhóm `front` lên trên cùng (hoặc ngay dưới slot `before`), nhóm `back` xuống dưới cùng; giữ thứ tự trong nhóm."""
    S=[s['name'] for s in sk['slots']];front=[s for s in S if s in(front or [])];back=[s for s in S if s in(back or [])];mid=[s for s in S if s not in front and s not in back]
    if before:i=mid.index(before);new=back+mid[:i]+front+mid[i:]
    else:new=back+mid+front
    return [dict(slot=s,offset=new.index(s)-S.index(s)) for s in S if s in front or s in back]
def finish(cfg,extra_slots=None,draw=None):
    """draw: [(frame, offsets | None)]"""
    from active_engine import build_active
    an=build_active(cfg,write=False);sk=K.load(cfg.IDLE.PATH)
    for s,tl in(extra_slots or {}).items():an['slots'].setdefault(s,{}).update(tl)
    if draw:an['drawOrder']=[dict(time=K.ktime(f/30),**({'offsets':o} if o else {})) for f,o in draw]
    K.write_anim(cfg.IDLE.PATH,cfg.ANIM,an,skel=sk);print(cfg.ANIM,cfg.L,'frame ->',cfg.IDLE.PATH)
