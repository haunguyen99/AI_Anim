"""Cấu hình tách layer nhân vật xanh dương (tai nghe). Toạ độ = điểm ảnh ảnh gốc runners_src.png."""
import numpy as np, cv2
NAME = "Blue"; XR = (6, 146)
DRAW = ["leg_B", "shoe_B", "leg_F", "shoe_F", "forearm_F", "fist_F", "grain", "body", "hp_band", "hp_cup", "eye", "pupil", "mouth", "nose", "brow", "forearm_B", "arm_B"]
STRAY = ["body", "leg_B", "shoe_B", "leg_F", "shoe_F", "forearm_F", "fist_F", "forearm_B", "arm_B", "grain", "hp_band"]
LEGS = ["leg_F", "leg_B"]
KEEP_DARK = {"brow", "pupil", "mouth", "eye", "nose", "hp_band", "hp_cup"}
FRONT = ["pupil", "eye", "brow", "nose", "mouth", "forearm_B", "arm_B", "hp_cup", "hp_band"]
BODY_BOX = (30, 40, 125, 150)
BODY_CUT = []
EYE = ("eye", "pupil")
GRAIN_EXT = [(30, 60), (104, 60), (104, 90), (30, 90)]
EXT = [("leg_F", ("disc", 88, 138, 13)), ("leg_B", ("disc", 58, 142, 12)), ("forearm_F", ("disc", 98, 137, 10)), ("leg_F", [(72, 128), (100, 128), (100, 152), (74, 152)]), ("leg_B", [(48, 140), (82, 140), (82, 160), (48, 160)]), ("forearm_F", [(92, 124), (112, 124), (112, 148), (92, 148)])]
UNDER = [("leg_F", "shoe_F", 6), ("leg_B", "shoe_B", 6), ("forearm_F", "fist_F", 5), ("forearm_B", "arm_B", 5)]

def claims(c):
    P, E, B = c.poly, c.ell, c.box
    dark = c.val < 0.45
    c.claim("pupil", E(107, 105, 5, 8) & (c.val < 0.25))
    white_zone = E(99, 105, 10, 12)
    c.claim("eye", white_zone & ~((c.hue > 195) & (c.hue < 215) & (c.sat > 0.9) & (c.val > 0.9)))   # lòng trắng (bóng xanh nhạt) không phải thân
    c.claim("brow", B(86, 78, 116, 94) & dark & (c.hue > 190) & (c.hue < 225), )
    c.claim("nose", E(114, 109, 7, 7))
    c.claim("mouth", P([(102, 115), (113, 114), (117, 117), (115, 126), (111, 131), (105, 131), (102, 124)]))
    # cánh tay trước (đè lên thân): cẳng tay + nắm đấm
    c.claim("forearm_B", P([(10, 130), (36, 130), (36, 150), (10, 150)]) & P([(24, 116), (32, 114), (42, 114), (50, 116), (50, 124), (44, 130), (38, 132), (34, 131), (34, 136), (32, 143), (26, 146), (18, 145), (12, 141), (12, 134), (15, 127), (18, 121)]), grow=True)
    c.claim("arm_B", P([(24, 116), (32, 114), (42, 114), (50, 116), (50, 124), (44, 130), (38, 132), (34, 131), (34, 136), (32, 143), (26, 146), (18, 145), (12, 141), (12, 134), (15, 127), (18, 121)]), grow=True)
    cup = E(62, 105, 22, 22)
    c.claim("hp_cup", cup)
    band = P([(50, 85), (49, 66), (52, 52), (58, 44), (68, 39), (82, 39), (93, 44), (99, 53), (98, 61), (92, 58), (86, 51), (78, 47), (72, 50), (68, 58), (66, 70), (67, 86)]) & (c.rgb[..., 0] < 120)
    c.claim("hp_band", band)
    c.claim("fist_F", P([(120, 127), (124, 123), (132, 123), (137, 128), (138, 135), (134, 141), (126, 143), (120, 141)]), grow=True)
    c.claim("forearm_F", P([(109, 137), (112, 132), (118, 127), (120, 127), (120, 141), (118, 143), (110, 146)]), grow=True)
    c.claim("grain", (c.hue >= 28) & (c.hue <= 62) & (c.sat > 0.5) & (c.val > 0.55) & B(28, 40, 104, 76))
    c.claim("shoe_F", P([(109, 160), (120, 159), (128, 162), (130, 170), (126, 180), (118, 189), (108, 194), (98, 195), (93, 191), (92, 184), (97, 176), (103, 168)]), grow=True)
    c.claim("leg_F", P([(78, 156), (99, 155), (108, 158), (112, 162), (108, 168), (100, 176), (94, 184), (90, 182), (84, 172), (78, 160)]))
    c.claim("shoe_B", P([(26, 152), (33, 152), (38, 158), (39, 168), (36, 178), (30, 184), (22, 184), (18, 179), (19, 170), (22, 160)]), grow=True)
    c.claim("leg_B", P([(37, 162), (44, 161), (55, 164), (66, 162), (68, 162), (62, 168), (54, 174), (44, 176), (37, 175), (36, 165)]))
