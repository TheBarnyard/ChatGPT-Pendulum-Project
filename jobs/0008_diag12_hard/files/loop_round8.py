"""Train loop job 0008 (Claude, 2026-12-05): L007 copies (12 m/s^2 env clamp) match their teachers, so: (1) what is
left at 12 (teacher with rig parts off) and how the teacher copes with 'hard' rig worlds and the weak 12-03 drive;
(2) the L007 / L007b copies in hard worlds and with the weak drive (does a cart that still slips break them?)."""
import os, subprocess, sys, time

R = 'L007_env_balance,L007_accel_balance,L007b_env_balance,L007b_accel_balance'
S = 'L007_env_swingup,L007_accel_swingup,L007b_env_swingup,L007b_accel_swingup'
STEPS = [
    ('balance diag at 12', ['loop_teacher_search.py', '--task', 'balance', '--mode', 'diag', '--grid', '12', '--holdout', '192', '--workers', '10']),
    ('swing-up diag at 12', ['loop_teacher_search.py', '--task', 'swingup', '--mode', 'diag', '--grid', '12', '--holdout', '128', '--workers', '10']),
    ('balance copies, hard worlds', ['loop_eval_policy.py', '--runs', R, '--episodes', '192', '--set', 'rig_world=hard', '--tag', '_hard', '--workers', '10']),
    ('balance copies, weak drive', ['loop_eval_policy.py', '--runs', R, '--episodes', '192', '--set', 'rig_drive=weak', '--tag', '_weak', '--workers', '10']),
    ('swing-up copies, hard worlds', ['loop_eval_policy.py', '--runs', S, '--episodes', '128', '--set', 'rig_world=hard', '--tag', '_hard', '--workers', '10']),
    ('swing-up copies, weak drive', ['loop_eval_policy.py', '--runs', S, '--episodes', '128', '--set', 'rig_drive=weak', '--tag', '_weak', '--workers', '10']),
]
stopf = os.environ.get('TRAINLOOP_STOPFILE')
for name, cmd in STEPS:
    if stopf and os.path.exists(stopf):
        print('runner asked to stop: skipping the rest', flush=True); break
    print(f'\n##### {name}: {" ".join(cmd)}', flush=True)
    t0 = time.time()
    rc = subprocess.call([sys.executable, '-u'] + cmd)
    print(f'##### {name}: exit {rc}, {(time.time() - t0) / 60:.1f} min', flush=True)
