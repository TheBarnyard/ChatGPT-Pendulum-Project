# Job 0014_plan_copy: Copy lanes L014 with the new swing-up plan (0.20 m track, catch 0.30 m/s, TV-LQR cart 0.05 m) + videos

- Started 2026-12-05 17:04:30, ended 2026-12-05 17:19:54, 0.26 h of a 1.5 h cap
- Stop reason: **finished**, exit code 0
- Command: `python loop_round14.py`
- Files changed in the work copy: imitate_rig_loop.py, loop_ensemble_eval.py, loop_eval_policy.py, loop_plan.py, loop_render.py, loop_round14.py, loop_teacher_search.py
- GPU: max 43 C, avg 42.0 C, util 0.4 %, mem max 2034 MiB
- CPU temp max n/a C, RAM max 44.0 %
- Report command `python report.py --prefix L014`: exit 0 (finished)

## Collected files

- runs/loop_search/eval_L014_accel_balance.json (0.00 MB)
- runs/loop_search/eval_L014_accel_swingup.json (0.00 MB)
- runs/loop_search/eval_L014_accel_swingup_weak.json (0.00 MB)
- runs/loop_search/eval_L014_env_balance.json (0.00 MB)
- runs/loop_search/eval_L014_env_swingup.json (0.00 MB)
- runs/loop_search/eval_L014_env_swingup_weak.json (0.00 MB)
- runs/loop_search/eval_L007_accel_swingup_384.json (0.00 MB)
- runs/loop_search/eval_L007_env_swingup_384.json (0.00 MB)
- runs/loop_search/eval_L007b_accel_swingup_384.json (0.00 MB)
- runs/L014_report_20261205-1719.zip (0.01 MB)
- runs/L014_lanes.json (0.00 MB)
- runs/L014_accel_balance/status.json (0.00 MB)
- runs/L014_accel_swingup/status.json (0.00 MB)
- runs/L014_env_balance/status.json (0.00 MB)
- runs/L014_env_swingup/status.json (0.00 MB)
- runs/L014_accel_balance/config.json (0.00 MB)
- runs/L014_accel_swingup/config.json (0.00 MB)
- runs/L014_env_balance/config.json (0.00 MB)
- runs/L014_env_swingup/config.json (0.00 MB)
- runs/L014_accel_balance/best.zip (1.49 MB)
- runs/L014_accel_swingup/best.zip (1.49 MB)
- runs/L014_env_balance/best.zip (1.49 MB)
- runs/L014_env_swingup/best.zip (1.49 MB)
- runs/loop_videos/L014_accel_swingup.mp4 (3.19 MB)
- runs/loop_videos/L014_env_swingup.mp4 (3.19 MB)

## Why this job

0013 teacher, 384 new starts: plan t20_h_e30 + TV-LQR cart weight 0.05 m 95.1 %, t20_h 94.8 %, t26_h (same 0.26 m track, healthy-drive limits) 93.8 %, current plan 87.5 %; with cart weight 0.07 the new plans give 91.1 %. Balance cart weights: cart_m 0.15 88.7 % vs 87.5 % (noise).

## Last lines of the console

