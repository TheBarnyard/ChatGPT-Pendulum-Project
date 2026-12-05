# Job 0011_weakdrive: Weak-drive teacher search (fallback if the cart still slips) + L011 copies with a calmer observer

- Started 2026-12-05 14:54:26, ended 2026-12-05 15:12:32, 0.30 h of a 1.5 h cap
- Stop reason: **finished**, exit code 0
- Command: `python loop_round11.py`
- Files changed in the work copy: loop_round11.py, loop_teacher_search.py
- GPU: max 43 C, avg 41.8 C, util 0.2 %, mem max 2034 MiB
- CPU temp max n/a C, RAM max 44.0 %
- Report command `python report.py --prefix L011`: exit 0 (finished)

## Collected files

- runs/loop_search/balance_search11.json (0.04 MB)
- runs/loop_search/swingup_search11.json (0.04 MB)
- runs/loop_search/eval_L011_accel_balance.json (0.00 MB)
- runs/loop_search/eval_L011_accel_balance_weak.json (0.00 MB)
- runs/loop_search/eval_L011_accel_swingup.json (0.00 MB)
- runs/loop_search/eval_L011_accel_swingup_weak.json (0.00 MB)
- runs/loop_search/eval_L011_env_balance.json (0.00 MB)
- runs/loop_search/eval_L011_env_balance_weak.json (0.00 MB)
- runs/loop_search/eval_L011_env_swingup.json (0.00 MB)
- runs/loop_search/eval_L011_env_swingup_weak.json (0.00 MB)
- runs/L011_report_20261205-1512.zip (0.01 MB)
- runs/L011_lanes.json (0.00 MB)
- runs/L011_accel_balance/status.json (0.00 MB)
- runs/L011_accel_swingup/status.json (0.00 MB)
- runs/L011_env_balance/status.json (0.00 MB)
- runs/L011_env_swingup/status.json (0.00 MB)
- runs/L011_accel_balance/best.zip (1.49 MB)
- runs/L011_accel_swingup/best.zip (1.49 MB)
- runs/L011_env_balance/best.zip (1.49 MB)
- runs/L011_env_swingup/best.zip (1.49 MB)

## Why this job

0009 at 12 m/s^2: observer s=8 best (balance 88.5 %, swing-up 89.8 % vs 86.5 / 88.3), s=20 worse; the kf estimator is a dead end with these gains (4-8 %); no radio loss / no calibration error each give the swing-up +3 pts (91.4 %), both 93.8 %. In 'hard' worlds sensing (52.6 % balance with it off) and model spread (43 %) dominate. The weak 12-03 drive costs ~25 pts, so this round searches a teacher for it as a fallback, and copies L007 with the calmer observer.

## Last lines of the console

