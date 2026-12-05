# Job 0002_baseline: Baseline inside the loop: rig18i copy lanes (env + accel) on the GPU

- Started 2026-12-05 11:56:04, ended 2026-12-05 12:05:45, 0.16 h of a 2 h cap
- Stop reason: **finished**, exit code 0
- Command: `python lanes4.py --imitate --prefix L002`
- Files changed in the work copy: none
- GPU: max 42 C, avg 38.2 C, util 0.0 %, mem max 1965 MiB
- CPU temp max n/a C, RAM max 36.0 %
- Report command `python report.py --prefix L002`: exit 0 (finished)

## Collected files

- runs/L002_report_20261205-1205.zip (0.01 MB)
- runs/L002_lanes.json (0.00 MB)
- runs/L002_accel_balance/status.json (0.00 MB)
- runs/L002_accel_swingup/status.json (0.00 MB)
- runs/L002_env_balance/status.json (0.00 MB)
- runs/L002_env_swingup/status.json (0.00 MB)
- runs/L002_accel_balance/best.zip (1.49 MB)
- runs/L002_accel_swingup/best.zip (1.49 MB)
- runs/L002_env_balance/best.zip (1.49 MB)
- runs/L002_env_swingup/best.zip (1.49 MB)

## Why this job

Same as Barney's 2026-12-04 desktop rig18i run (balance 16/20, swing-up 19/20 final checks), rerun inside the loop so every later change is compared with a baseline made the same way. About 20-60 min.

## Last lines of the console

