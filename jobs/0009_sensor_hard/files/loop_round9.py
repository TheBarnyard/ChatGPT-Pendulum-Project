"""Train loop job 0009 (Claude, 2026-12-05): split the 'sensor' loss (calibration vs radio loss), estimator variants, and
what kills the hard rig worlds, all at the 12 m/s^2 clamp (teacher of the L007 copies)."""
import os, subprocess, sys, time
STEPS = [
    ('balance grid 9', ['loop_teacher_search.py', '--task', 'balance', '--mode', 'diag', '--grid', '9', '--holdout', '192', '--workers', '10']),
    ('swing-up grid 9', ['loop_teacher_search.py', '--task', 'swingup', '--mode', 'diag', '--grid', '9', '--holdout', '128', '--workers', '10']),
]
stopf = os.environ.get('TRAINLOOP_STOPFILE')
for name, cmd in STEPS:
    if stopf and os.path.exists(stopf):
        print('runner asked to stop: skipping the rest', flush=True); break
    print(f'\n##### {name}: {" ".join(cmd)}', flush=True)
    t0 = time.time()
    rc = subprocess.call([sys.executable, '-u'] + cmd)
    print(f'##### {name}: exit {rc}, {(time.time() - t0) / 60:.1f} min', flush=True)
