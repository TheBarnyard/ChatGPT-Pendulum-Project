"""Train loop job 0010 (Claude, 2026-12-05): videos of the best L007 policies for Barney."""
import os, subprocess, sys, time
STEPS = [
    ['loop_render.py', '--run', 'L007_env_swingup', '--episodes', '3'],
    ['loop_render.py', '--run', 'L007b_accel_swingup', '--episodes', '3'],
    ['loop_render.py', '--run', 'L007_env_balance', '--episodes', '3'],
]
for cmd in STEPS:
    t0 = time.time(); rc = subprocess.call([sys.executable, '-u'] + cmd)
    print(f'##### {" ".join(cmd)}: exit {rc}, {(time.time() - t0) / 60:.1f} min', flush=True)
