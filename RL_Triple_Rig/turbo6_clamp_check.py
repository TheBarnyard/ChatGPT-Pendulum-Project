"""Evaluate turbo6 best.zip policies in the v2j env (old V2-arms triple model), as trained and with rig-like limits.
usage: python eval_t6.py <v2j folder> <policies root> <mode> <n_episodes>
mode: ideal | cap18 | env8  (env8 = symmetric motor envelope |dv| <= max(2, 8 (1-(v/1.0)^2)) * 0.01 per step, plus |v| <= 1.0)
"""
import sys, os, json, numpy as np
V2J, POL, MODE, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
os.chdir(V2J); sys.path.insert(0, V2J)
import torch; torch.set_num_threads(1)
from stable_baselines3 import SAC
from pendulum_env import CartPendulumEnv

def run(seed_name, model, mode, n):
    cfg = dict(randomize=False, model='model', action_mode='velocity', reward='track', hold_bonus=1.0)
    if mode == 'cap18': cfg['cart_accel_limit'] = 18.0
    out = []
    for ep in range(n):
        env = CartPendulumEnv('triple_swingup', **cfg)
        obs, _ = env.reset(seed=10_000 + ep)
        ms = env.cfg['max_speed']; v_prev = 0.0
        up = 0; hold = 0; best_hold = 0; cmd_a = []; cart_a = []; vs = []; ts = []; ups = []
        for t in range(env.max_steps):
            act, _ = model.predict(obs, deterministic=True)
            a = float(np.clip(act[0], -1, 1))
            if mode.startswith('acc'):
                A = float(mode[3:]); lim = A * 0.01
                v = float(np.clip(a * ms, v_prev - lim, v_prev + lim)); a = v / ms
            if mode == 'env8':
                want = a * ms
                lim = max(2.0, 8.0 * (1.0 - min(1.0, (v_prev / 1.0) ** 2))) * 0.01
                v = float(np.clip(want, v_prev - lim, v_prev + lim)); v = float(np.clip(v, -1.0, 1.0))
                a = v / ms
            obs, r, term, trunc, info = env.step(np.array([a], dtype=np.float32))
            v_now = env.v_cmd
            cmd_a.append((v_now - v_prev) / 0.01); v_prev = v_now
            th, w = env.angles()
            u = bool(np.all(np.cos(th) > np.cos(np.radians(20))))
            up += u; hold = hold + 1 if u else 0; best_hold = max(best_hold, hold)
            vs.append(float(env.data.qvel[0])); ups.append(u)
            if term or trunc: break
        steps = t + 1
        cmd_a = np.abs(np.array(cmd_a)); vs = np.abs(np.array(vs)); ups = np.array(ups)
        k_plan = int(round(len(env.plan_Z) - 1))   # plan length in steps
        sw = slice(0, min(k_plan, steps)); hd = slice(min(k_plan, steps), steps)
        out.append(dict(up=up / steps, hold_s=best_hold * 0.01, steps=steps,
                        cmd_a_max_swing=float(cmd_a[sw].max()) if steps else 0, cmd_a_p95_swing=float(np.percentile(cmd_a[sw], 95)),
                        cmd_a_max_hold=float(cmd_a[hd].max()) if steps > k_plan else 0.0,
                        cmd_a_p95_hold=float(np.percentile(cmd_a[hd], 95)) if steps > k_plan else 0.0,
                        v_max=float(vs.max()), rev_per_s_hold=float(np.mean(np.abs(np.diff(np.sign(np.diff(np.cumsum(cmd_a[hd]))))) > 0) * 100) if steps > k_plan + 3 else 0.0))
    return out

name = os.path.basename(os.path.dirname(sys.argv[5])) if len(sys.argv) > 5 else ''
for s in ['turbo6_s1', 'turbo6_s2', 'turbo6_s3', 'turbo6_s4']:
    m = SAC.load(os.path.join(POL, s, 'best.zip'), device='cpu')
    res = run(s, m, MODE, N)
    keys = ['up', 'hold_s', 'cmd_a_max_swing', 'cmd_a_p95_swing', 'cmd_a_max_hold', 'cmd_a_p95_hold', 'v_max']
    agg = {k: round(float(np.median([r[k] for r in res])), 2) for k in keys}
    held = sum(r['hold_s'] >= 5.0 for r in res)
    print(f"{MODE:6s} {s}: held>=5s {held}/{len(res)}  median {json.dumps(agg)}", flush=True)
