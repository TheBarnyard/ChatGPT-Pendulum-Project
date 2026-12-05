# Job 0008_diag12_hard: What is left at the 12 m/s^2 clamp + L007 copies in hard rig worlds and with the weak (slipping) drive

- Started 2026-12-05 14:20:43, ended 2026-12-05 14:26:41, 0.10 h of a 1 h cap
- Stop reason: **finished**, exit code 0
- Command: `python loop_round8.py`
- Files changed in the work copy: loop_eval_policy.py, loop_round8.py, loop_teacher_search.py
- GPU: max 42 C, avg 41.2 C, util 0.0 %, mem max 1735 MiB
- CPU temp max n/a C, RAM max 44.0 %

## Collected files

- runs/loop_search/balance_diag12.json (0.02 MB)
- runs/loop_search/swingup_diag12.json (0.02 MB)
- runs/loop_search/eval_L007_accel_balance_hard.json (0.00 MB)
- runs/loop_search/eval_L007_accel_swingup_hard.json (0.00 MB)
- runs/loop_search/eval_L007_env_balance_hard.json (0.00 MB)
- runs/loop_search/eval_L007_env_swingup_hard.json (0.00 MB)
- runs/loop_search/eval_L007b_accel_balance_hard.json (0.00 MB)
- runs/loop_search/eval_L007b_accel_swingup_hard.json (0.00 MB)
- runs/loop_search/eval_L007b_env_balance_hard.json (0.00 MB)
- runs/loop_search/eval_L007b_env_swingup_hard.json (0.00 MB)
- runs/loop_search/eval_L007_accel_balance_weak.json (0.00 MB)
- runs/loop_search/eval_L007_accel_swingup_weak.json (0.00 MB)
- runs/loop_search/eval_L007_env_balance_weak.json (0.00 MB)
- runs/loop_search/eval_L007_env_swingup_weak.json (0.00 MB)
- runs/loop_search/eval_L007b_accel_balance_weak.json (0.00 MB)
- runs/loop_search/eval_L007b_accel_swingup_weak.json (0.00 MB)
- runs/loop_search/eval_L007b_env_balance_weak.json (0.00 MB)
- runs/loop_search/eval_L007b_env_swingup_weak.json (0.00 MB)

## Why this job

0007: with the 12 m/s^2 clamp in the environment the copies match their teachers: balance L007 env/accel 86.5/86.5 % (192 new starts; teacher 87.9 %), swing-up L007 env 91.4 %, L007b accel 92.2 % (128; teacher 90.0 %); final checks 18/20 balance, 20/20 swing-up (baseline rig18i 16/20, 19/20); cmd acc p95 12.1 m/s^2, no slip failures. Longer DAgger (L007b) did not help balance. This round measures what is still lost at 12 and how much margin the copies have on harder rigs (open question 32: the real cart may still slip).

## Last lines of the console

