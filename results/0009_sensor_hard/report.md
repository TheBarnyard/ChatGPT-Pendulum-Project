# Job 0009_sensor_hard: Split the sensor loss (calibration vs radio), estimator variants, and what breaks the hard rig worlds (12 m/s^2)

- Started 2026-12-05 14:37:04, ended 2026-12-05 14:40:48, 0.06 h of a 1 h cap
- Stop reason: **finished**, exit code 0
- Command: `python loop_round9.py`
- Files changed in the work copy: loop_round9.py, loop_teacher_search.py
- GPU: max 41 C, avg 41.0 C, util 1.0 %, mem max 1799 MiB
- CPU temp max n/a C, RAM max 43.0 %

## Collected files

- runs/loop_search/balance_diag9.json (0.04 MB)
- runs/loop_search/swingup_diag9.json (0.03 MB)

## Why this job

0008 at the 12 m/s^2 clamp (holdout): balance teacher 86.5 % -> 95.3 % sensor off, 93.8 % latency off, 89.1 % spread off, 97.9 % all off; swing-up 88.3 % -> 99.2 % sensor off, 95.3 % spread off. Harder rigs: 'hard' worlds collapse teacher AND copies (balance ~20 %, swing-up ~8 %); the weak 12-03 drive gives ~60-67 % (8-10 m/s^2 clamps do not help it). So the controller design, not the copying, limits robustness. This round finds which part of 'sensor' matters (calibration offset vs radio loss), tries the kf estimator and other observer levels, and switches parts off inside the hard worlds.

## Last lines of the console

