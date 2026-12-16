"""Cấu hình tách layer nhân vật tím (tóc dài). Toạ độ = điểm ảnh ảnh gốc runners_src.png."""
import numpy as np
NAME = "Purple"; XR = (148, 298)
DRAW = ["leg_B", "shoe_B", "leg_F", "shoe_F", "forearm_F", "fist_F", "grain", "body", "hair", "rim", "eye", "brow", "nose", "mouth", "forearm_B", "arm_B"]
STRAY = ["body", "leg_B", "shoe_B", "leg_F", "shoe_F", "forearm_F", "fist_F", "forearm_B", "arm_B", "grain", "hair", "rim"]
LEGS = ["leg_F", "leg_B"]
KEEP_DARK = {"brow", "mouth", "eye", "nose", "hair"}
FRONT = ["eye", "brow", "nose", "mouth", "forearm_B", "arm_B", "hair", "rim"]
BODY_BOX = (170, 56, 266, 152)
BODY_CUT = []
EYE = None
GRAIN_EXT = [(172, 48), (256, 48), (256, 70), (172, 70)]
EXT = [("leg_F", ("disc", 236, 138, 15)), ("leg_B", ("disc", 203, 144, 14)), ("forearm_F", ("disc", 248, 130, 11)), ("leg_F", [(226, 134), (250, 134), (250, 152), (226, 152)]), ("leg_B", [(195, 140), (225, 140), (225, 160), (195, 160)]), ("forearm_F", [(246, 120), (264, 120), (264, 144), (246, 144)])]
UNDER = [("leg_F", "shoe_F", 6), ("leg_B", "shoe_B", 6), ("forearm_F", "fist_F", 5), ("forearm_B", "arm_B", 5), ("hair", "arm_B", 5)]

def _body_under_rim(c, L, layer_rgb, layer_a, solid, rgb, meancol):
    # thân kéo dài lên dưới vành xô + sau tóc (phần khuất): tô màu thân trong hình nhân vật
    solid("body", c.box(168, 60, 266, 84) & c.A & ~L["body"])

EXTRA = [_body_under_rim]

def claims(c):
    P, E, B = c.poly, c.ell, c.box
    brown = (c.hue >= 5) & (c.hue <= 32) & (c.val < 0.5) & (c.sat > 0.55)
    c.claim("eye", c.dil(B(236, 86, 266, 103) & (c.val < 0.33), 1) & B(236, 86, 266, 103) & (c.val < 0.6))
    c.claim("brow", B(238, 67, 262, 85) & brown)
    c.claim("nose", E(264, 101, 5, 4))
    c.claim("mouth", P([(250, 106), (257, 104), (263, 106), (263, 116), (259, 124), (254, 125), (251, 118)]))
    arm = [(172, 111), (184, 110), (196, 112), (202, 117), (200, 123), (193, 126), (187, 126), (182, 128), (184, 134), (180, 139), (172, 143), (163, 144), (160, 138), (160, 128), (164, 119)]
    c.claim("forearm_B", P([(156, 127), (188, 127), (188, 150), (156, 150)]) & P(arm) & ~brown, grow=True)
    c.claim("arm_B", P(arm) & ~brown, grow=True)
    c.claim("grain", (c.hue >= 30) & (c.hue <= 62) & (c.sat > 0.5) & (c.val > 0.55) & B(170, 24, 262, 62))
    c.claim("rim", P([(158, 50), (274, 50), (274, 74), (236, 76), (158, 78)]))
    from scipy import ndimage as ndi
    hair = brown & B(150, 70, 238, 150)
    hair = ndi.binary_closing(hair, structure=np.ones((3, 3))) | ndi.binary_fill_holes(hair)
    hair |= c.dil(hair, 1) & (c.val < 0.8) & B(150, 70, 238, 150)          # điểm viền lẫn tím / nâu
    c.claim("hair", hair)
    c.claim("fist_F", P([(270, 118), (275, 114), (284, 113), (290, 117), (292, 125), (289, 133), (282, 135), (274, 134), (270, 128)]), grow=True)
    c.claim("forearm_F", P([(259, 132), (262, 126), (270, 125), (271, 130), (270, 135), (264, 141), (259, 141)]), grow=True)
    c.claim("shoe_F", P([(256, 160), (266, 159), (276, 163), (280, 170), (277, 180), (270, 190), (260, 197), (250, 199), (242, 197), (239, 190), (244, 182), (250, 172)]), grow=True)
    c.claim("leg_F", P([(225, 157), (245, 156), (254, 160), (260, 164), (256, 170), (248, 178), (242, 188), (238, 186), (232, 174), (224, 162)]))
    c.claim("shoe_B", P([(172, 151), (179, 152), (181, 160), (180, 172), (175, 181), (168, 184), (162, 182), (159, 176), (160, 165), (165, 155)]), grow=True)
    c.claim("leg_B", P([(182, 162), (188, 160), (200, 162), (210, 161), (212, 161), (206, 168), (198, 174), (188, 176), (182, 175), (180, 166)]))
