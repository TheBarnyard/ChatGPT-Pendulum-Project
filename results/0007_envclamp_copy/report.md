# Job 0007_envclamp_copy: Copy lanes with a 12 m/s^2 clamp in the environment (L007, L007b longer DAgger) + 192/128-start tests

- Started 2026-12-05 13:42:40, ended 2026-12-05 14:14:12, 0.53 h of a 1.5 h cap
- Stop reason: **finished**, exit code 0
- Command: `python loop_round7.py`
- Files changed in the work copy: loop_round7.py
- GPU: max 42 C, avg 41.2 C, util 0.3 %, mem max 2028 MiB
- CPU temp max n/a C, RAM max 44.0 %
- Report command `python report.py --prefix L007`: exit 0 (finished)
- Report command `python report.py --prefix L007b`: exit 0 (finished)

## Collected files

- runs/loop_search/eval_L007_accel_balance.json (0.00 MB)
- runs/loop_search/eval_L007_accel_swingup.json (0.00 MB)
- runs/loop_search/eval_L007_env_balance.json (0.00 MB)
- runs/loop_search/eval_L007_env_swingup.json (0.00 MB)
- runs/loop_search/eval_L007b_accel_balance.json (0.00 MB)
- runs/loop_search/eval_L007b_accel_swingup.json (0.00 MB)
- runs/loop_search/eval_L007b_env_balance.json (0.00 MB)
- runs/loop_search/eval_L007b_env_swingup.json (0.00 MB)
- runs/L007_report_20261205-1414.zip (0.02 MB)
- runs/L007b_report_20261205-1414.zip (0.01 MB)
- runs/L007_lanes.json (0.00 MB)
- runs/L007b_lanes.json (0.00 MB)
- runs/L007_accel_balance/status.json (0.00 MB)
- runs/L007_accel_swingup/status.json (0.00 MB)
- runs/L007_env_balance/status.json (0.00 MB)
- runs/L007_env_swingup/status.json (0.00 MB)
- runs/L007b_accel_balance/status.json (0.00 MB)
- runs/L007b_accel_swingup/status.json (0.00 MB)
- runs/L007b_env_balance/status.json (0.00 MB)
- runs/L007b_env_swingup/status.json (0.00 MB)
- runs/L007_accel_balance/best.zip (1.49 MB)
- runs/L007_accel_swingup/best.zip (1.49 MB)
- runs/L007_env_balance/best.zip (1.49 MB)
- runs/L007_env_swingup/best.zip (1.49 MB)
- runs/L007b_accel_balance/best.zip (1.49 MB)
- runs/L007b_accel_swingup/best.zip (1.49 MB)
- runs/L007b_env_balance/best.zip (1.49 MB)
- runs/L007b_env_swingup/best.zip (1.49 MB)

## Why this job

0006: copies L006 (teacher clamp 13) on new starts: balance env/accel 85.4/84.9 % (L004 83.9/83.3), swing-up 82.8/85.9 % (L004 82.0/79.7). But the copies command up to 13.6-16.9 m/s^2 (p95), above their teacher's 13, and stay below the teacher (swing-up teacher 88-90 %). Grid 6: clamp 12 with --x-lp-obs 2 and command weight 1.5 is the best teacher in both tasks (balance 225/256 = 87.9 %, swing-up 153/170 = 90.0 %); lower than 12 gets worse (11: 81 %, 10: 76 %). This round puts the 12 m/s^2 clamp in the environment (--env-a 12), so the copy is held to it too and the Pi runner just uses envelope_clamp with A = 12.

## Last lines of the console

