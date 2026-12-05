"""
LOOP COPY (Claude train loop, 2026-12-05) of imitate_rig.py with slip-aware teacher options: --teacher-jerk (m/s^3),
--teacher-vfac (clamp vfac x 17.5 x (1 - (v/1.5)^2)), --teacher-clip (flat clamp, 0005: 13 beats 17.5), --plan-angle-deg / --plan-rate-deg-s (swing-up TV-LQR weights), --episode-seed-offset (0012), --plan-file (0014).
The original imitate_rig.py is unchanged.

Copy the rig controllers into neural policies by imitation (rig lanes, 2026-12-04), in the environment the given
train.py options describe (rig mode, the lane's action mode). Balance about 10 minutes, swing-up 20-60 on a CPU.

  python imitate_rig.py --task triple_balance --name imit_bal --plan-obs --x-lp-obs 4 --rig-obs-s 5 --rig \
      --rig-drive healthy --max-speed 1.0 --rail-limit 0.36 --upright-spread 0.03 --rig-envelope --action-mode accel --max-accel 17.5
  python imitate_rig.py --task triple_swingup --reward track --name imit_swing  (same rig options)
  python watch.py --run imit_swing --policy best

Teachers (they read what the Pi knows in rig mode: RigObserver angles and rates, step count, sent speed):
  balance   the balance LQR (command weight --lqr-accel-cost, default 2 m/s^2) with one extra input, the cart position
            averaged over --x-lp-obs seconds (integral-like action against calibration offsets), clipped to 17.5 m/s^2;
  swing-up  plan_expert.py: the 5.0 s plan + time-varying LQR (rig command weight 1.0, cart weight --plan-cart-m 0.10 m
            instead of 0.25: with 0.25 the cart drifted 0.1-0.25 m off the plan during the catch and 5 of 16 swing-ups
            ran into the 0.36 m stop; on 40 new starts 0.10 passes 34, 0.25 26 [SIM]), then that same balance LQR.
Why: SAC learns triple balance in the rig simulator slowly. Cloud tests 2026-12-04 (8 envs): about 0.6 s holds after
100-120k steps in every rig variant tried (calmer estimator, no calibration error, more gradient steps, quieter
exploration, warm start from an ideal-sim policy), while the ideal simulator passes at 100k. In the same rig sim
the balance LQR with the averaged position passes 19 of 24 (12 of 24 without it: a +-0.25 deg calibration offset
walks the cart into the rail; joint 3 is the worst, 0.25 deg parks the LQR 0.46 m off centre), and the planned
swing-up with it 13 of 16, 34 of 40 new starts with the stiffer cart weight (strict tests: slip <= 10 mm, commanded
accel <= 18 m/s^2) [SIM].

How (DAgger, as imitate.py did for the swing-up on 2026-11-15):
  round 0     the teacher drives with noise on its command; every visited state is stored with the teacher's command;
  later       in half of the episodes the policy drives 40-70 % of the steps (the teacher still labels every state),
              the other half stay with the noisy teacher; swing-up: half the episodes start at a random point of the
              plan; an episode ends early once the arms are far from the plan / from upright (junk labels);
  each round  the SAC actor (256x256, the network train.py uses) is fitted to all labels, then tested on the
              standard starts (the ones train.py evaluates on). The best one is kept. Stops early once the copy
              passes as many test episodes as the teacher itself two rounds in a row (from round 1 on).
The saved best.zip is a normal SAC model (watch.py, record.py, report.py) with a small exploration noise (--std).
Plain SAC fine-tuning on top of it is NOT ready: it wrecked the copied balance within 10k steps (2026-12-04), as it
did the copied swing-up on 2026-11-15. status.json is written like train.py's (phase 'solved' when the final check
passes train.py's test for the task), so lanes4.py and report.py can read it.
"""
import json, math, os, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
RUNS = ROOT / 'runs'


def _plain(o):
    """numpy numbers -> plain numbers for json."""
    return o.item() if hasattr(o, 'item') else str(o)


