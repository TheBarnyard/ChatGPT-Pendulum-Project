# Job 0006_clamp_copy: Copy the 13 m/s^2-clamp teachers (L006) + search clamps 8-13 + test L006 on 192/128 new starts

- Started 2026-12-05 13:15:26, ended 2026-12-05 13:34:19, 0.32 h of a 1.5 h cap
- Stop reason: **finished**, exit code 0
- Command: `python loop_round6.py`
- Files changed in the work copy: imitate_rig_loop.py, lanes4_loop.py, loop_round6.py, loop_teacher_search.py
- GPU: max 42 C, avg 41.6 C, util 0.0 %, mem max 2025 MiB
- CPU temp max n/a C, RAM max 44.0 %
- Report command `python report.py --prefix L006`: exit 0 (finished)

## Collected files

- runs/loop_search/balance_search6.json (0.03 MB)
- runs/loop_search/swingup_search6.json (0.03 MB)
- runs/loop_search/eval_L006_accel_balance.json (0.00 MB)
- runs/loop_search/eval_L006_accel_swingup.json (0.00 MB)
- runs/loop_search/eval_L006_env_balance.json (0.00 MB)
- runs/loop_search/eval_L006_env_swingup.json (0.00 MB)
- runs/L006_report_20261205-1334.zip (0.01 MB)
- runs/L006_lanes.json (0.00 MB)
- runs/L006_accel_balance/status.json (0.00 MB)
- runs/L006_accel_swingup/status.json (0.00 MB)
- runs/L006_env_balance/status.json (0.00 MB)
- runs/L006_env_swingup/status.json (0.00 MB)
- runs/L006_accel_balance/best.zip (1.49 MB)
- runs/L006_accel_swingup/best.zip (1.49 MB)
- runs/L006_env_balance/best.zip (1.49 MB)
- runs/L006_env_swingup/best.zip (1.49 MB)

## Why this job

0005: a LOWER teacher clamp wins clearly. Clamp 13 m/s^2: balance 224/256 (87.5 %) vs 213/256 (83.2 %) at 17.5, swing-up 150/170 (88.2 %) vs 125/170 (73.5 %), slip p95 1.4 mm vs 99 mm. Jerk limits and the speed-dependent clamp help less. 13 was the lowest tried, so this round copies clamp-13 teachers (L006, loop copies lanes4_loop.py + imitate_rig_loop.py with --teacher-clip; originals untouched) and searches 8-13 plus retuning at 12.

## Last lines of the console