```
  holdout: 378/850 episodes (0.4 min)
  holdout: 420/850 episodes (0.4 min)
  holdout: 462/850 episodes (0.6 min)
  holdout: 504/850 episodes (0.7 min)
  holdout: 546/850 episodes (0.7 min)
  holdout: 588/850 episodes (0.7 min)
  holdout: 630/850 episodes (0.7 min)
  holdout: 672/850 episodes (0.7 min)
  holdout: 714/850 episodes (0.7 min)
  holdout: 756/850 episodes (0.7 min)
  holdout: 798/850 episodes (0.7 min)
  holdout: 840/850 episodes (0.7 min)
HOLDOUT (170 new starts):
  104/170  61.2%  hold med  7.9s  cmd acc p95  9.3  slip p95 158.2mm  fails {'fell': 65, 'accel': 0, 'slip': 1}  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=9 env_a=9 drive=weak
  104/170  61.2%  hold med  7.9s  cmd acc p95  7.3  slip p95 95.5mm  fails {'fell': 65, 'accel': 0, 'slip': 1}  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=7 env_a=7 drive=weak
   99/170  58.2%  hold med  7.9s  cmd acc p95  6.4  slip p95 91.7mm  fails {'fell': 69, 'accel': 0, 'slip': 2}  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=6 env_a=6 drive=weak
   92/170  54.1%  hold med  7.9s  cmd acc p95 10.5  slip p95 181.2mm  fails {'fell': 76, 'accel': 0, 'slip': 2}  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 vfac=0.6 env_a=12 drive=weak
   84/170  49.4%  hold med  7.9s  cmd acc p95 12.3  slip p95 226.2mm  fails {'fell': 83, 'accel': 0, 'slip': 3}  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 drive=weak
wrote runs/loop_search/swingup_search11.json (2.0 min)
##### weak-drive teacher search: exit 0, 4.3 min
##### copy lanes L011 (obs s 8): lanes4_loop.py --imitate --prefix L011 --x-lp-obs 2 --lqr-accel-cost 1.5 --plan-cart-m 0.07 --teacher-clip 12 --env-a 12 --rig-obs-s 8
Copy lanes env, accel  (imitate_rig.py on the CPU, 5 threads each)
  env      started balance  L011_env_balance   (18 m/s^2 clamp (17.5))   log: runs/L011_env_balance/console.log
  accel    started balance  L011_accel_balance   (policy sets accel, max 17.5)   log: runs/L011_accel_balance/console.log
Dashboards (one window each):  python dashboard.py --port 8000 --lane env   python dashboard.py --port 8001 --lane accel
[14:59:18  0.01 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
  accel    balance  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
[14:59:48  0.02 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 0: 12/12 test episodes pass, hold med 10.0s, cmd acc max 12.0  (1 min)
  accel    balance  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
[15:00:18  0.03 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 0: 12/12 test episodes pass, hold med 10.0s, cmd acc max 12.0  (1 min)
  accel    balance  copying, round 0: 12/12 test episodes pass, hold med 10.0s, cmd acc max 12.0  (1 min)
[15:00:48  0.03 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 1: 12/12 test episodes pass, hold med 10.0s, cmd acc max 12.0  (2 min)
  accel    balance  copying, round 0: 12/12 test episodes pass, hold med 10.0s, cmd acc max 12.0  (1 min)
[15:01:18  0.04 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 1: 12/12 test episodes pass, hold med 10.0s, cmd acc max 12.0  (2 min)
  accel    balance  copying, round 1: 12/12 test episodes pass, hold med 10.0s, cmd acc max 12.0  (2 min)
[15:01:48  0.05 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 2: 12/12 test episodes pass, hold med 10.0s, cmd acc max 12.1  (3 min)
  accel    balance  copying, round 1: 12/12 test episodes pass, hold med 10.0s, cmd acc max 12.0  (2 min)
  env: balance copied: 18/20 final check episodes pass; starting its swing-up
  env      started swingup  L011_env_swingup   (18 m/s^2 clamp (17.5))   log: runs/L011_env_swingup/console.log
[15:02:18  0.06 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup            0 st     0 st/s  eval ret     nan  up   0%  hold  0.0s  cmd acc   -   slip   - mm  pass 0/-  best     nan  starting
  accel    balance  copying, round 2: 12/12 test episodes pass, hold med 10.0s, cmd acc max 12.0  (3 min)
  accel: balance copied: 18/20 final check episodes pass; starting its swing-up
  accel    started swingup  L011_accel_swingup   (policy sets accel, max 17.5)   log: runs/L011_accel_swingup/console.log
[15:02:48  0.07 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
  accel    swingup            0 st     0 st/s  eval ret     nan  up   0%  hold  0.0s  cmd acc   -   slip   - mm  pass 0/-  best     nan  starting
[15:03:18  0.08 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 0: 0/12 test episodes pass, hold med  0.0s, cmd acc max 12.3  (1 min)
  accel    swingup  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
[15:03:48  0.08 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 0: 0/12 test episodes pass, hold med  0.0s, cmd acc max 12.3  (1 min)
  accel    swingup  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
[15:04:18  0.09 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 1: 0/12 test episodes pass, hold med  0.0s, cmd acc max 12.5  (2 min)
  accel    swingup  copying, round 0: 0/12 test episodes pass, hold med  0.0s, cmd acc max 12.4  (1 min)
[15:04:48  0.10 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 1: 0/12 test episodes pass, hold med  0.0s, cmd acc max 12.5  (2 min)
  accel    swingup  copying, round 0: 0/12 test episodes pass, hold med  0.0s, cmd acc max 12.4  (1 min)
[15:05:18  0.11 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 2: 9/12 test episodes pass, hold med  7.8s, cmd acc max 12.3  (3 min)
  accel    swingup  copying, round 1: 3/12 test episodes pass, hold med  0.0s, cmd acc max 12.6  (2 min)
[15:05:48  0.12 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 2: 9/12 test episodes pass, hold med  7.8s, cmd acc max 12.3  (3 min)
  accel    swingup  copying, round 1: 3/12 test episodes pass, hold med  0.0s, cmd acc max 12.6  (2 min)
[15:06:18  0.13 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 3: 10/12 test episodes pass, hold med  7.9s, cmd acc max 12.2  (4 min)
  accel    swingup  copying, round 2: 10/12 test episodes pass, hold med  8.0s, cmd acc max 12.3  (3 min)
[15:06:48  0.13 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 3: 10/12 test episodes pass, hold med  7.9s, cmd acc max 12.2  (4 min)
  accel    swingup  copying, round 2: 10/12 test episodes pass, hold med  8.0s, cmd acc max 12.3  (3 min)
[15:07:18  0.14 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 4: 12/12 test episodes pass, hold med  8.0s, cmd acc max 12.0  (5 min)
  accel    swingup  copying, round 2: 10/12 test episodes pass, hold med  8.0s, cmd acc max 12.3  (3 min)
[15:07:48  0.15 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 4: 12/12 test episodes pass, hold med  8.0s, cmd acc max 12.0  (5 min)
  accel    swingup  copying, round 3: 11/12 test episodes pass, hold med  8.0s, cmd acc max 12.1  (5 min)
[15:08:18  0.16 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 5: 12/12 test episodes pass, hold med  8.0s, cmd acc max 11.5  (6 min)
  accel    swingup  copying, round 3: 11/12 test episodes pass, hold med  8.0s, cmd acc max 12.1  (5 min)
  env: swing-up copied: 20/20 final check episodes pass
[15:08:48  0.17 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup      156,178 st     0 st/s  eval ret  1823.1  up  66%  hold  8.0s  cmd acc 12.0  slip    1mm  pass 1/1  best  1823.1  DONE
  accel    swingup  copying, round 4: 12/12 test episodes pass, hold med  7.9s, cmd acc max 12.0  (6 min)
[15:09:18  0.18 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup      156,178 st     0 st/s  eval ret  1823.1  up  66%  hold  8.0s  cmd acc 12.0  slip    1mm  pass 1/1  best  1823.1  DONE
  accel    swingup  copying, round 4: 12/12 test episodes pass, hold med  7.9s, cmd acc max 12.0  (6 min)
[15:09:48  0.18 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup      156,178 st     0 st/s  eval ret  1823.1  up  66%  hold  8.0s  cmd acc 12.0  slip    1mm  pass 1/1  best  1823.1  DONE
  accel    swingup  copying, round 5: 12/12 test episodes pass, hold med  8.0s, cmd acc max 12.0  (7 min)
  accel: swing-up copied: 20/20 final check episodes pass
[15:10:18  0.19 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup      156,178 st     0 st/s  eval ret  1823.1  up  66%  hold  8.0s  cmd acc 12.0  slip    1mm  pass 1/1  best  1823.1  DONE
  accel    swingup      248,547 st     0 st/s  eval ret  1822.8  up  66%  hold  8.0s  cmd acc 12.0  slip    1mm  pass 1/1  best  1822.8  DONE
Lanes:
  env      balance: copied: 18/20 final check episodes pass   swing-up: copied: 20/20 final check episodes pass   -> runs/L011_env_swingup/best.zip
  accel    balance: copied: 18/20 final check episodes pass   swing-up: copied: 20/20 final check episodes pass   -> runs/L011_accel_swingup/best.zip
##### copy lanes L011 (obs s 8): exit 0, 11.5 min
##### eval L011 balance: loop_eval_policy.py --runs L011_env_balance,L011_accel_balance --episodes 192 --workers 10
  L011_env_balance               160/192  83.3%  fails {'fell': 32, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 12.2  (0.3 min)
  L011_accel_balance             170/192  88.5%  fails {'fell': 22, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 12.3  (0.3 min)
##### eval L011 balance: exit 0, 0.6 min
##### eval L011 swing-up: loop_eval_policy.py --runs L011_env_swingup,L011_accel_swingup --episodes 128 --workers 10
  L011_env_swingup               117/128  91.4%  fails {'fell': 11, 'accel': 0, 'slip': 0}  hold med  8.0s  cmd acc p95 12.1  (0.3 min)
  L011_accel_swingup             112/128  87.5%  fails {'fell': 16, 'accel': 0, 'slip': 0}  hold med  8.0s  cmd acc p95 12.3  (0.2 min)
##### eval L011 swing-up: exit 0, 0.6 min
##### eval L011 balance weak: loop_eval_policy.py --runs L011_env_balance,L011_accel_balance --episodes 192 --set rig_drive=weak --tag _weak --workers 10
  L011_env_balance_weak          120/192  62.5%  fails {'fell': 72, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 12.1  (0.3 min)
  L011_accel_balance_weak        119/192  62.0%  fails {'fell': 73, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 12.3  (0.2 min)
##### eval L011 balance weak: exit 0, 0.5 min
##### eval L011 swing-up weak: loop_eval_policy.py --runs L011_env_swingup,L011_accel_swingup --episodes 128 --set rig_drive=weak --tag _weak --workers 10
  L011_env_swingup_weak           77/128  60.2%  fails {'fell': 50, 'accel': 0, 'slip': 1}  hold med  7.9s  cmd acc p95 12.3  (0.3 min)
  L011_accel_swingup_weak         58/128  45.3%  fails {'fell': 69, 'accel': 0, 'slip': 1}  hold med  0.0s  cmd acc p95 12.4  (0.2 min)
##### eval L011 swing-up weak: exit 0, 0.4 min
```

## Report command 0 (last lines)

```
[2026-12-05 15:12:28] $ C:\Python314\python.exe -u ~\trainloop\work\triple_rig\report.py --prefix L011
Report (4 runs): ~\trainloop\work\triple_rig\runs\L011_report_20261205-1512.zip
Upload that zip to Claude.
```