def lqr_with_xlp(ex, tau, lp_m, accel_cost, angle_deg=5.0, rate_deg_s=120.0, cart_m=0.25, cart_speed=0.3, Ts=0.01):
    """Balance LQR gain for the state [th1 w1 th2 w2 th3 w3 x v x_lp]; x_lp' = (x - x_lp) / tau. lp_m: Bryson
    size of x_lp (smaller = stronger pull of the averaged position to the centre). Without tau: the plain LQR."""
    nl = ex.nl
    env = ex.env
    P = json.load(open(ROOT / env.cfg['model'] / 'params.json'))[env.kind]
    rig = nl.Rig([nl.Link(a['mass'], a['com_along'], a['length'], a['I_swing'], b)
                  for a, b in zip(P['arms'], P['joint_damping'])])
    Ac, Bc = nl.linear_accel(rig)
    m = Ac.shape[0]
    q = []
    for _ in range(rig.n):
        q += [1 / np.radians(angle_deg) ** 2, 1 / np.radians(rate_deg_s) ** 2]
    q += [1 / cart_m ** 2, 1 / cart_speed ** 2]
    if not tau:
        Ad, Bd = nl.c2d(Ac, Bc, Ts)
        return np.r_[nl.dlqr(Ad, Bd, np.diag(q), np.array([[1 / accel_cost ** 2]]))[0][0], 0.0]
    A2 = np.zeros((m + 1, m + 1)); A2[:m, :m] = Ac; A2[m, m - 2] = 1.0 / tau; A2[m, m] = -1.0 / tau
    B2 = np.vstack([Bc, [[0.0]]])
    Ad, Bd = nl.c2d(A2, B2, Ts)
    return nl.dlqr(Ad, Bd, np.diag(q + [1 / lp_m ** 2]), np.array([[1 / accel_cost ** 2]]))[0][0]


