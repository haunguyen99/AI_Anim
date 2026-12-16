import time, math
NS='Hero_Rig_V3:'; C=NS+'CTL_HandSp_R'
api.set_playback_speed(0.1)
def sf(f):
    for _ in range(80):
        api.set_frame(f)
        if api.current_frame()==f: return
        time.sleep(0.05)
P={}
try:
    for f in range(0,41):
        for _ in range(30):
            sf(f); w=api.world_matrix(C)
            if api.current_frame()==f: break
        P[f]=w[12:15]
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
sp=[math.dist(P[f],P[f-1]) for f in range(1,41)]
print('speed cm/f', [round(s,1) for s in sp])
print('min y', round(min(p[1] for p in P.values()),1))
