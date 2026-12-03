"""Forward-simulation (output-error) model check and fit, batched over many windows at once.

Model (ratio form, everything / J1, hanging-frame absolute angles phi):
  sum_j Hn_ij [cos(phi_i - phi_j) phi_j'' + sin(phi_i - phi_j) phi_j'^2] + G Pg_i sin(phi_i + d_i)
      - Pa_i cos(phi_i) a + friction_i = 0
  friction: viscous b_i and Coulomb c_i*tanh(rel_i/0.05) on each joint's relative rate (equal and opposite
  on the link below). Cart: v' = (v_sent - v)/tau, v_sent starting at the send time (+ delay).
Each window starts from the measured state (angles; rates from a zero-phase 8 Hz derivative) and is driven by
the cart commands that were really sent; the error is simulated minus measured angle."""
import json, sys
from pathlib import Path
import numpy as np
import rigdata as rd

G = 9.81
H_SUB = 0.002


class Params:
    KEYS = ["H22", "H33", "H12", "H13", "H23", "Pg1", "Pg2", "Pg3", "Pa1", "Pa2", "Pa3",
            "b1", "b2", "b3", "c1", "c2", "c3", "d1", "d2", "d3", "tau", "delay"]

    def __init__(self, **kw):
        self.v = dict(H22=0.907, H33=0.446, H12=0.755, H13=0.335, H23=0.419, Pg1=5.177, Pg2=3.776, Pg3=1.675,
                      Pa1=5.177, Pa2=3.776, Pa3=1.675, b1=0.0104, b2=0.0079, b3=0.0079, c1=0.0, c2=0.0, c3=0.0,
                      d1=0.0, d2=0.0, d3=0.0, tau=0.008, delay=0.0)
        self.v.update(kw)

    def copy(self, **kw):
        p = Params(**self.v); p.v.update(kw); return p

    def mats(self):
        v = self.v
        H = np.array([[1.0, v["H12"], v["H13"]], [v["H12"], v["H22"], v["H23"]], [v["H13"], v["H23"], v["H33"]]])
        return (H, np.array([v["Pg1"], v["Pg2"], v["Pg3"]]), np.array([v["Pa1"], v["Pa2"], v["Pa3"]]),
                np.array([v["b1"], v["b2"], v["b3"]]), np.array([v["c1"], v["c2"], v["c3"]]),
                np.array([v["d1"], v["d2"], v["d3"]]))


def accel(P, ph, w, a):
    """Batched angular accelerations. ph, w: (N, 3); a: (N,)"""
    H, Pg, Pa, b, c, d = P
    D = ph[:, :, None] - ph[:, None, :]
    M = H[None] * np.cos(D)
    S = H[None] * np.sin(D)
    rel = np.c_[w[:, :1], w[:, 1:] - w[:, :-1]]
    fr = b * rel + c * np.tanh(rel / 0.05)                  # torque opposing joint i's relative motion
    tau = -fr.copy()
    tau[:, :-1] += fr[:, 1:]
    rhs = -G * Pg * np.sin(ph + d) + Pa * np.cos(ph) * a[:, None] - np.einsum("nij,nj->ni", S, w ** 2) + tau
    return np.linalg.solve(M, rhs[..., None])[..., 0]


