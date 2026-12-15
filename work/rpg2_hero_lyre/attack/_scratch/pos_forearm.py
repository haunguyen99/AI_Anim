import math,time
NS='Hero_Rig_V3:'
api.set_playback_speed(0.1)
try:
    for f in (6,9,10,11,12,16,20,25):
        for _ in range(60):
            api.set_frame(f)
            if api.current_frame()==f:
                d=api.mesh_data(NS+'Vk_t2_Lyre_lv1')['positions']; e=api.world_matrix(NS+'Elbow_R')[12:15]; w=api.world_matrix(NS+'Wrist_R')[12:15]
                if api.current_frame()==f: break
        c=[(min(a)+max(a))/2 for a in (d[0::3],d[1::3],d[2::3])]; mid=[(e[i]+w[i])/2 for i in range(3)]
        print(f,'lyre centre',[round(x) for x in c],'forearm mid',[round(x) for x in mid],'dist',round(math.dist(c,mid)))
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
print(api.save_scene('/home/ngocvb/Desktop/DataHDD/Ngoc/RPG2/Dan/Hero_Lyre_attack_V3.fv'))
