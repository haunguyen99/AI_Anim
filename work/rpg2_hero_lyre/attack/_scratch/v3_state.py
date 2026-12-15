NS='Hero_Rig_V3:'
print('range',api.frame_range(),'cf',api.current_frame())
C=NS+'CTL_HandSp_R'
print('lyre keys',{c:len(api.list_keys(C+'.'+c)) for c in ('tx','rx')}, api.list_keys(C+'.tx')[:12])
for f in (0,6,20,28,40):
    api.set_frame(f); print(f,'root',[round(x,1) for x in api.world_matrix(NS+'Root_M')[12:15]],'footL',[round(x,1) for x in api.world_matrix(NS+'Ankle_L')[12:15]],'lyre',[round(api.get_attr(C+'.'+c),1) for c in ('tx','ty','tz','rx','ry','rz')])
api.set_frame(0)