```
[2026-12-05 11:56:08] $ C:\Python314\python.exe -u ~\trainloop\work\triple_rig\lanes4.py --imitate --prefix L002
Copy lanes env, accel  (imitate_rig.py on the CPU, 5 threads each)
  env      started balance  L002_env_balance   (18 m/s^2 clamp (17.5))   log: runs/L002_env_balance/console.log
  accel    started balance  L002_accel_balance   (policy sets accel, max 17.5)   log: runs/L002_accel_balance/console.log
Dashboards (one window each):  python dashboard.py --port 8000 --lane env   python dashboard.py --port 8001 --lane accel
[11:56:39  0.01 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
  accel    balance  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
[11:57:09  0.02 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 0: 11/12 test episodes pass, hold med 10.0s, cmd acc max 17.5  (1 min)
  accel    balance  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
[11:57:39  0.03 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 0: 11/12 test episodes pass, hold med 10.0s, cmd acc max 17.5  (1 min)
  accel    balance  copying, round 0: 11/12 test episodes pass, hold med 10.0s, cmd acc max 17.7  (1 min)
[11:58:09  0.03 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 1: 11/12 test episodes pass, hold med 10.0s, cmd acc max 17.5  (2 min)
  accel    balance  copying, round 1: 11/12 test episodes pass, hold med 10.0s, cmd acc max 17.5  (2 min)
[11:58:39  0.04 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 1: 11/12 test episodes pass, hold med 10.0s, cmd acc max 17.5  (2 min)
  accel    balance  copying, round 1: 11/12 test episodes pass, hold med 10.0s, cmd acc max 17.5  (2 min)
[11:59:09  0.05 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      balance  copying, round 2: 11/12 test episodes pass, hold med 10.0s, cmd acc max 17.5  (3 min)
  accel    balance  copying, round 2: 11/12 test episodes pass, hold med 10.0s, cmd acc max 17.6  (3 min)
  env: balance copied: 16/20 final check episodes pass; starting its swing-up
  env      started swingup  L002_env_swingup   (18 m/s^2 clamp (17.5))   log: runs/L002_env_swingup/console.log
  accel: balance copied: 16/20 final check episodes pass; starting its swing-up
  accel    started swingup  L002_accel_swingup   (policy sets accel, max 17.5)   log: runs/L002_accel_swingup/console.log
[11:59:39  0.06 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup            0 st     0 st/s  eval ret     nan  up   0%  hold  0.0s  cmd acc   -   slip   - mm  pass 0/-  best     nan  starting
  accel    swingup            0 st     0 st/s  eval ret     nan  up   0%  hold  0.0s  cmd acc   -   slip   - mm  pass 0/-  best     nan  starting
[12:00:10  0.07 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
  accel    swingup  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
[12:00:40  0.08 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 0: 0/12 test episodes pass, hold med  0.0s, cmd acc max 17.7  (1 min)
  accel    swingup  copying, round -: -/- test episodes pass, hold med  0.0s, cmd acc max  0.0  (0 min)
[12:01:10  0.08 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 0: 0/12 test episodes pass, hold med  0.0s, cmd acc max 17.7  (1 min)
  accel    swingup  copying, round 0: 0/12 test episodes pass, hold med  0.0s, cmd acc max 17.6  (1 min)
[12:01:40  0.09 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 1: 0/12 test episodes pass, hold med  0.0s, cmd acc max 17.8  (2 min)
  accel    swingup  copying, round 0: 0/12 test episodes pass, hold med  0.0s, cmd acc max 17.6  (1 min)
[12:02:10  0.10 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 1: 0/12 test episodes pass, hold med  0.0s, cmd acc max 17.8  (2 min)
  accel    swingup  copying, round 1: 3/12 test episodes pass, hold med  0.2s, cmd acc max 17.9  (2 min)
[12:02:40  0.11 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 2: 10/12 test episodes pass, hold med  8.0s, cmd acc max 17.7  (2 min)
  accel    swingup  copying, round 1: 3/12 test episodes pass, hold med  0.2s, cmd acc max 17.9  (2 min)
[12:03:10  0.12 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 2: 10/12 test episodes pass, hold med  8.0s, cmd acc max 17.7  (2 min)
  accel    swingup  copying, round 2: 7/12 test episodes pass, hold med  7.8s, cmd acc max 17.7  (3 min)
[12:03:40  0.13 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup  copying, round 3: 12/12 test episodes pass, hold med  8.0s, cmd acc max 15.4  (3 min)
  accel    swingup  copying, round 2: 7/12 test episodes pass, hold med  7.8s, cmd acc max 17.7  (3 min)
  env: swing-up copied: 19/20 final check episodes pass
[12:04:10  0.13 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup       88,803 st     0 st/s  eval ret  1751.3  up  63%  hold  7.6s  cmd acc 17.5  slip    9mm  pass 0/1  best  1751.3  DONE
  accel    swingup  copying, round 3: 11/12 test episodes pass, hold med  7.9s, cmd acc max 16.7  (4 min)
[12:04:40  0.14 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup       88,803 st     0 st/s  eval ret  1751.3  up  63%  hold  7.6s  cmd acc 17.5  slip    9mm  pass 0/1  best  1751.3  DONE
  accel    swingup  copying, round 3: 11/12 test episodes pass, hold med  7.9s, cmd acc max 16.7  (4 min)
[12:05:10  0.15 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup       88,803 st     0 st/s  eval ret  1751.3  up  63%  hold  7.6s  cmd acc 17.5  slip    9mm  pass 0/1  best  1751.3  DONE
  accel    swingup  copying, round 4: 10/12 test episodes pass, hold med  8.0s, cmd acc max 17.6  (5 min)
  accel: swing-up copied: 19/20 final check episodes pass
[12:05:40  0.16 h  total 0 st/s]   cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost to drive slip in an eval episode (! = over 10 mm)
  env      swingup       88,803 st     0 st/s  eval ret  1751.3  up  63%  hold  7.6s  cmd acc 17.5  slip    9mm  pass 0/1  best  1751.3  DONE
  accel    swingup      187,326 st     0 st/s  eval ret  1744.1  up  63%  hold  7.5s  cmd acc 16.7  slip    6mm  pass 0/1  best  1744.1  DONE
Lanes:
  env      balance: copied: 16/20 final check episodes pass   swing-up: copied: 19/20 final check episodes pass   -> runs/L002_env_swingup/best.zip
  accel    balance: copied: 16/20 final check episodes pass   swing-up: copied: 19/20 final check episodes pass   -> runs/L002_accel_swingup/best.zip
```

## Report command 0 (last lines)

```
[2026-12-05 12:05:41] $ C:\Python314\python.exe -u ~\trainloop\work\triple_rig\report.py --prefix L002
Report (4 runs): ~\trainloop\work\triple_rig\runs\L002_report_20261205-1205.zip
Upload that zip to Claude.
```