```
[2026-12-05 17:04:37] $ C:\Python314\python.exe -u ~\trainloop\work\triple_rig\loop_round14.py
##### copy lanes L014 (new plan): lanes4_loop.py --imitate --prefix L014 --x-lp-obs 2 --lqr-accel-cost 1.5 --plan-cart-m 0.05 --teacher-clip 12 --env-a 12 --plan-file t20_h_e30
Copy lanes env, accel  (imitate_rig.py on the CPU, 5 threads each)
  env      started balance  L014_env_balance   (18 m/s^2 clamp (17.5))   log: runs/L014_env_balance/console.log
  accel    started balance  L014_accel_balance   (policy sets accel, max 17.5)   log: runs/L014_accel_balance/console.log
Dashboards (one window each):  python dashboard.py --port 8000 --lane env   python dashboard.py --port 8001 --lane accel
[17:05:09  0.01 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
  accel    balance  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
[17:05:39  0.02 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 0: 11/12 test episodes pass, hold med 10.0s, cmd acc max 12.1  (1 min)
  accel    balance  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
[17:06:09  0.03 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 0: 11/12 test episodes pass, hold med 10.0s, cmd acc max 12.1  (1 min)
  accel    balance  copying, round 0: 12/12 test episodes pass, hold med 10.0s, cmd acc max 12.0  (1 min)
[17:06:39  0.03 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 1: 12/12 test episodes pass, hold med 10.0s, cmd acc max 12.0  (2 min)
  accel    balance  copying, round 0: 12/12 test episodes pass, hold med 10.0s, cmd acc max 12.0  (1 min)
[17:07:09  0.04 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 1: 12/12 test episodes pass, hold med 10.0s, cmd acc max 12.0  (2 min)
  accel    balance  copying, round 1: 12/12 test episodes pass, hold med 10.0s, cmd acc max 12.0  (2 min)
[17:07:39  0.05 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 2: 12/12 test episodes pass, hold med 10.0s, cmd acc max 12.0  (3 min)
  accel    balance  copying, round 1: 12/12 test episodes pass, hold med 10.0s, cmd acc max 12.0  (2 min)
  env: balance copied: 18/20 final check episodes pass; starting its swing-up
  env      started swingup  L014_env_swingup   (18 m/s^2 clamp (17.5))   log: runs/L014_env_swingup/console.log
[17:08:09  0.06 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup            0 st     0 st/s  eval ret     nan  up   0%  hold  0.0s  cmd acc   -   slip   - mm  pass 0/-  best     nan  starting
  accel    balance  copying, round 2: 12/12 test episodes pass, hold med 10.0s, cmd acc max 12.0  (3 min)
  accel: balance copied: 18/20 final check episodes pass; starting its swing-up
  accel    started swingup  L014_accel_swingup   (policy sets accel, max 17.5)   log: runs/L014_accel_swingup/console.log
[17:08:39  0.07 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
  accel    swingup            0 st     0 st/s  eval ret     nan  up   0%  hold  0.0s  cmd acc   -   slip   - mm  pass 0/-  best     nan  starting
[17:09:09  0.08 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 0: 0/12 test episodes pass, hold med  0.0s, cmd acc max 12.5  (1 min)
  accel    swingup  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
[17:09:39  0.08 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 0: 0/12 test episodes pass, hold med  0.0s, cmd acc max 12.5  (1 min)
  accel    swingup  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
[17:10:09  0.09 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 1: 7/12 test episodes pass, hold med  8.0s, cmd acc max 12.6  (2 min)
  accel    swingup  copying, round 0: 0/12 test episodes pass, hold med  0.0s, cmd acc max 12.2  (1 min)
[17:10:39  0.10 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 1: 7/12 test episodes pass, hold med  8.0s, cmd acc max 12.6  (2 min)
  accel    swingup  copying, round 0: 0/12 test episodes pass, hold med  0.0s, cmd acc max 12.2  (1 min)
[17:11:09  0.11 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 2: 12/12 test episodes pass, hold med  8.1s, cmd acc max 12.1  (3 min)
  accel    swingup  copying, round 1: 8/12 test episodes pass, hold med  7.5s, cmd acc max 12.3  (2 min)
[17:11:39  0.12 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 2: 12/12 test episodes pass, hold med  8.1s, cmd acc max 12.1  (3 min)
  accel    swingup  copying, round 1: 8/12 test episodes pass, hold med  7.5s, cmd acc max 12.3  (2 min)
[17:12:09  0.13 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 3: 12/12 test episodes pass, hold med  8.1s, cmd acc max 12.2  (4 min)
  accel    swingup  copying, round 1: 8/12 test episodes pass, hold med  7.5s, cmd acc max 12.3  (2 min)
[17:12:39  0.13 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 3: 12/12 test episodes pass, hold med  8.1s, cmd acc max 12.2  (4 min)
  accel    swingup  copying, round 2: 12/12 test episodes pass, hold med  8.1s, cmd acc max 12.1  (4 min)
  env: swing-up copied: 20/20 final check episodes pass
[17:13:09  0.14 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup      101,270 st     0 st/s  eval ret  1838.3  up  67%  hold  8.1s  cmd acc 12.2  slip    1mm  pass 1/1  best  1838.3  DONE
  accel    swingup  copying, round 2: 12/12 test episodes pass, hold med  8.1s, cmd acc max 12.1  (4 min)
[17:13:39  0.15 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup      101,270 st     0 st/s  eval ret  1838.3  up  67%  hold  8.1s  cmd acc 12.2  slip    1mm  pass 1/1  best  1838.3  DONE
  accel    swingup  copying, round 3: 12/12 test episodes pass, hold med  8.1s, cmd acc max 12.1  (5 min)
  accel: swing-up copied: 20/20 final check episodes pass
[17:14:09  0.16 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup      101,270 st     0 st/s  eval ret  1838.3  up  67%  hold  8.1s  cmd acc 12.2  slip    1mm  pass 1/1  best  1838.3  DONE
  accel    swingup      169,271 st     0 st/s  eval ret  1840.2  up  67%  hold  8.1s  cmd acc 12.1  slip    1mm  pass 1/1  best  1840.2  DONE
Lanes:
  env      balance: copied: 18/20 final check episodes pass   swing-up: copied: 20/20 final check episodes pass   -> runs/L014_env_swingup/best.zip
  accel    balance: copied: 18/20 final check episodes pass   swing-up: copied: 20/20 final check episodes pass   -> runs/L014_accel_swingup/best.zip
##### copy lanes L014 (new plan): exit 0, 9.5 min
##### eval L014 swing-up 384: loop_eval_policy.py --runs L014_env_swingup,L014_accel_swingup --episodes 384 --workers 10
  L014_env_swingup               360/384  93.8%  fails {'fell': 24, 'accel': 0, 'slip': 0}  hold med  8.1s  cmd acc p95 12.1  (0.8 min)
  L014_accel_swingup             356/384  92.7%  fails {'fell': 28, 'accel': 0, 'slip': 0}  hold med  8.1s  cmd acc p95 12.1  (0.8 min)
##### eval L014 swing-up 384: exit 0, 1.6 min
##### eval L007 swing-up 384: loop_eval_policy.py --runs L007_env_swingup,L007_accel_swingup,L007b_accel_swingup --episodes 384 --tag _384 --workers 10
  L007_env_swingup_384           342/384  89.1%  fails {'fell': 42, 'accel': 0, 'slip': 0}  hold med  8.0s  cmd acc p95 12.1  (0.8 min)
  L007_accel_swingup_384         337/384  87.8%  fails {'fell': 47, 'accel': 0, 'slip': 0}  hold med  8.0s  cmd acc p95 12.2  (0.7 min)
  L007b_accel_swingup_384        333/384  86.7%  fails {'fell': 51, 'accel': 0, 'slip': 0}  hold med  7.9s  cmd acc p95 12.2  (0.7 min)
##### eval L007 swing-up 384: exit 0, 2.3 min
##### eval L014 balance: loop_eval_policy.py --runs L014_env_balance,L014_accel_balance --episodes 192 --workers 10
  L014_env_balance               166/192  86.5%  fails {'fell': 26, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 12.1  (0.4 min)
  L014_accel_balance             166/192  86.5%  fails {'fell': 26, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 12.3  (0.3 min)
##### eval L014 balance: exit 0, 0.7 min
##### eval L014 swing-up weak: loop_eval_policy.py --runs L014_env_swingup,L014_accel_swingup --episodes 128 --set rig_drive=weak --tag _weak --workers 10
  L014_env_swingup_weak           15/128  11.7%  fails {'fell': 113, 'accel': 0, 'slip': 0}  hold med  0.0s  cmd acc p95 12.3  (0.2 min)
  L014_accel_swingup_weak         15/128  11.7%  fails {'fell': 113, 'accel': 0, 'slip': 0}  hold med  0.0s  cmd acc p95 12.5  (0.1 min)
##### eval L014 swing-up weak: exit 0, 0.3 min
##### video L014 env swing-up: loop_render.py --run L014_env_swingup --episodes 3
L014_env_swingup: passing starts [10000, 10001, 10002] (3 of the first 3)
episode 1: upright 67%  hold 8.1s  cmd acc max 10.0  end=time
episode 2: upright 67%  hold 8.1s  cmd acc max 11.3  end=time
episode 3: upright 68%  hold 8.1s  cmd acc max 11.3  end=time
Video: runs/loop_videos/L014_env_swingup.mp4 (3.2 MB)
##### video L014 env swing-up: exit 0, 0.4 min
##### video L014 accel swing-up: loop_render.py --run L014_accel_swingup --episodes 3
L014_accel_swingup: passing starts [10000, 10001, 10002] (3 of the first 3)
episode 1: upright 67%  hold 8.1s  cmd acc max 11.1  end=time
episode 2: upright 67%  hold 8.1s  cmd acc max 11.3  end=time
episode 3: upright 68%  hold 8.1s  cmd acc max 11.3  end=time
Video: runs/loop_videos/L014_accel_swingup.mp4 (3.2 MB)
##### video L014 accel swing-up: exit 0, 0.4 min
```

## Report command 0 (last lines)

```
[2026-12-05 17:19:50] $ C:\Python314\python.exe -u ~\trainloop\work\triple_rig\report.py --prefix L014
Report (4 runs): ~\trainloop\work\triple_rig\runs\L014_report_20261205-1719.zip
Upload that zip to Claude.
```
