import time, json, sys
NS='Hero_Rig_V3:'
NODES=('Wrist_R','Wrist_L','Head_M','Root_M','R_hand_sp','Elbow_R','Elbow_L','Chest_M','Ankle_L','Ankle_R','IndexFinger1_R','MiddleFinger2_L')
api.set_playback_speed(0.1)
def sf(f):
    for _ in range(80):
        api.set_frame(f)
        if api.current_frame()==f: return
        time.sleep(0.05)
out={}
try:
    for f in (0,4,8,12,16,20,24,28,32,36,40):
        for _ in range(30):
            sf(f); w={n:list(api.world_matrix(NS+n))[12:15] for n in NODES}
            if api.current_frame()==f: break
        out[f]=w
finally:
    api.set_playback_speed(1.0)
json.dump(out, open('/tmp/lyr_dump_%s.json' % ('before'),'w'))
print('layers',api.layers(),'active',api.active_layer())
