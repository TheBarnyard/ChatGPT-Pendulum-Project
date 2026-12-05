"""
Train loop job 0003/0004/0005 (Claude, 2026-12-05; 0004 adds --mode diag, rig_off and clip variants; 0005 adds
slip-aware teachers: jerk limit, speed-dependent clamp vfac, and the swing-up TV-LQR angle/rate weights, --grid 5): search the TEACHERS that the copy lanes copy, in the rig simulator.

The copy lanes (lanes4.py --imitate) copy their teacher almost perfectly (baseline job 0002: balance 16/20 and swing-up
19/20 final checks, failing on the same starts as the teacher), so a better copy needs a better teacher. This script
runs each teacher variant on many seeded starts in rig mode (strict test: held, commanded accel <= 18 m/s^2, slip
<= 10 mm), ranks them on a SEARCH set of starts, then re-tests the best few on a separate HOLDOUT set so the winner
is not just lucky on the search starts.

  python loop_teacher_search.py --task balance --starts 96 --holdout 192 --top 6
  python loop_teacher_search.py --task swingup --starts 64 --holdout 128 --top 5

Balance teacher = imitate_rig.py's LQR with the averaged cart position (env --x-lp-obs tau, --rig-obs-s s).
Swing-up teacher = the 5.0 s plan + time-varying LQR (plan_cart_m, plan_accel_cost), then the balance LQR.
Writes runs/loop_search/<task>_search.json and prints a ranking. Stops early (keeps what it has) near the
runner's deadline (TRAINLOOP_DEADLINE).
"""
import argparse, itertools, json, math, os, sys, time
from pathlib import Path
for _v in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(_v, '1')                      # one thread per worker process
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
OUT = ROOT / 'runs' / 'loop_search'
STOPF = os.environ.get('TRAINLOOP_STOPFILE')
RIG = ['--rig', '--rig-drive', 'healthy', '--max-speed', '1.0', '--rail-limit', '0.36', '--upright-spread', '0.03',
       '--rig-envelope']
BASE = dict(tau=4.0, obs_s=5.0, accel_cost=2.0, lp_m=0.05, angle_deg=5.0, rate_deg_s=120.0, cart_m=0.25,
            cart_speed=0.3, plan_cart_m=0.10, plan_accel_cost=None, rig_off='', clip=17.5, jerk=0.0, vfac=0.0,
            plan_angle_deg=5.0, plan_rate_deg_s=120.0, env_a=17.5, world='normal', drive='healthy',
            est='model', kf_q=3.0e4, calib0=False, ploss0=False)
# best of job 0003 (holdout): balance tau=3 accel_cost=1.5 (83.3 % vs 77.6 %), swing-up plan_cart_m=0.07 (75.0 vs 71.9)
BEST = dict(BASE, tau=3.0, accel_cost=1.5, plan_cart_m=0.07)


def grid5(task):
    """Round 5 (after the 0004 diagnosis: slip is the main cause of balance failures, model spread of swing-up ones):
    variants around BEST with a jerk limit on the command, a speed-dependent clamp (vfac x 17.5 x (1 - (v/1.5)^2)),
    lower flat clamps, and (swing-up) the time-varying LQR's angle / rate weights."""
    out = [dict(BEST), dict(BASE)]
    for j in (300.0, 600.0, 1000.0, 1500.0):
        out.append(dict(BEST, jerk=j))
    for f in (0.8, 0.9, 1.0, 1.1):
        out.append(dict(BEST, vfac=f))
    for c in (13.0, 15.0, 16.5):
        out.append(dict(BEST, clip=c))
    for j, f in itertools.product((600.0, 1000.0), (0.9, 1.0)):
        out.append(dict(BEST, jerk=j, vfac=f))
    if task == 'swingup':
        for ad in (2.5, 3.5, 8.0):
            out.append(dict(BEST, plan_angle_deg=ad))
        for rd in (60.0, 240.0):
            out.append(dict(BEST, plan_rate_deg_s=rd))
        out.append(dict(BEST, plan_cart_m=0.05))
        out.append(dict(BEST, plan_angle_deg=3.5, jerk=1000.0))
    return out


