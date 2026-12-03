"""Base model vs fitted model on the validation windows (not used in the fit): fit the start state to
the first 0.2 s, then predict; RMS error over the next 0.25 / 0.5 / 1.0 s."""
import sys, json, numpy as np
from multiprocessing import Pool
from scipy.optimize import least_squares
sys.path.insert(0, ".")
import model_check as mc
import fit_model as fm
FIT_S = 0.2


def case(args):
    i0, q = args
    rig = fm.rig_from(np.array(q))
    D = mc.D; t = D["t"]
    nfit = int(np.searchsorted(t, t[i0] + FIT_S) - i0)
    n = int(np.searchsorted(t, t[i0] + FIT_S + 1.0) - i0)
    meas = D["th"][i0:i0 + n + 1]
    f = lambda z: mc.wrapd(fm.sim(rig, i0, z, nfit) - meas[:nfit + 1]).ravel()
    s = least_squares(f, np.r_[D["th"][i0], D["w"][i0]], x_scale=np.r_[0.01, 0.01, 0.01, 0.3, 0.3, 0.3], max_nfev=25)
    err = np.degrees(np.abs(mc.wrapd(fm.sim(rig, i0, s.x, n) - meas)))
    out = {"amp": float(np.degrees(np.abs(meas)).max()), "vmax": float(np.abs(D["vs"][i0:i0 + n + 1]).max())}
    for hs in (0.25, 0.5, 1.0):
        m = min(int(np.searchsorted(t[i0:i0 + n + 1], t[i0] + FIT_S + hs)), n)
        out[hs] = np.sqrt((err[nfit:m + 1] ** 2).mean(0)).tolist()
        out[f"mot{hs}"] = np.sqrt((np.degrees(mc.wrapd(meas[nfit:m + 1] - meas[nfit])) ** 2).mean(0)).tolist()
    return out


if __name__ == "__main__":
    base = json.load(open("res_base.json"))
    cand = [r["i0"] for r in base if r["amp"] < 150]
    val = cand[1::2][:140]
    fr = json.load(open("fit_result.json"))
    q_base = np.r_[np.zeros(5), np.log10(fm.B0)].tolist()
    with Pool(4, initializer=mc._init, initargs=(fm.RUN,)) as p:
        for name, q in (("model used today", q_base), ("fitted to this run", fr["q"])):
            res = p.map(case, [(i, q) for i in val], chunksize=4)
            json.dump(res, open(f"val_{name.split()[0]}.json", "w"))
            for cat, f in (("swing < 90 deg", lambda r: r["amp"] < 90), ("90-150 deg", lambda r: r["amp"] >= 90)):
                sel = [r for r in res if f(r)]
                print(f"{name:20s} {cat:15s} n={len(sel):3d} | " + " | ".join(
                    f"next {hs}s err {np.median([r[hs] for r in sel], 0).round(1).tolist()} (motion {np.median([r[f'mot{hs}'] for r in sel], 0).round(1).tolist()})"
                    for hs in (0.25, 0.5, 1.0)), flush=True)
