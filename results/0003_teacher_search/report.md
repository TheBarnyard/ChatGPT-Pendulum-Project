# Job 0003_teacher_search: Teacher search: balance LQR and planned swing-up variants in the rig sim (search + holdout starts)

- Started 2026-12-05 12:12:04, ended 2026-12-05 12:17:49, 0.10 h of a 2 h cap
- Stop reason: **finished**, exit code 0
- Command: `python loop_teacher_search.py --task both --starts 96 --holdout 192 --top 6 --workers 10`
- Files changed in the work copy: loop_teacher_search.py
- GPU: max 41 C, avg 40.7 C, util 0.0 %, mem max 1730 MiB
- CPU temp max n/a C, RAM max 42.0 %

## Collected files

- runs/loop_search/balance_search.json (0.04 MB)
- runs/loop_search/swingup_search.json (0.02 MB)

## Why this job

Baseline 0002 reproduced rig18i exactly (balance 16/20, swing-up 19/20 final checks, both lanes) in 10 min, and the copies fail on the same starts as their teachers. So the copies are teacher-limited: this job ranks ~40 balance-teacher variants (LQR command weight, averaged-position weight and time constant, estimator s, Bryson angle/rate/cart weights) and ~20 swing-up variants (time-varying LQR cart and command weights) on 96/64 search starts, then re-tests the top ones on 192/128 holdout starts. Next round copies the winners.

## Last lines of the console