```
[2026-12-05 14:37:07] $ C:\Python314\python.exe -u ~\trainloop\work\triple_rig\loop_round9.py
##### balance grid 9: loop_teacher_search.py --task balance --mode diag --grid 9 --holdout 192 --workers 10
balance DIAG: 18 variants x 192 holdout starts, 10 workers
  diag: 172/3456 episodes (0.5 min)
  diag: 344/3456 episodes (0.5 min)
  diag: 516/3456 episodes (0.8 min)
  diag: 688/3456 episodes (0.8 min)
  diag: 860/3456 episodes (0.8 min)
  diag: 1032/3456 episodes (0.8 min)
  diag: 1204/3456 episodes (0.8 min)
  diag: 1376/3456 episodes (0.8 min)
  diag: 1548/3456 episodes (1.1 min)
  diag: 1720/3456 episodes (1.2 min)
  diag: 1892/3456 episodes (1.2 min)
  diag: 2064/3456 episodes (1.5 min)
  diag: 2236/3456 episodes (1.5 min)
  diag: 2408/3456 episodes (1.5 min)
  diag: 2580/3456 episodes (1.5 min)
  diag: 2752/3456 episodes (1.6 min)
  diag: 2924/3456 episodes (1.7 min)
  diag: 3096/3456 episodes (1.8 min)
  diag: 3268/3456 episodes (1.8 min)
  diag: 3440/3456 episodes (1.8 min)
  170/192  88.5%  fails {'fell': 22, 'accel': 0, 'slip': 0}  start dev fail/pass 0.042/0.030 rad  calib fail/pass 0.19/0.19 deg  cmd acc p95 12.2  tau=2 obs_s=8 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12
  167/192  87.0%  fails {'fell': 25, 'accel': 0, 'slip': 0}  start dev fail/pass 0.040/0.030 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 12.2  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 ploss0=1
  166/192  86.5%  fails {'fell': 26, 'accel': 0, 'slip': 0}  start dev fail/pass 0.040/0.030 rad  calib fail/pass 0.20/0.19 deg  cmd acc p95 12.2  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12
  166/192  86.5%  fails {'fell': 26, 'accel': 0, 'slip': 0}  start dev fail/pass 0.041/0.030 rad  calib fail/pass 0.19/0.19 deg  cmd acc p95 12.2  tau=2 obs_s=12 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12
  157/192  81.8%  fails {'fell': 35, 'accel': 0, 'slip': 0}  start dev fail/pass 0.037/0.030 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 calib0=1 ploss0=1
  154/192  80.2%  fails {'fell': 38, 'accel': 0, 'slip': 0}  start dev fail/pass 0.036/0.030 rad  calib fail/pass 0.19/0.19 deg  cmd acc p95 12.2  tau=2 obs_s=20 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12
  153/192  79.7%  fails {'fell': 39, 'accel': 0, 'slip': 0}  start dev fail/pass 0.036/0.030 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 calib0=1
  101/192  52.6%  fails {'fell': 91, 'accel': 0, 'slip': 0}  start dev fail/pass 0.032/0.030 rad  calib fail/pass 0.37/0.37 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=sensor clip=12 env_a=12 world=hard
   83/192  43.2%  fails {'fell': 109, 'accel': 0, 'slip': 0}  start dev fail/pass 0.032/0.031 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=spread clip=12 env_a=12 world=hard
   68/192  35.4%  fails {'fell': 124, 'accel': 0, 'slip': 0}  start dev fail/pass 0.032/0.030 rad  calib fail/pass 0.39/0.33 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=latency clip=12 env_a=12 world=hard
   64/192  33.3%  fails {'fell': 128, 'accel': 0, 'slip': 0}  start dev fail/pass 0.031/0.031 rad  calib fail/pass 0.38/0.35 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=stall clip=12 env_a=12 world=hard
   41/192  21.4%  fails {'fell': 151, 'accel': 0, 'slip': 0}  start dev fail/pass 0.031/0.032 rad  calib fail/pass 0.38/0.34 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=slip clip=12 env_a=12 world=hard
   39/192  20.3%  fails {'fell': 153, 'accel': 0, 'slip': 0}  start dev fail/pass 0.031/0.031 rad  calib fail/pass 0.38/0.33 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 world=hard
   39/192  20.3%  fails {'fell': 153, 'accel': 0, 'slip': 0}  start dev fail/pass 0.031/0.033 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 world=hard calib0=1
   16/192   8.3%  fails {'fell': 176, 'accel': 0, 'slip': 0}  start dev fail/pass 0.031/0.029 rad  calib fail/pass 0.19/0.16 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 est=kf
   14/192   7.3%  fails {'fell': 178, 'accel': 0, 'slip': 0}  start dev fail/pass 0.031/0.028 rad  calib fail/pass 0.19/0.16 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 est=kf kf_q=10000
    9/192   4.7%  fails {'fell': 183, 'accel': 0, 'slip': 0}  start dev fail/pass 0.031/0.028 rad  calib fail/pass 0.19/0.17 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 est=kf kf_q=300000
    8/192   4.2%  fails {'fell': 184, 'accel': 0, 'slip': 0}  start dev fail/pass 0.031/0.028 rad  calib fail/pass 0.19/0.14 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 est=kf kf_q=100000
##### balance grid 9: exit 0, 1.9 min
##### swing-up grid 9: loop_teacher_search.py --task swingup --mode diag --grid 9 --holdout 128 --workers 10
swingup DIAG: 18 variants x 128 holdout starts, 10 workers
  diag: 115/2304 episodes (0.4 min)
  diag: 230/2304 episodes (0.4 min)
  diag: 345/2304 episodes (0.7 min)
  diag: 460/2304 episodes (0.7 min)
  diag: 575/2304 episodes (0.7 min)
  diag: 690/2304 episodes (0.7 min)
  diag: 805/2304 episodes (0.9 min)
  diag: 920/2304 episodes (0.9 min)
  diag: 1035/2304 episodes (1.1 min)
  diag: 1150/2304 episodes (1.2 min)
  diag: 1265/2304 episodes (1.2 min)
  diag: 1380/2304 episodes (1.4 min)
  diag: 1495/2304 episodes (1.4 min)
  diag: 1610/2304 episodes (1.5 min)
  diag: 1725/2304 episodes (1.5 min)
  diag: 1840/2304 episodes (1.6 min)
  diag: 1955/2304 episodes (1.7 min)
  diag: 2070/2304 episodes (1.7 min)
  diag: 2185/2304 episodes (1.7 min)
  diag: 2300/2304 episodes (1.8 min)
  120/128  93.8%  fails {'fell': 8, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95 12.1  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 calib0=1 ploss0=1
  117/128  91.4%  fails {'fell': 11, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95 12.1  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 calib0=1
  117/128  91.4%  fails {'fell': 11, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 12.1  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 ploss0=1
  115/128  89.8%  fails {'fell': 13, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 12.1  tau=2 obs_s=8 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12
  114/128  89.1%  fails {'fell': 14, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 12.2  tau=2 obs_s=12 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12
  113/128  88.3%  fails {'fell': 15, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 12.2  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12
  105/128  82.0%  fails {'fell': 23, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.19/0.18 deg  cmd acc p95 12.2  tau=2 obs_s=20 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12
   55/128  43.0%  fails {'fell': 73, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=spread clip=12 env_a=12 world=hard
   53/128  41.4%  fails {'fell': 75, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.38/0.34 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=sensor clip=12 env_a=12 world=hard
   26/128  20.3%  fails {'fell': 102, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.38/0.32 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=latency clip=12 env_a=12 world=hard
   23/128  18.0%  fails {'fell': 105, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 world=hard calib0=1
   20/128  15.6%  fails {'fell': 108, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.37/0.32 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=stall clip=12 env_a=12 world=hard
   13/128  10.2%  fails {'fell': 115, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.38/0.29 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 world=hard
   12/128   9.4%  fails {'fell': 116, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.37/0.30 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=slip clip=12 env_a=12 world=hard
    8/128   6.2%  fails {'fell': 120, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.18/0.17 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 est=kf kf_q=10000
    7/128   5.5%  fails {'fell': 121, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.18/0.17 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 est=kf kf_q=300000
    6/128   4.7%  fails {'fell': 122, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.18/0.17 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 est=kf
    6/128   4.7%  fails {'fell': 122, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.19/0.13 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 est=kf kf_q=100000
##### swing-up grid 9: exit 0, 1.8 min
```
