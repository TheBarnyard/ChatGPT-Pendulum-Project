"""Fit the triple's dynamics ratios (P = p/J1, J2r, J3r, friction B = b/J1) to a rig run.
Alternates: (1) each window's start state with the model fixed, (2) the model with the starts fixed."""
import sys, json, time, numpy as np
from pathlib import Path
from multiprocessing import Pool
from scipy.optimize import least_squares
sys.path.insert(0, ".")
import model_check as mc
import nlink_cart as nl
RUN = "rl/excite_triple_hot/hot_20261202_181835"
WIN_S = 0.6
L1, L2 = 0.2, 0.25
base_rig = mc.make_rig()
H0, p0 = base_rig.h(), base_rig.p()
J1 = H0[0, 0]
BASE = np.r_[p0 / J1, H0[1, 1] / J1, H0[2, 2] / J1]          # P1 P2 P3 J2r J3r
B0 = np.array(mc.DAMP) / J1


def rig_from(q):
    """q = [log scale of P1 P2 P3 J2r J3r, log10 B1 B2 B3]"""
    P1, P2, P3, J2, J3 = BASE * np.exp(q[:5])
    B = 10.0 ** q[5:8]
    Hn = np.array([[1.0, L1 * P2, L1 * P3], [L1 * P2, J2, L2 * P3], [L1 * P3, L2 * P3, J3]])
    r = nl.Rig.from_ratios([P1, P2, P3], Hn, B)
    return r


def sim(rig, i0, z0, n):
    D = mc.D
    t, send, vs = D["t"], D["send"], D["vs"]
    z = np.zeros(8); z[0:6:2] = np.pi + z0[:3]; z[1:6:2] = z0[3:]; z[6] = D["cart"][i0]
    j = np.searchsorted(send, t[i0]) - 1
    z[7] = vs[j] if j >= 0 else 0.0
    out = [z[0:6:2] - np.pi]; tc = t[i0]
    for i in range(i0 + 1, i0 + 1 + n):
        while tc < t[i] - 1e-9:
            dt = min(0.002, t[i] - tc)
            j = np.searchsorted(send, tc + 0.5 * dt) - 1
            vc = vs[j] if j >= 0 else 0.0
            f = lambda zz: nl.accel_dynamics(rig, zz, (vc - zz[7]) / mc.TAU)
            k1 = f(z); k2 = f(z + 0.5 * dt * k1); k3 = f(z + 0.5 * dt * k2); k4 = f(z + dt * k3)
            z = z + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4); tc += dt
        out.append(z[0:6:2] - np.pi)
    return np.array(out)


def nwin(i0):
    t = mc.D["t"]
    return int(np.searchsorted(t, t[i0] + WIN_S) - i0)


def resid(args):
    i0, z0, q = args
    n = nwin(i0)
    return mc.wrapd(sim(rig_from(q), i0, z0, n) - mc.D["th"][i0:i0 + n + 1]).ravel()


def fit_start(args):
    i0, z0, q = args
    rig = rig_from(q); n = nwin(i0); meas = mc.D["th"][i0:i0 + n + 1]
    f = lambda z: mc.wrapd(sim(rig, i0, z, n) - meas).ravel()
    s = least_squares(f, z0, x_scale=np.r_[0.01, 0.01, 0.01, 0.3, 0.3, 0.3], max_nfev=25)
    return s.x, float(np.degrees(np.sqrt(np.mean(s.fun ** 2))))


if __name__ == "__main__":
    base = json.load(open("res_base.json"))
    cand = [r["i0"] for r in base if r["amp"] < 150]
    fit_set = cand[::2][:140]
    val_set = cand[1::2][:140]
    print(len(fit_set), "fit windows,", len(val_set), "validation windows")
    q = np.r_[np.zeros(5), np.log10(B0)]
    prev = Path("fit_result.json")
    hist0 = []
    if prev.exists() and "--fresh" not in sys.argv:
        pr = json.loads(prev.read_text()); q = np.array(pr["q"]); hist0 = pr["hist"]
    lo = np.r_[[-1.0] * 5, np.log10(B0) - 3]; hi = np.r_[[1.0] * 5, np.log10(B0) + 3]
    q = np.clip(q, lo + 1e-6, hi - 1e-6)
    ROUNDS = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--rounds=")), "4"))
    with Pool(4, initializer=mc._init, initargs=(RUN,)) as pool:
        D = mc.load(RUN); mc.D = D
        starts = {i: np.r_[D["th"][i], D["w"][i]] for i in fit_set}
        hist = list(hist0)
        for rnd in range(len(hist0), len(hist0) + ROUNDS):
            t0 = time.time()
            out = pool.map(fit_start, [(i, starts[i], q) for i in fit_set], chunksize=4)
            for i, (z, e) in zip(fit_set, out):
                starts[i] = z
            e_start = float(np.median([e for _, e in out]))
            F = lambda qq: np.concatenate(pool.map(resid, [(i, starts[i], qq) for i in fit_set], chunksize=4))
            s = least_squares(F, q, diff_step=1e-3, max_nfev=12, bounds=(lo, hi), x_scale=np.r_[[0.1] * 5, [0.5] * 3])
            q = s.x
            rms = float(np.degrees(np.sqrt(np.mean(s.fun ** 2))))
            hist.append(dict(round=rnd, start_fit_median_deg=e_start, model_fit_rms_deg=rms, q=q.tolist()))
            print(f"round {rnd}: start-fit median {e_start:.2f} deg, after model fit rms {rms:.2f} deg, "
                  f"scales P1 P2 P3 J2r J3r {np.exp(q[:5]).round(3).tolist()}, B/base {(10**q[5:] / B0).round(2).tolist()} ({time.time()-t0:.0f} s)", flush=True)
            json.dump(dict(q=q.tolist(), hist=hist, BASE=BASE.tolist(), B0=B0.tolist(), J1=J1), open("fit_result.json", "w"))
