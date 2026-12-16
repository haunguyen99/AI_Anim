import os
print(api.frame_range())
raw='/tmp/lyre_attack_raw.fbx'
api.set_frame(0)
print(api.export_scene(raw,'fbx_ascii',False,0,40,30))
print(os.path.getsize(raw))
