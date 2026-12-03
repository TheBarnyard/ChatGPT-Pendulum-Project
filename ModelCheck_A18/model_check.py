"""How well does the 2026-12-02 three-arm model (the one behind today's triple swing-up plan and gains)
predict the real arms? Replays a PendulumExcite3(_hot) run: from the measured state at each window start,
simulate the model with the cart speeds that were actually sent, compare with the measured angles."""
import csv, gzip, json, math, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "PendulumExcite3" / "tools"))
import nlink_cart as nl

A18 = [(0.144615, 0.134722, 7.19212e-4, 0.2), (0.146834, 0.129220, 1.71578e-3, 0.25), (0.160037, 0.163433, 2.69704e-3, 0.3)]
DAMP = [1.62994e-4, 1.23589e-4, 1.23589e-4]
TAU = 0.008          # stepper speed lag (team stair model)
ARD_DELAY = 0.0015


def make_rig(dscale=(1, 1, 1), iscale=(1, 1, 1), mscale=(1, 1, 1), dc=(0, 0, 0)):
    links = [nl.Link(m * ms, c + d, L, I * isc, b * ds) for (m, c, I, L), b, ds, isc, ms, d in zip(A18, DAMP, dscale, iscale, mscale, dc)]
    r = nl.Rig(links)
    H, p = r.h(), r.p()
    r.h = lambda: H
    r.p = lambda: p
    return r


def load(run):
    f = Path(run) / "samples.csv.gz"
    rows = list(csv.DictReader(gzip.open(f, "rt") if f.exists() else open(Path(run) / "samples.csv")))
    g = lambda k: np.array([float(r[k]) if r[k] not in ("", "None") else np.nan for r in rows])
    t = g("t_run_s")
    d = dict(t=t, vs=g("v_sent_m_s"), cart=g("cart_m"), send=t + np.nan_to_num(g("cmd_sent_after_frame_ms")) / 1000 + ARD_DELAY,
             motion=np.array([r["motion"] for r in rows]), gov=np.array([r["governor"] for r in rows]))
    th = []
    for k in (1, 2, 3):
        a = g(f"arm{k}_abs_deg")
        age = g(f"radio_age_{ {1: 1, 2: 3, 3: 2}[k] }_ms")  # slots 1,3,2
        tk = t - np.nan_to_num(age, nan=3.0) / 1000
        ok = np.isfinite(a)
        tk, a = tk[ok], a[ok]
        o = np.argsort(tk, kind="stable")
        tk, a = tk[o], a[o]
        keep = np.r_[True, np.diff(tk) > 1e-4]
        th.append(np.interp(t, tk[keep], a[keep]))
    d["th"] = np.radians(np.array(th).T)       # from hanging, n x 3
    # rates: quadratic fit over +/-5 frames
    n = len(t)
    w = np.zeros_like(d["th"])
    for i in range(5, n - 5):
        tt = t[i - 5:i + 6] - t[i]
        for k in range(3):
            w[i, k] = np.polyfit(tt, d["th"][i - 5:i + 6, k], 2)[1]
    d["w"] = w
    return d


def simulate(rig, d, i0, n_steps, h=0.002, cart_sign=1.0, delay=0.0, tau=TAU, coulomb=(0, 0, 0)):
    t, send, vs = d["t"], d["send"] + delay, d["vs"] * cart_sign
    z = np.zeros(8)
    z[0:6:2] = np.pi + d["th"][i0]
    z[1:6:2] = d["w"][i0]
    z[6] = d["cart"][i0] * cart_sign
    j = np.searchsorted(send, t[i0]) - 1
    z[7] = vs[j] if j >= 0 else 0.0
    out = [z[0:6:2] - np.pi]
    tc = t[i0]
    for i in range(i0 + 1, i0 + 1 + n_steps):
        while tc < t[i] - 1e-9:
            dt = min(h, t[i] - tc)
            j = np.searchsorted(send, tc + 0.5 * dt) - 1
            vc = vs[j] if j >= 0 else 0.0
            if any(coulomb):
                f = lambda zz: accel_coulomb(rig, zz, (vc - zz[7]) / tau, coulomb)
            else:
                f = lambda zz: nl.accel_dynamics(rig, zz, (vc - zz[7]) / tau)
            k1 = f(z); k2 = f(z + 0.5 * dt * k1); k3 = f(z + 0.5 * dt * k2); k4 = f(z + dt * k3)
            z = z + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
            tc += dt
        out.append(z[0:6:2] - np.pi)
    return np.array(out)


def accel_coulomb(rig, z, a, coulomb):
    """accel_dynamics plus smooth Coulomb friction torque c_i*tanh(w_rel/0.05) at each joint (N m)."""
    n = rig.n
    th, w = z[0:2 * n:2], z[1:2 * n:2]
    H, p = rig.h(), rig.p()
    D = th[:, None] - th[None, :]
    Mq = H * np.cos(D)
    S = H * np.sin(D)
    tau = np.array(nl._friction(rig, w))
    for i in range(n):
        rel = w[i] - (w[i - 1] if i > 0 else 0.0)
        c = coulomb[i] * np.tanh(rel / 0.05)
        tau[i] -= c
        if i > 0:
            tau[i - 1] += c
    rhs = nl.G * p * np.sin(th) - p * np.cos(th) * a - S @ (w**2) + tau
    dw = np.linalg.solve(Mq, rhs)
    out = np.empty_like(z)
    out[0:2 * n:2], out[1:2 * n:2] = w, dw
    out[2 * n], out[2 * n + 1] = z[2 * n + 1], a
    return out


def wrapd(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def windows(d, step_s=0.5, horizon_s=2.0):
    t = d["t"]
    starts = []
    nxt = t[10]
    for i in range(10, len(t) - 400):
        if t[i] >= nxt:
            starts.append(i)
            nxt = t[i] + step_s
    return starts


D = None


def _init(run):
    global D
    D = load(run)


def eval_case(args):
    i0, rigkw, horizon = args
    rigkw = dict(rigkw)
    simkw = {k: rigkw.pop(k) for k in ("cart_sign", "delay", "tau", "coulomb") if k in rigkw}
    rig = make_rig(**rigkw)
    t = D["t"]
    n = int(np.searchsorted(t, t[i0] + horizon) - i0)
    sim = simulate(rig, D, i0, n, **simkw)
    meas = D["th"][i0:i0 + n + 1]
    err = np.degrees(np.abs(wrapd(sim - meas)))
    motion = np.degrees(np.abs(wrapd(meas - meas[0])))
    res = {}
    for hs in (0.1, 0.25, 0.5, 1.0, 2.0):
        m = int(np.searchsorted(t[i0:i0 + n + 1], t[i0] + hs))
        m = min(m, n)
        res[hs] = dict(rms=np.sqrt((err[:m + 1] ** 2).mean(0)).tolist(), end=err[m].tolist(),
                       mot=np.sqrt((motion[:m + 1] ** 2).mean(0)).tolist())
    vmax = float(np.nanmax(np.abs(D["vs"][i0:i0 + n + 1])))
    amp = float(np.degrees(np.abs(D["th"][i0:i0 + n + 1])).max())
    return dict(i0=i0, t0=float(t[i0]), motion=str(D["motion"][i0]), vmax=vmax, amp=amp, res=res)
