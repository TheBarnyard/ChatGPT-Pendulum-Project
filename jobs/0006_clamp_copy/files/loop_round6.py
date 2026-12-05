"""Train loop job 0006 (Claude, 2026-12-05): (1) copy lanes L006 with the 0005 winner (teacher clamp 13 m/s^2, via the
loop copies lanes4_loop.py / imitate_rig_loop.py), (2) search clamps 8-13 and retune at 12 (grid 6),
(3) L004 vs L006 copies on 192/128 new starts."""
import os, subprocess, sys, time

STEPS = [
    ('copy lanes L006 (teacher clamp 13)',
     ['lanes4_loop.py', '--imitate', '--prefix', 'L006', '--x-lp-obs', '3', '--lqr-accel-cost', '1.5', '--plan-cart-m', '0.07',
      '--teacher-clip', '13']),
    ('teacher search grid 6', ['loop_teacher_search.py', '--task', 'both', '--grid', '6', '--starts', '128', '--holdout', '256',
                               '--top', '6', '--workers', '10']),
    ('eval balance copies', ['loop_eval_policy.py', '--runs', 'L006_env_balance,L006_accel_balance', '--episodes', '192', '--workers', '10']),
    ('eval swing-up copies', ['loop_eval_policy.py', '--runs', 'L006_env_swingup,L006_accel_swingup', '--episodes', '128', '--workers', '10']),
]
stopf = os.environ.get('TRAINLOOP_STOPFILE')
for name, cmd in STEPS:
    if stopf and os.path.exists(stopf):
        print('runner asked to stop: skipping the rest', flush=True); break
    print(f'\n##### {name}: {" ".join(cmd)}', flush=True)
    t0 = time.time()
    rc = subprocess.call([sys.executable, '-u'] + cmd)
    print(f'##### {name}: exit {rc}, {(time.time() - t0) / 60:.1f} min', flush=True)
