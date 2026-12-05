# Job 0013_rail_margin: Rail margin: swing-up plans with less track (0.16-0.26 m, healthy-drive limits) + cart weights, teacher only

- Started 2026-12-05 16:41:21, ended 2026-12-05 16:50:18, 0.15 h of a 1 h cap
- Stop reason: **finished**, exit code 0
- Command: `python loop_round13.py`
- Files changed in the work copy: loop_plans/t16_h.json, loop_plans/t20_h.json, loop_plans/t20_h_e30.json, loop_plans/t26_h.json, loop_round13.py, loop_teacher_search.py
- GPU: max 42 C, avg 41.6 C, util 1.2 %, mem max 1750 MiB
- CPU temp max n/a C, RAM max 43.0 %

## Collected files

- runs/loop_search/balance_search13.json (0.02 MB)
- runs/loop_search/swingup_search13.json (0.04 MB)

## Why this job

0012: ensembles of 2/4/5 copies do not help (balance 85-87.5 %, swing-up 88-90 %; singles 84-88 / 85-92 %): the copies sit at the teacher's ceiling (all 23 balance starts that 8+ of 10 copies miss are teacher misses). Cloud failure analysis: balance misses are first-0.65 s falls (22/26) or rail hits (4/26), no world parameter stands out (all < 0.5 sd); swing-up misses are rail hits after the catch (6/14) or missed catches (8/14). Weak drive with 4-copy ensembles: 63 % balance, 66-68 % swing-up.

## Last lines of the console

