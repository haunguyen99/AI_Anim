import time
f0=api.current_frame()
def cost(tag):
    t=time.time(); n=0
    for r in range(3):
        for f in range(0,41):
            api.set_frame(f); api.world_matrix('Hero_Rig_V3:Wrist_R'); n+=1
    print(tag,'ms/frame: %.1f' % (1000*(time.time()-t)/n))
cost('2 layer bật')
api.set_layer_mute(1, True)
try: cost('mute layer1')
finally:
    api.set_layer_mute(1, False)
cost('2 layer bật lại')
api.set_frame(f0)
