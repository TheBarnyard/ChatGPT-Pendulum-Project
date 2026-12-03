"""Rig run -> clean, time-aligned arrays for system identification.

Time base = the receiver ESP32 clock (receiver_ms), which has no USB/Pi jitter. Every joint angle is placed at
its own sample time (receiver_ms - radio_age of its slot) and interpolated onto a uniform 100 Hz grid.
Joint angles: q1 = slot 1 (arm 1), q2 = slot 2 (joint 2), q3 = slot 3 (joint 3); absolute arm angles from
hanging are the cumulative sums (arm1 = q1, arm2 = q1 + q2, arm3 = q1 + q2 + q3).
NOTE (found 2026-12-03 from these logs): the excite/TripleRig scripts assumed slots 1,3,2, so the LOGGED
arm2_abs_deg is arm1 + joint 3 (wrong); arm3_abs_deg (sum of all three) and the raw/unwrapped slots are right.
With slots 1,2,3 the three-arm model fits the free swings ~15x better (sysid notes in README).
Cart: the speed each timer command gives (v_sent) starts at the Pi send time (+ Arduino delay), mapped into
the receiver clock, through a first-order stepper lag; position, speed and acceleration on the same grid.
Derivatives of angles and cart position use the same Savitzky-Golay filter so they stay consistent."""
from pathlib import Path
import numpy as np
from scipy.signal import savgol_coeffs, lfilter

NPZ = Path("/tmp/claude-0/rig/ana/npz")
DT = 0.01
ARD_DELAY = 0.0015
TAU = 0.008
SLOT_OF_JOINT = (1, 2, 3)


def clock_map(tp, tr):
    """Fit receiver time = a * Pi time + b (robust; frame latency varies by a few ms)."""
    ok = np.isfinite(tp) & np.isfinite(tr)
    x, y = tp[ok], tr[ok]
    keep = np.ones(len(x), bool)
    for _ in range(4):
        a, b = np.polyfit(x[keep] - x[0], y[keep], 1)
        r = y - (a * (x - x[0]) + b)
        # latency is one-sided: keep the faster frames (lower residual band)
        lo, hi = np.percentile(r[keep], [2, 60])
        keep = (r >= lo) & (r <= hi)
    a, b = np.polyfit(x[keep] - x[0], y[keep], 1)
    x0 = x[0]
    return lambda t: a * (t - x0) + b, a


def sg(y, deriv, window=11, poly=3, dt=DT):
    c = savgol_coeffs(window, poly, deriv=deriv, delta=dt, use="conv")
    out = np.convolve(y, c, mode="same")
    h = window // 2
    out[:h] = np.nan
    out[-h:] = np.nan
    return out


