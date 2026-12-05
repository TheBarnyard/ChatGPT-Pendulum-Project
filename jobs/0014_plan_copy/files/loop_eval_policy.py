"""
Train loop helper (Claude, 2026-12-05): test trained policies on MANY new starts with the strict rig test, so lanes
can be compared better than the 20-episode final check allows (16/20 vs 17/20 is noise).

  python loop_eval_policy.py --runs L002_env_balance,L004_env_balance --episodes 192
  python loop_eval_policy.py --runs L002_env_swingup --episodes 128

Same starts as loop_teacher_search.py's holdout (seeds 60000+), so a copy can be compared with its teacher start by
start. Each run is tested in its own config.json env_cfg. Writes runs/loop_search/eval_<run>.json and prints a table.
"""
import argparse, json, math, os, sys, time
from pathlib import Path
for _v in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
OUT = ROOT / 'runs' / 'loop_search'
STOPF = os.environ.get('TRAINLOOP_STOPFILE')
_pol = {}


def episode(job):
    run, policy, seed, over = job
    import torch
    torch.set_num_threads(1)
    from pendulum_env import CartPendulumEnv, TASKS
    from train import accel_ok, slip_ok
    from common import load_policy
    key = (run, json.dumps(over, sort_keys=True))
    if key not in _pol:
        cfg = json.load(open(ROOT / 'runs' / run / 'config.json'))
        from loop_plan import use_plan
        use_plan(cfg.get('plan_file'))           # loop 0014: the plan the run was trained with
        env = CartPendulumEnv(cfg['task'], **{**cfg['env_cfg'], **over})
        _pol.clear(); _pol[key] = (env, load_policy(ROOT / 'runs' / run / f'{policy}.zip', 'sac'), cfg['task'])
    env, pol, task = _pol[key]
    T = TASKS[task]; swing = 'swingup' in task
    obs, _ = env.reset(seed=seed, options=dict(start='hanging') if swing else None)
    done = False
    while not done:
        act, _ = pol.predict(obs, deterministic=True)
        obs, _, term, trunc, info = env.step(act); done = term or trunc
    ev = dict(max_cmd_a=info.get('max_cmd_a', 0.0))
    if 'slip_mm' in info: ev['max_slip_mm'] = info['slip_mm']
    if swing:
        held = info['best_hold_s'] >= T['seconds'] - T.get('swing_s', 4.0) and info['upright_frac'] >= T.get('pass_up_frac', 0.55)
    else:
        held = info['upright_frac'] >= 0.95
    a_ok = accel_ok(ev, 18.0); s_ok = slip_ok(ev, env.cfg.get('slip_pass_mm'))
    ok = info['end'] == 'time' and held and a_ok and s_ok
    return dict(seed=seed, ok=bool(ok), why='pass' if ok else ('fell' if info['end'] != 'time' or not held else
                                                              'accel' if not a_ok else 'slip'),
                hold=float(info['best_hold_s']), cmd_a=float(ev['max_cmd_a']), slip=float(ev.get('max_slip_mm', 0.0)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--runs', required=True, help='comma list of run folders in runs/')
    ap.add_argument('--policy', default='best')
    ap.add_argument('--episodes', type=int, default=192)
    ap.add_argument('--seed0', type=int, default=60000)
    ap.add_argument('--set', default='', help="env_cfg overrides, e.g. rig_world=hard,rig_drive=weak (loop 0008)")
    ap.add_argument('--tag', default='', help='suffix for the output file names')
    ap.add_argument('--workers', type=int, default=max(1, (os.cpu_count() or 2) - 2))
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    deadline = float(os.environ.get('TRAINLOOP_DEADLINE', time.time() + 86400)) - 180
    import multiprocessing as mp
    runs = [r.strip() for r in a.runs.split(',') if r.strip() and (ROOT / 'runs' / r.strip() / f'{a.policy}.zip').exists()]
    missing = set(x.strip() for x in a.runs.split(',')) - set(runs)
    if missing: print(f'missing (skipped): {sorted(missing)}', flush=True)
    over = {}
    for kv in [x for x in a.set.split(',') if x.strip()]:
        k, val = kv.split('=', 1)
        try: val = float(val)
        except ValueError: pass
        over[k.strip()] = val
    pool = mp.Pool(a.workers) if a.workers > 1 else None
    for run in runs:
        jobs = [(run, a.policy, a.seed0 + i, over) for i in range(a.episodes)]
        t0 = time.time(); res = []
        it = pool.imap(episode, jobs, chunksize=max(1, a.episodes // (4 * a.workers))) if pool else map(episode, jobs)
        for r in it:
            res.append(r)
            if time.time() > deadline or (STOPF and os.path.exists(STOPF)):
                print('deadline / stop: partial result', flush=True); break
        n = len(res); ok = sum(r['ok'] for r in res)
        why = {w: sum(1 for r in res if r['why'] == w) for w in ('fell', 'accel', 'slip')}
        row = dict(run=run, policy=a.policy, set=over, passed=ok, of=n, rate=ok / max(1, n), fails=why,
                   hold_med=float(np.median([r['hold'] for r in res])) if res else 0,
                   cmd_a_p95=float(np.percentile([r['cmd_a'] for r in res], 95)) if res else 0,
                   failed_seeds=[r['seed'] for r in res if not r['ok']], minutes=round((time.time() - t0) / 60, 1))
        json.dump(row, open(OUT / f'eval_{run}{a.tag}.json', 'w'), indent=1)
        print(f"  {run + a.tag:30s} {ok:3d}/{n:<3d} {100 * ok / max(1, n):5.1f}%  fails {why}  hold med {row['hold_med']:4.1f}s  "
              f"cmd acc p95 {row['cmd_a_p95']:4.1f}  ({row['minutes']} min)", flush=True)
    if pool: pool.close()


if __name__ == '__main__':
    main()