def grid6(task):
    """Round 6 (0005: a lower flat clamp beats everything: 13 m/s^2 -> balance 87.5 % vs 83.2 %, swing-up 88.2 % vs
    73.5 %, slip p95 1.4 mm vs 99 mm; 13 was the lowest tried): lower clamps, and retuning at clamp 12."""
    C = dict(BEST, clip=12.0)
    out = [dict(BEST, clip=13.0), dict(BEST)]
    for c in (8.0, 9.0, 10.0, 11.0, 12.0):
        out.append(dict(BEST, clip=c))
    for ac in (1.0, 2.0, 3.0):
        out.append(dict(C, accel_cost=ac))
    for t in (2.0, 4.0):
        out.append(dict(C, tau=t))
    for lp in (0.03, 0.08):
        out.append(dict(C, lp_m=lp))
    for f in (0.6, 0.7):
        out.append(dict(C, vfac=f))
    out.append(dict(C, obs_s=3.0))
    out.append(dict(C, jerk=1000.0))
    if task == 'swingup':
        for pc in (0.05, 0.10):
            out.append(dict(C, plan_cart_m=pc))
        for pa in (0.7, 1.5):
            out.append(dict(C, plan_accel_cost=pa))
        out.append(dict(C, plan_angle_deg=3.5))
    return out


BEST12 = dict(BEST, tau=2.0, clip=12.0, env_a=12.0)     # round 7 copies (L007): --x-lp-obs 2, 12 m/s^2 clamp in the env


def diag12_grid(task):
    """Round 8: what is left at the 12 m/s^2 clamp (rig parts off one at a time), and how the teacher copes with
    harder rigs: 'hard' rig worlds and the weak (slipping, 12-03) drive."""
    out = []
    for off in ['', 'sensor', 'slip', 'latency', 'spread', 'stall', 'sensor,slip,latency,spread,stall,timer']:
        out.append(dict(BEST12, rig_off=off))
    out += [dict(BEST12, world='hard'), dict(BEST12, drive='weak'), dict(BEST12, drive='weak', clip=8.0, env_a=8.0),
            dict(BEST12, drive='weak', clip=10.0, env_a=10.0), dict(BEST12, world='hard', clip=10.0, env_a=10.0)]
    return out


def grid9(task):
    """Round 9 (0008 at 12 m/s^2: 'sensor' off is now the biggest gain, balance 86.5 -> 95.3 %, swing-up 88.3 -> 99.2 %;
    hard rig worlds collapse to 20 % / 10 % for teacher and copy alike): split 'sensor' into calibration error and
    radio loss, try the other estimator (kf) and observer levels, and find what kills the hard worlds."""
    out = [dict(BEST12), dict(BEST12, calib0=True), dict(BEST12, ploss0=True), dict(BEST12, calib0=True, ploss0=True)]
    for q in (1e4, 3e4, 1e5, 3e5):
        out.append(dict(BEST12, est='kf', kf_q=q))
    for s_ in (8.0, 12.0, 20.0):
        out.append(dict(BEST12, obs_s=s_))
    H = dict(BEST12, world='hard')
    out.append(dict(H))
    for off in ['sensor', 'slip', 'latency', 'spread', 'stall']:
        out.append(dict(H, rig_off=off))
    out.append(dict(H, calib0=True))
    return out


def grid11(task):
    """Round 11 (fallback in case the real cart still slips, PUC open question 32): the 12 m/s^2 teacher scores
    57-65 % with the weak 12-03 drive. Search the teacher in that drive: clamps, command weight, averaging, observer."""
    W = dict(BEST12, drive='weak')
    out = [dict(W)]
    for c in (6.0, 7.0, 9.0):
        out.append(dict(W, clip=c, env_a=c))
    for ac in (1.0, 2.5, 4.0):
        out.append(dict(W, accel_cost=ac))
    for t in (1.0, 4.0):
        out.append(dict(W, tau=t))
    for lp in (0.02, 0.10):
        out.append(dict(W, lp_m=lp))
    out.append(dict(W, obs_s=8.0))
    out.append(dict(W, vfac=0.6))
    out.append(dict(W, cart_m=0.15))
    out.append(dict(W, jerk=600.0))
    if task == 'swingup':
        for pc in (0.05, 0.15):
            out.append(dict(W, plan_cart_m=pc))
        out.append(dict(W, plan_accel_cost=2.0))
    return out


def diag_grid(task):
    """Which rig part costs the failures: the teacher with one part switched off at a time, all off, and a looser clamp."""
    out = []
    for b in (BASE, BEST):
        for off in ['', 'sensor', 'slip', 'latency', 'spread', 'stall', 'timer', 'sensor,slip,latency,spread,stall,timer']:
            out.append(dict(b, rig_off=off))
        out.append(dict(b, clip=25.0))
        out.append(dict(b, clip=25.0, rig_off='slip'))
    return out