```
  search: 1820/3648 episodes (1.4 min)
  search: 2002/3648 episodes (1.5 min)
  search: 2184/3648 episodes (1.7 min)
  search: 2366/3648 episodes (1.8 min)
  search: 2548/3648 episodes (1.9 min)
  search: 2730/3648 episodes (2.1 min)
  search: 2912/3648 episodes (2.2 min)
  search: 3094/3648 episodes (2.3 min)
  search: 3276/3648 episodes (2.4 min)
  search: 3458/3648 episodes (2.6 min)
  search: 3640/3648 episodes (2.7 min)
SEARCH (96 starts):
   81/96   84.4%  hold med 10.0s  cmd acc p95 17.7  slip p95 79.1mm  fails {'fell': 15, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 lp_m=0.03
   80/96   83.3%  hold med 10.0s  cmd acc p95 17.7  slip p95 86.6mm  fails {'fell': 16, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5
   79/96   82.3%  hold med 10.0s  cmd acc p95 17.7  slip p95 78.5mm  fails {'fell': 17, 'accel': 0, 'slip': 0}  tau=6 accel_cost=1.5 lp_m=0.03
   78/96   81.2%  hold med 10.0s  cmd acc p95 17.7  slip p95 86.4mm  fails {'fell': 18, 'accel': 0, 'slip': 0}  accel_cost=1.5
   78/96   81.2%  hold med 10.0s  cmd acc p95 17.7  slip p95 91.6mm  fails {'fell': 18, 'accel': 0, 'slip': 0}  angle_deg=7
   77/96   80.2%  hold med 10.0s  cmd acc p95 17.7  slip p95 78.1mm  fails {'fell': 19, 'accel': 0, 'slip': 0}  cart_speed=0.5
   74/96   77.1%  hold med 10.0s  cmd acc p95 17.7  slip p95 70.8mm  fails {'fell': 22, 'accel': 0, 'slip': 0}  tau=6 accel_cost=1.5
   74/96   77.1%  hold med 10.0s  cmd acc p95 17.7  slip p95 89.8mm  fails {'fell': 22, 'accel': 0, 'slip': 0}  BASE
   74/96   77.1%  hold med 10.0s  cmd acc p95 17.7  slip p95 102.3mm  fails {'fell': 22, 'accel': 0, 'slip': 0}  tau=3
   74/96   77.1%  hold med 10.0s  cmd acc p95 17.7  slip p95 83.8mm  fails {'fell': 22, 'accel': 0, 'slip': 0}  rate_deg_s=90
   74/96   77.1%  hold med 10.0s  cmd acc p95 17.7  slip p95 102.3mm  fails {'fell': 22, 'accel': 0, 'slip': 0}  cart_m=0.18
   73/96   76.0%  hold med 10.0s  cmd acc p95 17.7  slip p95 100.6mm  fails {'fell': 23, 'accel': 0, 'slip': 0}  rate_deg_s=60
   73/96   76.0%  hold med 10.0s  cmd acc p95 17.7  slip p95 100.5mm  fails {'fell': 23, 'accel': 0, 'slip': 0}  rate_deg_s=180
   73/96   76.0%  hold med 10.0s  cmd acc p95 17.7  slip p95 99.1mm  fails {'fell': 23, 'accel': 0, 'slip': 0}  cart_m=0.35
   73/96   76.0%  hold med 10.0s  cmd acc p95 17.7  slip p95 87.0mm  fails {'fell': 23, 'accel': 0, 'slip': 0}  obs_s=3
  holdout: 67/1344 episodes (0.4 min)
  holdout: 134/1344 episodes (0.4 min)
  holdout: 201/1344 episodes (0.4 min)
  holdout: 268/1344 episodes (0.4 min)
  holdout: 335/1344 episodes (0.4 min)
  holdout: 402/1344 episodes (0.4 min)
  holdout: 469/1344 episodes (0.4 min)
  holdout: 536/1344 episodes (0.7 min)
  holdout: 603/1344 episodes (0.7 min)
  holdout: 670/1344 episodes (0.7 min)
  holdout: 737/1344 episodes (0.8 min)
  holdout: 804/1344 episodes (0.8 min)
  holdout: 871/1344 episodes (0.8 min)
  holdout: 938/1344 episodes (0.8 min)
  holdout: 1005/1344 episodes (1.0 min)
  holdout: 1072/1344 episodes (1.1 min)
  holdout: 1139/1344 episodes (1.1 min)
  holdout: 1206/1344 episodes (1.1 min)
  holdout: 1273/1344 episodes (1.1 min)
  holdout: 1340/1344 episodes (1.1 min)
HOLDOUT (192 new starts):
  160/192  83.3%  hold med 10.0s  cmd acc p95 17.7  slip p95 89.2mm  fails {'fell': 32, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5
  158/192  82.3%  hold med 10.0s  cmd acc p95 17.7  slip p95 101.5mm  fails {'fell': 34, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 lp_m=0.03
  157/192  81.8%  hold med 10.0s  cmd acc p95 17.7  slip p95 106.0mm  fails {'fell': 35, 'accel': 0, 'slip': 0}  angle_deg=7
  155/192  80.7%  hold med 10.0s  cmd acc p95 17.6  slip p95 77.9mm  fails {'fell': 37, 'accel': 0, 'slip': 0}  accel_cost=1.5
  155/192  80.7%  hold med 10.0s  cmd acc p95 17.7  slip p95 90.5mm  fails {'fell': 37, 'accel': 0, 'slip': 0}  tau=6 accel_cost=1.5 lp_m=0.03
  155/192  80.7%  hold med 10.0s  cmd acc p95 17.7  slip p95 105.8mm  fails {'fell': 37, 'accel': 0, 'slip': 0}  cart_speed=0.5
  149/192  77.6%  hold med 10.0s  cmd acc p95 17.7  slip p95 98.1mm  fails {'fell': 43, 'accel': 0, 'slip': 0}  BASE
wrote runs/loop_search/balance_search.json (3.8 min)
swingup teacher search: 19 variants x 64 starts, then top 5 x 128 holdout starts, 10 workers
  search: 60/1216 episodes (0.2 min)
  search: 120/1216 episodes (0.2 min)
  search: 180/1216 episodes (0.4 min)
  search: 240/1216 episodes (0.4 min)
  search: 300/1216 episodes (0.4 min)
  search: 360/1216 episodes (0.5 min)
  search: 420/1216 episodes (0.5 min)
  search: 480/1216 episodes (0.6 min)
  search: 540/1216 episodes (0.7 min)
  search: 600/1216 episodes (0.7 min)
  search: 660/1216 episodes (0.8 min)
  search: 720/1216 episodes (0.8 min)
  search: 780/1216 episodes (0.8 min)
  search: 840/1216 episodes (1.0 min)
  search: 900/1216 episodes (1.0 min)
  search: 960/1216 episodes (1.0 min)
  search: 1020/1216 episodes (1.1 min)
  search: 1080/1216 episodes (1.2 min)
  search: 1140/1216 episodes (1.3 min)
  search: 1200/1216 episodes (1.3 min)
SEARCH (64 starts):
   55/64   85.9%  hold med  8.0s  cmd acc p95 17.7  slip p95 52.6mm  fails {'fell': 8, 'accel': 0, 'slip': 1}  plan_cart_m=0.05
   53/64   82.8%  hold med  8.0s  cmd acc p95 17.6  slip p95 49.8mm  fails {'fell': 10, 'accel': 0, 'slip': 1}  plan_cart_m=0.07
   51/64   79.7%  hold med  8.0s  cmd acc p95 17.7  slip p95 88.4mm  fails {'fell': 12, 'accel': 0, 'slip': 1}  plan_accel_cost=1.5
   50/64   78.1%  hold med  8.0s  cmd acc p95 17.7  slip p95 59.8mm  fails {'fell': 10, 'accel': 0, 'slip': 4}  plan_cart_m=0.07 plan_accel_cost=1.5
   49/64   76.6%  hold med  7.9s  cmd acc p95 17.6  slip p95 47.5mm  fails {'fell': 13, 'accel': 0, 'slip': 2}  BASE
   49/64   76.6%  hold med  7.9s  cmd acc p95 17.6  slip p95 47.5mm  fails {'fell': 13, 'accel': 0, 'slip': 2}  lp_m=0.03
   48/64   75.0%  hold med  8.0s  cmd acc p95 17.8  slip p95 55.4mm  fails {'fell': 14, 'accel': 0, 'slip': 2}  plan_accel_cost=2
   48/64   75.0%  hold med  7.9s  cmd acc p95 17.7  slip p95 61.2mm  fails {'fell': 16, 'accel': 0, 'slip': 0}  obs_s=8
   48/64   75.0%  hold med  7.9s  cmd acc p95 17.6  slip p95 20.4mm  fails {'fell': 13, 'accel': 0, 'slip': 3}  plan_cart_m=0.07 plan_accel_cost=0.7
   47/64   73.4%  hold med  7.9s  cmd acc p95 17.6  slip p95 47.5mm  fails {'fell': 15, 'accel': 0, 'slip': 2}  accel_cost=1.5
   47/64   73.4%  hold med  7.9s  cmd acc p95 17.6  slip p95 47.5mm  fails {'fell': 15, 'accel': 0, 'slip': 2}  lp_m=0.08
   47/64   73.4%  hold med  7.9s  cmd acc p95 17.7  slip p95 69.7mm  fails {'fell': 16, 'accel': 0, 'slip': 1}  plan_cart_m=0.14 plan_accel_cost=1.5
   46/64   71.9%  hold med  7.9s  cmd acc p95 17.5  slip p95 20.4mm  fails {'fell': 16, 'accel': 0, 'slip': 2}  plan_cart_m=0.14
   46/64   71.9%  hold med  7.9s  cmd acc p95 17.6  slip p95 59.9mm  fails {'fell': 17, 'accel': 0, 'slip': 1}  obs_s=3
   46/64   71.9%  hold med  7.9s  cmd acc p95 17.6  slip p95 93.9mm  fails {'fell': 16, 'accel': 0, 'slip': 2}  accel_cost=3
  holdout: 32/640 episodes (0.3 min)
  holdout: 64/640 episodes (0.3 min)
  holdout: 96/640 episodes (0.3 min)
  holdout: 128/640 episodes (0.3 min)
  holdout: 160/640 episodes (0.3 min)
  holdout: 192/640 episodes (0.3 min)
  holdout: 224/640 episodes (0.3 min)
  holdout: 256/640 episodes (0.3 min)
  holdout: 288/640 episodes (0.3 min)
  holdout: 320/640 episodes (0.3 min)
  holdout: 352/640 episodes (0.6 min)
  holdout: 384/640 episodes (0.6 min)
  holdout: 416/640 episodes (0.6 min)
  holdout: 448/640 episodes (0.6 min)
  holdout: 480/640 episodes (0.6 min)
  holdout: 512/640 episodes (0.6 min)
  holdout: 544/640 episodes (0.6 min)
  holdout: 576/640 episodes (0.6 min)
  holdout: 608/640 episodes (0.6 min)
  holdout: 640/640 episodes (0.6 min)
HOLDOUT (128 new starts):
   96/128  75.0%  hold med  7.9s  cmd acc p95 17.7  slip p95 98.1mm  fails {'fell': 28, 'accel': 0, 'slip': 4}  plan_cart_m=0.07
   95/128  74.2%  hold med  7.9s  cmd acc p95 17.7  slip p95 93.3mm  fails {'fell': 31, 'accel': 0, 'slip': 2}  plan_accel_cost=1.5
   93/128  72.7%  hold med  7.9s  cmd acc p95 17.7  slip p95 98.3mm  fails {'fell': 29, 'accel': 0, 'slip': 6}  plan_cart_m=0.05
   92/128  71.9%  hold med  7.9s  cmd acc p95 17.7  slip p95 106.0mm  fails {'fell': 33, 'accel': 0, 'slip': 3}  BASE
   88/128  68.8%  hold med  7.9s  cmd acc p95 17.7  slip p95 69.3mm  fails {'fell': 36, 'accel': 0, 'slip': 4}  plan_cart_m=0.07 plan_accel_cost=1.5
wrote runs/loop_search/swingup_search.json (1.9 min)
```
