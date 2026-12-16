import time, json
NS='Hero_Rig_V3:'
api.set_playback_speed(0.1)
def sf(f):
    for _ in range(80):
        api.set_frame(f)
        if api.current_frame()==f: return
        time.sleep(0.05)
out={}
try:
    for f in (0,3,6,10,14,20,24,30,36,40):
        for _ in range(30):
            sf(f); w={n:list(api.world_matrix(NS+n)) for n in ('R_hand_sp','Root_M','Wrist_R','Wrist_L','Head_M')}
            if api.current_frame()==f: break
        out[f]=w
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
json.dump(out, open('/tmp/lyre_world_ref.json','w'))
print('ok')