```
  search: 644/3230 episodes (1.0 min)
  search: 805/3230 episodes (1.0 min)
  search: 966/3230 episodes (1.4 min)
  search: 1127/3230 episodes (1.4 min)
  search: 1288/3230 episodes (1.8 min)
  search: 1449/3230 episodes (1.9 min)
  search: 1610/3230 episodes (1.9 min)
  search: 1771/3230 episodes (2.3 min)
  search: 1932/3230 episodes (2.3 min)
  search: 2093/3230 episodes (2.4 min)
  search: 2254/3230 episodes (2.7 min)
  search: 2415/3230 episodes (2.8 min)
  search: 2576/3230 episodes (3.1 min)
  search: 2737/3230 episodes (3.2 min)
  search: 2898/3230 episodes (3.2 min)
  search: 3059/3230 episodes (3.5 min)
  search: 3220/3230 episodes (3.5 min)
SEARCH (170 starts):
  163/170  95.9%  hold med  8.1s  cmd acc p95 12.1  slip p95  1.3mm  fails {'fell': 7, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.05 clip=12 env_a=12 plan=t20_h_e30
  163/170  95.9%  hold med  8.1s  cmd acc p95 12.1  slip p95  1.3mm  fails {'fell': 7, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.05 clip=12 env_a=12 plan=t20_h
  160/170  94.1%  hold med  8.1s  cmd acc p95 12.1  slip p95  1.2mm  fails {'fell': 10, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.05 clip=12 env_a=12 plan=t26_h
  157/170  92.4%  hold med  8.1s  cmd acc p95 12.1  slip p95  1.3mm  fails {'fell': 13, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 plan=t20_h_e30
  156/170  91.8%  hold med  8.1s  cmd acc p95 12.1  slip p95  1.3mm  fails {'fell': 14, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 plan=t20_h
  156/170  91.8%  hold med  8.1s  cmd acc p95 12.1  slip p95  1.3mm  fails {'fell': 14, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 cart_m=0.15 plan_cart_m=0.07 clip=12 env_a=12 plan=t20_h
  155/170  91.2%  hold med  7.6s  cmd acc p95 12.1  slip p95  1.3mm  fails {'fell': 15, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 plan=t16_h
  155/170  91.2%  hold med  7.6s  cmd acc p95 12.1  slip p95  1.3mm  fails {'fell': 15, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 cart_m=0.15 plan_cart_m=0.07 clip=12 env_a=12 plan=t16_h
  154/170  90.6%  hold med  8.1s  cmd acc p95 12.1  slip p95  1.3mm  fails {'fell': 16, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 cart_m=0.15 plan_cart_m=0.07 clip=12 env_a=12 plan=t20_h_e30
  154/170  90.6%  hold med  7.6s  cmd acc p95 12.1  slip p95  1.4mm  fails {'fell': 16, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.05 clip=12 env_a=12 plan=t16_h
  151/170  88.8%  hold med  8.1s  cmd acc p95 12.1  slip p95  1.2mm  fails {'fell': 19, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 plan=t26_h
  151/170  88.8%  hold med  8.1s  cmd acc p95 12.1  slip p95  1.2mm  fails {'fell': 19, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 cart_m=0.15 plan_cart_m=0.07 clip=12 env_a=12 plan=t26_h
  139/170  81.8%  hold med  8.0s  cmd acc p95 12.2  slip p95  1.5mm  fails {'fell': 31, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 cart_m=0.15 plan_cart_m=0.07 clip=12 env_a=12
  138/170  81.2%  hold med  7.9s  cmd acc p95 12.2  slip p95  1.5mm  fails {'fell': 32, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 cart_m=0.35 plan_cart_m=0.07 clip=12 env_a=12
  138/170  81.2%  hold med  7.9s  cmd acc p95 12.2  slip p95  1.5mm  fails {'fell': 32, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 cart_speed=0.15 plan_cart_m=0.07 clip=12 env_a=12
  holdout: 134/2688 episodes (1.1 min)
  holdout: 268/2688 episodes (1.1 min)
  holdout: 402/2688 episodes (1.1 min)
  holdout: 536/2688 episodes (1.1 min)
  holdout: 670/2688 episodes (1.1 min)
  holdout: 804/2688 episodes (1.1 min)
  holdout: 938/2688 episodes (1.1 min)
  holdout: 1072/2688 episodes (2.0 min)
  holdout: 1206/2688 episodes (2.1 min)
  holdout: 1340/2688 episodes (2.1 min)
  holdout: 1474/2688 episodes (2.1 min)
  holdout: 1608/2688 episodes (2.1 min)
  holdout: 1742/2688 episodes (2.1 min)
  holdout: 1876/2688 episodes (2.1 min)
  holdout: 2010/2688 episodes (3.0 min)
  holdout: 2144/2688 episodes (3.0 min)
  holdout: 2278/2688 episodes (3.0 min)
  holdout: 2412/2688 episodes (3.0 min)
  holdout: 2546/2688 episodes (3.0 min)
  holdout: 2680/2688 episodes (3.0 min)
HOLDOUT (384 new starts):
  365/384  95.1%  hold med  8.1s  cmd acc p95 12.1  slip p95  1.3mm  fails {'fell': 19, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.05 clip=12 env_a=12 plan=t20_h_e30
  364/384  94.8%  hold med  8.1s  cmd acc p95 12.1  slip p95  1.3mm  fails {'fell': 20, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.05 clip=12 env_a=12 plan=t20_h
  360/384  93.8%  hold med  8.1s  cmd acc p95 12.1  slip p95  1.3mm  fails {'fell': 24, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.05 clip=12 env_a=12 plan=t26_h
  350/384  91.1%  hold med  8.1s  cmd acc p95 12.1  slip p95  1.3mm  fails {'fell': 34, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 plan=t20_h_e30
  350/384  91.1%  hold med  8.1s  cmd acc p95 12.1  slip p95  1.3mm  fails {'fell': 34, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12 plan=t20_h
  349/384  90.9%  hold med  8.1s  cmd acc p95 12.1  slip p95  1.3mm  fails {'fell': 35, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 cart_m=0.15 plan_cart_m=0.07 clip=12 env_a=12 plan=t20_h
  336/384  87.5%  hold med  8.0s  cmd acc p95 12.2  slip p95  1.4mm  fails {'fell': 48, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12
wrote runs/loop_search/swingup_search13.json (6.6 min)
##### swing-up teacher search, new plans: exit 0, 6.6 min
##### balance teacher search, cart weights: loop_teacher_search.py --task balance --grid 13 --starts 192 --holdout 256 --top 4 --workers 10
balance teacher search: 7 variants x 192 starts, then top 4 x 256 holdout starts, 10 workers
  search: 67/1344 episodes (0.5 min)
  search: 134/1344 episodes (0.5 min)
  search: 201/1344 episodes (0.5 min)
  search: 268/1344 episodes (0.5 min)
  search: 335/1344 episodes (0.5 min)
  search: 402/1344 episodes (0.5 min)
  search: 469/1344 episodes (0.5 min)
  search: 536/1344 episodes (0.8 min)
  search: 603/1344 episodes (0.8 min)
  search: 670/1344 episodes (0.8 min)
  search: 737/1344 episodes (0.9 min)
  search: 804/1344 episodes (0.9 min)
  search: 871/1344 episodes (0.9 min)
  search: 938/1344 episodes (0.9 min)
  search: 1005/1344 episodes (1.1 min)
  search: 1072/1344 episodes (1.2 min)
  search: 1139/1344 episodes (1.2 min)
  search: 1206/1344 episodes (1.2 min)
  search: 1273/1344 episodes (1.2 min)
  search: 1340/1344 episodes (1.2 min)
SEARCH (192 starts):
  165/192  85.9%  hold med 10.0s  cmd acc p95 12.2  slip p95  1.2mm  fails {'fell': 27, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 cart_m=0.15 plan_cart_m=0.07 clip=12 env_a=12
  163/192  84.9%  hold med 10.0s  cmd acc p95 12.3  slip p95  1.2mm  fails {'fell': 29, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12
  163/192  84.9%  hold med 10.0s  cmd acc p95 12.2  slip p95  1.1mm  fails {'fell': 29, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.2 plan_cart_m=0.07 clip=12 env_a=12
  162/192  84.4%  hold med 10.0s  cmd acc p95 12.3  slip p95  1.2mm  fails {'fell': 30, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 cart_m=0.35 plan_cart_m=0.07 clip=12 env_a=12
  157/192  81.8%  hold med 10.0s  cmd acc p95 12.2  slip p95  1.3mm  fails {'fell': 35, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 lp_m=0.03 plan_cart_m=0.07 clip=12 env_a=12
  153/192  79.7%  hold med 10.0s  cmd acc p95 12.2  slip p95  1.2mm  fails {'fell': 39, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 lp_m=0.08 plan_cart_m=0.07 clip=12 env_a=12
  149/192  77.6%  hold med 10.0s  cmd acc p95 12.2  slip p95  1.3mm  fails {'fell': 43, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 cart_speed=0.15 plan_cart_m=0.07 clip=12 env_a=12
  holdout: 51/1024 episodes (0.5 min)
  holdout: 102/1024 episodes (0.5 min)
  holdout: 153/1024 episodes (0.6 min)
  holdout: 204/1024 episodes (0.6 min)
  holdout: 255/1024 episodes (0.6 min)
  holdout: 306/1024 episodes (0.6 min)
  holdout: 357/1024 episodes (0.6 min)
  holdout: 408/1024 episodes (0.6 min)
  holdout: 459/1024 episodes (0.6 min)
  holdout: 510/1024 episodes (0.6 min)
  holdout: 561/1024 episodes (0.6 min)
  holdout: 612/1024 episodes (0.6 min)
  holdout: 663/1024 episodes (1.0 min)
  holdout: 714/1024 episodes (1.0 min)
  holdout: 765/1024 episodes (1.0 min)
  holdout: 816/1024 episodes (1.0 min)
  holdout: 867/1024 episodes (1.0 min)
  holdout: 918/1024 episodes (1.1 min)
  holdout: 969/1024 episodes (1.1 min)
  holdout: 1020/1024 episodes (1.1 min)
HOLDOUT (256 new starts):
  227/256  88.7%  hold med 10.0s  cmd acc p95 12.2  slip p95  1.2mm  fails {'fell': 29, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 cart_m=0.15 plan_cart_m=0.07 clip=12 env_a=12
  224/256  87.5%  hold med 10.0s  cmd acc p95 12.2  slip p95  1.2mm  fails {'fell': 32, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 plan_cart_m=0.07 clip=12 env_a=12
  224/256  87.5%  hold med 10.0s  cmd acc p95 12.2  slip p95  1.2mm  fails {'fell': 32, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.5 cart_m=0.35 plan_cart_m=0.07 clip=12 env_a=12
  221/256  86.3%  hold med 10.0s  cmd acc p95 12.1  slip p95  1.2mm  fails {'fell': 35, 'accel': 0, 'slip': 0}  tau=2 accel_cost=1.2 plan_cart_m=0.07 clip=12 env_a=12
wrote runs/loop_search/balance_search13.json (2.3 min)
##### balance teacher search, cart weights: exit 0, 2.3 min
```
