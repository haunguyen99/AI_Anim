print([a for a in dir(api) if any(k in a.lower() for k in ('playback','fps','realtime','real_time','play','frame_rate','framerate','time_unit'))])
for n in ('get_playback_speed','playback_speed','get_fps','fps','playback_mode','is_playing','get_frame_rate','frame_rate'):
    if hasattr(api,n):
        try:
            v=getattr(api,n); print(n, v() if callable(v) else v)
        except Exception as e: print(n,'err',str(e)[:100])
