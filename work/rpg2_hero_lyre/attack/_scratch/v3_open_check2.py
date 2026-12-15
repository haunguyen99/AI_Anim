import time
NS='Hero_Rig_V3:'
print('frame', api.current_frame(), api.current_frame())
for c in ('tx','ty','tz','rx','ry','rz'):
    print('ctl',c,[ (round(k[0],1),round(k[1],1)) if isinstance(k,(list,tuple)) else k for k in api.list_keys(NS+'CTL_HandSp_R.'+c)])
print('grp tx',api.list_keys(NS+'CTL_HandSp_R_grp.tx'))
print('range', [a for a in dir(api) if 'range' in a.lower()])