```
  search: 2070/2304 episodes (1.8 min)
  search: 2185/2304 episodes (1.8 min)
  search: 2300/2304 episodes (1.9 min)
SEARCH (128 starts):
  111/128  86.7%  hold med 10.0s  cmd acc p95 13.2  slip p95  1.4mm  fails {'fell': 17, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=13
  111/128  86.7%  hold med 10.0s  cmd acc p95 12.3  slip p95  1.2mm  fails {'fell': 17, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 lp_m=0.03 plan_cart_m=0.07 clip=12
  110/128  85.9%  hold med 10.0s  cmd acc p95 12.3  slip p95  1.2mm  fails {'fell': 18, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12
  109/128  85.2%  hold med 10.0s  cmd acc p95 12.3  slip p95  1.2mm  fails {'fell': 19, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=12
  109/128  85.2%  hold med 10.0s  cmd acc p95 12.0  slip p95  1.0mm  fails {'fell': 19, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=12 vfac=0.7
  108/128  84.4%  hold med 10.0s  cmd acc p95 12.3  slip p95  1.2mm  fails {'fell': 20, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=12 jerk=1000
  107/128  83.6%  hold med 10.0s  cmd acc p95 12.2  slip p95  1.1mm  fails {'fell': 21, 'accel': 0, 'slip': 0}  accel_cost=1.5 plan_cart_m=0.07 clip=12
  106/128  82.8%  hold med 10.0s  cmd acc p95 12.3  slip p95  1.4mm  fails {'fell': 22, 'accel': 0, 'slip': 0}  tau=3 plan_cart_m=0.07 clip=12
  106/128  82.8%  hold med 10.0s  cmd acc p95 12.3  slip p95  1.2mm  fails {'fell': 22, 'accel': 0, 'slip': 0}  tau=3 obs_s=3 accel_cost=1.5 plan_cart_m=0.07 clip=12
  105/128  82.0%  hold med 10.0s  cmd acc p95 17.6  slip p95 86.7mm  fails {'fell': 23, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07
  104/128  81.2%  hold med 10.0s  cmd acc p95 11.3  slip p95  1.1mm  fails {'fell': 24, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=11
   99/128  77.3%  hold med 10.0s  cmd acc p95 10.5  slip p95  1.0mm  fails {'fell': 29, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=12 vfac=0.6
   98/128  76.6%  hold med 10.0s  cmd acc p95 12.2  slip p95  1.2mm  fails {'fell': 30, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 lp_m=0.08 plan_cart_m=0.07 clip=12
   97/128  75.8%  hold med 10.0s  cmd acc p95 10.3  slip p95  1.0mm  fails {'fell': 31, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=10
   95/128  74.2%  hold med 10.0s  cmd acc p95 12.0  slip p95  0.9mm  fails {'fell': 33, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1 plan_cart_m=0.07 clip=12
  holdout: 76/1536 episodes (0.6 min)
  holdout: 152/1536 episodes (0.6 min)
  holdout: 228/1536 episodes (0.6 min)
  holdout: 304/1536 episodes (0.6 min)
  holdout: 380/1536 episodes (0.6 min)
  holdout: 456/1536 episodes (0.6 min)
  holdout: 532/1536 episodes (0.6 min)
  holdout: 608/1536 episodes (0.6 min)
  holdout: 684/1536 episodes (1.0 min)
  holdout: 760/1536 episodes (1.0 min)
  holdout: 836/1536 episodes (1.1 min)
  holdout: 912/1536 episodes (1.1 min)
  holdout: 988/1536 episodes (1.1 min)
  holdout: 1064/1536 episodes (1.1 min)
  holdout: 1140/1536 episodes (1.1 min)
  holdout: 1216/1536 episodes (1.1 min)
  holdout: 1292/1536 episodes (1.5 min)
  holdout: 1368/1536 episodes (1.5 min)
  holdout: 1444/1536 episodes (1.5 min)
  holdout: 1520/1536 episodes (1.5 min)
HOLDOUT (256 new starts):
  225/256  87.9%  hold med 10.0s  cmd acc p95 12.3  slip p95  1.2mm  fails {'fell': 31, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12
  225/256  87.9%  hold med 10.0s  cmd acc p95 12.2  slip p95  1.2mm  fails {'fell': 31, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 lp_m=0.03 plan_cart_m=0.07 clip=12
  224/256  87.5%  hold med 10.0s  cmd acc p95 13.2  slip p95  1.4mm  fails {'fell': 32, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=13
  219/256  85.5%  hold med 10.0s  cmd acc p95 12.2  slip p95  1.2mm  fails {'fell': 37, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=12
  219/256  85.5%  hold med 10.0s  cmd acc p95 12.0  slip p95  1.0mm  fails {'fell': 37, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=12 vfac=0.7
  218/256  85.2%  hold med 10.0s  cmd acc p95 12.2  slip p95  1.2mm  fails {'fell': 38, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=12 jerk=1000
wrote runs/loop_search/balance_search6.json (3.5 min)
swingup teacher search: 23 variants x 85 starts, then top 5 x 170 holdout starts, 10 workers
  search: 97/1955 episodes (0.3 min)
  search: 194/1955 episodes (0.3 min)
  search: 291/1955 episodes (0.5 min)
  search: 388/1955 episodes (0.5 min)
  search: 485/1955 episodes (0.7 min)
  search: 582/1955 episodes (0.7 min)
  search: 679/1955 episodes (0.9 min)
  search: 776/1955 episodes (0.9 min)
  search: 873/1955 episodes (1.1 min)
  search: 970/1955 episodes (1.1 min)
  search: 1067/1955 episodes (1.3 min)
  search: 1164/1955 episodes (1.3 min)
  search: 1261/1955 episodes (1.5 min)
  search: 1358/1955 episodes (1.5 min)
  search: 1455/1955 episodes (1.6 min)
  search: 1552/1955 episodes (1.8 min)
  search: 1649/1955 episodes (1.8 min)
  search: 1746/1955 episodes (2.0 min)
  search: 1843/1955 episodes (2.0 min)
  search: 1940/1955 episodes (2.1 min)
SEARCH (85 starts):
   76/85   89.4%  hold med  8.0s  cmd acc p95 13.1  slip p95  1.4mm  fails {'fell': 9, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=13
   75/85   88.2%  hold med  8.0s  cmd acc p95 12.2  slip p95  1.3mm  fails {'fell': 10, 'accel': 0, 'slip': 0}  tau=3 plan_cart_m=0.07 clip=12
   74/85   87.1%  hold med  8.0s  cmd acc p95 12.2  slip p95  1.3mm  fails {'fell': 11, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=12
   74/85   87.1%  hold med  8.0s  cmd acc p95 12.2  slip p95  1.3mm  fails {'fell': 11, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12
   74/85   87.1%  hold med  8.0s  cmd acc p95 12.3  slip p95  1.5mm  fails {'fell': 11, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.05 clip=12
   73/85   85.9%  hold med  8.0s  cmd acc p95 12.2  slip p95  1.3mm  fails {'fell': 12, 'accel': 0, 'slip': 0}  accel_cost=1.5 plan_cart_m=0.07 clip=12
   73/85   85.9%  hold med  8.0s  cmd acc p95 12.2  slip p95  1.3mm  fails {'fell': 12, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 lp_m=0.03 plan_cart_m=0.07 clip=12
   73/85   85.9%  hold med  8.0s  cmd acc p95 12.0  slip p95  1.3mm  fails {'fell': 12, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=12 vfac=0.7
   72/85   84.7%  hold med  8.0s  cmd acc p95 11.2  slip p95  1.3mm  fails {'fell': 13, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=11
   72/85   84.7%  hold med  8.0s  cmd acc p95 12.2  slip p95  1.3mm  fails {'fell': 13, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=12 jerk=1000
   72/85   84.7%  hold med  8.0s  cmd acc p95 12.2  slip p95  1.4mm  fails {'fell': 13, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=12 plan_angle_deg=3.5
   72/85   84.7%  hold med  7.9s  cmd acc p95 12.2  slip p95  1.3mm  fails {'fell': 13, 'accel': 0, 'slip': 0}  tau=3 accel_cost=3 plan_cart_m=0.07 clip=12
   71/85   83.5%  hold med  8.0s  cmd acc p95 10.2  slip p95  1.3mm  fails {'fell': 14, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=10
   71/85   83.5%  hold med  8.0s  cmd acc p95 12.3  slip p95  1.5mm  fails {'fell': 14, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 plan_accel_cost=1.5 clip=12
   71/85   83.5%  hold med  7.9s  cmd acc p95 12.2  slip p95  1.3mm  fails {'fell': 14, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 lp_m=0.08 plan_cart_m=0.07 clip=12
  holdout: 42/850 episodes (0.4 min)
  holdout: 84/850 episodes (0.4 min)
  holdout: 126/850 episodes (0.4 min)
  holdout: 168/850 episodes (0.4 min)
  holdout: 210/850 episodes (0.5 min)
  holdout: 252/850 episodes (0.5 min)
  holdout: 294/850 episodes (0.5 min)
  holdout: 336/850 episodes (0.5 min)
  holdout: 378/850 episodes (0.5 min)
  holdout: 420/850 episodes (0.5 min)
  holdout: 462/850 episodes (0.8 min)
  holdout: 504/850 episodes (0.8 min)
  holdout: 546/850 episodes (0.9 min)
  holdout: 588/850 episodes (0.9 min)
  holdout: 630/850 episodes (0.9 min)
  holdout: 672/850 episodes (0.9 min)
  holdout: 714/850 episodes (0.9 min)
  holdout: 756/850 episodes (0.9 min)
  holdout: 798/850 episodes (0.9 min)
  holdout: 840/850 episodes (0.9 min)
HOLDOUT (170 new starts):
  153/170  90.0%  hold med  8.0s  cmd acc p95 12.2  slip p95  1.3mm  fails {'fell': 17, 'accel': 0, 'slip': 0}  tau=3 plan_cart_m=0.07 clip=12
  153/170  90.0%  hold med  8.0s  cmd acc p95 12.2  slip p95  1.3mm  fails {'fell': 17, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12
  151/170  88.8%  hold med  8.0s  cmd acc p95 12.2  slip p95  1.3mm  fails {'fell': 19, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=12
  150/170  88.2%  hold med  8.0s  cmd acc p95 13.2  slip p95  1.7mm  fails {'fell': 20, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=13
  149/170  87.6%  hold med  8.0s  cmd acc p95 12.3  slip p95  1.6mm  fails {'fell': 21, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.05 clip=12
wrote runs/loop_search/swingup_search6.json (3.0 min)
##### teacher search grid 6: exit 0, 6.5 min
##### eval balance copies: loop_eval_policy.py --runs L006_env_balance,L006_accel_balance --episodes 192 --workers 10
  L006_env_balance         164/192  85.4%  fails {'fell': 28, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 13.6  (0.4 min)
  L006_accel_balance       163/192  84.9%  fails {'fell': 29, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 15.6  (0.3 min)
##### eval balance copies: exit 0, 0.6 min
##### eval swing-up copies: loop_eval_policy.py --runs L006_env_swingup,L006_accel_swingup --episodes 128 --workers 10
  L006_env_swingup         106/128  82.8%  fails {'fell': 22, 'accel': 0, 'slip': 0}  hold med  7.9s  cmd acc p95 16.9  (0.3 min)
  L006_accel_swingup       110/128  85.9%  fails {'fell': 18, 'accel': 0, 'slip': 0}  hold med  8.0s  cmd acc p95 14.6  (0.2 min)
##### eval swing-up copies: exit 0, 0.5 min
```

## Report command 0 (last lines)

```
[2026-12-05 13:34:15] $ C:\Python314\python.exe -u ~\trainloop\work\triple_rig\report.py --prefix L006
Report (4 runs): ~\trainloop\work\triple_rig\runs\L006_report_20261205-1334.zip
Upload that zip to Claude.
```
