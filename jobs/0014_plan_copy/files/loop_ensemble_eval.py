"""
Train loop helper (Claude, 2026-12-05, round 12): test an ENSEMBLE of copy policies (the mean of their actions)
on the same new starts as loop_eval_policy.py (seeds 60000+, strict rig test).

  python loop_ensemble_eval.py --name ens_env_balance --runs L007_env_balance,L007b_env_balance,L012_env_balance
  python loop_ensemble_eval.py --name ens_env_swingup --runs L007_env_swingup,L012_env_swingup --episodes 128

Why: the copies fail on DIFFERENT starts (round 11: of 26 swing-up starts any of 6 copies failed, only 3 failed in
all 6), so averaging small networks may remove the copy-specific misses. All members must share the action mode;
the env is the FIRST member's config.json env_cfg (+ --set overrides). On the Pi an ensemble is just K small MLPs
per 10 ms frame (each 2x256: well under 1 ms in numpy).
Balance episodes also record the start deviation (largest absolute arm angle), so the pass rate can be read
against how far from upright the start was. Writes runs/loop_search/ens_<name><tag>.json.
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
_cache = {}


def _setup(runs, policy, over):
    key = (tuple(runs), policy, json.dumps(over, sort_keys=True))
    if key not in _cache:
        from pendulum_env import CartPendulumEnv
        from common import load_policy
        cfgs = [json.load(open(ROOT / 'runs' / r / 'config.json')) for r in runs]
        modes = {c['env_cfg'].get('action_mode') for c in cfgs}
        tasks = {c['task'] for c in cfgs}
        if len(modes) != 1 or len(tasks) != 1:
            raise SystemExit(f'ensemble members differ: action modes {modes}, tasks {tasks}')
        plans = {c.get('plan_file') for c in cfgs}
        if len(plans) != 1:
            raise SystemExit(f'ensemble members use different plans: {plans}')
        from loop_plan import use_plan
        use_plan(plans.pop())
        env = CartPendulumEnv(cfgs[0]['task'], **{**cfgs[0]['env_cfg'], **over})
        pols = [load_policy(ROOT / 'runs' / r / f'{policy}.zip', 'sac') for r in runs]
        _cache.clear(); _cache[key] = (env, pols, cfgs[0]['task'])
    return _cache[key]


def episode(job):
    runs, policy, seed, over, how = job
    import torch
    torch.set_num_threads(1)
    from pendulum_env import TASKS, wrap
    from train import accel_ok, slip_ok
    env, pols, task = _setup(runs, policy, over)
    T = TASKS[task]; swing = 'swingup' in task
    obs, _ = env.reset(seed=seed, options=dict(start='hanging') if swing else None)
    start_dev = 0.0 if swing else float(np.abs(wrap(env.angles()[0])).max())
    done = False
    spread = []
    while not done:
        acts = np.array([p.predict(obs, deterministic=True)[0] for p in pols], float)
        act = np.median(acts, axis=0) if how == 'median' else acts.mean(axis=0)
        if len(pols) > 1:
            spread.append(float(np.abs(acts - act).max()))
        obs, _, term, trunc, info = env.step(act.astype(np.float32)); done = term or trunc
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
                hold=float(info['best_hold_s']), cmd_a=float(ev['max_cmd_a']), slip=float(ev.get('max_slip_mm', 0.0)),
                start_dev=start_dev, disagree_p95=float(np.percentile(spread, 95)) if spread else 0.0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--name', required=True, help='output name (runs/loop_search/ens_<name><tag>.json)')
    ap.add_argument('--runs', required=True, help='comma list of run folders in runs/ (same task and action mode)')
    ap.add_argument('--policy', default='best')
    ap.add_argument('--how', default='mean', choices=['mean', 'median'])
    ap.add_argument('--episodes', type=int, default=192)
    ap.add_argument('--seed0', type=int, default=60000)
    ap.add_argument('--set', default='', help='env_cfg overrides, e.g. rig_drive=weak')
    ap.add_argument('--tag', default='')
    ap.add_argument('--workers', type=int, default=max(1, (os.cpu_count() or 2) - 2))
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    deadline = float(os.environ.get('TRAINLOOP_DEADLINE', time.time() + 86400)) - 180
    runs = [r.strip() for r in a.runs.split(',') if r.strip() and (ROOT / 'runs' / r.strip() / f'{a.policy}.zip').exists()]
    missing = [x.strip() for x in a.runs.split(',') if x.strip() and x.strip() not in runs]
    if missing: print(f'missing (skipped): {missing}', flush=True)
    if not runs:
        print('no members found', flush=True); return
    over = {}
    for kv in [x for x in a.set.split(',') if x.strip()]:
        k, val = kv.split('=', 1)
        try: val = float(val)
        except ValueError: pass
        over[k.strip()] = val
    import multiprocessing as mp
    pool = mp.Pool(a.workers) if a.workers > 1 else None
    jobs = [(runs, a.policy, a.seed0 + i, over, a.how) for i in range(a.episodes)]
    t0 = time.time(); res = []
    it = pool.imap(episode, jobs, chunksize=max(1, a.episodes // (4 * a.workers))) if pool else map(episode, jobs)
    for r in it:
        res.append(r)
        if time.time() > deadline or (STOPF and os.path.exists(STOPF)):
            print('deadline / stop: partial result', flush=True); break
    if pool: pool.close()
    n = len(res); ok = sum(r['ok'] for r in res)
    why = {w: sum(1 for r in res if r['why'] == w) for w in ('fell', 'accel', 'slip')}
    bins = []
    if res and res[0]['start_dev'] > 0:
        edges = [0.0, 0.02, 0.03, 0.04, 0.05, 0.07, 1.0]
        for lo, hi in zip(edges[:-1], edges[1:]):
            rr = [r for r in res if lo <= r['start_dev'] < hi]
            if rr:
                bins.append(dict(lo_deg=round(math.degrees(lo), 1), hi_deg=round(math.degrees(hi), 1), n=len(rr),
                                 passed=sum(r['ok'] for r in rr)))
    row = dict(name=a.name, members=runs, how=a.how, set=over, passed=ok, of=n, rate=ok / max(1, n), fails=why,
               hold_med=float(np.median([r['hold'] for r in res])) if res else 0,
               cmd_a_p95=float(np.percentile([r['cmd_a'] for r in res], 95)) if res else 0,
               disagree_p95=float(np.median([r['disagree_p95'] for r in res])) if res else 0,
               start_dev_bins=bins, failed_seeds=[r['seed'] for r in res if not r['ok']],
               minutes=round((time.time() - t0) / 60, 1))
    json.dump(row, open(OUT / f'ens_{a.name}{a.tag}.json', 'w'), indent=1)
    b = '  '.join(f"{x['lo_deg']}-{x['hi_deg']} deg {x['passed']}/{x['n']}" for x in bins)
    print(f"  {a.name + a.tag:28s} K={len(runs)} {ok:3d}/{n:<3d} {100 * ok / max(1, n):5.1f}%  fails {why}  "
          f"cmd acc p95 {row['cmd_a_p95']:4.1f}  ({row['minutes']} min){'  start dev: ' + b if b else ''}", flush=True)


if __name__ == '__main__':
    main()
