# Job 0012_ensemble: Ensembles of copy policies: 2 new L007-style copy lanes (L012, L013) + mean action of 2/4/5 copies

- Started 2026-12-05 15:38:58, ended 2026-12-05 16:18:39, 0.66 h of a 1.5 h cap
- Stop reason: **finished**, exit code 0
- Command: `python loop_round12.py`
- Files changed in the work copy: imitate_rig_loop.py, loop_ensemble_eval.py, loop_round12.py
- GPU: max 43 C, avg 41.9 C, util 0.2 %, mem max 2031 MiB
- CPU temp max n/a C, RAM max 44.0 %
- Report command `python report.py --prefix L012`: exit 0 (finished)
- Report command `python report.py --prefix L013`: exit 0 (finished)

## Collected files

- runs/loop_search/ens_k2_accel_balance.json (0.00 MB)
- runs/loop_search/ens_k2_accel_swingup.json (0.00 MB)
- runs/loop_search/ens_k2_env_balance.json (0.00 MB)
- runs/loop_search/ens_k2_env_swingup.json (0.00 MB)
- runs/loop_search/ens_k4_accel_balance.json (0.00 MB)
- runs/loop_search/ens_k4_accel_balance_weak.json (0.00 MB)
- runs/loop_search/ens_k4_accel_swingup.json (0.00 MB)
- runs/loop_search/ens_k4_accel_swingup_weak.json (0.00 MB)
- runs/loop_search/ens_k4_env_balance.json (0.00 MB)
- runs/loop_search/ens_k4_env_balance_weak.json (0.00 MB)
- runs/loop_search/ens_k4_env_swingup.json (0.00 MB)
- runs/loop_search/ens_k4_env_swingup_weak.json (0.00 MB)
- runs/loop_search/ens_k4med_accel_swingup.json (0.00 MB)
- runs/loop_search/ens_k4med_env_swingup.json (0.00 MB)
- runs/loop_search/ens_k5_accel_balance.json (0.00 MB)
- runs/loop_search/ens_k5_accel_swingup.json (0.00 MB)
- runs/loop_search/ens_k5_env_balance.json (0.00 MB)
- runs/loop_search/ens_k5_env_swingup.json (0.00 MB)
- runs/loop_search/eval_L012_accel_balance.json (0.00 MB)
- runs/loop_search/eval_L012_accel_swingup.json (0.00 MB)
- runs/loop_search/eval_L012_env_balance.json (0.00 MB)
- runs/loop_search/eval_L012_env_swingup.json (0.00 MB)
- runs/loop_search/eval_L013_accel_balance.json (0.00 MB)
- runs/loop_search/eval_L013_accel_swingup.json (0.00 MB)
- runs/loop_search/eval_L013_env_balance.json (0.00 MB)
- runs/loop_search/eval_L013_env_swingup.json (0.00 MB)
- runs/L012_report_20261205-1618.zip (0.01 MB)
- runs/L013_report_20261205-1618.zip (0.01 MB)
- runs/L012_lanes.json (0.00 MB)
- runs/L013_lanes.json (0.00 MB)
- runs/L012_accel_balance/status.json (0.00 MB)
- runs/L012_accel_swingup/status.json (0.00 MB)
- runs/L012_env_balance/status.json (0.00 MB)
- runs/L012_env_swingup/status.json (0.00 MB)
- runs/L013_accel_balance/status.json (0.00 MB)
- runs/L013_accel_swingup/status.json (0.00 MB)
- runs/L013_env_balance/status.json (0.00 MB)
- runs/L013_env_swingup/status.json (0.00 MB)
- runs/L012_accel_balance/best.zip (1.49 MB)
- runs/L012_accel_swingup/best.zip (1.49 MB)
- runs/L012_env_balance/best.zip (1.49 MB)
- runs/L012_env_swingup/best.zip (1.49 MB)
- runs/L013_accel_balance/best.zip (1.49 MB)
- runs/L013_accel_swingup/best.zip (1.49 MB)
- runs/L013_env_balance/best.zip (1.49 MB)
- runs/L013_env_swingup/best.zip (1.49 MB)

## Why this job

0011: weak-drive teachers top out at 64.5 % balance (accel_cost 1 or vfac 0.6) and 61.2 % swing-up (clamp 9 vs 49.4 % at 12): the weak drive cannot give the triple the authority it needs, a hardware fix. L011 (obs s 8) copies: balance 83.3/88.5 %, swing-up 91.4/87.5 % (env/accel) = within noise of L007. Copies fail on different starts (swing-up 26 any / 3 all of 6 copies; balance 36 any / 21 all), so this round tests ensembles.

