"""Train loop job 0007 (Claude, 2026-12-05): copy lanes with the clamp in the ENVIRONMENT (--env-a 12: the same 12 m/s^2
limit for teacher and copy, so the Pi runner just uses envelope_clamp with A = 12), with the grid-6 winner
(--x-lp-obs 2 --lqr-accel-cost 1.5 --plan-cart-m 0.07), default DAgger (L007) and longer DAgger (L007b), then both on
192/128 new starts. 0006 copies (teacher clamp only) overshot the clamp (cmd acc p95 13.6-16.9) and fell short of the teacher."""
import os, subprocess, sys, time

T = ['--x-lp-obs', '2', '--lqr-accel-cost', '1.5', '--plan-cart-m', '0.07', '--teacher-clip', '12', '--env-a', '12']
STEPS = [
    ('copy lanes L007 (env clamp 12)', ['lanes4_loop.py', '--imitate', '--prefix', 'L007'] + T),
    ('copy lanes L007b (env clamp 12, longer DAgger)', ['lanes4_loop.py', '--imitate', '--prefix', 'L007b'] + T +
     ['--episodes', '80', '--test-episodes', '24', '--rounds', '14']),
    ('eval balance copies', ['loop_eval_policy.py', '--runs', 'L007_env_balance,L007_accel_balance,L007b_env_balance,L007b_accel_balance',
                             '--episodes', '192', '--workers', '10']),
    ('eval swing-up copies', ['loop_eval_policy.py', '--runs', 'L007_env_swingup,L007_accel_swingup,L007b_env_swingup,L007b_accel_swingup',
                              '--episodes', '128', '--workers', '10']),
]
stopf = os.environ.get('TRAINLOOP_STOPFILE')
for name, cmd in STEPS:
    if stopf and os.path.exists(stopf):
        print('runner asked to stop: skipping the rest', flush=True); break
    print(f'\n##### {name}: {" ".join(cmd)}', flush=True)
    t0 = time.time()
    rc = subprocess.call([sys.executable, '-u'] + cmd)
    print(f'##### {name}: exit {rc}, {(time.time() - t0) / 60:.1f} min', flush=True)
