"""How well did the cart follow each strong commanded acceleration pulse?

For every pulse (|a_cmd| > A_MIN for >= 30 ms, one sign) with trustworthy arms (spin < SPIN_MAX deg/s), the
following ratio = (commanded speed change + smoothed cart error change) / commanded speed change over the pulse
(1 = followed, 0 = cart did not move). Grouped by peak commanded acceleration, the speed at the pulse, whether it
speeds the cart up or slows it down, and the force the motor had to give (cart + rotor + arms, plus arm reaction).
Usage: python pulse_follow.py"""
import json
import numpy as np

ANA = "/tmp/claude-0/rig/ana"
RUNS = ["excite_20261202_175048", "hot_20261202_181835", "hot_20261203_151458", "hot_20261203_152547",
        "accel_20261203_152430"]
DT = 0.01
A_MIN, SPIN_MAX = 3.0, 450


def pulses(run):
    A = np.load(f"{ANA}/dragscan_{run}.npz")
    a, da, v, spin, ok, fneed, t = A["a_cmd"], A["da"], A["v_cmd"], A["spin"], A["ok"], A["f_need"], A["t"]
    out = []
    s = np.sign(a) * (np.abs(a) > A_MIN)
    i, n = 0, len(a)
    while i < n:
        if s[i] == 0:
            i += 1; continue
        j = i
        while j < n and s[j] == s[i]:
            j += 1
        if (j - i) * DT >= 0.03 and ok[i:j].all():
            dvc = a[i:j].sum() * DT
            dve = da[i:j].sum() * DT
            v0 = v[max(0, i - 1)]
            out.append(dict(run=run, t=round(float(t[i]), 2), dur=round((j - i) * DT, 2), a_pk=float(np.abs(a[i:j]).max()),
                            dv_cmd=float(dvc), ratio=float(1 + dve / dvc), v0=float(v0), v1=float(v[j - 1]),
                            speedup=bool(abs(v[j - 1]) > abs(v0)), spin=float(spin[i:j].max()),
                            f_need=float(np.abs(fneed[i:j]).max()), vmax=float(np.abs(v[i:j]).max())))
        i = j
    return out


if __name__ == "__main__":
    P = []
    for r in RUNS:
        P += pulses(r)
    P = [p for p in P if p["spin"] < SPIN_MAX]
    print("pulses", len(P))
    a = np.array([p["a_pk"] for p in P]); r = np.array([p["ratio"] for p in P])
    vm = np.array([p["vmax"] for p in P]); f = np.array([p["f_need"] for p in P]); up = np.array([p["speedup"] for p in P])
    def show(lab, m):
        if m.sum() == 0:
            return
        print(f"{lab:38s} n={m.sum():4d} ratio median {np.median(r[m]):.2f}  p10 {np.percentile(r[m], 10):.2f}  "
              f"<0.8: {np.mean(r[m] < 0.8) * 100:4.0f}%  <0.6: {np.mean(r[m] < 0.6) * 100:4.0f}%")
    for lo, hi in ((3, 5), (5, 7), (7, 9), (9, 11), (11, 20)):
        show(f"a_pk {lo}-{hi} m/s^2", (a >= lo) & (a < hi))
    for lo, hi in ((0, 0.3), (0.3, 0.5), (0.5, 0.65), (0.65, 1.0)):
        show(f"|v|max {lo}-{hi} m/s, a>=7", (vm >= lo) & (vm < hi) & (a >= 7))
    show("a>=7 speeding up", (a >= 7) & up); show("a>=7 slowing down", (a >= 7) & ~up)
    for lo, hi in ((0, 8), (8, 11), (11, 14), (14, 30)):
        show(f"motor force need {lo}-{hi} N", (f >= lo) & (f < hi))
    print("worst pulses:")
    for p in sorted(P, key=lambda p: p["ratio"])[:25]:
        print("  ", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in p.items()})
    json.dump(P, open(f"{ANA}/pulse_follow.json", "w"))
