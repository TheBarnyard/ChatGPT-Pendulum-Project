# Job 0005_slip_aware: Slip-aware teachers: jerk limit, speed-dependent clamp, lower clamps; swing-up TV-LQR angle/rate weights

- Started 2026-12-05 12:56:27, ended 2026-12-05 13:03:13, 0.11 h of a 1 h cap
- Stop reason: **finished**, exit code 0
- Command: `python loop_teacher_search.py --task both --grid 5 --starts 128 --holdout 256 --top 6 --workers 10`
- Files changed in the work copy: loop_teacher_search.py
- GPU: max 41 C, avg 41.0 C, util 0.0 %, mem max 1735 MiB
- CPU temp max n/a C, RAM max 43.0 %

## Collected files

- runs/loop_search/balance_search5.json (0.03 MB)
- runs/loop_search/swingup_search5.json (0.03 MB)

## Why this job

0004 diagnosis (192/128 holdout starts): balance teacher 83 % -> 94 % with drive slip off, 87 % latency off, 90 % sensor off, 99 % all off; a 25 m/s^2 clamp is WORSE (82 %, more slip). Swing-up 75 % -> 95 % with model spread off, 93 % sensor off, 92 % slip off. Copies: balance L002/L004 both ~84 % (copies beat their teachers, maybe because the network smooths the command); swing-up L004 82 % / 80 % vs L002 75 % / 77 %. So this round tries teachers that do not ask the drive for what makes it slip: jerk-limited commands, a clamp that falls with cart speed like the drive force, lower flat clamps; and for the swing-up the TV-LQR angle/rate weights (model spread).

## Last lines of the console

