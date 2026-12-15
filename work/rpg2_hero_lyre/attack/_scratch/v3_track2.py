import time,json,math
NS='Hero_Rig_V3:'
api.set_playback_speed(0.1)
def rd(f,fn):
    for _ in range(80):
        api.set_frame(f)
        if api.current_frame()==f:
            v=fn()
            if api.current_frame()==f: return v
        time.sleep(0.02)
    raise RuntimeError('frame')
P=lambda n:[round(x,1) for x in api.world_matrix(NS+n)[12:15]]
rows={}
try:
    for f in range(0,41):
        rows[f]=rd(f,lambda:{'wr':P('Wrist_R'),'wl':P('Wrist_L'),'head':P('Head_M'),'root':P('Root_M'),'fl':P('Ankle_L'),'fr':P('Ankle_R'),'chest':P('Chest_M')})
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
print('JSON'+json.dumps(rows))
for f in range(0,41,2): print(f,'root',rows[f]['root'],'footL',rows[f]['fl'],'footR',rows[f]['fr'],'head',rows[f]['head'])
mx=0
for k in ('fl','fr','root'):
    sp=[math.dist(rows[f][k],rows[f-1][k]) for f in range(1,41)]
    print(k,'max step cm/frame',round(max(sp),1),'at',sp.index(max(sp))+1)
