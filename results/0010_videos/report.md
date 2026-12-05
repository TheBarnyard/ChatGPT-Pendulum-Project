# Job 0010_videos: Videos of the best policies: L007 swing-up (env, accel) and balance, same MuJoCo model as the earlier clips

- Started 2026-12-05 14:49:00, ended 2026-12-05 14:50:12, 0.02 h of a 0.5 h cap
- Stop reason: **finished**, exit code 0
- Command: `python loop_round10.py`
- Files changed in the work copy: loop_render.py, loop_round10.py
- GPU: max 43 C, avg 42.0 C, util 3.5 %, mem max 1952 MiB
- CPU temp max n/a C, RAM max 41.0 %

## Collected files

- runs/loop_videos/L007_env_balance.mp4 (2.24 MB)
- runs/loop_videos/L007_env_swingup.mp4 (3.25 MB)
- runs/loop_videos/L007b_accel_swingup.mp4 (3.22 MB)

## Why this job

Barney asked (2026-12-05 14:46 local) for a visual of the best swing-up and balance runs in the MuJoCo model. Renders L007_env_swingup (91.4 % on 128 new starts), L007b_accel_swingup (92.2 %) and L007_env_balance (86.5 % on 192), 3 passing episodes each, like record.py.

## Last lines of the console

```
[2026-12-05 14:49:04] $ C:\Python314\python.exe -u ~\trainloop\work\triple_rig\loop_round10.py
L007_env_swingup: passing starts [10000, 10001, 10002] (3 of the first 3)
episode 1: upright 66%  hold 8.0s  cmd acc max 9.6  end=time
episode 2: upright 66%  hold 7.9s  cmd acc max 9.9  end=time
episode 3: upright 66%  hold 8.0s  cmd acc max 11.1  end=time
Video: runs/loop_videos/L007_env_swingup.mp4 (3.3 MB)
##### loop_render.py --run L007_env_swingup --episodes 3: exit 0, 0.4 min
L007b_accel_swingup: passing starts [10000, 10001, 10002] (3 of the first 3)
episode 1: upright 66%  hold 7.9s  cmd acc max 7.9  end=time
episode 2: upright 66%  hold 8.0s  cmd acc max 8.2  end=time
episode 3: upright 66%  hold 8.0s  cmd acc max 10.5  end=time
Video: runs/loop_videos/L007b_accel_swingup.mp4 (3.2 MB)
##### loop_render.py --run L007b_accel_swingup --episodes 3: exit 0, 0.4 min
L007_env_balance: passing starts [10000, 10001, 10002] (3 of the first 3)
episode 1: upright 100%  hold 9.8s  cmd acc max 12.0  end=time
episode 2: upright 100%  hold 9.8s  cmd acc max 12.0  end=time
episode 3: upright 100%  hold 10.0s  cmd acc max 8.3  end=time
Video: runs/loop_videos/L007_env_balance.mp4 (2.2 MB)
##### loop_render.py --run L007_env_balance --episodes 3: exit 0, 0.3 min
```