## Last lines of the console

```
[15:58:07  0.08 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 0: 0/12 test episodes pass, hold med  0.0s, cmd acc max 12.3  (1 min)
  accel    swingup  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
[15:58:37  0.09 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 1: 0/12 test episodes pass, hold med  0.0s, cmd acc max 12.4  (2 min)
  accel    swingup  copying, round 0: 0/12 test episodes pass, hold med  0.0s, cmd acc max 12.5  (1 min)
[15:59:07  0.10 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 2: 1/12 test episodes pass, hold med  0.0s, cmd acc max 12.4  (2 min)
  accel    swingup  copying, round 0: 0/12 test episodes pass, hold med  0.0s, cmd acc max 12.5  (1 min)
[15:59:37  0.11 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 2: 1/12 test episodes pass, hold med  0.0s, cmd acc max 12.4  (2 min)
  accel    swingup  copying, round 1: 0/12 test episodes pass, hold med  0.0s, cmd acc max 12.3  (2 min)
[16:00:07  0.12 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 3: 11/12 test episodes pass, hold med  8.0s, cmd acc max 12.1  (3 min)
  accel    swingup  copying, round 1: 0/12 test episodes pass, hold med  0.0s, cmd acc max 12.3  (2 min)
[16:00:37  0.13 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 3: 11/12 test episodes pass, hold med  8.0s, cmd acc max 12.1  (3 min)
  accel    swingup  copying, round 2: 2/12 test episodes pass, hold med  0.0s, cmd acc max 12.5  (3 min)
[16:01:07  0.13 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 4: 11/12 test episodes pass, hold med  7.9s, cmd acc max 12.4  (4 min)
  accel    swingup  copying, round 2: 2/12 test episodes pass, hold med  0.0s, cmd acc max 12.5  (3 min)
[16:01:37  0.14 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 4: 11/12 test episodes pass, hold med  7.9s, cmd acc max 12.4  (4 min)
  accel    swingup  copying, round 3: 11/12 test episodes pass, hold med  7.9s, cmd acc max 12.0  (4 min)
[16:02:07  0.15 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 5: 11/12 test episodes pass, hold med  7.9s, cmd acc max 12.3  (5 min)
  accel    swingup  copying, round 3: 11/12 test episodes pass, hold med  7.9s, cmd acc max 12.0  (4 min)
[16:02:37  0.16 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 5: 11/12 test episodes pass, hold med  7.9s, cmd acc max 12.3  (5 min)
  accel    swingup  copying, round 4: 11/12 test episodes pass, hold med  8.0s, cmd acc max 12.3  (5 min)
[16:03:08  0.17 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 6: 12/12 test episodes pass, hold med  8.0s, cmd acc max 12.1  (6 min)
  accel    swingup  copying, round 4: 11/12 test episodes pass, hold med  8.0s, cmd acc max 12.3  (5 min)
[16:03:38  0.18 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 6: 12/12 test episodes pass, hold med  8.0s, cmd acc max 12.1  (6 min)
  accel    swingup  copying, round 5: 12/12 test episodes pass, hold med  8.0s, cmd acc max 12.1  (6 min)
[16:04:08  0.18 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 7: 12/12 test episodes pass, hold med  8.0s, cmd acc max 11.8  (7 min)
  accel    swingup  copying, round 5: 12/12 test episodes pass, hold med  8.0s, cmd acc max 12.1  (6 min)
[16:04:38  0.19 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 7: 12/12 test episodes pass, hold med  8.0s, cmd acc max 11.8  (7 min)
  accel    swingup  copying, round 6: 12/12 test episodes pass, hold med  7.9s, cmd acc max 12.0  (7 min)
  env: swing-up copied: 20/20 final check episodes pass
[16:05:08  0.20 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup      200,721 st     0 st/s  eval ret  1821.2  up  66%  hold  7.9s  cmd acc 12.0  slip    1mm  pass 1/1  best  1821.2  DONE
  accel    swingup  copying, round 6: 12/12 test episodes pass, hold med  7.9s, cmd acc max 12.0  (7 min)
  accel: swing-up copied: 20/20 final check episodes pass
[16:05:38  0.21 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup      200,721 st     0 st/s  eval ret  1821.2  up  66%  hold  7.9s  cmd acc 12.0  slip    1mm  pass 1/1  best  1821.2  DONE
  accel    swingup      271,884 st     0 st/s  eval ret  1822.0  up  66%  hold  8.0s  cmd acc 12.1  slip    1mm  pass 1/1  best  1822.0  DONE
Lanes:
  env      balance: copied: 18/20 final check episodes pass   swing-up: copied: 20/20 final check episodes pass   -> runs/L013_env_swingup/best.zip
  accel    balance: copied: 18/20 final check episodes pass   swing-up: copied: 20/20 final check episodes pass   -> runs/L013_accel_swingup/best.zip
##### copy lanes L013 (new seed): exit 0, 12.5 min
##### eval L012/L013 balance: loop_eval_policy.py --runs L012_env_balance,L012_accel_balance,L013_env_balance,L013_accel_balance --episodes 192 --workers 10
  L012_env_balance               162/192  84.4%  fails {'fell': 30, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 12.2  (0.4 min)
  L012_accel_balance             166/192  86.5%  fails {'fell': 26, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 12.3  (0.3 min)
  L013_env_balance               164/192  85.4%  fails {'fell': 28, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 12.3  (0.3 min)
  L013_accel_balance             169/192  88.0%  fails {'fell': 23, 'accel': 0, 'slip': 0}  hold med 10.0s  cmd acc p95 12.2  (0.3 min)
##### eval L012/L013 balance: exit 0, 1.2 min
##### eval L012/L013 swing-up: loop_eval_policy.py --runs L012_env_swingup,L012_accel_swingup,L013_env_swingup,L013_accel_swingup --episodes 128 --workers 10
  L012_env_swingup               109/128  85.2%  fails {'fell': 19, 'accel': 0, 'slip': 0}  hold med  7.9s  cmd acc p95 12.2  (0.3 min)
  L012_accel_swingup             114/128  89.1%  fails {'fell': 14, 'accel': 0, 'slip': 0}  hold med  7.9s  cmd acc p95 12.1  (0.2 min)
  L013_env_swingup               114/128  89.1%  fails {'fell': 14, 'accel': 0, 'slip': 0}  hold med  7.9s  cmd acc p95 12.1  (0.2 min)
  L013_accel_swingup             110/128  85.9%  fails {'fell': 18, 'accel': 0, 'slip': 0}  hold med  8.0s  cmd acc p95 12.2  (0.2 min)
##### eval L012/L013 swing-up: exit 0, 1.0 min
##### ensemble 2 env balance: loop_ensemble_eval.py --name k2_env_balance --runs L007_env_balance,L012_env_balance --episodes 192 --workers 10
  k2_env_balance               K=2 166/192  86.5%  fails {'fell': 26, 'accel': 0, 'slip': 0}  cmd acc p95 12.1  (0.5 min)  start dev: 0.0-1.1 deg 44/47  1.1-1.7 deg 52/62  1.7-2.3 deg 36/36  2.3-2.9 deg 19/25  2.9-4.0 deg 13/19  4.0-57.3 deg 2/3
##### ensemble 2 env balance: exit 0, 0.5 min
##### ensemble 4 env balance: loop_ensemble_eval.py --name k4_env_balance --runs L007_env_balance,L007b_env_balance,L012_env_balance,L013_env_balance --episodes 192 --workers 10
  k4_env_balance               K=4 164/192  85.4%  fails {'fell': 28, 'accel': 0, 'slip': 0}  cmd acc p95 12.2  (0.7 min)  start dev: 0.0-1.1 deg 43/47  1.1-1.7 deg 51/62  1.7-2.3 deg 36/36  2.3-2.9 deg 19/25  2.9-4.0 deg 13/19  4.0-57.3 deg 2/3
##### ensemble 4 env balance: exit 0, 0.7 min
##### ensemble 5 env balance: loop_ensemble_eval.py --name k5_env_balance --runs L007_env_balance,L007b_env_balance,L012_env_balance,L013_env_balance,L011_env_balance --episodes 192 --workers 10
  k5_env_balance               K=5 167/192  87.0%  fails {'fell': 25, 'accel': 0, 'slip': 0}  cmd acc p95 12.2  (0.8 min)  start dev: 0.0-1.1 deg 44/47  1.1-1.7 deg 53/62  1.7-2.3 deg 36/36  2.3-2.9 deg 19/25  2.9-4.0 deg 13/19  4.0-57.3 deg 2/3
##### ensemble 5 env balance: exit 0, 0.8 min
##### ensemble 2 accel balance: loop_ensemble_eval.py --name k2_accel_balance --runs L007_accel_balance,L012_accel_balance --episodes 192 --workers 10
  k2_accel_balance             K=2 167/192  87.0%  fails {'fell': 25, 'accel': 0, 'slip': 0}  cmd acc p95 12.3  (0.5 min)  start dev: 0.0-1.1 deg 44/47  1.1-1.7 deg 54/62  1.7-2.3 deg 36/36  2.3-2.9 deg 19/25  2.9-4.0 deg 12/19  4.0-57.3 deg 2/3
##### ensemble 2 accel balance: exit 0, 0.5 min
##### ensemble 4 accel balance: loop_ensemble_eval.py --name k4_accel_balance --runs L007_accel_balance,L007b_accel_balance,L012_accel_balance,L013_accel_balance --episodes 192 --workers 10
  k4_accel_balance             K=4 167/192  87.0%  fails {'fell': 25, 'accel': 0, 'slip': 0}  cmd acc p95 12.3  (0.7 min)  start dev: 0.0-1.1 deg 44/47  1.1-1.7 deg 53/62  1.7-2.3 deg 36/36  2.3-2.9 deg 20/25  2.9-4.0 deg 12/19  4.0-57.3 deg 2/3
##### ensemble 4 accel balance: exit 0, 0.7 min
##### ensemble 5 accel balance: loop_ensemble_eval.py --name k5_accel_balance --runs L007_accel_balance,L007b_accel_balance,L012_accel_balance,L013_accel_balance,L011_accel_balance --episodes 192 --workers 10
  k5_accel_balance             K=5 168/192  87.5%  fails {'fell': 24, 'accel': 0, 'slip': 0}  cmd acc p95 12.3  (0.8 min)  start dev: 0.0-1.1 deg 44/47  1.1-1.7 deg 54/62  1.7-2.3 deg 36/36  2.3-2.9 deg 20/25  2.9-4.0 deg 12/19  4.0-57.3 deg 2/3
##### ensemble 5 accel balance: exit 0, 0.8 min
##### ensemble 2 env swingup: loop_ensemble_eval.py --name k2_env_swingup --runs L007_env_swingup,L012_env_swingup --episodes 128 --workers 10
  k2_env_swingup               K=2 113/128  88.3%  fails {'fell': 15, 'accel': 0, 'slip': 0}  cmd acc p95 12.1  (0.4 min)
##### ensemble 2 env swingup: exit 0, 0.4 min
##### ensemble 4 env swingup: loop_ensemble_eval.py --name k4_env_swingup --runs L007_env_swingup,L007b_env_swingup,L012_env_swingup,L013_env_swingup --episodes 128 --workers 10
  k4_env_swingup               K=4 115/128  89.8%  fails {'fell': 13, 'accel': 0, 'slip': 0}  cmd acc p95 12.1  (0.6 min)
##### ensemble 4 env swingup: exit 0, 0.6 min
##### ensemble 5 env swingup: loop_ensemble_eval.py --name k5_env_swingup --runs L007_env_swingup,L007b_env_swingup,L012_env_swingup,L013_env_swingup,L011_env_swingup --episodes 128 --workers 10
  k5_env_swingup               K=5 114/128  89.1%  fails {'fell': 14, 'accel': 0, 'slip': 0}  cmd acc p95 12.1  (0.7 min)
##### ensemble 5 env swingup: exit 0, 0.7 min
##### ensemble 2 accel swingup: loop_ensemble_eval.py --name k2_accel_swingup --runs L007_accel_swingup,L012_accel_swingup --episodes 128 --workers 10
  k2_accel_swingup             K=2 113/128  88.3%  fails {'fell': 15, 'accel': 0, 'slip': 0}  cmd acc p95 12.2  (0.4 min)
##### ensemble 2 accel swingup: exit 0, 0.4 min
##### ensemble 4 accel swingup: loop_ensemble_eval.py --name k4_accel_swingup --runs L007_accel_swingup,L007b_accel_swingup,L012_accel_swingup,L013_accel_swingup --episodes 128 --workers 10
  k4_accel_swingup             K=4 115/128  89.8%  fails {'fell': 13, 'accel': 0, 'slip': 0}  cmd acc p95 12.1  (0.6 min)
##### ensemble 4 accel swingup: exit 0, 0.6 min
##### ensemble 5 accel swingup: loop_ensemble_eval.py --name k5_accel_swingup --runs L007_accel_swingup,L007b_accel_swingup,L012_accel_swingup,L013_accel_swingup,L011_accel_swingup --episodes 128 --workers 10
  k5_accel_swingup             K=5 112/128  87.5%  fails {'fell': 16, 'accel': 0, 'slip': 0}  cmd acc p95 12.2  (0.7 min)
##### ensemble 5 accel swingup: exit 0, 0.7 min
##### ensemble 4 env balance weak: loop_ensemble_eval.py --name k4_env_balance --runs L007_env_balance,L007b_env_balance,L012_env_balance,L013_env_balance --episodes 192 --set rig_drive=weak --tag _weak --workers 10
  k4_env_balance_weak          K=4 121/192  63.0%  fails {'fell': 71, 'accel': 0, 'slip': 0}  cmd acc p95 12.1  (0.5 min)  start dev: 0.0-1.1 deg 32/47  1.1-1.7 deg 40/62  1.7-2.3 deg 24/36  2.3-2.9 deg 16/25  2.9-4.0 deg 9/19  4.0-57.3 deg 0/3
##### ensemble 4 env balance weak: exit 0, 0.5 min
##### ensemble 4 accel balance weak: loop_ensemble_eval.py --name k4_accel_balance --runs L007_accel_balance,L007b_accel_balance,L012_accel_balance,L013_accel_balance --episodes 192 --set rig_drive=weak --tag _weak --workers 10
  k4_accel_balance_weak        K=4 122/192  63.5%  fails {'fell': 70, 'accel': 0, 'slip': 0}  cmd acc p95 12.3  (0.5 min)  start dev: 0.0-1.1 deg 33/47  1.1-1.7 deg 41/62  1.7-2.3 deg 25/36  2.3-2.9 deg 16/25  2.9-4.0 deg 7/19  4.0-57.3 deg 0/3
##### ensemble 4 accel balance weak: exit 0, 0.5 min
##### ensemble 4 env swingup weak: loop_ensemble_eval.py --name k4_env_swingup --runs L007_env_swingup,L007b_env_swingup,L012_env_swingup,L013_env_swingup --episodes 128 --set rig_drive=weak --tag _weak --workers 10
  k4_env_swingup_weak          K=4  87/128  68.0%  fails {'fell': 41, 'accel': 0, 'slip': 0}  cmd acc p95 12.3  (0.5 min)
##### ensemble 4 env swingup weak: exit 0, 0.5 min
##### ensemble 4 accel swingup weak: loop_ensemble_eval.py --name k4_accel_swingup --runs L007_accel_swingup,L007b_accel_swingup,L012_accel_swingup,L013_accel_swingup --episodes 128 --set rig_drive=weak --tag _weak --workers 10
  k4_accel_swingup_weak        K=4  84/128  65.6%  fails {'fell': 42, 'accel': 0, 'slip': 2}  cmd acc p95 12.4  (0.5 min)
##### ensemble 4 accel swingup weak: exit 0, 0.5 min
##### ensemble 4 median env swingup: loop_ensemble_eval.py --name k4med_env_swingup --how median --runs L007_env_swingup,L007b_env_swingup,L012_env_swingup,L013_env_swingup --episodes 128 --workers 10
  k4med_env_swingup            K=4 113/128  88.3%  fails {'fell': 15, 'accel': 0, 'slip': 0}  cmd acc p95 12.2  (0.6 min)
##### ensemble 4 median env swingup: exit 0, 0.6 min
##### ensemble 4 median accel swingup: loop_ensemble_eval.py --name k4med_accel_swingup --how median --runs L007_accel_swingup,L007b_accel_swingup,L012_accel_swingup,L013_accel_swingup --episodes 128 --workers 10
  k4med_accel_swingup          K=4 114/128  89.1%  fails {'fell': 14, 'accel': 0, 'slip': 0}  cmd acc p95 12.3  (0.6 min)
##### ensemble 4 median accel swingup: exit 0, 0.6 min
```

## Report command 0 (last lines)

```
[2026-12-05 16:18:31] $ C:\Python314\python.exe -u ~\trainloop\work\triple_rig\report.py --prefix L012
Report (4 runs): ~\trainloop\work\triple_rig\runs\L012_report_20261205-1618.zip
Upload that zip to Claude.
```

## Report command 1 (last lines)

```
[2026-12-05 16:18:35] $ C:\Python314\python.exe -u ~\trainloop\work\triple_rig\report.py --prefix L013
Report (4 runs): ~\trainloop\work\triple_rig\runs\L013_report_20261205-1618.zip
Upload that zip to Claude.
```
