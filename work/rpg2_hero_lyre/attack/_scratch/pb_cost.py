import time
f0=api.current_frame()
t=time.time(); n=0
for r in range(3):
    for f in range(0,41):
        api.set_frame(f); api.world_matrix('Hero_Rig_V3:Wrist_R'); n+=1
dt=time.time()-t
print('ms/frame set+eval: %.1f' % (1000*dt/n), ' (30fps cần < 33 ms)')
api.set_frame(f0)
