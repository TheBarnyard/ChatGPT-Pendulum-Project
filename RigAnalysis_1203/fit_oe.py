"""Output-error fit of the physical triple model to every rig run (correct slots 1,2,3).

Physical parametrization (ratio form, / J1): Pg1-3, H22, H33 free; couplings from the known joint spacing
(H12 = L1*Pg2, H13 = L1*Pg3, H23 = L2*Pg3; L1 = 0.20 m, L2 = 0.25 m); cart coupling Pa = k_cart * Pg;
viscous b1-3 and Coulomb c1-3 at the joints; gravity zero offsets d1-3; stepper lag tau.
Fit windows: 1.0 s, swing < 120 deg, every 1 s; validation: the other windows and 2 s horizons.
Usage: python fit_oe.py [out.json] [max_fit_windows]"""
import json, sys, time
import numpy as np
from scipy.optimize import least_squares
import rigdata as rd, simfit as sf

L1, L2 = 0.20, 0.25
FREE = ["Pg1", "Pg2", "Pg3", "H22", "H33", "k_cart", "b1", "b2", "b3", "c1", "c2", "c3", "d1", "d2", "d3", "tau"]
X0 = dict(Pg1=5.177, Pg2=3.776, Pg3=1.675, H22=0.907, H33=0.446, k_cart=1.0, b1=0.0104, b2=0.0079, b3=0.0079,
          c1=0.0, c2=0.0, c3=0.0, d1=0.0, d2=0.0, d3=0.0, tau=0.008)
SCALE = dict(Pg1=0.5, Pg2=0.4, Pg3=0.2, H22=0.1, H33=0.05, k_cart=0.1, b1=0.01, b2=0.01, b3=0.01,
             c1=0.01, c2=0.01, c3=0.01, d1=0.01, d2=0.01, d3=0.01, tau=0.004)
BOUNDS = dict(Pg1=(2, 8), Pg2=(1, 6), Pg3=(0.5, 3), H22=(0.3, 1.5), H33=(0.1, 0.9), k_cart=(0.7, 1.3),
              b1=(0, 0.5), b2=(0, 0.5), b3=(0, 0.5), c1=(0, 0.3), c2=(0, 0.3), c3=(0, 0.3),
              d1=(-0.05, 0.05), d2=(-0.05, 0.05), d3=(-0.05, 0.05), tau=(0.001, 0.05))


def to_params(x):
    v = dict(zip(FREE, x))
    return sf.Params(H22=v["H22"], H33=v["H33"], H12=L1 * v["Pg2"], H13=L1 * v["Pg3"], H23=L2 * v["Pg3"],
                     Pg1=v["Pg1"], Pg2=v["Pg2"], Pg3=v["Pg3"], Pa1=v["k_cart"] * v["Pg1"],
                     Pa2=v["k_cart"] * v["Pg2"], Pa3=v["k_cart"] * v["Pg3"], b1=v["b1"], b2=v["b2"], b3=v["b3"],
                     c1=v["c1"], c2=v["c2"], c3=v["c3"], d1=v["d1"], d2=v["d2"], d3=v["d3"], tau=v["tau"])


def load_items(runs=None):
    runs = runs or [r for r in rd.RUNS if r not in ("excite_20261202_175009", "hot_20261203_151404", "accel_20261203_152335")]
    return [sf.add_vcmd_fn(rd.load(r)) for r in runs]


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/rig/ana/oe_fit.json"
    nmax = int(sys.argv[2]) if len(sys.argv) > 2 else 700
    items = load_items()
    W = sf.Windows(items, horizon=1.0, step=1.0, max_rate_deg=None)
    amp = np.degrees(np.abs(W.meas).max((1, 2)))
    rng = np.random.default_rng(0)
    cand = np.where(amp < 120)[0]
    fit_idx = np.sort(rng.choice(cand, size=min(nmax, len(cand)), replace=False))
    val_idx = np.setdiff1d(np.arange(len(W)), fit_idx)
    print("windows", len(W), "fit", len(fit_idx), "val", len(val_idx), flush=True)
    x0 = np.array([X0[k] for k in FREE]); sc = np.array([SCALE[k] for k in FREE])
    lo = np.array([BOUNDS[k][0] for k in FREE]); hi = np.array([BOUNDS[k][1] for k in FREE])
    calls = [0]; t0 = time.time()

    def resid(z):
        x = x0 + z * sc
        x = np.clip(x, lo, hi)
        e = W.errors(to_params(x), fit_idx)[:, 1:]          # deg
        calls[0] += 1
        if calls[0] % 17 == 1:
            print(f"  call {calls[0]} rms {np.sqrt((e**2).mean()):.3f} deg  {time.time()-t0:.0f}s", flush=True)
        return e.reshape(-1)

    zlo, zhi = (lo - x0) / sc, (hi - x0) / sc
    r = least_squares(resid, np.zeros(len(FREE)), bounds=(zlo, zhi), loss="soft_l1", f_scale=2.0,
                      diff_step=1e-3, max_nfev=int(sys.argv[3]) if len(sys.argv) > 3 else 25, x_scale=1.0)
    x = np.clip(x0 + r.x * sc, lo, hi)
    # covariance (approximate) from the Jacobian
    J = r.jac / sc[None, :]
    try:
        cov = np.linalg.pinv(J.T @ J) * (2 * r.cost / max(1, len(r.fun) - len(x)))
        se = np.sqrt(np.diag(cov))
    except Exception:
        se = np.full(len(x), np.nan)
    p = to_params(x)
    res = dict(free=FREE, x=x.tolist(), se=se.tolist(), params=p.v, nfev=r.nfev, status=int(r.status))
    for lab, idx in (("fit", fit_idx), ("val", val_idx)):
        e = W.errors(p, idx); e0 = W.errors(sf.Params(), idx)
        a = amp[idx]
        res[lab] = {"fitted": {"<90": sf.summary(e[a < 90]), ">=90": sf.summary(e[a >= 90])},
                    "a18": {"<90": sf.summary(e0[a < 90]), ">=90": sf.summary(e0[a >= 90])}}
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps({k: (round(v, 5) if isinstance(v, float) else v) for k, v in zip(FREE, x)}))
    print(json.dumps(res["val"]))
