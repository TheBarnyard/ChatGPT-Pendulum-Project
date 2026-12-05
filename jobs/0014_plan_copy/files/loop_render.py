"""Train loop job 0010 (Claude, 2026-12-05): videos of the best copy-lane policies (L007, 12 m/s^2 clamp in the env),
rendered like record.py (same MuJoCo model, camera and HUD). For each run it first finds starts the policy passes
(strict test), then renders the first N of them back to back.

  python loop_render.py --run L007_env_swingup --episodes 3
"""
import argparse, json, os, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', required=True)
    ap.add_argument('--episodes', type=int, default=3)
    ap.add_argument('--seed', type=int, default=10_000)
    ap.add_argument('--label', default=None)
    ap.add_argument('--width', type=int, default=1280)
    ap.add_argument('--height', type=int, default=720)
    a = ap.parse_args()
    from pendulum_env import CartPendulumEnv, TASKS
    from common import load_policy
    from train import accel_ok, slip_ok
    run_dir = ROOT / 'runs' / a.run
    cfg = json.load(open(run_dir / 'config.json'))
    from loop_plan import use_plan
    use_plan(cfg.get('plan_file'))                 # loop 0014: the plan the run was trained with
    task = cfg['task']; T = TASKS[task]; swing = 'swingup' in task
    ecfg = {k: v for k, v in cfg['env_cfg'].items() if k != 'upright_start_prob'}
    pol = load_policy(run_dir / 'best.zip', 'sac')
    opts = dict(start='hanging') if swing else None

    def passes(seed):
        env = CartPendulumEnv(task, **ecfg)
        obs, _ = env.reset(seed=seed, options=opts); done = False
        while not done:
            obs, _, term, trunc, info = env.step(pol.predict(obs, deterministic=True)[0]); done = term or trunc
        ev = dict(max_cmd_a=info.get('max_cmd_a', 0.0), max_slip_mm=info.get('slip_mm', 0.0))
        held = (info['best_hold_s'] >= T['seconds'] - T.get('swing_s', 4.0) and info['upright_frac'] >= T.get('pass_up_frac', 0.55)) \
            if swing else info['upright_frac'] >= 0.95
        return info['end'] == 'time' and held and accel_ok(ev, 18.0) and slip_ok(ev, env.cfg.get('slip_pass_mm'))

    seeds, tried = [], 0
    while len(seeds) < a.episodes and tried < 40:
        s = a.seed + tried; tried += 1
        if passes(s): seeds.append(s)
    if not seeds:
        seeds = list(range(a.seed, a.seed + a.episodes))     # none passed: show the first starts anyway
    print(f'{a.run}: passing starts {seeds} ({len(seeds)} of the first {tried})', flush=True)

    env = CartPendulumEnv(task, width=a.width, height=a.height, **ecfg)
    label = a.label or f'{a.run}  (copy lane, 12 m/s^2 limit, rig-mode sim)'
    frames = []
    for i, s in enumerate(seeds):
        obs, _ = env.reset(seed=s, options=opts); done = False
        while not done:
            obs, r, term, trunc, info = env.step(pol.predict(obs, deterministic=True)[0]); done = term or trunc
            if env.steps % 2 == 0 or done:
                th, _ = env.angles()
                hud = [label, f'episode {i + 1} (start {s})   t {env.steps * 0.01:5.2f} s   x {env.data.qpos[0] * 1000:+6.0f} mm',
                       'theta ' + '  '.join(f'{np.degrees((t + np.pi) % (2 * np.pi) - np.pi):+7.1f}' for t in th) + ' deg',
                       f'return {env.ep_return:7.1f}   hold {env.hold * 0.01:4.1f} s', env.cart_hud()]
                frames.append(env.render(hud))
        print(f"episode {i + 1}: upright {100 * info['upright_frac']:.0f}%  hold {info['best_hold_s']:.1f}s  "
              f"cmd acc max {info.get('max_cmd_a', 0):.1f}  end={info['end']}", flush=True)
        frames += [frames[-1]] * 25
    env.close()
    import imageio.v2 as imageio
    out = ROOT / 'runs' / 'loop_videos' / f'{a.run}.mp4'
    out.parent.mkdir(parents=True, exist_ok=True)
    imageio.mimsave(str(out), frames, fps=50, macro_block_size=1, quality=7)
    print(f'Video: runs/loop_videos/{out.name} ({out.stat().st_size / 1e6:.1f} MB)', flush=True)


if __name__ == '__main__':
    main()
