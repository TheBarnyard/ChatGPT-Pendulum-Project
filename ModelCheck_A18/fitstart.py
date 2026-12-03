"""Fit each window's start state (angles, rates) to the first FIT_S of measured motion, then compare
the model's prediction after that with the measurement. Separates model error from start-state noise."""
import sys, json, numpy as np
from multiprocessing import Pool
from scipy.optimize import least_squares
sys.path.insert(0, ".")
import model_check as mc
RUN = "rl/excite_triple_hot/hot_20261202_181835"
FIT_S = 0.2


def sim_from(rig, D, i0, z0, n):
    d2 = dict(D)
    th = D["th"].copy(); w = D["w"].copy()
    th[i0] = z0[:3]; w[i0] = z0[3:]
    d2["th"], d2["w"] = th, w
    return mc.simulate(rig, d2, i0, n)


def case(args):
    i0, rigkw = args
    rig = mc.make_rig(**rigkw)
    D = mc.D; t = D["t"]
    nfit = int(np.searchsorted(t, t[i0] + FIT_S) - i0)
    n = int(np.searchsorted(t, t[i0] + 1.0 + FIT_S) - i0)
    meas = D["th"][i0:i0 + n + 1]
    z0 = np.r_[D["th"][i0], D["w"][i0]]
    f = lambda z: mc.wrapd(sim_from(rig, D, i0, z, nfit) - meas[:nfit + 1]).ravel()
    sol = least_squares(f, z0, x_scale=np.r_[0.01, 0.01, 0.01, 0.3, 0.3, 0.3], max_nfev=40)
    sim = sim_from(rig, D, i0, sol.x, n)
    err = np.degrees(np.abs(mc.wrapd(sim - meas)))
    out = {"fit_rms": float(np.sqrt((err[:nfit + 1] ** 2).mean()))}
    for hs in (0.1, 0.25, 0.5, 1.0):
        m = min(int(np.searchsorted(t[i0:i0 + n + 1], t[i0] + FIT_S + hs)), n)
        out[hs] = err[m].tolist()
        out[f"mot{hs}"] = np.degrees(np.abs(mc.wrapd(meas[m] - meas[nfit]))).tolist()
    out["amp"] = float(np.degrees(np.abs(meas)).max()); out["vmax"] = float(np.abs(D["vs"][i0:i0 + n + 1]).max())
    out["dw0"] = np.degrees(sol.x[3:] - D["w"][i0]).tolist()
    return out


if __name__ == "__main__":
    rigkw = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    base = json.load(open("res_base.json"))
    starts = [r["i0"] for r in base if r["amp"] < 90]
    with Pool(4, initializer=mc._init, initargs=(RUN,)) as p:
        res = p.map(case, [(i, rigkw) for i in starts], chunksize=4)
    json.dump(res, open(f"fit_{sys.argv[2] if len(sys.argv) > 2 else 'base'}.json", "w"))
    print("fit rms median", np.median([r["fit_rms"] for r in res]).round(2), "deg; start-rate correction median |dw|",
          np.median(np.abs([r["dw0"] for r in res]), 0).round(1), "deg/s")
    for cat, f in (("cart still", lambda r: r["vmax"] < 0.01), ("cart moving", lambda r: r["vmax"] >= 0.01)):
        sel = [r for r in res if f(r)]
        print(cat, len(sel), " | ".join(f"+{hs}s err {np.median([r[hs] for r in sel], 0).round(1).tolist()} (motion {np.median([r[f'mot{hs}'] for r in sel], 0).round(1).tolist()})" for hs in (0.1, 0.25, 0.5, 1.0)))
