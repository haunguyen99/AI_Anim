import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "_core"))
import rig_core, cfg_rig
out = os.path.join(HERE, "Purple.json")
if os.path.exists(out) and not os.environ.get("REBUILD"):
    sys.exit("Purple.json đã có (có thể người dùng đã sửa trên Spine Live): đặt REBUILD=1 để dựng lại")
rig_core.build(cfg_rig, HERE, out)
