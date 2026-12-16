"""Cấu hình rig nhân vật tím (tóc dài, chuỗi xương tóc 3 đốt)."""
OX, OY = 225.0, 203.0
SKEL = (-85, -5, 150, 160)
def make(h):
    f = h.face
    BONES = [
        ("root", None, (225, 203), (225, 193)),
        ("hip", "root", (225, 152), (225, 134)),
        ("body", "hip", (225, 134), (225, 68)),
        ("grain", "body", (215, 52), (215, 30)),
        f("eye", "body", (251, 92)), f("brow", "body", (250, 76)), f("nose", "body", (264, 102)), f("mouth", "body", (256, 114)),
        ("hair1", "body", (200, 78), (192, 100)), ("hair2", "hair1", (192, 100), (182, 122)), ("hair3", "hair2", (182, 122), (168, 142)),
        ("upper_B", "body", (195, 118), (163, 128)), ("forearm_B", "upper_B", (163, 128), (174, 140)),
        ("arm_F", "body", (247, 130), (268, 126)), ("hand_F", "arm_F", (268, 126), (282, 123)),
        ("thigh_F", "hip", (236, 138), (246, 186)), ("foot_F", "thigh_F", (246, 186), (272, 176)),
        ("thigh_B", "hip", (203, 144), (183, 168)), ("foot_B", "thigh_B", (183, 168), (166, 178)),
    ]
    C = h.chain
    LAYERS = {
        "leg_B": ("thigh_B", "mesh", C("thigh_B", "foot_B", 6)), "shoe_B": ("foot_B", "mesh", C("thigh_B", "foot_B", 3)),
        "leg_F": ("thigh_F", "mesh", C("thigh_F", "foot_F", 6)), "shoe_F": ("foot_F", "mesh", C("thigh_F", "foot_F", 3)),
        "forearm_F": ("arm_F", "mesh", C("arm_F", "hand_F", 5)), "fist_F": ("hand_F", "mesh", C("arm_F", "hand_F", 3)),
        "body": ("body", "mesh", h.vband(110, 148, "body", "hip")),
        "rim": ("body", "mesh", h.vband(110, 148, "body", "hip")),
        "hair": ("hair1", "mesh", h.chainN(["hair1", "hair2", "hair3"], 7)),
        "forearm_B": ("forearm_B", "mesh", C("upper_B", "forearm_B", 8)), "arm_B": ("upper_B", "mesh", C("upper_B", "forearm_B", 8)),
        "grain": ("grain", "region", None), "eye": ("eye", "region", None), "mouth": ("mouth", "region", None),
        "nose": ("nose", "region", None), "brow": ("brow", "region", None),
    }
    return BONES, LAYERS
