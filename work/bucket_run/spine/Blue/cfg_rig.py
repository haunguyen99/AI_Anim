"""Cấu hình rig nhân vật xanh dương (tai nghe). Toạ độ nguồn = điểm ảnh ảnh gốc."""
OX, OY = 68.0, 200.0
SKEL = (-66, -5, 142, 165)
def make(h):
    f = h.face
    BONES = [
        ("root", None, (68, 200), (68, 190)),
        ("hip", "root", (70, 152), (70, 134)),
        ("body", "hip", (70, 134), (70, 70)),
        ("grain", "body", (68, 66), (68, 44)),
        f("hp", "body", (62, 105)),
        f("eye", "body", (99, 105)), f("pupil", "eye", (107, 105)), f("brow", "body", (101, 85)),
        f("nose", "body", (114, 109)), f("mouth", "body", (108, 123)),
        ("upper_B", "body", (46, 121), (18, 132)), ("forearm_B", "upper_B", (18, 132), (28, 141)),
        ("arm_F", "body", (96, 137), (118, 132)), ("hand_F", "arm_F", (118, 132), (130, 131)),
        ("thigh_F", "hip", (88, 138), (96, 182)), ("foot_F", "thigh_F", (96, 182), (120, 176)),
        ("thigh_B", "hip", (58, 142), (40, 166)), ("foot_B", "thigh_B", (40, 166), (24, 178)),
    ]
    C = h.chain
    LAYERS = {
        "leg_B": ("thigh_B", "mesh", C("thigh_B", "foot_B", 6)), "shoe_B": ("foot_B", "mesh", C("thigh_B", "foot_B", 3)),
        "leg_F": ("thigh_F", "mesh", C("thigh_F", "foot_F", 6)), "shoe_F": ("foot_F", "mesh", C("thigh_F", "foot_F", 3)),
        "forearm_F": ("arm_F", "mesh", C("arm_F", "hand_F", 5)), "fist_F": ("hand_F", "mesh", C("arm_F", "hand_F", 3)),
        "body": ("body", "mesh", h.vband(108, 146, "body", "hip")),
        "forearm_B": ("forearm_B", "mesh", C("upper_B", "forearm_B", 8)), "arm_B": ("upper_B", "mesh", C("upper_B", "forearm_B", 8)),
        "grain": ("grain", "region", None), "hp_band": ("hp", "region", None), "hp_cup": ("hp", "region", None),
        "eye": ("eye", "region", None), "pupil": ("pupil", "region", None), "mouth": ("mouth", "region", None),
        "nose": ("nose", "region", None), "brow": ("brow", "region", None),
    }
    return BONES, LAYERS
