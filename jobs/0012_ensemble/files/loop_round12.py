"""Train loop job 0012 (Claude, 2026-12-05): ENSEMBLES of copy policies. Round 11 showed the copies fail on different
starts (swing-up: 26 starts failed in at least one of 6 copies, only 3 in all 6; balance: 21 of 36 in all 6), and
single copies sit within noise of each other (balance 83-89 %, swing-up 87-92 %). So: (1) two more L007-style copy
lanes with new seeds and new DAgger starts (L012, L013), (2) each alone on the 192/128 new starts (seed spread),
(3) the mean action of 2, 4 and 5 copies per lane, normal drive, (4) the 4-copy ensembles in the weak drive,
(5) median instead of mean for the swing-up."""
import os, subprocess, sys, time
T = ['--x-lp-obs', '2', '--lqr-accel-cost', '1.5', '--plan-cart-m', '0.07', '--teacher-clip', '12', '--env-a', '12']
W = ['--workers', '10']
STEPS = [
    ('copy lanes L012 (new seed)', ['lanes4_loop.py', '--imitate', '--prefix', 'L012'] + T + ['--seed', '7001', '--episode-seed-offset', '100000']),
    ('copy lanes L013 (new seed)', ['lanes4_loop.py', '--imitate', '--prefix', 'L013'] + T + ['--seed', '9001', '--episode-seed-offset', '200000']),
    ('eval L012/L013 balance', ['loop_eval_policy.py', '--runs', 'L012_env_balance,L012_accel_balance,L013_env_balance,L013_accel_balance', '--episodes', '192'] + W),
    ('eval L012/L013 swing-up', ['loop_eval_policy.py', '--runs', 'L012_env_swingup,L012_accel_swingup,L013_env_swingup,L013_accel_swingup', '--episodes', '128'] + W),
]
for task, n in (('balance', '192'), ('swingup', '128')):
    for lane in ('env', 'accel'):
        m = lambda *p: ','.join(f'{x}_{lane}_{task}' for x in p)
        STEPS += [
            (f'ensemble 2 {lane} {task}', ['loop_ensemble_eval.py', '--name', f'k2_{lane}_{task}', '--runs', m('L007', 'L012'), '--episodes', n] + W),
            (f'ensemble 4 {lane} {task}', ['loop_ensemble_eval.py', '--name', f'k4_{lane}_{task}', '--runs', m('L007', 'L007b', 'L012', 'L013'), '--episodes', n] + W),
            (f'ensemble 5 {lane} {task}', ['loop_ensemble_eval.py', '--name', f'k5_{lane}_{task}', '--runs', m('L007', 'L007b', 'L012', 'L013', 'L011'), '--episodes', n] + W),
        ]
for task, n in (('balance', '192'), ('swingup', '128')):
    for lane in ('env', 'accel'):
        m = lambda *p: ','.join(f'{x}_{lane}_{task}' for x in p)
        STEPS.append((f'ensemble 4 {lane} {task} weak', ['loop_ensemble_eval.py', '--name', f'k4_{lane}_{task}', '--runs', m('L007', 'L007b', 'L012', 'L013'),
                                                         '--episodes', n, '--set', 'rig_drive=weak', '--tag', '_weak'] + W))
for lane in ('env', 'accel'):
    m = lambda *p: ','.join(f'{x}_{lane}_swingup' for x in p)
    STEPS.append((f'ensemble 4 median {lane} swingup', ['loop_ensemble_eval.py', '--name', f'k4med_{lane}_swingup', '--how', 'median',
                                                        '--runs', m('L007', 'L007b', 'L012', 'L013'), '--episodes', '128'] + W))
stopf = os.environ.get('TRAINLOOP_STOPFILE')
for name, cmd in STEPS:
    if stopf and os.path.exists(stopf):
        print('runner asked to stop: skipping the rest', flush=True); break
    print(f'\n##### {name}: {" ".join(cmd)}', flush=True)
    t0 = time.time()
    rc = subprocess.call([sys.executable, '-u'] + cmd)
    print(f'##### {name}: exit {rc}, {(time.time() - t0) / 60:.1f} min', flush=True)
