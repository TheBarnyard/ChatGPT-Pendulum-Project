"""Train loop job 0013 (Claude, 2026-12-05): rail margin. Failure analysis of the 12 m/s^2 teacher on the 0012 starts
(cloud): balance 22 of 26 misses fall in the first 0.65 s (outside the clamped LQR's reach), 4 run into the 0.36 m
rail; swing-up 6 of 14 misses catch and then run into the rail, 8 miss the catch. The plan uses the full 0.26 m of
track (made 2026-12-03 for the weak drive: 9.5 N, 8 m/s^2). New plans (model/make_plan_rig.py --guess, cloud
2026-12-05, loop_plans/): t26_h (same track, healthy-drive limits 14 N / 18 N / envelope 12, accel 10),
t20_h (0.20 m), t20_h_e30 (0.20 m, catch speed 0.30 m/s), t16_h (0.16 m). Teacher only: search 170 starts,
then the top 6 + the current teacher on 384 new starts (swing-up) / 256 (balance)."""
import os, subprocess, sys, time
STEPS = [
    ('swing-up teacher search, new plans', ['loop_teacher_search.py', '--task', 'swingup', '--grid', '13', '--starts', '170', '--holdout', '384', '--top', '6', '--workers', '10']),
    ('balance teacher search, cart weights', ['loop_teacher_search.py', '--task', 'balance', '--grid', '13', '--starts', '192', '--holdout', '256', '--top', '4', '--workers', '10']),
]
stopf = os.environ.get('TRAINLOOP_STOPFILE')
for name, cmd in STEPS:
    if stopf and os.path.exists(stopf):
        print('runner asked to stop: skipping the rest', flush=True); break
    print(f'\n##### {name}: {" ".join(cmd)}', flush=True)
    t0 = time.time()
    rc = subprocess.call([sys.executable, '-u'] + cmd)
    print(f'##### {name}: exit {rc}, {(time.time() - t0) / 60:.1f} min', flush=True)