def grid13(task):
    """Round 13: rail margin. 0012 failure analysis (12 m/s^2 teacher, 192/128 new starts): balance 22 of 26 misses fall
    in the first 0.65 s (outside the clamped LQR's reach), 4 run into the 0.36 m rail; swing-up 6 of 14 misses catch
    and then run into the rail, 8 miss the catch. The plan uses the full 0.26 m of track. So: re-planned swing-ups with
    less track (loop_plans/, model/make_plan_rig.py --guess) and tighter cart weights after the catch."""
    out = [dict(BEST12)]
    if task == 'swingup':
        for pl in PLANS13:
            out.append(dict(BEST12, plan=pl))
            out.append(dict(BEST12, plan=pl, cart_m=0.15))
            out.append(dict(BEST12, plan=pl, plan_cart_m=0.05))
    for cm in (0.15, 0.35):
        out.append(dict(BEST12, cart_m=cm))
    for lp in (0.03, 0.08):
        out.append(dict(BEST12, lp_m=lp))
    out.append(dict(BEST12, cart_speed=0.15))
    out.append(dict(BEST12, accel_cost=1.2))
    return out


PLANS13 = [p.stem for p in sorted((ROOT / 'loop_plans').glob('*.json'))] if (ROOT / 'loop_plans').exists() else []


def grid(task, size):
    """Variants around the current teacher (BASE): one-at-a-time sweeps plus a few combinations."""
    if task == 'balance':
        sweeps = dict(accel_cost=[1.0, 1.5, 3.0, 4.0], lp_m=[0.02, 0.03, 0.08, 0.15], tau=[2.0, 3.0, 6.0, 8.0],
                      obs_s=[2.0, 3.0, 8.0, 12.0], angle_deg=[2.5, 3.5, 7.0], rate_deg_s=[60.0, 90.0, 180.0],
                      cart_m=[0.12, 0.18, 0.35], cart_speed=[0.15, 0.5])
        combos = [dict(accel_cost=a, lp_m=l, tau=t) for a, l, t in itertools.product([1.5, 2.0, 3.0], [0.03, 0.05], [3.0, 6.0])]
    else:
        sweeps = dict(plan_cart_m=[0.05, 0.07, 0.14, 0.2], plan_accel_cost=[0.5, 0.7, 1.5, 2.0],
                      obs_s=[3.0, 8.0], accel_cost=[1.5, 3.0], lp_m=[0.03, 0.08])
        combos = [dict(plan_cart_m=c, plan_accel_cost=p) for c, p in itertools.product([0.07, 0.10, 0.14], [0.7, 1.5])]
    out = [dict(BASE)]
    for k, vals in sweeps.items():
        for v in vals:
            out.append(dict(BASE, **{k: v}))
    for c in combos:
        out.append(dict(BASE, **c))
    seen, uniq = set(), []
    for v in out:
        key = json.dumps(v, sort_keys=True)
        if key not in seen:
            seen.add(key); uniq.append(v)
    return uniq[:size] if size else uniq


def label(v):
    d = {k: x for k, x in v.items() if BASE.get(k) != x}
    return 'BASE' if not d else ' '.join(f'{k}={x:g}' if isinstance(x, (int, float)) else f'{k}={x}' for k, x in d.items())


_cache = {}


