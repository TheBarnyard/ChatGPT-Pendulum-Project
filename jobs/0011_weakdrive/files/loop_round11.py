"""Train loop job 0011 (Claude, 2026-12-05): (1) teacher search with the WEAK 12-03 drive (fallback if the real cart still
slips), (2) copy lanes L011 = L007 + calmer observer (--rig-obs-s 8, the 0009 best: balance 88.5 vs 86.5 %, swing-up
89.8 vs 88.3 %), (3) L011 on 192/128 new starts, normal and weak drive."""
import os, subprocess, sys, time
T = ['--x-lp-obs', '2', '--lqr-accel-cost', '1.5', '--plan-cart-m', '0.07', '--teacher-clip', '12', '--env-a', '12', '--rig-obs-s', '8']
STEPS = [
    ('weak-drive teacher search', ['loop_teacher_search.py', '--task', 'both', '--grid', '11', '--starts', '128', '--holdout', '256', '--top', '5', '--workers', '10']),
    ('copy lanes L011 (obs s 8)', ['lanes4_loop.py', '--imitate', '--prefix', 'L011'] + T),
    ('eval L011 balance', ['loop_eval_policy.py', '--runs', 'L011_env_balance,L011_accel_balance', '--episodes', '192', '--workers', '10']),
    ('eval L011 swing-up', ['loop_eval_policy.py', '--runs', 'L011_env_swingup,L011_accel_swingup', '--episodes', '128', '--workers', '10']),
    ('eval L011 balance weak', ['loop_eval_policy.py', '--runs', 'L011_env_balance,L011_accel_balance', '--episodes', '192', '--set', 'rig_drive=weak', '--tag', '_weak', '--workers', '10']),
    ('eval L011 swing-up weak', ['loop_eval_policy.py', '--runs', 'L011_env_swingup,L011_accel_swingup', '--episodes', '128', '--set', 'rig_drive=weak', '--tag', '_weak', '--workers', '10']),
]
stopf = os.environ.get('TRAINLOOP_STOPFILE')
for name, cmd in STEPS:
    if stopf and os.path.exists(stopf):
        print('runner asked to stop: skipping the rest', flush=True); break
    print(f'\n##### {name}: {" ".join(cmd)}', flush=True)
    t0 = time.time()
    rc = subprocess.call([sys.executable, '-u'] + cmd)
    print(f'##### {name}: exit {rc}, {(time.time() - t0) / 60:.1f} min', flush=True)