def load(name, window=11, tau=TAU, ard_delay=ARD_DELAY, cart_delay=0.0):
    d = np.load(NPZ / f"{name}.npz", allow_pickle=True)
    tp = d["t_mono_s"]
    tr = d["receiver_ms"] / 1000.0
    # receiver clock should be monotonic; guard against a reset
    to_r, drift = clock_map(tp, tr)
    t0 = np.nanmin(tr)
    tg = np.arange(np.ceil(t0 / DT) * DT, np.nanmax(tr), DT)
    n = len(tg)
    q = np.full((n, 3), np.nan)
    gap = np.zeros((n, 3), bool)
    for j, slot in enumerate(SLOT_OF_JOINT):
        st = d[f"status_{slot}"]
        age = d[f"radio_age_{slot}_ms"]
        u = d[f"unwrapped_{slot}_deg"]
        ok = (st == "valid") & np.isfinite(u) & np.isfinite(age) & (age < 1000) & np.isfinite(tr)
        ts = tr[ok] - age[ok] / 1000.0
        uu = np.radians(u[ok])
        o = np.argsort(ts, kind="stable")
        ts, uu = ts[o], uu[o]
        keep = np.r_[True, np.diff(ts) > 5e-4]
        ts, uu = ts[keep], uu[keep]
        q[:, j] = np.interp(tg, ts, uu, left=np.nan, right=np.nan)
        # no new sample within 35 ms of a grid point -> gap
        k = np.searchsorted(ts, tg)
        prev = ts[np.clip(k - 1, 0, len(ts) - 1)]
        nxt = ts[np.clip(k, 0, len(ts) - 1)]
        gap[:, j] = (nxt - prev > 0.035) | (k == 0) | (k >= len(ts))
    th = np.cumsum(q, axis=1)                                 # absolute arm angles from hanging
    # cart: piecewise-constant v_sent from each send time (receiver clock), then first-order lag
    send = to_r(tp + np.nan_to_num(d["cmd_sent_after_frame_ms"]) / 1000.0 + ard_delay) + cart_delay
    vs = np.nan_to_num(d["v_sent_m_s"])
    okc = np.isfinite(send)
    send, vs = send[okc], vs[okc]
    fine = np.arange(tg[0] - 0.05, tg[-1] + 0.05, 0.0005)
    k = np.searchsorted(send, fine, side="right") - 1
    vcmd = np.where(k >= 0, vs[np.clip(k, 0, len(vs) - 1)], 0.0)
    alpha = 1 - np.exp(-0.0005 / tau)
    v = lfilter([0.0, alpha], [1.0, -(1.0 - alpha)], vcmd)
    x = np.cumsum(v) * 0.0005
    x += np.interp(fine[0], to_r(tp), np.nan_to_num(d["cart_m"]))
    xg = np.interp(tg, fine, x)
    vg = np.interp(tg, fine, v)
    ag_true = np.interp(tg, fine, np.gradient(v, 0.0005))
    vcmd_g = np.interp(tg, fine, vcmd)
    # labels on the grid (nearest frame in receiver time)
    tri = to_r(tp)
    idx = np.clip(np.searchsorted(tri, tg), 0, len(tp) - 1)
    out = dict(name=name, t=tg, q=q, th=th, gap=gap, x=xg, v=vg, a_lag=ag_true, vcmd=vcmd_g,
               motion=d["motion"][idx], segment=d["segment"][idx], governor=d["governor"][idx],
               stopping=d["stopping"][idx], drift_ppm=(drift - 1) * 1e6, frame_idx=idx)
    out["w"] = np.stack([sg(th[:, j], 1, window) for j in range(3)], 1)
    out["dw"] = np.stack([sg(th[:, j], 2, window) for j in range(3)], 1)
    out["a"] = sg(xg, 2, window)
    out["xs"] = sg(xg, 0, window)
    bad = gap.any(1).astype(float)
    badw = np.convolve(bad, np.ones(window), mode="same") > 0
    out["valid"] = (~badw) & np.isfinite(out["dw"]).all(1) & np.isfinite(out["a"]) & (out["stopping"] < 0.5)
    return out


RUNS = ["excite_20261202_175009", "excite_20261202_175048", "hot_20261202_181835", "hot_20261203_151404",
        "hot_20261203_151458", "accel_20261203_152335", "accel_20261203_152430", "hot_20261203_152547"]


def lowpass(D, fc=5.0, order=4):
    """Zero-phase Butterworth low-pass of the arm angles and the cart position (gaps bridged linearly), then
    central differences. Same filter on both, so the cart acceleration matches the arm accelerations."""
    from scipy.signal import butter, filtfilt
    th = D["th"].copy()
    for j in range(3):
        m = np.isfinite(th[:, j])
        th[~m, j] = np.interp(np.where(~m)[0], np.where(m)[0], th[m, j])
    b, a = butter(order, fc / (0.5 / DT))
    thf = filtfilt(b, a, th, axis=0)
    xf = filtfilt(b, a, D["x"])
    w = np.gradient(thf, DT, axis=0)
    dw = np.gradient(w, DT, axis=0)
    v = np.gradient(xf, DT)
    acc = np.gradient(v, DT)
    out = dict(D)
    out.update(th=thf, w=w, dw=dw, a=acc, vf=v, fc=fc)
    return out
