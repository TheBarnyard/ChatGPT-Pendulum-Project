"""Train loop job 0001 (smoke test): checks the PC's Python setup and runs a ~1 min rig-mode balance training,
so the first results push shows the whole chain works. Written by Claude for the train loop, 2026-12-05."""
import json, os, platform, subprocess, sys, time

print(f'python {platform.python_version()} on {platform.system()} {platform.release()}, {os.cpu_count()} cores', flush=True)
for mod in ('numpy', 'torch', 'mujoco', 'gymnasium', 'stable_baselines3', 'scipy'):
    try:
        m = __import__(mod); print(f'{mod} {m.__version__}', flush=True)
    except Exception as e:
        print(f'{mod} MISSING: {e!r}', flush=True)
try:
    import torch
    print('cuda', torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else '', flush=True)
    dev = 'cuda' if torch.cuda.is_available() else 'cpu'
except Exception:
    dev = 'cpu'

layout = ['--device', 'cuda', '--envs', '64', '--gradient-steps', '8', '--batch-size', '4096'] if dev == 'cuda' else \
         ['--device', 'cpu', '--envs', '8', '--gradient-steps', '4', '--batch-size', '256']
steps = sys.argv[1] if len(sys.argv) > 1 else '30000'
cmd = [sys.executable, 'train.py', '--name', 'loop_smoke', '--task', 'triple_balance', '--plan-obs',
       '--rig', '--rig-drive', 'healthy', '--max-speed', '1.0', '--rail-limit', '0.36', '--upright-spread', '0.03',
       '--rig-envelope', '--steps', steps, '--eval-every', '10000', '--no-video', '--print-every', '15'] + layout
deadline = float(os.environ.get('TRAINLOOP_DEADLINE', time.time() + 900))
print('$', ' '.join(cmd[1:]), flush=True)
t0 = time.time()
try:
    rc = subprocess.run(cmd, timeout=max(60, deadline - time.time() - 90)).returncode
except subprocess.TimeoutExpired:
    rc = 'timeout'
st = {}
try:
    st = json.load(open(os.path.join('runs', 'loop_smoke', 'status.json')))
except Exception:
    pass
print(f"SMOKE RESULT: train.py exit {rc}, {time.time() - t0:.0f} s, steps {st.get('steps')}, "
      f"{st.get('steps_per_s')} st/s, phase {st.get('phase')}, evals {len(st.get('evals', []))}", flush=True)
sys.exit(0 if rc == 0 else 1)
