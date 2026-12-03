"""Motor drag / lost cart motion from the arms: the arms are an accelerometer.

With the (now well-fitting) model, each arm equation gives the cart acceleration that would produce the
measured arm motion: Pa_i cos(phi_i) a = sum_j Hn_ij[...] + G Pg_i sin(phi_i) + friction_i. A weighted
combination gives a_est(t); the stepper command gives a_cmd(t). Where the cart did not follow its steps,
a_est departs from a_cmd, and the leaky integral of the difference is the speed the cart lost.
Also computes the horizontal force the arms put on the cart (big when they spin) and the force the motor
needed: F = M_eff * a + F_arms."""
import json, sys
import numpy as np
import rigdata as rd, simfit as sf

J1 = 0.015619                 # kg m^2, CAD (three-arm model), arm 1 about its pivot incl. arms 2-3
M_ARMS = 0.4515               # kg, CAD three links
M_CART = 0.91                 # kg, team model cart mass [?]
M_ROTOR = 3.0e-5 / 0.0127 ** 2  # kg, rotor inertia 300 g cm^2 reflected through the 1 in pulley (0.19 kg)
PULLEY_R = 0.0127


def estimate(D, p, fc=10.0):
    Df = rd.lowpass(D, fc)
    H, Pg, Pa, b, c, d = p.mats()
    ph, w, dw, acmd = Df["th"], Df["w"], Df["dw"], Df["a"]
    n = len(ph)
    Dm = ph[:, :, None] - ph[:, None, :]
    lhs = np.einsum("ij,nij,nj->ni", H, np.cos(Dm), dw) + np.einsum("ij,nij,nj->ni", H, np.sin(Dm), w ** 2)
    rel = np.c_[w[:, :1], w[:, 1:] - w[:, :-1]]
    fr = b * rel + c * np.tanh(rel / 0.05)
    tau = -fr.copy(); tau[:, :-1] += fr[:, 1:]
    rhs_no_a = lhs + G_ * Pg * np.sin(ph + d) - tau            # = Pa cos(phi) a
    coef = Pa * np.cos(ph)
    sig = np.array([1.2, 1.1, 0.7])                            # equation noise (rad/s^2, from the LS fit)
    wgt = coef ** 2 / sig ** 2
    a_est = (coef * rhs_no_a / sig ** 2).sum(1) / np.maximum(wgt.sum(1), 1e-9)
    a_se = 1.0 / np.sqrt(np.maximum(wgt.sum(1), 1e-9))
    # arms' horizontal force on the cart (+ = same direction as cart +x), angle-only part and total
    pabs = J1 * Pg
    f_ang = -(pabs * (dw * np.cos(ph) - w ** 2 * np.sin(ph))).sum(1)
    out = dict(t=D["t"], a_cmd=acmd, a_est=a_est, a_se=a_se, v_cmd=Df["vf"], f_arms_angles=f_ang,
               f_motor_cmd=(M_CART + M_ROTOR + M_ARMS) * acmd + f_ang, valid=D["valid"],
               spin=np.degrees(np.abs(w).max(1)), motion=D["motion"], x=D["x"])
    # leaky integral of the acceleration mismatch = speed lost (time constant 0.4 s)
    dt = rd.DT
    lam = np.exp(-dt / 0.4)
    dv = np.zeros(n); acc = 0.0
    diff = np.where(np.isfinite(a_est - acmd) & D["valid"], a_est - acmd, 0.0)
    for i in range(n):
        acc = lam * acc + diff[i] * dt
        dv[i] = acc
    out["dv_lost"] = dv
    return out


G_ = 9.81


def events(E, thr=0.12, min_s=0.05):
    """Spans where the speed mismatch exceeds thr (m/s) for at least min_s."""
    big = np.abs(E["dv_lost"]) > thr
    ev = []
    i = 0
    n = len(big)
    while i < n:
        if big[i]:
            j = i
            while j < n and big[j]:
                j += 1
            if (j - i) * rd.DT >= min_s:
                k = slice(max(0, i - 30), min(n, j + 30))
                ev.append(dict(t0=float(E["t"][i] - E["t"][0]), dur=round((j - i) * rd.DT, 2),
                               peak_dv=round(float(E["dv_lost"][i:j][np.argmax(np.abs(E["dv_lost"][i:j]))]), 3),
                               lost_m=round(float(np.sum(E["dv_lost"][i:j]) * rd.DT), 3),
                               v_cmd=round(float(np.nanmax(np.abs(E["v_cmd"][k]))), 2),
                               a_cmd=round(float(np.nanmax(np.abs(E["a_cmd"][k]))), 1),
                               f_motor=round(float(np.nanmax(np.abs(E["f_motor_cmd"][k]))), 1),
                               f_arms=round(float(np.nanmax(np.abs(E["f_arms_angles"][k]))), 1),
                               spin=round(float(np.nanmax(E["spin"][k]))), motion=str(E["motion"][i])))
            i = j
        else:
            i += 1
    return ev
