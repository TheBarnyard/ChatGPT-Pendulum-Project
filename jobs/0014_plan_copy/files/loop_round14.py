"""Train loop job 0014 (Claude, 2026-12-05): copy lanes with the new swing-up plan. 0013 (teacher, 384 new starts):
plan t20_h_e30 (0.20 m track, healthy-drive limits 14 N / 18 N, envelope 12, accel 10, catch speed 0.30 m/s) with a
TV-LQR cart weight of 0.05 m catches 95.1 % vs 87.5 % for the current teacher (2026-12-03 plan, 0.26 m, 9.5 N).
(1) copy lanes L014 = L007 settings + --plan-cart-m 0.05 --plan-file t20_h_e30 (loop_plan.py switches the plan for the
teacher AND the policy's plan inputs; model/triple_swingup_plan.json is untouched), (2) L014 and L007 swing-up on the
same 384 new starts, L014 balance on 192, L014 swing-up in the weak drive, (3) videos of L014 swing-ups."""
import os, subprocess, sys, time
T = ['--x-lp-obs', '2', '--lqr-accel-cost', '1.5', '--plan-cart-m', '0.05', '--teacher-clip', '12', '--env-a', '12', '--plan-file', 't20_h_e30']
W = ['--workers', '10']
STEPS = [
    ('copy lanes L014 (new plan)', ['lanes4_loop.py', '--imitate', '--prefix', 'L014'] + T),
    ('eval L014 swing-up 384', ['loop_eval_policy.py', '--runs', 'L014_env_swingup,L014_accel_swingup', '--episodes', '384'] + W),
    ('eval L007 swing-up 384', ['loop_eval_policy.py', '--runs', 'L007_env_swingup,L007_accel_swingup,L007b_accel_swingup', '--episodes', '384', '--tag', '_384'] + W),
    ('eval L014 balance', ['loop_eval_policy.py', '--runs', 'L014_env_balance,L014_accel_balance', '--episodes', '192'] + W),
    ('eval L014 swing-up weak', ['loop_eval_policy.py', '--runs', 'L014_env_swingup,L014_accel_swingup', '--episodes', '128', '--set', 'rig_drive=weak', '--tag', '_weak'] + W),
    ('video L014 env swing-up', ['loop_render.py', '--run', 'L014_env_swingup', '--episodes', '3']),
    ('video L014 accel swing-up', ['loop_render.py', '--run', 'L014_accel_swingup', '--episodes', '3']),
]
stopf = os.environ.get('TRAINLOOP_STOPFILE')
for name, cmd in STEPS:
    if stopf and os.path.exists(stopf):
        print('runner asked to stop: skipping the rest', flush=True); break
    print(f'\n##### {name}: {" ".join(cmd)}', flush=True)
    t0 = time.time()
    rc = subprocess.call([sys.executable, '-u'] + cmd)
    print(f'##### {name}: exit {rc}, {(time.time() - t0) / 60:.1f} min', flush=True)
