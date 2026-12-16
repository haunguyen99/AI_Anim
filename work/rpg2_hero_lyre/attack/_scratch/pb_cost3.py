import time
f0=api.current_frame(); t=time.time(); n=0
for r in range(3):
    for f in range(0,41):
        api.set_frame(f); n+=1
print('9880 chỉ set_frame ms/frame: %.1f' % (1000*(time.time()-t)/n)); api.set_frame(f0)
