"""Where did the cart not follow its steps? Extended Kalman (RTS) smoother with the cart acceleration error
as an unknown state.

State s = [phi1..3, w1..3, da]: the arms (absolute angles from hanging) and da = (true cart acceleration) -
(acceleration the step commands give). da is a mean-reverting random process (it can jump when the motor
slips). Measurements: the three arm angles (receiver-time grid). The arms are three accelerometers with known
coupling (Pa_i cos phi_i), so a cart error shows up as a specific, coherent pattern in all three; ordinary
model error is absorbed by process noise on the rates. Integrating the smoothed da gives the speed and
position the cart lost. Run: python cart_smoother.py <run> [params.json]"""
import json, sys
import numpy as np
import rigdata as rd, simfit as sf

DT = rd.DT


def f_batch(P, s, a_cmd, dt, sub=2):
    """Propagate states s (N, 7) over dt with cart accel a_cmd + da (RK2 substeps)."""
    h = dt / sub
    ph, w, da = s[:, 0:3].copy(), s[:, 3:6].copy(), s[:, 6].copy()
    for _ in range(sub):
        a = a_cmd + da
        k1w = sf.accel(P, ph, w, a); k1p = w
        ph2 = ph + 0.5 * h * k1p; w2 = w + 0.5 * h * k1w
        k2w = sf.accel(P, ph2, w2, a); k2p = w2
        ph = ph + h * k2p; w = w + h * k2w
    out = np.empty_like(s)
    out[:, 0:3], out[:, 3:6], out[:, 6] = ph, w, da
    return out


def smooth(D, p, q_w=3.0, q_a=40.0, tau_a=0.15, r_deg=0.08):
    P = p.mats()
    t = D["t"]; n = len(t)
    Df = rd.lowpass(D, 8.0)
    a_cmd = np.nan_to_num(rd.lowpass(D, 20.0)["a"])
    z = D["th"]
    meas_ok = ~D["gap"].any(1) & np.isfinite(z).all(1)
    ns = 7
    phi_a = np.exp(-DT / tau_a)
    Q = np.diag([np.radians(0.01) ** 2] * 3 + [(q_w * DT) ** 2] * 3 + [(q_a * DT) ** 2])
    R = np.eye(3) * np.radians(r_deg) ** 2
    Hm = np.zeros((3, ns)); Hm[:, 0:3] = np.eye(3)
    xs = np.zeros((n, ns)); Ps = np.zeros((n, ns, ns))
    xp_all = np.zeros((n, ns)); Pp_all = np.zeros((n, ns, ns)); F_all = np.zeros((n, ns, ns))
    i0 = int(np.argmax(meas_ok & np.isfinite(Df["w"]).all(1)))
    x = np.r_[Df["th"][i0], Df["w"][i0], 0.0]
    Pc = np.diag([1e-6] * 3 + [0.05] * 3 + [1.0])
    eps = np.r_[[1e-5] * 3, [1e-4] * 3, [1e-3]]
    for i in range(i0, n):
        if i > i0:
            # Jacobian by batched finite differences
            S = np.vstack([x, x + np.diag(eps)])
            Fx = f_batch(P, S, a_cmd[i - 1], DT)
            Fx[:, 6] = S[:, 6] * phi_a
            xp = Fx[0]
            F = ((Fx[1:] - xp) / eps[:, None]).T
            Pp = F @ Pc @ F.T + Q
        else:
            xp, Pp, F = x, Pc, np.eye(ns)
        xp_all[i], Pp_all[i], F_all[i] = xp, Pp, F
        if meas_ok[i]:
            y = z[i] - xp[0:3]
            S_ = Pp[0:3, 0:3] + R
            K = np.linalg.solve(S_, Pp[0:3, :]).T
            x = xp + K @ y
            IKH = np.eye(ns) - K @ Hm
            Pc = IKH @ Pp @ IKH.T + K @ R @ K.T          # Joseph form keeps P positive definite
            Pc = 0.5 * (Pc + Pc.T)
        else:
            x, Pc = xp, Pp
        xs[i], Ps[i] = x, Pc
    # RTS smoother
    xsm = xs.copy(); Psm = Ps.copy()
    for i in range(n - 2, i0 - 1, -1):
        Pp1 = Pp_all[i + 1]
        C = np.linalg.solve(Pp1.T, (Ps[i] @ F_all[i + 1].T).T).T
        xsm[i] = xs[i] + C @ (xsm[i + 1] - xp_all[i + 1])
        Psm[i] = Ps[i] + C @ (Psm[i + 1] - Pp1) @ C.T
        Psm[i] = 0.5 * (Psm[i] + Psm[i].T)
    da = xsm[:, 6]; da_sd = np.sqrt(np.maximum(Psm[:, 6, 6], 0))
    return dict(t=t, da=da, da_sd=da_sd, a_cmd=a_cmd, v_cmd=Df["vf"], ph=xsm[:, 0:3], w=xsm[:, 3:6],
                motion=D["motion"], valid=meas_ok, i0=i0)


def lost_motion(S, tau_v=None):
    """Integrate the smoothed cart acceleration error: speed and position the cart lost."""
    da = np.where(np.isfinite(S["da"]), S["da"], 0.0)
    dv = np.cumsum(da) * DT
    if tau_v:
        lam = np.exp(-DT / tau_v); dv = np.zeros_like(da); acc = 0.0
        for i, v in enumerate(da):
            acc = lam * acc + v * DT; dv[i] = acc
    dx = np.cumsum(dv) * DT
    return dv, dx


if __name__ == "__main__":
    run = sys.argv[1]
    p = sf.Params(); tag = "smooth"
    if len(sys.argv) > 2:
        p = sf.Params(**json.load(open(sys.argv[2]))["params"]); tag = "smoothfit"
    D = rd.load(run, tau=p.v.get("tau", rd.TAU))          # cart lag from the fit (4.6 ms) when given
    S = smooth(D, p)
    np.savez_compressed(f"/tmp/claude-0/rig/ana/{tag}_{run}.npz", **{k: v for k, v in S.items() if isinstance(v, np.ndarray)})
    da = S["da"][S["valid"]]
    print(run, "da: MAD %.3f p99 %.2f max %.2f m/s^2" % (1.4826 * np.median(np.abs(da)), np.percentile(np.abs(da), 99), np.abs(da).max()))
