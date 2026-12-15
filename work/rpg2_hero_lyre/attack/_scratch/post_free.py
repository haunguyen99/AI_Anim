NS='Hero_Rig_V3:'; C=NS+'CTL_HandSp_R'
for f in (0,1,2,35,36,40):
    for _ in range(60):
        api.set_frame(f)
        if api.current_frame()==f: break
    print(f,[round(api.get_attr(C+'.'+c),2) for c in ('tx','ty','tz','rx','ry','rz')],[round(x,1) for x in api.world_matrix(C)[12:15]])
api.set_frame(0)
print(api.save_scene('/home/ngocvb/Desktop/DataHDD/Ngoc/RPG2/Dan/Hero_Lyre_attack_V3.fv'))
