# Job 0001_smoke: Smoke test: setup check + 30k-step rig balance on the GPU

- Started 2026-12-05 11:54:55, ended 2026-12-05 11:55:55, 0.02 h of a 0.25 h cap
- Stop reason: **finished**, exit code 0
- Command: `python loop_smoke.py 30000`
- Files changed in the work copy: loop_smoke.py
- GPU: max 40 C, avg 40.0 C, util 0.0 %, mem max 1855 MiB
- CPU temp max n/a C, RAM max 33.0 %

## Collected files

- runs/loop_smoke/status.json (0.01 MB)
- runs/loop_smoke/config.json (0.00 MB)
- runs/loop_smoke/metrics.csv (0.00 MB)

## Why this job

First job of the train loop: proves the PC can pull a job, run it in the work copy, and push results back. Not a real training.

## Last lines of the console

```
[2026-12-05 11:54:59] $ C:\Python314\python.exe -u ~\trainloop\work\triple_rig\loop_smoke.py 30000
python 3.14.3 on Windows 11, 12 cores
numpy 2.5.3
torch 2.11.0+cu128
mujoco 3.14.0
gymnasium 1.4.0
stable_baselines3 2.9.2
scipy 1.18.1
cuda True NVIDIA GeForce RTX 4060
$ train.py --name loop_smoke --task triple_balance --plan-obs --rig --rig-drive healthy --max-speed 1.0 --rail-limit 0.36 --upright-spread 0.03 --rig-envelope --steps 30000 --eval-every 10000 --no-video --print-every 15 --device cuda --envs 64 --gradient-steps 8 --batch-size 4096
Run folder: ~\trainloop\work\triple_rig\runs\loop_smoke
Task triple_balance  algo sac  max 30,000 steps  envs 64  gradient steps 8  batch 4096  auto-stop after 3 passing evals
[------------------------------]   0.2%  64/30,000  0 st/s  ETA --  max --:--:--  ret --  up --  ep 0
  eval @ 64: BEST return 35.3  upright 53%  hold 0.2s  ends f,f,f  cmd acc max 10.8 m/s^2 ok  cart max 0.09 m/s  measu~
    rig drive: slip max 0 mm ok  (0 slips, 0 force-capped frames, 0 Pi stalls)
    behaviour: fell over
  eval @ 10,048: BEST return 39.4  upright 58%  hold 0.2s  ends f,f,f  cmd acc max 3.5 m/s^2 ok  cart max 0.09 m/s  me~
    rig drive: slip max 0 mm ok  (0 slips, 0 force-capped frames, 0 Pi stalls)
    behaviour: fell over
[############------------------]  42.2%  12,672/30,000  838 st/s  ETA --  max 0:00:20  ret 32  up 46%  ep 341
  eval @ 20,032: BEST return 39.8  upright 58%  hold 0.2s  ends f,f,f  cmd acc max 3.1 m/s^2 ok  cart max 0.15 m/s  me~
    rig drive: slip max 0 mm ok  (0 slips, 0 force-capped frames, 0 Pi stalls)
    behaviour: fell over
[######################--------]  75.5%  22,656/30,000  752 st/s  ETA --  max 0:00:09  ret 35  up 49%  ep 619
  eval @ 30,016: BEST return 42.4  upright 61%  hold 0.3s  ends f,f,f  cmd acc max 5.8 m/s^2 ok  cart max 0.23 m/s  me~
    rig drive: slip max 0 mm ok  (0 slips, 0 force-capped frames, 0 Pi stalls)
    behaviour: fell over
Done. Best eval return 42.4.  Policies: ~\trainloop\work\triple_rig\runs\loop_smoke\best.zip
Replay: python watch.py --run loop_smoke     Video: python record.py --run loop_smoke
SMOKE RESULT: train.py exit 0, 48 s, steps 30016, 726.2544939006265 st/s, phase done, evals 4
```