def build(task, v):
    key = (task, json.dumps(v, sort_keys=True))
    if key in _cache:
        return _cache[key]
    from train import build_parser, env_cfg_from_args
    from pendulum_env import CartPendulumEnv, TASKS
    from plan_expert import PlanExpert
    from imitate_rig import lqr_with_xlp
    tname = 'triple_balance' if task == 'balance' else 'triple_swingup'
    import plan_expert as _pe                  # loop 0013: another swing-up plan from loop_plans/<name>.json
    if not hasattr(_pe, '_orig_load_plan'):
        _pe._orig_load_plan = _pe.load_plan
    if v.get('plan'):
        _path = ROOT / 'loop_plans' / f"{v['plan']}.json"

        def _lp(model_dir='model', kind='triple', _p=_path):
            doc = json.load(open(_p))
            return np.array(doc['z'], float), np.array(doc['a'], float), float(doc['dt']), doc
        _pe.load_plan = _lp
    else:
        _pe.load_plan = _pe._orig_load_plan
    rig = RIG if v.get('clip', 17.5) <= 17.5 else [x for x in RIG if x != '--rig-envelope']
    rig = [v.get('drive', 'healthy') if x == 'healthy' else x for x in rig]
    if v.get('world', 'normal') != 'normal':
        rig = rig + ['--rig-world', v['world']]
    if v.get('env_a', 17.5) != 17.5:
        rig = rig + ['--env-a', str(v['env_a'])]
    if v.get('est', 'model') != 'model':
        rig = rig + ['--rig-est', v['est']]
    args = ['--task', tname] + rig + ['--rig-obs-s', str(v['obs_s']), '--x-lp-obs', str(v['tau'])]
    if v.get('rig_off'):
        args += ['--rig-off', v['rig_off']]
    args += ['--plan-obs'] if task == 'balance' else ['--reward', 'track']
    a = build_parser().parse_args(args)
    cfg = env_cfg_from_args(a)
    if v.get('est') == 'kf':
        cfg['rig_kf_q'] = float(v.get('kf_q', 3.0e4))
    env = CartPendulumEnv(tname, **cfg)
    if task == 'swingup':
        ex = PlanExpert(env, cart_m=v['plan_cart_m'], accel_cost=v['plan_accel_cost'],
                        angle_deg=v.get('plan_angle_deg', 5.0), rate_deg_s=v.get('plan_rate_deg_s', 120.0))
    else:
        ex = PlanExpert(env, accel_cost=v['accel_cost'])
    K = lqr_with_xlp(ex, v['tau'], v['lp_m'], v['accel_cost'], angle_deg=v['angle_deg'], rate_deg_s=v['rate_deg_s'],
                     cart_m=v['cart_m'], cart_speed=v['cart_speed'])
    _cache.clear(); _cache[key] = (env, ex, K, TASKS[tname], cfg)
    return _cache[key]


def episode(job):
    task, v, seed = job
    from pendulum_env import wrap
    from train import accel_ok, slip_ok
    env, ex, K, T, cfg = build(task, v)
    swing = task == 'swingup'
    N = ex.N; amax = env.cfg['max_accel']; ms = env.cfg['max_speed']
    clip_a = v.get('clip', 17.5)
    if env.accel_mode: clip_a = min(clip_a, amax)
    env.reset(seed=seed, options=dict(start='hanging') if swing else None)
    if v.get('calib0'): env.rw['calib'] = np.zeros_like(env.rw['calib'])
    if v.get('ploss0'): env.rw['p_loss'] = 0.0; env.rw['block'] = 0.0
    start_dev = float(np.abs(wrap(env.angles()[0])).max()) if not swing else 0.0
    calib = float(np.abs(env.rw['calib']).max()) if getattr(env, 'rw', None) is not None and 'calib' in env.rw else 0.0
    done = False; a_prev = 0.0; dt = env.cfg['ctrl_dt']
    jerk, vfac = v.get('jerk', 0.0), v.get('vfac', 0.0)
    while not done:
        z = ex.state(); k = ex.plan_index() if swing else N
        if swing and k < N:
            acc = float(ex.a[k] - ex.K[k] @ (z - ex.Z[k]))
        else:
            z[0:6:2] = wrap(z[0:6:2])
            acc = float(-K @ np.r_[z, env.x_lp if v['tau'] else 0.0])
        lim = clip_a
        if vfac:                                        # drive force falls with speed: F0 (1 - (v/V0)^2), V0 ~1.5 m/s
            lim = min(lim, vfac * 17.5 * max(0.3, 1.0 - (z[7] / 1.5) ** 2))
        acc = float(np.clip(acc, -lim, lim))
        if jerk:                                        # no instant reversals of the commanded acceleration
            acc = float(np.clip(acc, a_prev - jerk * dt, a_prev + jerk * dt))
        a_prev = acc
        act = np.clip(acc / amax, -1, 1) if env.accel_mode else np.clip((z[7] + acc * env.cfg['ctrl_dt']) / ms, -1, 1)
        _, _, term, trunc, info = env.step(np.array([float(act)])); done = term or trunc
    ev = dict(max_cmd_a=info.get('max_cmd_a', 0.0))
    if 'slip_mm' in info: ev['max_slip_mm'] = info['slip_mm']
    if swing:
        held = info['best_hold_s'] >= T['seconds'] - T.get('swing_s', 4.0) and info['upright_frac'] >= T.get('pass_up_frac', 0.55)
    else:
        held = info['upright_frac'] >= 0.95
    a_ok = accel_ok(ev, 18.0 if clip_a <= 17.5 else 1e9); s_ok = slip_ok(ev, env.cfg.get('slip_pass_mm'))
    ok = info['end'] == 'time' and held and a_ok and s_ok
    why = 'pass' if ok else ('fell' if info['end'] != 'time' or not held else 'accel' if not a_ok else 'slip')
    return dict(seed=seed, ok=bool(ok), why=why, hold=float(info['best_hold_s']), up=float(info['upright_frac']),
                cmd_a=float(ev['max_cmd_a']), slip=float(ev.get('max_slip_mm', 0.0)), end=info['end'],
                start_dev=start_dev, calib=calib)


