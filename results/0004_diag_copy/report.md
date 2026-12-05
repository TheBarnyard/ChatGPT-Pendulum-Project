# Job 0004_diag_copy: Copy the 0003 winners (L004) + rig-part diagnosis of the teachers + 192/128-start test of L002 vs L004

- Started 2026-12-05 12:22:00, ended 2026-12-05 12:40:02, 0.30 h of a 1.5 h cap
- Stop reason: **finished**, exit code 0
- Command: `python loop_round4.py`
- Files changed in the work copy: loop_eval_policy.py, loop_round4.py, loop_teacher_search.py
- GPU: max 42 C, avg 41.3 C, util 0.4 %, mem max 2024 MiB
- CPU temp max n/a C, RAM max 44.0 %
- Report command `python report.py --prefix L004`: exit 0 (finished)

## Collected files

- runs/loop_search/balance_diag.json (0.02 MB)
- runs/loop_search/swingup_diag.json (0.02 MB)
- runs/loop_search/eval_L002_accel_balance.json (0.00 MB)
- runs/loop_search/eval_L002_accel_swingup.json (0.00 MB)
- runs/loop_search/eval_L002_env_balance.json (0.00 MB)
- runs/loop_search/eval_L002_env_swingup.json (0.00 MB)
- runs/loop_search/eval_L004_accel_balance.json (0.00 MB)
- runs/loop_search/eval_L004_accel_swingup.json (0.00 MB)
- runs/loop_search/eval_L004_env_balance.json (0.00 MB)
- runs/loop_search/eval_L004_env_swingup.json (0.00 MB)
- runs/L004_report_20261205-1239.zip (0.01 MB)
- runs/L004_lanes.json (0.00 MB)
- runs/L004_accel_balance/status.json (0.00 MB)
- runs/L004_accel_swingup/status.json (0.00 MB)
- runs/L004_env_balance/status.json (0.00 MB)
- runs/L004_env_swingup/status.json (0.00 MB)
- runs/L004_accel_balance/best.zip (1.49 MB)
- runs/L004_accel_swingup/best.zip (1.49 MB)
- runs/L004_env_balance/best.zip (1.49 MB)
- runs/L004_env_swingup/best.zip (1.49 MB)

## Why this job

0003 (6 min): best balance teacher tau=3 s + command weight 1.5 m/s^2 passed 160/192 holdout starts vs 149/192 for the current one (+5.7 pts); swing-up plan_cart_m 0.07 96/128 vs 92/128 (noise level). 26 holdout balance starts fail in EVERY variant, so linear re-tuning is near its ceiling. This round: (1) copy lanes with the new teachers (L004), (2) switch rig parts off one at a time (sensor, slip, latency, spread, stall, timer) and try a 25 m/s^2 clamp, to see which part causes the remaining failures, (3) test the L002 and L004 copies on the same 192/128 new starts as the teachers.

## Last lines of the console