```
[2026-12-05 14:20:48] $ C:\Python314\python.exe -u ~\trainloop\work\triple_rig\loop_round8.py
##### balance diag at 12: loop_teacher_search.py --task balance --mode diag --grid 12 --holdout 192 --workers 10
balance DIAG: 12 variants x 192 holdout starts, 10 workers
  diag: 115/2304 episodes (0.4 min)
  diag: 230/2304 episodes (0.4 min)
  diag: 345/2304 episodes (0.5 min)
  diag: 460/2304 episodes (0.5 min)
  diag: 575/2304 episodes (0.8 min)
  diag: 690/2304 episodes (0.9 min)
  diag: 805/2304 episodes (0.9 min)
  diag: 920/2304 episodes (0.9 min)
  diag: 1035/2304 episodes (1.2 min)
  diag: 1150/2304 episodes (1.2 min)
  diag: 1265/2304 episodes (1.3 min)
  diag: 1380/2304 episodes (1.3 min)
  diag: 1495/2304 episodes (1.3 min)
  diag: 1610/2304 episodes (1.5 min)
  diag: 1725/2304 episodes (1.5 min)
  diag: 1840/2304 episodes (1.6 min)
  diag: 1955/2304 episodes (1.6 min)
  diag: 2070/2304 episodes (1.7 min)
  diag: 2185/2304 episodes (1.7 min)
  diag: 2300/2304 episodes (1.7 min)
  188/192  97.9%  fails {'fell': 4, 'accel': 0, 'slip': 0}  start dev fail/pass 0.061/0.030 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95 12.0  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=sensor,slip,latency,spread,stall,timer clip=12 env_a=12
  183/192  95.3%  fails {'fell': 9, 'accel': 0, 'slip': 0}  start dev fail/pass 0.048/0.030 rad  calib fail/pass 0.18/0.19 deg  cmd acc p95 12.1  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=sensor clip=12 env_a=12
  180/192  93.8%  fails {'fell': 12, 'accel': 0, 'slip': 0}  start dev fail/pass 0.050/0.030 rad  calib fail/pass 0.19/0.19 deg  cmd acc p95 12.0  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=latency clip=12 env_a=12
  171/192  89.1%  fails {'fell': 21, 'accel': 0, 'slip': 0}  start dev fail/pass 0.044/0.030 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=spread clip=12 env_a=12
  168/192  87.5%  fails {'fell': 24, 'accel': 0, 'slip': 0}  start dev fail/pass 0.039/0.030 rad  calib fail/pass 0.20/0.19 deg  cmd acc p95 12.1  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=stall clip=12 env_a=12
  167/192  87.0%  fails {'fell': 25, 'accel': 0, 'slip': 0}  start dev fail/pass 0.038/0.030 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 12.2  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=slip clip=12 env_a=12
  166/192  86.5%  fails {'fell': 26, 'accel': 0, 'slip': 0}  start dev fail/pass 0.040/0.030 rad  calib fail/pass 0.20/0.19 deg  cmd acc p95 12.2  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12
  124/192  64.6%  fails {'fell': 68, 'accel': 0, 'slip': 0}  start dev fail/pass 0.035/0.029 rad  calib fail/pass 0.18/0.19 deg  cmd acc p95 10.4  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=10 env_a=10 drive=weak
  117/192  60.9%  fails {'fell': 75, 'accel': 0, 'slip': 0}  start dev fail/pass 0.034/0.029 rad  calib fail/pass 0.19/0.18 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 drive=weak
  110/192  57.3%  fails {'fell': 82, 'accel': 0, 'slip': 0}  start dev fail/pass 0.034/0.029 rad  calib fail/pass 0.18/0.19 deg  cmd acc p95  8.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=8 env_a=8 drive=weak
   39/192  20.3%  fails {'fell': 153, 'accel': 0, 'slip': 0}  start dev fail/pass 0.031/0.031 rad  calib fail/pass 0.38/0.33 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 world=hard
   33/192  17.2%  fails {'fell': 159, 'accel': 0, 'slip': 0}  start dev fail/pass 0.031/0.033 rad  calib fail/pass 0.38/0.32 deg  cmd acc p95 10.5  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=10 env_a=10 world=hard
##### balance diag at 12: exit 0, 1.7 min
##### swing-up diag at 12: loop_teacher_search.py --task swingup --mode diag --grid 12 --holdout 128 --workers 10
swingup DIAG: 12 variants x 128 holdout starts, 10 workers
  diag: 76/1536 episodes (0.4 min)
  diag: 152/1536 episodes (0.4 min)
  diag: 228/1536 episodes (0.4 min)
  diag: 304/1536 episodes (0.4 min)
  diag: 380/1536 episodes (0.7 min)
  diag: 456/1536 episodes (0.7 min)
  diag: 532/1536 episodes (0.8 min)
  diag: 608/1536 episodes (0.8 min)
  diag: 684/1536 episodes (1.0 min)
  diag: 760/1536 episodes (1.1 min)
  diag: 836/1536 episodes (1.1 min)
  diag: 912/1536 episodes (1.1 min)
  diag: 988/1536 episodes (1.1 min)
  diag: 1064/1536 episodes (1.2 min)
  diag: 1140/1536 episodes (1.3 min)
  diag: 1216/1536 episodes (1.3 min)
  diag: 1292/1536 episodes (1.4 min)
  diag: 1368/1536 episodes (1.5 min)
  diag: 1444/1536 episodes (1.5 min)
  diag: 1520/1536 episodes (1.5 min)
  128/128 100.0%  fails {'fell': 0, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95  9.5  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=sensor,slip,latency,spread,stall,timer clip=12 env_a=12
  127/128  99.2%  fails {'fell': 1, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.16/0.18 deg  cmd acc p95 12.0  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=sensor clip=12 env_a=12
  122/128  95.3%  fails {'fell': 6, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.00/0.00 deg  cmd acc p95 12.0  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=spread clip=12 env_a=12
  119/128  93.0%  fails {'fell': 9, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.21/0.18 deg  cmd acc p95 12.1  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=stall clip=12 env_a=12
  115/128  89.8%  fails {'fell': 13, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 12.1  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=latency clip=12 env_a=12
  114/128  89.1%  fails {'fell': 14, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 12.2  tau=2 accel_cost=1.5 plan_cart_m=0.07 rig_off=slip clip=12 env_a=12
  113/128  88.3%  fails {'fell': 15, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.20/0.18 deg  cmd acc p95 12.2  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12
   78/128  60.9%  fails {'fell': 48, 'accel': 0, 'slip': 2}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.18/0.18 deg  cmd acc p95  8.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=8 env_a=8 drive=weak
   68/128  53.1%  fails {'fell': 59, 'accel': 0, 'slip': 1}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.19/0.18 deg  cmd acc p95 10.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=10 env_a=10 drive=weak
   61/128  47.7%  fails {'fell': 65, 'accel': 0, 'slip': 2}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.18/0.18 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 drive=weak
   13/128  10.2%  fails {'fell': 115, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.38/0.29 deg  cmd acc p95 12.3  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 world=hard
   11/128   8.6%  fails {'fell': 117, 'accel': 0, 'slip': 0}  start dev fail/pass 0.000/0.000 rad  calib fail/pass 0.37/0.28 deg  cmd acc p95 10.4  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=10 env_a=10 world=hard
##### swing-up diag at 12: exit 0, 1.5 min
##### balance copies, hard worlds: loop_eval_policy.py --runs L007_env_balance,L007_accel_balance,L007b_env_balance,L007b_accel_balance --episodes 192 --set rig_world=hard --tag _hard --workers 10
  L007_env_balance_hard           38/192  19.8%  fails {'fell': 154, 'accel': 0, 'slip': 0}  hold med  0.5s  cmd acc p95 12.5  (0.2 min)
  L007_accel_balance_hard         38/192  19.8%  fails {'fell': 154, 'accel': 0, 'slip': 0}  hold med  0.5s  cmd acc p95 12.5  (0.1 min)
  L007b_env_balance_hard          40/192  20.8%  fails {'fell': 152, 'accel': 0, 'slip': 0}  hold med  0.6s  cmd acc p95 12.4  (0.1 min)
  L007b_accel_balance_hard        39/192  20.3%  fails {'fell': 153, 'accel': 0, 'slip': 0}  hold med  0.5s  cmd acc p95 12.5  (0.1 min)
##### balance copies, hard worlds: exit 0, 0.5 min
##### balance copies, weak drive: loop_eval_policy.py --runs L007_env_balance,L007_accel_balance,L007b_env_balance,L007b_accel_balance --episodes 192 --set rig_drive=weak --tag _weak --workers 10
  L007_env_balance_weak          128/192  66.7%  fails {'fell': 64, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 12.2  (0.3 min)
  L007_accel_balance_weak        119/192  62.0%  fails {'fell': 73, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 12.3  (0.2 min)
  L007b_env_balance_weak         120/192  62.5%  fails {'fell': 72, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 12.2  (0.2 min)
  L007b_accel_balance_weak       118/192  61.5%  fails {'fell': 74, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 12.3  (0.2 min)
##### balance copies, weak drive: exit 0, 0.9 min
##### swing-up copies, hard worlds: loop_eval_policy.py --runs L007_env_swingup,L007_accel_swingup,L007b_env_swingup,L007b_accel_swingup --episodes 128 --set rig_world=hard --tag _hard --workers 10
  L007_env_swingup_hard           11/128   8.6%  fails {'fell': 117, 'accel': 0, 'slip': 0}  hold med  0.0s  cmd acc p95 12.4  (0.2 min)
  L007_accel_swingup_hard          8/128   6.2%  fails {'fell': 120, 'accel': 0, 'slip': 0}  hold med  0.0s  cmd acc p95 12.5  (0.1 min)
  L007b_env_swingup_hard           9/128   7.0%  fails {'fell': 119, 'accel': 0, 'slip': 0}  hold med  0.0s  cmd acc p95 12.5  (0.1 min)
  L007b_accel_swingup_hard         7/128   5.5%  fails {'fell': 121, 'accel': 0, 'slip': 0}  hold med  0.0s  cmd acc p95 12.5  (0.1 min)
##### swing-up copies, hard worlds: exit 0, 0.5 min
##### swing-up copies, weak drive: loop_eval_policy.py --runs L007_env_swingup,L007_accel_swingup,L007b_env_swingup,L007b_accel_swingup --episodes 128 --set rig_drive=weak --tag _weak --workers 10
  L007_env_swingup_weak           83/128  64.8%  fails {'fell': 44, 'accel': 0, 'slip': 1}  hold med  7.9s  cmd acc p95 12.3  (0.3 min)
  L007_accel_swingup_weak         78/128  60.9%  fails {'fell': 49, 'accel': 0, 'slip': 1}  hold med  7.9s  cmd acc p95 12.3  (0.2 min)
  L007b_env_swingup_weak          79/128  61.7%  fails {'fell': 47, 'accel': 0, 'slip': 2}  hold med  7.9s  cmd acc p95 12.2  (0.2 min)
  L007b_accel_swingup_weak        75/128  58.6%  fails {'fell': 49, 'accel': 0, 'slip': 4}  hold med  7.9s  cmd acc p95 12.3  (0.2 min)
##### swing-up copies, weak drive: exit 0, 0.8 min
```
