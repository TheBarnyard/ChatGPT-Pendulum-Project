"""Train loop job 0004 (Claude, 2026-12-05): (1) copy lanes L004 with job 0003's best teachers,
(2) rig-part diagnosis of the teachers, (3) baseline L002 and new L004 copies on 192/128 new starts."""
import os, subprocess, sys, time

PY = sys.executable
STEPS = [
    ('copy lanes L004 (balance tau=3 accel_cost=1.5, swing-up plan_cart_m=0.07)',
     ['lanes4.py', '--imitate', '--prefix', 'L004', '--x-lp-obs', '3', '--lqr-accel-cost', '1.5', '--plan-cart-m', '0.07']),
    ('balance diag', ['loop_teacher_search.py', '--task', 'balance', '--mode', 'diag', '--holdout', '192', '--workers', '10']),
    ('swing-up diag', ['loop_teacher_search.py', '--task', 'swingup', '--mode', 'diag', '--holdout', '128', '--workers', '10']),
    ('eval balance copies', ['loop_eval_policy.py', '--runs', 'L002_env_balance,L002_accel_balance,L004_env_balance,L004_accel_balance',
                             '--episodes', '192', '--workers', '10']),
    ('eval swing-up copies', ['loop_eval_policy.py', '--runs', 'L002_env_swingup,L002_accel_swingup,L004_env_swingup,L004_accel_swingup',
                              '--episodes', '128', '--workers', '10']),
]
stopf = os.environ.get('TRAINLOOP_STOPFILE')
for name, cmd in STEPS:
    if stopf and os.path.exists(stopf):
        print('runner asked to stop: skipping the rest', flush=True); break
    print(f'\n##### {name}: {" ".join(cmd)}', flush=True)
    t0 = time.time()
    rc = subprocess.call([PY, '-u'] + cmd)
    print(f'##### {name}: exit {rc}, {(time.time() - t0) / 60:.1f} min', flush=True)
