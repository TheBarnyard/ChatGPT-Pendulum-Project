"""Fast (not real-time) comparison of /64 vs /8 motor timing for the single swing-up [SIM].
Uses PUC Math/Single/sims/single_sim.py (a line-by-line model of PythonMasterUpExpClaudeImproved.py)
with its stepper_speed() replaced by the --fine-timing command rule.
usage: python3 sim_fine_compare.py <path to Project-Unified-Codex/Math/Single/sims> [runs]"""
import sys
import numpy as np
sys.path.insert(0, sys.argv[1])
import single_sim as s

RUNS = int(sys.argv[2]) if len(sys.argv) > 2 else 20
coarse = s.stepper_speed


def fine(v_cmd):
    """--fine-timing rule of PythonMasterUpExpClaudeImproved_Fine.py + ArduinoSlave_Fine.ino."""
    f = -(v_cmd * 6400) / 0.638175
    if abs(f) < 1e6 / 65536:
        return coarse(v_cmd)
    top = max(1, min(65535, int(round(1e6 / abs(f))) - 1))
    step_hz = 1e6 / (top + 1)
    direction = -1 if f > 0 else 1
    return direction * step_hz * s.M_PER_STEP, top


def summary(name, rule):
    s.stepper_speed = rule
    first, bal, th_std, x_std, lost = [], [], [], [], 0
    for seed in range(RUNS):
        w0 = 7.34 + 0.15 * np.random.default_rng(100 + seed).standard_normal()
        r = s.run(T=25.0, w0_true=w0, angle_offset_deg=float(np.random.default_rng(200 + seed).uniform(-1.5, 1.5)),
                  pushes=[(18.0, 1.0)], seed=seed)
        lqg = r["mode"] == s.LQG
        first.append(r["catches"][0][0] if r["catches"] else np.nan)
        bal.append(lqg.sum() * 0.01)
        lost += len(r["losses"])
        if lqg.sum() > 300:
            th_std.append(np.rad2deg(np.std(r["th"][lqg][-300:]))); x_std.append(1000 * np.std(r["x"][lqg][-300:]))
    print(f"{name}: caught {np.sum(~np.isnan(first))}/{RUNS}, first catch median {np.nanmedian(first):.1f} s, "
          f"balanced {np.mean(bal):.1f} s of 25 s, losses {lost}, last 3 s: angle std {np.mean(th_std):.3f} deg, "
          f"cart std {np.mean(x_std):.2f} mm")


summary("/64 (flag off)", coarse)
summary("/8  (--fine-timing)", fine)