```
  search: 1188/2176 episodes (1.1 min)
  search: 1296/2176 episodes (1.1 min)
  search: 1404/2176 episodes (1.3 min)
  search: 1512/2176 episodes (1.3 min)
  search: 1620/2176 episodes (1.4 min)
  search: 1728/2176 episodes (1.5 min)
  search: 1836/2176 episodes (1.6 min)
  search: 1944/2176 episodes (1.7 min)
  search: 2052/2176 episodes (1.8 min)
  search: 2160/2176 episodes (1.8 min)
SEARCH (128 starts):
  111/128  86.7%  hold med 10.0s  cmd acc p95 13.2  slip p95  1.4mm  fails {'fell': 17, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=13
  111/128  86.7%  hold med 10.0s  cmd acc p95 15.7  slip p95 43.4mm  fails {'fell': 17, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 jerk=1000 vfac=0.9
  109/128  85.2%  hold med 10.0s  cmd acc p95 14.0  slip p95  1.7mm  fails {'fell': 19, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 vfac=0.8
  109/128  85.2%  hold med 10.0s  cmd acc p95 15.7  slip p95 58.9mm  fails {'fell': 19, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 vfac=0.9
  109/128  85.2%  hold med 10.0s  cmd acc p95 15.2  slip p95 60.2mm  fails {'fell': 19, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=15
  108/128  84.4%  hold med 10.0s  cmd acc p95 17.7  slip p95 74.6mm  fails {'fell': 20, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 jerk=1000
  108/128  84.4%  hold med 10.0s  cmd acc p95 17.5  slip p95 72.8mm  fails {'fell': 20, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 jerk=1000 vfac=1
  106/128  82.8%  hold med 10.0s  cmd acc p95 16.8  slip p95 65.8mm  fails {'fell': 22, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=16.5
  105/128  82.0%  hold med 10.0s  cmd acc p95 17.6  slip p95 86.7mm  fails {'fell': 23, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07
  105/128  82.0%  hold med 10.0s  cmd acc p95 17.7  slip p95 72.3mm  fails {'fell': 23, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 jerk=1500
  105/128  82.0%  hold med 10.0s  cmd acc p95 17.5  slip p95 84.5mm  fails {'fell': 23, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 vfac=1
  105/128  82.0%  hold med 10.0s  cmd acc p95 17.5  slip p95 86.6mm  fails {'fell': 23, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 vfac=1.1
  103/128  80.5%  hold med 10.0s  cmd acc p95 15.7  slip p95 42.4mm  fails {'fell': 25, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 jerk=600 vfac=0.9
  101/128  78.9%  hold med 10.0s  cmd acc p95 17.5  slip p95 83.4mm  fails {'fell': 27, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 jerk=600 vfac=1
  100/128  78.1%  hold med 10.0s  cmd acc p95 17.7  slip p95 85.4mm  fails {'fell': 28, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 jerk=600
  holdout: 89/1792 episodes (0.5 min)
  holdout: 178/1792 episodes (0.5 min)
  holdout: 267/1792 episodes (0.5 min)
  holdout: 356/1792 episodes (0.5 min)
  holdout: 445/1792 episodes (0.5 min)
  holdout: 534/1792 episodes (0.5 min)
  holdout: 623/1792 episodes (0.5 min)
  holdout: 712/1792 episodes (1.0 min)
  holdout: 801/1792 episodes (1.0 min)
  holdout: 890/1792 episodes (1.1 min)
  holdout: 979/1792 episodes (1.1 min)
  holdout: 1068/1792 episodes (1.1 min)
  holdout: 1157/1792 episodes (1.1 min)
  holdout: 1246/1792 episodes (1.1 min)
  holdout: 1335/1792 episodes (1.4 min)
  holdout: 1424/1792 episodes (1.5 min)
  holdout: 1513/1792 episodes (1.5 min)
  holdout: 1602/1792 episodes (1.5 min)
  holdout: 1691/1792 episodes (1.5 min)
  holdout: 1780/1792 episodes (1.5 min)
HOLDOUT (256 new starts):
  224/256  87.5%  hold med 10.0s  cmd acc p95 13.2  slip p95  1.4mm  fails {'fell': 32, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=13
  222/256  86.7%  hold med 10.0s  cmd acc p95 14.0  slip p95  1.2mm  fails {'fell': 34, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 vfac=0.8
  222/256  86.7%  hold med 10.0s  cmd acc p95 15.2  slip p95 41.5mm  fails {'fell': 34, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=15
  220/256  85.9%  hold med 10.0s  cmd acc p95 15.7  slip p95 53.9mm  fails {'fell': 36, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 jerk=1000 vfac=0.9
  220/256  85.9%  hold med 10.0s  cmd acc p95 15.8  slip p95 57.4mm  fails {'fell': 36, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 vfac=0.9
  215/256  84.0%  hold med 10.0s  cmd acc p95 17.6  slip p95 77.9mm  fails {'fell': 41, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 jerk=1000
  213/256  83.2%  hold med 10.0s  cmd acc p95 17.7  slip p95 99.6mm  fails {'fell': 43, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07
wrote runs/loop_search/balance_search5.json (3.4 min)
swingup teacher search: 24 variants x 85 starts, then top 5 x 170 holdout starts, 10 workers
  search: 102/2040 episodes (0.3 min)
  search: 204/2040 episodes (0.3 min)
  search: 306/2040 episodes (0.5 min)
  search: 408/2040 episodes (0.5 min)
  search: 510/2040 episodes (0.6 min)
  search: 612/2040 episodes (0.7 min)
  search: 714/2040 episodes (0.9 min)
  search: 816/2040 episodes (0.9 min)
  search: 918/2040 episodes (1.1 min)
  search: 1020/2040 episodes (1.1 min)
  search: 1122/2040 episodes (1.3 min)
  search: 1224/2040 episodes (1.3 min)
  search: 1326/2040 episodes (1.5 min)
  search: 1428/2040 episodes (1.5 min)
  search: 1530/2040 episodes (1.7 min)
  search: 1632/2040 episodes (1.7 min)
  search: 1734/2040 episodes (1.9 min)
  search: 1836/2040 episodes (1.9 min)
  search: 1938/2040 episodes (2.1 min)
  search: 2040/2040 episodes (2.1 min)
SEARCH (85 starts):
   76/85   89.4%  hold med  8.0s  cmd acc p95 13.1  slip p95  1.4mm  fails {'fell': 9, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=13
   73/85   85.9%  hold med  8.0s  cmd acc p95 14.0  slip p95  3.6mm  fails {'fell': 12, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 vfac=0.8
   70/85   82.4%  hold med  8.0s  cmd acc p95 15.1  slip p95 35.9mm  fails {'fell': 15, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=15
   70/85   82.4%  hold med  7.9s  cmd acc p95 15.8  slip p95 38.3mm  fails {'fell': 14, 'accel': 0, 'slip': 1}  tau=3 accel_cost=1.5 plan_cart_m=0.07 vfac=0.9
   70/85   82.4%  hold med  7.9s  cmd acc p95 15.8  slip p95 32.5mm  fails {'fell': 14, 'accel': 0, 'slip': 1}  tau=3 accel_cost=1.5 plan_cart_m=0.07 jerk=1000 vfac=0.9
   68/85   80.0%  hold med  8.0s  cmd acc p95 17.7  slip p95 59.6mm  fails {'fell': 16, 'accel': 0, 'slip': 1}  tau=3 accel_cost=1.5 plan_cart_m=0.05
   67/85   78.8%  hold med  7.9s  cmd acc p95 17.6  slip p95 51.0mm  fails {'fell': 16, 'accel': 0, 'slip': 2}  tau=3 accel_cost=1.5 plan_cart_m=0.07 vfac=1.1
   67/85   78.8%  hold med  7.9s  cmd acc p95 15.8  slip p95 48.1mm  fails {'fell': 18, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 jerk=600 vfac=0.9
   66/85   77.6%  hold med  7.9s  cmd acc p95 17.7  slip p95 52.3mm  fails {'fell': 16, 'accel': 0, 'slip': 3}  tau=3 accel_cost=1.5 plan_cart_m=0.07 jerk=1500
   66/85   77.6%  hold med  7.9s  cmd acc p95 17.5  slip p95 42.7mm  fails {'fell': 16, 'accel': 0, 'slip': 3}  tau=3 accel_cost=1.5 plan_cart_m=0.07 vfac=1
   66/85   77.6%  hold med  7.9s  cmd acc p95 16.7  slip p95 45.2mm  fails {'fell': 16, 'accel': 0, 'slip': 3}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=16.5
   66/85   77.6%  hold med  7.9s  cmd acc p95 17.5  slip p95 52.0mm  fails {'fell': 15, 'accel': 0, 'slip': 4}  tau=3 accel_cost=1.5 plan_cart_m=0.07 jerk=1000 vfac=1
   66/85   77.6%  hold med  7.9s  cmd acc p95 17.7  slip p95 54.3mm  fails {'fell': 17, 'accel': 0, 'slip': 2}  tau=3 accel_cost=1.5 plan_cart_m=0.07 plan_angle_deg=8
   65/85   76.5%  hold med  7.9s  cmd acc p95 17.7  slip p95 52.1mm  fails {'fell': 17, 'accel': 0, 'slip': 3}  tau=3 accel_cost=1.5 plan_cart_m=0.07
   65/85   76.5%  hold med  7.9s  cmd acc p95 17.7  slip p95 52.8mm  fails {'fell': 17, 'accel': 0, 'slip': 3}  tau=3 accel_cost=1.5 plan_cart_m=0.07 plan_rate_deg_s=60
  holdout: 51/1020 episodes (0.4 min)
  holdout: 102/1020 episodes (0.4 min)
  holdout: 153/1020 episodes (0.4 min)
  holdout: 204/1020 episodes (0.4 min)
  holdout: 255/1020 episodes (0.4 min)
  holdout: 306/1020 episodes (0.4 min)
  holdout: 357/1020 episodes (0.4 min)
  holdout: 408/1020 episodes (0.4 min)
  holdout: 459/1020 episodes (0.8 min)
  holdout: 510/1020 episodes (0.8 min)
  holdout: 561/1020 episodes (0.9 min)
  holdout: 612/1020 episodes (0.9 min)
  holdout: 663/1020 episodes (0.9 min)
  holdout: 714/1020 episodes (0.9 min)
  holdout: 765/1020 episodes (0.9 min)
  holdout: 816/1020 episodes (0.9 min)
  holdout: 867/1020 episodes (1.2 min)
  holdout: 918/1020 episodes (1.2 min)
  holdout: 969/1020 episodes (1.2 min)
  holdout: 1020/1020 episodes (1.2 min)
HOLDOUT (170 new starts):
  150/170  88.2%  hold med  8.0s  cmd acc p95 13.2  slip p95  1.7mm  fails {'fell': 20, 'accel': 0, 'slip': 0}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=13
  147/170  86.5%  hold med  7.9s  cmd acc p95 14.0  slip p95  8.6mm  fails {'fell': 21, 'accel': 0, 'slip': 2}  tau=3 accel_cost=1.5 plan_cart_m=0.07 vfac=0.8
  142/170  83.5%  hold med  7.9s  cmd acc p95 15.2  slip p95 76.8mm  fails {'fell': 26, 'accel': 0, 'slip': 2}  tau=3 accel_cost=1.5 plan_cart_m=0.07 clip=15
  138/170  81.2%  hold med  7.9s  cmd acc p95 15.8  slip p95 62.6mm  fails {'fell': 30, 'accel': 0, 'slip': 2}  tau=3 accel_cost=1.5 plan_cart_m=0.07 vfac=0.9
  135/170  79.4%  hold med  7.9s  cmd acc p95 15.8  slip p95 57.7mm  fails {'fell': 33, 'accel': 0, 'slip': 2}  tau=3 accel_cost=1.5 plan_cart_m=0.07 jerk=1000 vfac=0.9
  125/170  73.5%  hold med  7.9s  cmd acc p95 17.7  slip p95 97.9mm  fails {'fell': 39, 'accel': 0, 'slip': 6}  tau=3 accel_cost=1.5 plan_cart_m=0.07
wrote runs/loop_search/swingup_search5.json (3.3 min)
```
