for n in ('set_play_every_frame','set_playback_free','set_playback_speed'):
    print(n, getattr(api,n).__doc__)
print([a for a in dir(api) if a.startswith(('play','stop','is_','get_scene','scene_'))])