class Windows:
    """Many fixed-length windows from one or more runs, packed for batched simulation on the 10 ms grid."""

    def __init__(self, items, horizon=1.0, step=1.0, select=None, min_motion_deg=3.0, max_rate_deg=None):
        self.horizon = horizon
        n_out = int(round(horizon / rd.DT))
        P0, W0, X0, V0, MEAS, VC, TAG = [], [], [], [], [], [], []
        for D in items:
            Df = rd.lowpass(D, 8.0)
            t = D["t"]
            ok_all = D["valid"]
            i = 20
            while i + n_out + 2 < len(t):
                sl = slice(i, i + n_out + 1)
                good = ok_all[sl].all()
                if good and select is not None:
                    good = select(D, i, n_out)
                if good:
                    meas = D["th"][sl]
                    mot = np.degrees(np.abs(meas - meas[0]).max())
                    rate = np.degrees(np.abs(Df["w"][sl]).max())
                    if mot >= min_motion_deg and (max_rate_deg is None or rate <= max_rate_deg):
                        P0.append(Df["th"][i]); W0.append(Df["w"][i]); X0.append(D["x"][i]); V0.append(D["v"][i])
                        MEAS.append(meas)
                        VC.append(D["vcmd_fn"](t[i] + np.arange(n_out * 5 + 5) * H_SUB))
                        TAG.append((D["name"], float(t[i] - t[0]), str(D["motion"][i])))
                i += max(1, int(round(step / rd.DT)))
        self.ph0, self.w0 = np.array(P0), np.array(W0)
        self.v0 = np.array(V0)
        self.meas = np.array(MEAS)                     # (N, n_out+1, 3)
        self.vc = np.array(VC)                         # (N, substeps) commanded speed at each 2 ms substep
        self.tag = TAG
        self.n_out = n_out

    def __len__(self):
        return len(self.tag)

    def simulate(self, p, idx=None, delay_steps=None):
        idx = np.arange(len(self)) if idx is None else idx
        P = p.mats()
        tau = p.v["tau"]
        dshift = int(round(p.v["delay"] / H_SUB)) if delay_steps is None else delay_steps
        ph, w, v = self.ph0[idx].copy(), self.w0[idx].copy(), self.v0[idx].copy()
        vc = self.vc[idx]
        out = np.empty((len(idx), self.n_out + 1, 3)); out[:, 0] = ph
        sub = int(round(rd.DT / H_SUB))
        k = 0
        for s in range(self.n_out):
            for _ in range(sub):
                j = min(max(k - dshift, 0), vc.shape[1] - 1)
                u = vc[:, j]
                def f(ph_, w_, v_):
                    a = (u - v_) / tau
                    return w_, accel(P, ph_, w_, a), a
                k1 = f(ph, w, v)
                k2 = f(ph + 0.5 * H_SUB * k1[0], w + 0.5 * H_SUB * k1[1], v + 0.5 * H_SUB * k1[2])
                k3 = f(ph + 0.5 * H_SUB * k2[0], w + 0.5 * H_SUB * k2[1], v + 0.5 * H_SUB * k2[2])
                k4 = f(ph + H_SUB * k3[0], w + H_SUB * k3[1], v + H_SUB * k3[2])
                ph = ph + H_SUB / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
                w = w + H_SUB / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
                v = v + H_SUB / 6 * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2])
                k += 1
            out[:, s + 1] = ph
        return out

    def errors(self, p, idx=None):
        idx = np.arange(len(self)) if idx is None else idx
        sim = self.simulate(p, idx)
        e = sim - self.meas[idx]
        return np.degrees(e)


def add_vcmd_fn(D):
    """Commanded-speed lookup in the receiver clock (piecewise constant), for the simulator."""
    d = np.load(rd.NPZ / f"{D['name']}.npz", allow_pickle=True)
    to_r, _ = rd.clock_map(d["t_mono_s"], d["receiver_ms"] / 1000.0)
    send = to_r(d["t_mono_s"] + np.nan_to_num(d["cmd_sent_after_frame_ms"]) / 1000.0 + rd.ARD_DELAY)
    vs = np.nan_to_num(d["v_sent_m_s"])
    ok = np.isfinite(send)
    send, vs = send[ok], vs[ok]
    def fn(t):
        k = np.searchsorted(send, t, side="right") - 1
        return np.where(k >= 0, vs[np.clip(k, 0, len(vs) - 1)], 0.0)
    D["vcmd_fn"] = fn
    return D


def summary(err, horizons=(0.25, 0.5, 1.0, 2.0)):
    out = {}
    n = err.shape[1] - 1
    for h in horizons:
        k = int(round(h / rd.DT))
        if k > n: continue
        out[h] = dict(median_end=np.median(np.abs(err[:, k]), 0).round(2).tolist(),
                      rms_path=np.sqrt((err[:, :k + 1] ** 2).mean((0, 1))).round(2).tolist())
    return out