```
  env      balance: copied: 18/20 final check episodes pass   swing-up: copied: 20/20 final check episodes pass   -> runs/L007_env_swingup/best.zip
  accel    balance: copied: 18/20 final check episodes pass   swing-up: copied: 20/20 final check episodes pass   -> runs/L007_accel_swingup/best.zip
##### copy lanes L007 (env clamp 12): exit 0, 14.0 min
##### copy lanes L007b (env clamp 12, longer DAgger): lanes4_loop.py --imitate --prefix L007b --x-lp-obs 2 --lqr-accel-cost 1.5 --plan-cart-m 0.07 --teacher-clip 12 --env-a 12 --episodes 80 --test-episodes 24 --rounds 14
Copy lanes env, accel  (imitate_rig.py on the CPU, 5 threads each)
  env      started balance  L007b_env_balance   (18 m/s^2 clamp (17.5))   log: runs/L007b_env_balance/console.log
  accel    started balance  L007b_accel_balance   (policy sets accel, max 17.5)   log: runs/L007b_accel_balance/console.log
Dashboards (one window each):  python dashboard.py --port 8000 --lane env   python dashboard.py --port 8001 --lane accel
[13:57:19  0.01 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
  accel    balance  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
[13:57:49  0.02 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
  accel    balance  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
[13:58:19  0.03 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 0: 20/24 test episodes pass, hold med 10.0s, cmd acc max 12.4  (1 min)
  accel    balance  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
[13:58:49  0.03 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 0: 20/24 test episodes pass, hold med 10.0s, cmd acc max 12.4  (1 min)
  accel    balance  copying, round 0: 20/24 test episodes pass, hold med 10.0s, cmd acc max 12.3  (1 min)
[13:59:19  0.04 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 1: 20/24 test episodes pass, hold med 10.0s, cmd acc max 12.3  (2 min)
  accel    balance  copying, round 0: 20/24 test episodes pass, hold med 10.0s, cmd acc max 12.3  (1 min)
[13:59:49  0.05 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 1: 20/24 test episodes pass, hold med 10.0s, cmd acc max 12.3  (2 min)
  accel    balance  copying, round 1: 20/24 test episodes pass, hold med 10.0s, cmd acc max 12.4  (3 min)
[14:00:19  0.06 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 2: 20/24 test episodes pass, hold med 10.0s, cmd acc max 12.2  (3 min)
  accel    balance  copying, round 1: 20/24 test episodes pass, hold med 10.0s, cmd acc max 12.4  (3 min)
[14:00:49  0.07 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 2: 20/24 test episodes pass, hold med 10.0s, cmd acc max 12.2  (3 min)
  accel    balance  copying, round 1: 20/24 test episodes pass, hold med 10.0s, cmd acc max 12.4  (3 min)
  env: balance copied: 18/20 final check episodes pass; starting its swing-up
  env      started swingup  L007b_env_swingup   (18 m/s^2 clamp (17.5))   log: runs/L007b_env_swingup/console.log
[14:01:19  0.08 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup            0 st     0 st/s  eval ret     nan  up   0%  hold  0.0s  cmd acc   -   slip   - mm  pass 0/-  best     nan  starting
  accel    balance  copying, round 2: 20/24 test episodes pass, hold med 10.0s, cmd acc max 12.5  (4 min)
  accel: balance copied: 18/20 final check episodes pass; starting its swing-up
  accel    started swingup  L007b_accel_swingup   (policy sets accel, max 17.5)   log: runs/L007b_accel_swingup/console.log
[14:01:49  0.08 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
  accel    swingup            0 st     0 st/s  eval ret     nan  up   0%  hold  0.0s  cmd acc   -   slip   - mm  pass 0/-  best     nan  starting
[14:02:19  0.09 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
  accel    swingup  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
[14:02:49  0.10 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 0: 0/24 test episodes pass, hold med  0.0s, cmd acc max 12.4  (1 min)
  accel    swingup  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
[14:03:19  0.11 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 0: 0/24 test episodes pass, hold med  0.0s, cmd acc max 12.4  (1 min)
  accel    swingup  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
[14:03:49  0.12 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 0: 0/24 test episodes pass, hold med  0.0s, cmd acc max 12.4  (1 min)
  accel    swingup  copying, round 0: 0/24 test episodes pass, hold med  0.0s, cmd acc max 12.5  (2 min)
[14:04:19  0.13 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 1: 17/24 test episodes pass, hold med  7.9s, cmd acc max 12.4  (2 min)
  accel    swingup  copying, round 0: 0/24 test episodes pass, hold med  0.0s, cmd acc max 12.5  (2 min)
[14:04:49  0.13 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 1: 17/24 test episodes pass, hold med  7.9s, cmd acc max 12.4  (2 min)
  accel    swingup  copying, round 0: 0/24 test episodes pass, hold med  0.0s, cmd acc max 12.5  (2 min)
[14:05:19  0.14 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 1: 17/24 test episodes pass, hold med  7.9s, cmd acc max 12.4  (2 min)
  accel    swingup  copying, round 1: 11/24 test episodes pass, hold med  0.5s, cmd acc max 12.6  (3 min)
[14:05:49  0.15 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 2: 20/24 test episodes pass, hold med  7.9s, cmd acc max 12.3  (4 min)
  accel    swingup  copying, round 1: 11/24 test episodes pass, hold med  0.5s, cmd acc max 12.6  (3 min)
[14:06:19  0.16 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 2: 20/24 test episodes pass, hold med  7.9s, cmd acc max 12.3  (4 min)
  accel    swingup  copying, round 1: 11/24 test episodes pass, hold med  0.5s, cmd acc max 12.6  (3 min)
[14:06:49  0.17 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 2: 20/24 test episodes pass, hold med  7.9s, cmd acc max 12.3  (4 min)
  accel    swingup  copying, round 1: 11/24 test episodes pass, hold med  0.5s, cmd acc max 12.6  (3 min)
[14:07:19  0.18 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 3: 22/24 test episodes pass, hold med  8.0s, cmd acc max 12.3  (6 min)
  accel    swingup  copying, round 2: 23/24 test episodes pass, hold med  7.9s, cmd acc max 12.1  (5 min)
[14:07:49  0.18 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 3: 22/24 test episodes pass, hold med  8.0s, cmd acc max 12.3  (6 min)
  accel    swingup  copying, round 2: 23/24 test episodes pass, hold med  7.9s, cmd acc max 12.1  (5 min)
[14:08:19  0.19 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 3: 22/24 test episodes pass, hold med  8.0s, cmd acc max 12.3  (6 min)
  accel    swingup  copying, round 2: 23/24 test episodes pass, hold med  7.9s, cmd acc max 12.1  (5 min)
[14:08:49  0.20 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 4: 22/24 test episodes pass, hold med  8.0s, cmd acc max 12.1  (7 min)
  accel    swingup  copying, round 3: 23/24 test episodes pass, hold med  7.9s, cmd acc max 12.3  (7 min)
[14:09:19  0.21 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 4: 22/24 test episodes pass, hold med  8.0s, cmd acc max 12.1  (7 min)
  accel    swingup  copying, round 3: 23/24 test episodes pass, hold med  7.9s, cmd acc max 12.3  (7 min)
  accel: swing-up copied: 20/20 final check episodes pass
[14:09:49  0.22 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 4: 22/24 test episodes pass, hold med  8.0s, cmd acc max 12.1  (7 min)
  accel    swingup      325,423 st     0 st/s  eval ret  1818.2  up  66%  hold  7.9s  cmd acc 12.0  slip    1mm  pass 1/1  best  1818.2  DONE
[14:10:19  0.23 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 5: 23/24 test episodes pass, hold med  8.0s, cmd acc max 12.1  (9 min)
  accel    swingup      325,423 st     0 st/s  eval ret  1818.2  up  66%  hold  7.9s  cmd acc 12.0  slip    1mm  pass 1/1  best  1818.2  DONE
[14:10:49  0.23 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 5: 23/24 test episodes pass, hold med  8.0s, cmd acc max 12.1  (9 min)
  accel    swingup      325,423 st     0 st/s  eval ret  1818.2  up  66%  hold  7.9s  cmd acc 12.0  slip    1mm  pass 1/1  best  1818.2  DONE
[14:11:19  0.24 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 6: 23/24 test episodes pass, hold med  8.0s, cmd acc max 12.5  (10 min)
  accel    swingup      325,423 st     0 st/s  eval ret  1818.2  up  66%  hold  7.9s  cmd acc 12.0  slip    1mm  pass 1/1  best  1818.2  DONE
  env: swing-up copied: 20/20 final check episodes pass
[14:11:49  0.25 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup      386,208 st     0 st/s  eval ret  1820.6  up  66%  hold  8.0s  cmd acc 12.0  slip    1mm  pass 1/1  best  1820.6  DONE
  accel    swingup      325,423 st     0 st/s  eval ret  1818.2  up  66%  hold  7.9s  cmd acc 12.0  slip    1mm  pass 1/1  best  1818.2  DONE
Lanes:
  env      balance: copied: 18/20 final check episodes pass   swing-up: copied: 20/20 final check episodes pass   -> runs/L007b_env_swingup/best.zip
  accel    balance: copied: 18/20 final check episodes pass   swing-up: copied: 20/20 final check episodes pass   -> runs/L007b_accel_swingup/best.zip
##### copy lanes L007b (env clamp 12, longer DAgger): exit 0, 15.0 min
##### eval balance copies: loop_eval_policy.py --runs L007_env_balance,L007_accel_balance,L007b_env_balance,L007b_accel_balance --episodes 192 --workers 10
  L007_env_balance         166/192  86.5%  fails {'fell': 26, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 12.1  (0.4 min)
  L007_accel_balance       166/192  86.5%  fails {'fell': 26, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 12.3  (0.3 min)
  L007b_env_balance        166/192  86.5%  fails {'fell': 26, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 12.1  (0.3 min)
  L007b_accel_balance      164/192  85.4%  fails {'fell': 28, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 12.3  (0.3 min)
##### eval balance copies: exit 0, 1.2 min
##### eval swing-up copies: loop_eval_policy.py --runs L007_env_swingup,L007_accel_swingup,L007b_env_swingup,L007b_accel_swingup --episodes 128 --workers 10
  L007_env_swingup         117/128  91.4%  fails {'fell': 11, 'accel': 0, 'slip': 0}  hold med  8.0s  cmd acc p95 12.1  (0.3 min)
  L007_accel_swingup       113/128  88.3%  fails {'fell': 15, 'accel': 0, 'slip': 0}  hold med  8.0s  cmd acc p95 12.2  (0.2 min)
  L007b_env_swingup        114/128  89.1%  fails {'fell': 14, 'accel': 0, 'slip': 0}  hold med  8.0s  cmd acc p95 12.2  (0.2 min)
  L007b_accel_swingup      118/128  92.2%  fails {'fell': 10, 'accel': 0, 'slip': 0}  hold med  7.9s  cmd acc p95 12.1  (0.2 min)
##### eval swing-up copies: exit 0, 1.0 min
```

## Report command 0 (last lines)

```
[2026-12-05 14:14:04] $ C:\Python314\python.exe -u ~\trainloop\work\triple_rig\report.py --prefix L007
Report (8 runs): ~\trainloop\work\triple_rig\runs\L007_report_20261205-1414.zip
Upload that zip to Claude.
```

## Report command 1 (last lines)

```
[2026-12-05 14:14:08] $ C:\Python314\python.exe -u ~\trainloop\work\triple_rig\report.py --prefix L007b
Report (4 runs): ~\trainloop\work\triple_rig\runs\L007b_report_20261205-1414.zip
Upload that zip to Claude.
```
