import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "_core"))
import split_core, cfg_split
split_core.run(cfg_split, HERE, os.path.join(HERE, "src", "runners_src.png"))