def main():
    from train import build_parser, env_cfg_from_args
    p = build_parser()
    p.description = __doc__
    p.add_argument('--rounds', type=int, default=10, help='at most this many DAgger rounds (default 10)')
    p.add_argument('--episodes', type=int, default=40, help='episodes collected per round (default 40)')
    p.add_argument('--fit-steps', type=int, default=3000, help='gradient steps per round, batch 4096 (default 3000)')
    p.add_argument('--test-episodes', type=int, default=12, help='test episodes per round (default 12)')
    p.add_argument('--final-episodes', type=int, default=20, help='final check of best.zip (default 20)')
    p.add_argument('--std', type=float, default=0.03, help='exploration noise the saved policy starts RL with')
    p.add_argument('--noise-scale', type=float, default=1.0,
                   help='multiplies the noise put on the teacher while collecting (default 1; with speed commands 0.01 of '
                        'command is 1 m/s^2 for 10 ms, 0.175 would match the accel lane; untested, 1 copied the swing-up)')
    p.add_argument('--lqr-accel-cost', type=float, default=2.0,
                   help='LQR command weight (Bryson, m/s^2; default 2: 1 drifted more, 5 slipped the cart in rig tests)')
    p.add_argument('--lqr-lp-m', type=float, default=0.05, help='LQR weight on the averaged cart position (m, default 0.05)')
    p.add_argument('--plan-cart-m', type=float, default=0.10,
                   help='swing-up: cart weight of the time-varying LQR (Bryson, m; default 0.10: plan_expert.py uses 0.25, '
                        'which let the cart drift 0.1-0.25 m off the plan at the catch and into the 0.36 m stop)')
    p.add_argument('--teacher-clip', type=float, default=17.5, help='loop: teacher command clamp, m/s^2 (default 17.5)')
    p.add_argument('--plan-file', default=None,
                   help='loop 0014: swing-up plan loop_plans/<name>.json instead of model/triple_swingup_plan.json (teacher AND env)')
    p.add_argument('--episode-seed-offset', type=int, default=0,
                   help='loop 0012: added to the DAgger episode seeds (0 = the same starts as imitate_rig.py), for ensemble members')
    p.add_argument('--teacher-jerk', type=float, default=0.0, help='loop: teacher command jerk limit, m/s^3 (0 = off)')
    p.add_argument('--teacher-vfac', type=float, default=0.0, help='loop: speed-dependent teacher clamp factor (0 = off)')
    p.add_argument('--plan-angle-deg', type=float, default=5.0, help='loop: swing-up TV-LQR angle weight (Bryson, deg)')
    p.add_argument('--plan-rate-deg-s', type=float, default=120.0, help='loop: swing-up TV-LQR rate weight (Bryson, deg/s)')
    p.add_argument('--plan-accel-cost', type=float, default=None,
                   help='swing-up: command weight of the time-varying LQR (default: plan_expert.py\'s rig value, 1 m/s^2)')
    a = p.parse_args()
    if a.task not in ('triple_balance', 'triple_swingup'):
        raise SystemExit('imitate_rig.py: --task triple_balance or triple_swingup')
    swing = a.task == 'triple_swingup'
    if swing and a.reward != 'track':
        raise SystemExit('imitate_rig.py --task triple_swingup needs --reward track (the plan inputs the policy follows)')
    a.name = a.name or f'imit_{a.task}_{time.strftime("%Y%m%d-%H%M%S")}'
    env_cfg = env_cfg_from_args(a)
    tau = float(env_cfg.get('x_lp_obs') or 0.0)
    if a.plan_file:
        from loop_plan import use_plan
        print(f'plan: {use_plan(a.plan_file)}', flush=True)

    import torch
    from stable_baselines3.common.vec_env import DummyVecEnv
    from pendulum_env import CartPendulumEnv, make_env, wrap, TASKS
    from plan_expert import PlanExpert
    from train import build_model, evaluate, is_solved, accel_ok, slip_ok, ACCEL_PASS, safe_replace
    threads = a.threads or max(1, min(6, (os.cpu_count() or 2) // 2))
    torch.set_num_threads(threads); torch.manual_seed(a.seed)
    rng = np.random.default_rng(a.seed)
    run = RUNS / a.name; (run / 'videos').mkdir(parents=True, exist_ok=True)
    cfg_out = dict(vars(a), task=a.task, algo='sac', env_cfg=env_cfg, imitation='lqr_xlp' if tau else 'lqr')
    with open(run / 'config.json', 'w') as f:
        json.dump(cfg_out, f, indent=1, default=_plain)
    (RUNS / 'LATEST').write_text(a.name)
    t0 = time.time()

    dev = 'cpu' if a.device in (None, 'auto') else a.device
    venv = DummyVecEnv([make_env(a.task, 0, a.seed, **env_cfg)])
    model = build_model('sac', venv, dev, 8, 512, a.seed)
    actor = model.actor; tdev = model.device
    opt = torch.optim.Adam(actor.parameters(), lr=1e-3)
    log_std_target = math.log(a.std)

    env = CartPendulumEnv(a.task, **env_cfg)        # standard starts unless a rollout asks for a plan start
    ex = PlanExpert(env, cart_m=a.plan_cart_m, accel_cost=a.plan_accel_cost, angle_deg=a.plan_angle_deg,
                    rate_deg_s=a.plan_rate_deg_s) if swing else \
        PlanExpert(env, accel_cost=a.lqr_accel_cost)
    K = lqr_with_xlp(ex, tau, a.lqr_lp_m, a.lqr_accel_cost)
    N = ex.N
    T = TASKS[a.task]
    accel_mode = env.accel_mode
    ms = env.cfg['max_speed']; amax = env.cfg['max_accel']
    clip_a = min(a.teacher_clip, amax) if accel_mode else a.teacher_clip
    noise_scale = a.noise_scale
    print(f'Run folder: {run}\nTeacher: ' + (f'planned swing-up ({ex.doc["T"]} s plan + time-varying LQR, cart weight '
                                              f'{a.plan_cart_m:g} m), then ' if swing else '')
          + f'balance LQR (command weight {a.lqr_accel_cost:g} m/s^2)'
          + (f' + cart position averaged over {tau:g} s (weight {a.lqr_lp_m:g} m)' if tau else ' (no averaged-position input)')
          + f'; commands clipped to {clip_a:g} m/s^2; collection noise x{noise_scale:.3g}. Up to {a.rounds} rounds of {a.episodes} episodes; '
            f'{"rig mode" if env.rig else "ideal simulator"}, {env.cfg["action_mode"]} action.', flush=True)

    tstate = dict(a=0.0)
    _reset = env.reset
    def _reset_and_clear(*ra, **rk):
        tstate['a'] = 0.0
        return _reset(*ra, **rk)
    env.reset = _reset_and_clear

    def teacher():
        z = ex.state()
        k = ex.plan_index() if swing else N
        if swing and k < N:                     # on the plan: plan acceleration + time-varying LQR
            acc = float(ex.a[k] - ex.K[k] @ (z - ex.Z[k]))
        else:                                   # balance: LQR with the averaged cart position
            z[0:6:2] = wrap(z[0:6:2])
            x_lp = env.x_lp if tau else 0.0
            acc = float(-K @ np.r_[z, x_lp])
        lim = clip_a
        if a.teacher_vfac:                      # loop: the drive force falls with speed
            lim = min(lim, a.teacher_vfac * 17.5 * max(0.3, 1.0 - (z[7] / 1.5) ** 2))
        acc = float(np.clip(acc, -lim, lim))
        if a.teacher_jerk:                      # loop: no instant reversals
            dtc = env.cfg['ctrl_dt']
            acc = float(np.clip(acc, tstate['a'] - a.teacher_jerk * dtc, tstate['a'] + a.teacher_jerk * dtc))
        tstate['a'] = acc
        if accel_mode:
            return float(np.clip(acc / amax, -1.0, 1.0))
        return float(np.clip((z[7] + acc * env.cfg['ctrl_dt']) / ms, -1.0, 1.0))

    def student(obs):
        return float(model.predict(obs, deterministic=True)[0][0])

    def far():
        if swing:
            return ex.track_error() > (0.6 if ex.plan_index() < N else 0.4)
        th = env.th_meas if env.rig else env.angles()[0]
        return float(np.abs(wrap(th)).max()) > 0.5

    def rollout(beta, noise, seed, from_plan=False):
        if from_plan:
            obs, _ = env.reset(seed=seed, options=dict(start='plan', plan_k=int(rng.integers(0, N + 100))))
        else:
            obs, _ = env.reset(seed=seed, options=dict(start='hanging') if swing else None)
        O, A = [], []
        while True:
            a_t = teacher()
            O.append(obs); A.append(a_t)
            act = a_t if rng.random() < beta else student(obs)
            obs, r, term, trunc, info = env.step(np.array([float(np.clip(act + rng.normal(0, noise), -1, 1))]))
            if term or trunc or far():
                return O, A

    def fit(O, A, steps, lr):
        for g in opt.param_groups: g['lr'] = lr
        Ot = torch.as_tensor(np.asarray(O), dtype=torch.float32, device=tdev)
        At = torch.as_tensor(np.asarray(A), dtype=torch.float32, device=tdev).reshape(-1, 1)
        actor.train()
        for _ in range(steps):
            idx = torch.randint(0, len(Ot), (4096,), device=tdev)
            mean, log_std, _ = actor.get_action_dist_params(Ot[idx])
            loss = ((torch.tanh(mean) - At[idx]) ** 2).mean() + 0.01 * ((log_std - log_std_target) ** 2).mean()
            opt.zero_grad(); loss.backward(); opt.step()
        actor.eval()
        with torch.no_grad():
            mean, _, _ = actor.get_action_dist_params(Ot)
            return float(((torch.tanh(mean) - At) ** 2).mean())

    slip_lim = env.cfg.get('slip_pass_mm') if env.rig else None

    def passed(info):
        ev = dict(max_cmd_a=info.get('max_cmd_a', 0.0))
        if 'slip_mm' in info: ev['max_slip_mm'] = info['slip_mm']
        if swing:
            held = info['best_hold_s'] >= T['seconds'] - T.get('swing_s', 4.0) and info['upright_frac'] >= T.get('pass_up_frac', 0.55)
        else:
            held = info['upright_frac'] >= 0.95
        return info['end'] == 'time' and held and accel_ok(ev, a.accel_pass) and slip_ok(ev, slip_lim)

    def test(n, seed=10_000):
        res = []
        for ep in range(n):
            obs, _ = env.reset(seed=seed + ep, options=dict(start='hanging') if swing else None); done = False
            while not done:
                obs, r, term, trunc, info = env.step(np.array([student(obs)])); done = term or trunc
            res.append(info)
        return (int(sum(bool(passed(i)) for i in res)), float(np.mean([i['ep_return'] for i in res])),
                float(np.median([i['best_hold_s'] for i in res])), float(max(i['max_cmd_a'] for i in res)))

    def save(path):
        with torch.no_grad():
            if getattr(model, 'log_ent_coef', None) is not None:
                model.log_ent_coef.fill_(math.log(0.003))
        model.target_entropy = float(0.5 * math.log(2 * math.pi * math.e) + log_std_target)
        tmp = str(path) + '.tmp.zip'; model.save(tmp); safe_replace(tmp, path)     # Windows: tolerate readers

    def status(phase, extra=None):
        st = dict(task=a.task, algo='sac', run=a.name, phase=phase, imitation=True, steps=len(DO),
                  total_steps=len(DO), elapsed_s=time.time() - t0, steps_per_s=0.0, pass_streak=0, patience=1,
                  best_eval_return=best[1] if best[0] >= 0 else None, rounds=hist, evals=evs, updated=time.time(),
                  pid=os.getpid())
        st.update(extra or {})
        with open(str(run / 'status.json') + '.tmp', 'w') as f:
            json.dump(st, f, indent=1, default=_plain)
        safe_replace(str(run / 'status.json') + '.tmp', run / 'status.json')

    # the teacher alone on the test starts, for reference
    ok_t = 0
    for ep in range(a.test_episodes):
        obs, _ = env.reset(seed=10_000 + ep, options=dict(start='hanging') if swing else None); done = False
        while not done:
            obs, r, term, trunc, info = env.step(np.array([teacher()])); done = term or trunc
        ok_t += passed(info)
    print(f'Teacher alone: {ok_t}/{a.test_episodes} test episodes pass.', flush=True)

    DO, DA = [], []; best, hist, evs, streak = (-1, -1e9), [], [], 0
    status('imitating')
    for rnd in range(a.rounds):
        beta = 1.0 if rnd == 0 else max(0.3, 0.6 - 0.1 * rnd)
        for e in range(a.episodes):
            if swing:                           # as imitate.py: half from plan points, a quarter with the noisy teacher
                b, nz = (1.0, 0.03 + 0.05 * rng.random()) if (rnd == 0 or e % 4 >= 2) else (beta, 0.01)
            else:
                b, nz = (1.0, 0.03 + 0.07 * rng.random()) if (rnd == 0 or e % 2 == 1) else (beta, 0.01)
            O, A = rollout(b, nz * noise_scale, seed=1000 * (rnd + 1) + e + a.episode_seed_offset, from_plan=swing and e % 2 == 1)
            DO += O; DA += A
        mse = fit(DO, DA, a.fit_steps, 1e-3 if rnd < 3 else 3e-4 if rnd < 7 else 1e-4)
        ok, ret, hold, acc = test(a.test_episodes)
        hist.append(dict(round=rnd, data=len(DO), fit_error=mse, passed=ok, of=a.test_episodes, mean_return=ret,
                         median_hold_s=hold, max_cmd_a=acc, elapsed_s=time.time() - t0))
        save(run / 'latest.zip')
        tag = ''
        if (ok, ret) > best:
            best = (ok, ret); save(run / 'best.zip'); tag = '  BEST'
        streak = streak + 1 if (rnd >= 1 and ok >= max(ok_t, 1)) else 0     # as good as the teacher itself
        print(f'round {rnd:2d}  policy drives {100 * (1 - beta):3.0f}%  data {len(DO):>9,}  fit error {mse:.1e}  '
              f'test: {ok}/{a.test_episodes} pass, return {ret:6.1f}, hold med {hold:4.1f} s, cmd acc max {acc:4.1f} m/s^2  '
              f'({(time.time() - t0) / 60:.1f} min){tag}', flush=True)
        status('imitating')
        if streak >= 2:
            print(f'The copy passed as many test episodes as the teacher ({ok_t}/{a.test_episodes}) two rounds in a row: '
                  'stopping.', flush=True); break

    # final check of best.zip: the strict test per episode (same starts as train.py's evaluation), then train.py's own
    try:
        model.set_parameters(str(run / 'best.zip'))
    except Exception:
        model.set_parameters(str(run / 'best.zip'), exact_match=False)
    ok_f, ret_f, hold_f, acc_f = test(a.final_episodes)
    from common import load_policy
    pol = load_policy(run / 'best.zip', 'sac')
    ev = evaluate(pol, a.task, env_cfg, a.final_episodes, video_path=None if a.no_video else run / 'videos' / 'imitation_best.mp4',
                  label=f'{a.name}  {"swing-up copied from the planned controller" if swing else "balance copied from the LQR"}',
                  trace_path=None)
    solved = is_solved(a.task, ev, a.accel_pass, slip_lim)
    row = dict(steps=len(DO), elapsed_s=time.time() - t0, ep_return=ev['ep_return'], upright_frac=ev['upright_frac'],
               best_hold_s=ev['best_hold_s'], ends=ev['ends'], max_cmd_a=ev['max_cmd_a'],
               accel_ok=accel_ok(ev, a.accel_pass), passed=bool(solved), best=True)
    if 'max_slip_mm' in ev:
        row['max_slip_mm'] = ev['max_slip_mm']; row['slip_ok'] = slip_ok(ev, slip_lim)
    evs.append(row)
    n_time = sum(1 for e in ev['ends'] if e == 'time')
    status('solved' if solved else 'done', dict(pass_streak=1 if solved else 0, best_eval_return=ev['ep_return'],
                                                final=dict(episodes=a.final_episodes, full_length=n_time,
                                                           passed=ok_f, passes_test=bool(solved))))
    print(f"\nFinal check of best.zip, {a.final_episodes} episodes: {ok_f} pass the strict test, {n_time} ran the full {T['seconds']} s, upright "
          f"{100 * ev['upright_frac']:.0f}%, best hold {ev['best_hold_s']:.1f} s, commanded accel max {ev['max_cmd_a']:.1f} m/s^2"
          + (f", slip max {ev['max_slip_mm']:.0f} mm" if 'max_slip_mm' in ev else '')
          + f"  ->  {'PASSES' if solved else 'does NOT pass'} train.py's {a.task} test (every episode must).", flush=True)


if __name__ == '__main__':
    main()