def run_set(pool, task, variants, seeds, deadline, tag):
    jobs = [(task, v, s) for v in variants for s in seeds]
    res = {i: [] for i in range(len(variants))}
    t0 = time.time(); n = 0
    chunk = max(1, len(seeds) // 4)
    it = pool.imap(episode, jobs, chunksize=chunk) if pool else map(episode, jobs)
    for j, r in zip(jobs, it):
        res[variants.index(j[1])].append(r); n += 1
        if n % max(1, len(jobs) // 20) == 0:
            print(f'  {tag}: {n}/{len(jobs)} episodes ({(time.time() - t0) / 60:.1f} min)', flush=True)
        if time.time() > deadline or (STOPF and os.path.exists(STOPF)):
            print(f'  {tag}: deadline near, stopping with {n}/{len(jobs)} episodes', flush=True)
            if pool: pool.terminate()
            break
    rows = []
    for i, v in enumerate(variants):
        rr = res[i]
        if not rr: continue
        why = {w: sum(1 for r in rr if r['why'] == w) for w in ('fell', 'accel', 'slip')}
        rows.append(dict(variant=v, label=label(v), passed=sum(r['ok'] for r in rr), of=len(rr),
                         rate=sum(r['ok'] for r in rr) / len(rr), fails=why,
                         hold_med=float(np.median([r['hold'] for r in rr])),
                         cmd_a_p95=float(np.percentile([r['cmd_a'] for r in rr], 95)),
                         slip_p95=float(np.percentile([r['slip'] for r in rr], 95)),
                         failed_seeds=[r['seed'] for r in rr if not r['ok']],
                         start_dev_fail=float(np.mean([r['start_dev'] for r in rr if not r['ok']] or [0])),
                         start_dev_pass=float(np.mean([r['start_dev'] for r in rr if r['ok']] or [0])),
                         calib_fail=float(np.mean([r['calib'] for r in rr if not r['ok']] or [0])),
                         calib_pass=float(np.mean([r['calib'] for r in rr if r['ok']] or [0]))))
    rows.sort(key=lambda r: (-r['rate'], -r['hold_med']))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--task', choices=['balance', 'swingup', 'both'], default='balance')
    ap.add_argument('--starts', type=int, default=96, help='search starts per variant (seeds 40000+)')
    ap.add_argument('--holdout', type=int, default=192, help='holdout starts for the top variants (seeds 60000+)')
    ap.add_argument('--top', type=int, default=6, help='variants re-tested on the holdout (BASE always included)')
    ap.add_argument('--size', type=int, default=0, help='only the first N variants (tests)')
    ap.add_argument('--workers', type=int, default=max(1, (os.cpu_count() or 2) - 2))
    ap.add_argument('--grid', type=int, default=3, help='3: the 0003 grid around BASE; 5: slip-aware grid around BEST; 11 weak drive; 13 rail margin (loop_plans/)')
    ap.add_argument('--mode', choices=['search', 'diag'], default='search',
                    help='diag: one run over the rig-off / clamp variants on the holdout starts (no ranking step)')
    a = ap.parse_args()
    if a.task == 'both':
        for t, st, ho, top in (('balance', a.starts, a.holdout, a.top), ('swingup', a.starts * 2 // 3, a.holdout * 2 // 3, a.top - 1)):
            a2 = argparse.Namespace(**{**vars(a), 'task': t, 'starts': st, 'holdout': ho, 'top': top})
            search_one(a2)
        return
    search_one(a)


def search_one(a):
    deadline = float(os.environ.get('TRAINLOOP_DEADLINE', time.time() + 86400)) - 240
    OUT.mkdir(parents=True, exist_ok=True)
    if a.mode == 'diag':
        import multiprocessing as mp
        variants = grid9(a.task) if a.grid == 9 else diag12_grid(a.task) if a.grid == 12 else diag_grid(a.task)
        print(f'{a.task} DIAG: {len(variants)} variants x {a.holdout} holdout starts, {a.workers} workers', flush=True)
        pool = mp.Pool(a.workers) if a.workers > 1 else None
        t0 = time.time()
        rows = run_set(pool, a.task, variants, list(range(60000, 60000 + a.holdout)), deadline, 'diag')
        if pool: pool.close()
        for r in rows:
            print(f"  {r['passed']:3d}/{r['of']:<3d} {100 * r['rate']:5.1f}%  fails {r['fails']}  start dev fail/pass "
                  f"{r['start_dev_fail']:.3f}/{r['start_dev_pass']:.3f} rad  calib fail/pass {math.degrees(r['calib_fail']):.2f}/"
                  f"{math.degrees(r['calib_pass']):.2f} deg  cmd acc p95 {r['cmd_a_p95']:4.1f}  {r['label']}", flush=True)
        json.dump(dict(task=a.task, mode='diag', base=BASE, best=BEST, holdout=a.holdout, rows=rows,
                       elapsed_min=round((time.time() - t0) / 60, 1)), open(OUT / f'{a.task}_diag{a.grid if a.grid in (9, 12) else ""}.json', 'w'), indent=1)
        return
    variants = grid13(a.task) if a.grid == 13 else grid11(a.task) if a.grid == 11 else grid6(a.task) if a.grid == 6 else grid5(a.task) if a.grid == 5 else grid(a.task, a.size)
    if a.size: variants = variants[:a.size]
    print(f'{a.task} teacher search: {len(variants)} variants x {a.starts} starts, then top {a.top} x {a.holdout} '
          f'holdout starts, {a.workers} workers', flush=True)
    import multiprocessing as mp
    pool = mp.Pool(a.workers) if a.workers > 1 else None
    t0 = time.time()
    search = run_set(pool, a.task, variants, list(range(40000, 40000 + a.starts)), deadline, 'search')
    result = dict(task=a.task, base=BASE, starts=a.starts, search=search, holdout=[], elapsed_min=None)
    print(f'\nSEARCH ({a.starts} starts):', flush=True)
    for r in search[:15]:
        print(f"  {r['passed']:3d}/{r['of']:<3d} {100 * r['rate']:5.1f}%  hold med {r['hold_med']:4.1f}s  cmd acc p95 "
              f"{r['cmd_a_p95']:4.1f}  slip p95 {r['slip_p95']:4.1f}mm  fails {r['fails']}  {r['label']}", flush=True)
    json.dump(result, open(OUT / f'{a.task}_search{a.grid}.json', 'w'), indent=1)
    if time.time() < deadline and a.holdout > 0:
        top = [r['variant'] for r in search[:a.top]]
        ref = dict(BEST12) if a.grid == 13 else dict(BEST12, drive='weak') if a.grid == 11 else dict(BEST, clip=13.0) if a.grid == 6 else BEST if a.grid == 5 else BASE
        if ref not in top: top.append(dict(ref))
        if pool is None or getattr(pool, '_state', 'RUN') != 'RUN':
            pool = mp.Pool(a.workers) if a.workers > 1 else None
        hold = run_set(pool, a.task, top, list(range(60000, 60000 + a.holdout)), deadline, 'holdout')
        result['holdout'] = hold
        print(f'\nHOLDOUT ({a.holdout} new starts):', flush=True)
        for r in hold:
            print(f"  {r['passed']:3d}/{r['of']:<3d} {100 * r['rate']:5.1f}%  hold med {r['hold_med']:4.1f}s  cmd acc p95 "
                  f"{r['cmd_a_p95']:4.1f}  slip p95 {r['slip_p95']:4.1f}mm  fails {r['fails']}  {r['label']}", flush=True)
    result['elapsed_min'] = round((time.time() - t0) / 60, 1)
    json.dump(result, open(OUT / f'{a.task}_search{a.grid}.json', 'w'), indent=1)
    if pool: pool.close()
    print(f'\nwrote runs/loop_search/{a.task}_search{a.grid}.json ({result["elapsed_min"]} min)', flush=True)


if __name__ == '__main__':
    main()