```
  accel    swingup  copying, round 2: 4/12 test episodes pass, hold med  0.0s, cmd acc max 17.7  (3 min)
[12:29:37  0.13 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 3: 11/12 test episodes pass, hold med  8.0s, cmd acc max 17.8  (4 min)
  accel    swingup  copying, round 2: 4/12 test episodes pass, hold med  0.0s, cmd acc max 17.7  (3 min)
[12:30:07  0.13 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup       84,955 st     0 st/s  eval ret  1617.2  up  58%  hold  6.9s  cmd acc 17.8  slip  145!mm  pass 0/1  best  1617.2  done
  accel    swingup  copying, round 3: 10/12 test episodes pass, hold med  8.0s, cmd acc max 18.0  (4 min)
  env: swing-up copied: 17/20 final check episodes pass
[12:30:37  0.14 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup       84,955 st     0 st/s  eval ret  1617.2  up  58%  hold  6.9s  cmd acc 17.8  slip  145!mm  pass 0/1  best  1617.2  DONE
  accel    swingup  copying, round 3: 10/12 test episodes pass, hold med  8.0s, cmd acc max 18.0  (4 min)
[12:31:07  0.15 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup       84,955 st     0 st/s  eval ret  1617.2  up  58%  hold  6.9s  cmd acc 17.8  slip  145!mm  pass 0/1  best  1617.2  DONE
  accel    swingup  copying, round 4: 11/12 test episodes pass, hold med  7.9s, cmd acc max 17.7  (5 min)
  accel: swing-up copied: 18/20 final check episodes pass
[12:31:37  0.16 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup       84,955 st     0 st/s  eval ret  1617.2  up  58%  hold  6.9s  cmd acc 17.8  slip  145!mm  pass 0/1  best  1617.2  DONE
  accel    swingup      184,595 st     0 st/s  eval ret  1748.0  up  63%  hold  7.5s  cmd acc 17.7  slip   13!mm  pass 0/1  best  1748.0  DONE
Lanes:
  env      balance: copied: 16/20 final check episodes pass   swing-up: copied: 17/20 final check episodes pass   -> runs/L004_env_swingup/best.zip
  accel    balance: copied: 16/20 final check episodes pass   swing-up: copied: 18/20 final check episodes pass   -> runs/L004_accel_swingup/best.zip
##### copy lanes L004 (balance tau=3 accel_cost=1.5, swing-up plan_cart_m=0.07): exit 0, 9.5 min
##### balance diag: loop_teacher_search.py --task balance --mode diag --holdout 192 --workers 10
balance DIAG: 20 variants x 192 holdout starts, 10 workers
  diag: 192/3840 episodes (0.5 min)
  diag: 384/3840 episodes (0.5 min)
  diag: 576/3840 episodes (0.9 min)
  diag: 768/3840 episodes (0.9 min)
  diag: 960/3840 episodes (0.9 min)
  diag: 1152/3840 episodes (1.3 min)
  diag: 1344/3840 episodes (1.3 min)
  diag: 1536/3840 episodes (1.6 min)
  diag: 1728/3840 episodes (1.6 min)
  diag: 1920/3840 episodes (1.8 min)
  diag: 2112/3840 episodes (2.0 min)
  diag: 2304/3840 episodes (2.1 min)
  diag: 2496/3840 episodes (2.4 min)
  diag: 2688/3840 episodes (2.5 min)
  diag: 2880/3840 episodes (2.7 min)
  diag: 3072/3840 episodes (2.8 min)
  diag: 3264/3840 episodes (2.9 min)
  diag: 3456/3840 episodes (3.2 min)
  diag: 3648/3840 episodes (3.2 min)
  diag: 3840/3840 episodes (3.4 min)
  190/192  99.0%  fails {'fell': 2, 'accel': 0, 'slip': 0}  start dev fail/pass 0.063/0.031 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95 17.5  rig_off=sensor,slip,latency,spread,stall,timer
  190/192  99.0%  fails {'fell': 2, 'accel': 0, 'slip': 0}  start dev fail/pass 0.063/0.031 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95 17.5  tau=3 accel_cost=1.5 plan_cart_m=0.07 rig_off=sensor,slip,latency,spread,stall,timer
  185/192  96.4%  fails {'fell': 7, 'accel': 0, 'slip': 0}  start dev fail/pass 0.043/0.031 rad  calib fail/pass 0.20/0.19 deg  cmd acc p95 23.7  rig_off=slip clip=25
  181/192  94.3%  fails {'fell': 11, 'accel': 0, 'slip': 0}  start dev fail/pass 0.040/0.031 rad  calib fail/pass 0.20/0.19 deg  cmd acc p95 17.6  rig_off=slip
  180/192  93.8%  fails {'fell': 12, 'accel': 0, 'slip': 0}  start dev fail/pass 0.038/0.031 rad  calib fail/pass 0.21/0.18 deg  cmd acc p95 20.8  tau=3 accel_cost=1.5 plan_cart_m=0.07 rig_off=slip clip=25
  178/192  92.7%  fails {'fell': 14, 'accel': 0, 'slip': 0}  start dev fail/pass 0.038/0.031 rad  calib fail/pass 0.20/0.19 deg  cmd acc p95 17.5  tau=3 accel_cost=1.5 plan_cart_m=0.07 rig_off=slip
  172/192  89.6%  fails {'fell': 20, 'accel': 0, 'slip': 0}  start dev fail/pass 0.039/0.030 rad  calib fail/pass 0.19/0.19 deg  cmd acc p95 17.6  tau=3 accel_cost=1.5 plan_cart_m=0.07 rig_off=sensor
  168/192  87.5%  fails {'fell': 24, 'accel': 0, 'slip': 0}  start dev fail/pass 0.040/0.030 rad  calib fail/pass 0.20/0.19 deg  cmd acc p95 17.6  rig_off=latency
  167/192  87.0%  fails {'fell': 25, 'accel': 0, 'slip': 0}  start dev fail/pass 0.043/0.029 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95 17.7  tau=3 accel_cost=1.5 plan_cart_m=0.07 rig_off=spread
  166/192  86.5%  fails {'fell': 26, 'accel': 0, 'slip': 0}  start dev fail/pass 0.039/0.030 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 17.6  tau=3 accel_cost=1.5 plan_cart_m=0.07 rig_off=latency
  164/192  85.4%  fails {'fell': 28, 'accel': 0, 'slip': 0}  start dev fail/pass 0.038/0.030 rad  calib fail/pass 0.18/0.19 deg  cmd acc p95 17.6  rig_off=sensor
  161/192  83.9%  fails {'fell': 31, 'accel': 0, 'slip': 0}  start dev fail/pass 0.036/0.030 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 17.7  tau=3 accel_cost=1.5 plan_cart_m=0.07 rig_off=stall
  160/192  83.3%  fails {'fell': 32, 'accel': 0, 'slip': 0}  start dev fail/pass 0.037/0.030 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 17.7  tau=3 accel_cost=1.5 plan_cart_m=0.07
  159/192  82.8%  fails {'fell': 33, 'accel': 0, 'slip': 0}  start dev fail/pass 0.037/0.030 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 17.5  tau=3 accel_cost=1.5 plan_cart_m=0.07 rig_off=timer
  157/192  81.8%  fails {'fell': 35, 'accel': 0, 'slip': 0}  start dev fail/pass 0.037/0.030 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 25.1  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=25
  151/192  78.6%  fails {'fell': 41, 'accel': 0, 'slip': 0}  start dev fail/pass 0.035/0.030 rad  calib fail/pass 0.18/0.19 deg  cmd acc p95 17.7  rig_off=stall
  150/192  78.1%  fails {'fell': 42, 'accel': 0, 'slip': 0}  start dev fail/pass 0.037/0.030 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95 17.7  rig_off=spread
  149/192  77.6%  fails {'fell': 43, 'accel': 0, 'slip': 0}  start dev fail/pass 0.036/0.030 rad  calib fail/pass 0.18/0.19 deg  cmd acc p95 17.7  BASE
  148/192  77.1%  fails {'fell': 44, 'accel': 0, 'slip': 0}  start dev fail/pass 0.036/0.030 rad  calib fail/pass 0.19/0.19 deg  cmd acc p95 17.5  rig_off=timer
  142/192  74.0%  fails {'fell': 50, 'accel': 0, 'slip': 0}  start dev fail/pass 0.035/0.030 rad  calib fail/pass 0.19/0.19 deg  cmd acc p95 25.3  clip=25
##### balance diag: exit 0, 3.4 min
##### swing-up diag: loop_teacher_search.py --task swingup --mode diag --holdout 128 --workers 10
swingup DIAG: 20 variants x 128 holdout starts, 10 workers
  diag: 128/2560 episodes (0.4 min)
  diag: 256/2560 episodes (0.4 min)
  diag: 384/2560 episodes (0.7 min)
  diag: 512/2560 episodes (0.7 min)
  diag: 640/2560 episodes (0.8 min)
  diag: 768/2560 episodes (1.0 min)
  diag: 896/2560 episodes (1.0 min)
  diag: 1024/2560 episodes (1.3 min)
  diag: 1152/2560 episodes (1.3 min)
  diag: 1280/2560 episodes (1.4 min)
  diag: 1408/2560 episodes (1.6 min)
  diag: 1536/2560 episodes (1.7 min)
  diag: 1664/2560 episodes (1.9 min)
  diag: 1792/2560 episodes (2.0 min)
  diag: 1920/2560 episodes (2.1 min)
  diag: 2048/2560 episodes (2.2 min)
  diag: 2176/2560 episodes (2.4 min)
  diag: 2304/2560 episodes (2.6 min)
  diag: 2432/2560 episodes (2.6 min)
  diag: 2560/2560 episodes (2.8 min)
  128/128 100.0%  fails {'fell': 0, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95  9.2  rig_off=sensor,slip,latency,spread,stall,timer
  128/128 100.0%  fails {'fell': 0, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95  9.5  tau=3 accel_cost=1.5 plan_cart_m=0.07 rig_off=sensor,slip,latency,spread,stall,timer
  122/128  95.3%  fails {'fell': 6, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95 13.9  rig_off=spread
  122/128  95.3%  fails {'fell': 6, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95 13.7  tau=3 accel_cost=1.5 plan_cart_m=0.07 rig_off=spread
  121/128  94.5%  fails {'fell': 6, 'accel': 0, 'slip': 1}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.18/0.18 deg  cmd acc p95 17.5  rig_off=sensor
  119/128  93.0%  fails {'fell': 7, 'accel': 0, 'slip': 2}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.19/0.18 deg  cmd acc p95 17.5  tau=3 accel_cost=1.5 plan_cart_m=0.07 rig_off=sensor
  118/128  92.2%  fails {'fell': 10, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 17.6  tau=3 accel_cost=1.5 plan_cart_m=0.07 rig_off=slip
  118/128  92.2%  fails {'fell': 10, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 25.2  tau=3 accel_cost=1.5 plan_cart_m=0.07 rig_off=slip clip=25
  107/128  83.6%  fails {'fell': 21, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.21/0.18 deg  cmd acc p95 25.1  rig_off=slip clip=25
  105/128  82.0%  fails {'fell': 23, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.21/0.18 deg  cmd acc p95 17.6  rig_off=slip
  105/128  82.0%  fails {'fell': 19, 'accel': 0, 'slip': 4}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 17.6  tau=3 accel_cost=1.5 plan_cart_m=0.07 rig_off=latency
  102/128  79.7%  fails {'fell': 21, 'accel': 0, 'slip': 5}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 17.6  tau=3 accel_cost=1.5 plan_cart_m=0.07 rig_off=stall
  100/128  78.1%  fails {'fell': 24, 'accel': 0, 'slip': 4}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 17.5  tau=3 accel_cost=1.5 plan_cart_m=0.07 rig_off=timer
   98/128  76.6%  fails {'fell': 26, 'accel': 0, 'slip': 4}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 17.6  rig_off=latency
   96/128  75.0%  fails {'fell': 29, 'accel': 0, 'slip': 3}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.21/0.18 deg  cmd acc p95 17.6  rig_off=stall
   96/128  75.0%  fails {'fell': 28, 'accel': 0, 'slip': 4}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 17.7  tau=3 accel_cost=1.5 plan_cart_m=0.07
   92/128  71.9%  fails {'fell': 33, 'accel': 0, 'slip': 3}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 17.7  BASE
   92/128  71.9%  fails {'fell': 33, 'accel': 0, 'slip': 3}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 17.5  rig_off=timer
   92/128  71.9%  fails {'fell': 33, 'accel': 0, 'slip': 3}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 25.4  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=25
   86/128  67.2%  fails {'fell': 40, 'accel': 0, 'slip': 2}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.20/0.17 deg  cmd acc p95 25.2  clip=25
##### swing-up diag: exit 0, 2.8 min
##### eval balance copies: loop_eval_policy.py --runs L002_env_balance,L002_accel_balance,L004_env_balance,L004_accel_balance --episodes 192 --workers 10
  L002_env_balance         161/192  83.9%  fails {'fell': 31, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 17.6  (0.4 min)
  L002_accel_balance       162/192  84.4%  fails {'fell': 30, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 17.6  (0.3 min)
  L004_env_balance         161/192  83.9%  fails {'fell': 31, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 17.6  (0.3 min)
  L004_accel_balance       160/192  83.3%  fails {'fell': 32, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 17.6  (0.3 min)
##### eval balance copies: exit 0, 1.2 min
##### eval swing-up copies: loop_eval_policy.py --runs L002_env_swingup,L002_accel_swingup,L004_env_swingup,L004_accel_swingup --episodes 128 --workers 10
  L002_env_swingup          96/128  75.0%  fails {'fell': 31, 'accel': 0, 'slip': 1}  hold med  8.0s  cmd acc p95 17.7  (0.3 min)
  L002_accel_swingup        98/128  76.6%  fails {'fell': 29, 'accel': 0, 'slip': 1}  hold med  7.9s  cmd acc p95 17.7  (0.2 min)
  L004_env_swingup         105/128  82.0%  fails {'fell': 22, 'accel': 0, 'slip': 1}  hold med  8.0s  cmd acc p95 17.6  (0.2 min)
  L004_accel_swingup       102/128  79.7%  fails {'fell': 23, 'accel': 0, 'slip': 3}  hold med  7.9s  cmd acc p95 17.6  (0.2 min)
##### eval swing-up copies: exit 0, 1.0 min
```

## Report command 0 (last lines)

```
[2026-12-05 12:39:58] $ C:\Python314\python.exe -u ~\trainloop\work\triple_rig\report.py --prefix L004
Report (4 runs): ~\trainloop\work\triple_rig\runs\L004_report_20261205-1239.zip
Upload that zip to Claude.
```
