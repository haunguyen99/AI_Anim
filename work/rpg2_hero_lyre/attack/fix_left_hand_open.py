# Bàn tay trái mở ra dần ở f17-f21 thay vì búng từ nắm sang mở trong 1 frame (handPose 1 -> 0 ở f19).
# handPose là kiểu chọn (không nhận số lẻ); handPose=1 giống hệt curl=0.5 (curl chỉ nhận 0-1), nên f17 chuyển sang curl 0.5 rồi giảm dần về 0.
import time
NS = 'Hero_Rig_V3:'; SW = NS + 'CTL_ArmSwitch_L'
CURL = {14: 0.0, 15: 0.5, 16: 0.2, 17: 0.04, 18: 0.0, 19: 0.0, 20: 0.0, 21: 0.0, 22: 0.0}   # ném ra là mở luôn: nắm 0.5 (= handPose 1) ở f15, mở hết ở f18
HP = {15: 0.0, 16: 0.0, 17: 0.0, 18: 0.0}
api.set_playback_speed(0.1)


def sf(f):
    for _ in range(80):
        api.set_frame(f)
        if api.current_frame() == f:
            return
        time.sleep(0.02)
    raise RuntimeError('frame keeps moving')


try:
    sf(16)
    print('trước:', {f: (None) for f in ()}, 'handPose keys', api.list_keys(SW + '.handPose'), 'curl keys', api.list_keys(SW + '.curl'))
    api.select([SW])
    for f in (14, 17, 20, 21, 22):
        sf(f)
        if float(f) not in api.list_keys(SW + '.curl'):
            api.set_key()
    # curl = 0 ở f16 phải giữ nguyên, các frame còn lại đặt theo bảng
    for rnd in range(6):
        bad = 0
        for f in range(14, 23):
            sf(f)
            want = {'curl': CURL[f]}
            if f in HP: want['handPose'] = HP[f]
            for a, v in want.items():
                if abs(api.get_attr(SW + '.' + a) - v) > 0.01 and api.current_frame() == f:
                    api.set_attr(SW + '.' + a, v); bad += 1
        if not bad:
            break
    for f in (15, 16, 17, 18):
        api.set_key_interp(SW + '.handPose', f, 'stepped')
    for f in range(14, 23):
        api.set_key_interp(SW + '.curl', f, 'linear')
    # kiểm: góc ngón giữa tay trái mỗi frame
    js = ['DEF_MiddleFinger1_L', 'DEF_MiddleFinger2_L', 'DEF_MiddleFinger3_L']
    for f in range(13, 21):
        sf(f)
        print(f, 'handPose', api.get_attr(SW + '.handPose'), 'curl', round(api.get_attr(SW + '.curl'), 2), [round(api.get_attr(NS + j + '.rz'), 1) for j in js])
finally:
    api.set_playback_speed(1.0); api.set_frame(0)
