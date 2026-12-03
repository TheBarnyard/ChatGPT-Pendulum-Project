"""Scan every run for times the cart did not follow its commanded motion (smoother da), and describe each event.

Uses smoothfit_<run>.npz (cart_smoother.py with the fitted model). An event = the cart's speed error (leaky
integral of da, tau 0.4 s) beyond THR m/s for >= 40 ms with the arms' evidence consistent. For each event:
time, motion, commanded speed/accel around it, direction relative to the command (lag = cart moved less than
commanded), arm spin, the horizontal force the arms put on the cart, the motor force the command needed,
cart position, and the forward-simulation check (arm error with the commanded cart vs the corrected cart).
Usage: python drag_scan.py [thr]"""
import json, sys
import numpy as np
import rigdata as rd, simfit as sf, cart_smoother as cs

ANA = "/tmp/claude-0/rig/ana"
RUNS = ["excite_20261202_175048", "hot_20261202_181835", "hot_20261203_151458", "hot_20261203_152547",
        "accel_20261203_152430"]
J1 = 0.015619; M_CART = 0.91; M_ARMS = 0.4515; M_ROTOR = 3.0e-5 / 0.0127 ** 2
DT = rd.DT


def leaky(x, tau):
    lam = np.exp(-DT / tau); out = np.zeros_like(x); acc = 0.0
    for i, v in enumerate(x):
        acc = lam * acc + v * DT; out[i] = acc
    return out


def fwd_check(P, S, a_cmd, i0, i1):
    """Forward-simulate the arms from the smoothed state at i0 with the commanded cart and with the corrected
    cart (a_cmd + da). Returns RMS and max arm error (deg) against the measured angles for both."""
    z = S["z"]
    res = {}
    for lab, acc in (("cmd", a_cmd), ("corr", a_cmd + S["da"])):
        s = np.r_[S["ph"][i0], S["w"][i0], 0.0][None, :]
        err = []
        for i in range(i0, i1):
            s = cs.f_batch(P, s, acc[i], DT)
            if np.isfinite(z[i + 1]).all():
                err.append(np.degrees(s[0, 0:3] - z[i + 1]))
        e = np.array(err)
        res[lab] = (float(np.sqrt((e ** 2).mean())), float(np.abs(e).max()))
    return res


def scan(run, p, thr=0.08):
    S = dict(np.load(f"{ANA}/smoothfit_{run}.npz", allow_pickle=True))
    D = rd.load(run, tau=p.v["tau"])
    P = p.mats()
    S["z"] = D["th"]
    t = S["t"] - S["t"][0]
    ok = S["valid"] & (D["stopping"] < 0.5)
    da = np.where(ok, S["da"], 0.0)
    a_cmd = S["a_cmd"]; v_cmd = S["v_cmd"]
    spin = np.degrees(np.abs(S["w"]).max(1))
    swing = np.degrees(np.abs(S["ph"]).max(1))
    dv = leaky(da, 0.4)
    # arms' horizontal force on the cart (absolute-angle form, + along cart +x) and the motor force needed
    H, Pg, Pa, b, c, d = P
    ph, w = S["ph"], S["w"]
    dw = np.gradient(w, DT, axis=0)
    f_arms = -(J1 * Pa * (dw * np.cos(ph) - w ** 2 * np.sin(ph))).sum(1)
    a_act = a_cmd + da
    f_motor = (M_CART + M_ROTOR + M_ARMS) * a_act + f_arms   # belt force the motor delivered (actual motion)
    f_need = (M_CART + M_ROTOR + M_ARMS) * a_cmd + f_arms    # what the command would have needed
    big = np.abs(dv) > thr
    ev = []
    i, n = 0, len(t)
    while i < n:
        if not big[i]:
            i += 1; continue
        j = i
        while j < n and big[j]:
            j += 1
        if (j - i) * DT >= 0.04:
            k0 = max(0, i - 50); k1 = min(n - 1, j + 10)
            ipk = i + int(np.argmax(np.abs(dv[i:j])))
            # onset: last time before the event where |dv| was below thr/3
            k = i
            while k > 0 and abs(dv[k]) > thr / 3:
                k -= 1
            seg = slice(k, j)
            am = a_cmd[seg]; dam = da[seg]
            lag = float(-np.sum(dam * np.sign(am)) * DT)          # >0: cart moved less than commanded
            fc = fwd_check(P, S, a_cmd, max(0, k - 5), min(n - 2, j + 30))
            ev.append(dict(run=run, t=round(float(t[k]), 2), dur=round((j - k) * DT, 2),
                           dv_peak=round(float(dv[ipk]), 3), lag_mps=round(lag, 3),
                           v_cmd_max=round(float(np.nanmax(np.abs(v_cmd[k0:k1]))), 2),
                           a_cmd_max=round(float(np.nanmax(np.abs(a_cmd[k0:k1]))), 1),
                           a_cmd_at=round(float(a_cmd[k]), 1), v_cmd_at=round(float(v_cmd[k]), 2),
                           spin=int(np.nanmax(spin[k0:k1])), swing=int(np.nanmax(swing[k0:k1])),
                           f_arms=round(float(np.nanmax(np.abs(f_arms[k0:k1]))), 1),
                           f_need=round(float(np.nanmax(np.abs(f_need[k0:k1]))), 1),
                           x=round(float(D["x"][k]), 3), motion=str(S["motion"][k]),
                           governor=int(D["governor"][k] > 0.5),
                           err_cmd=[round(v, 1) for v in fc["cmd"]], err_corr=[round(v, 1) for v in fc["corr"]]))
        i = j
    stats = dict(run=run, n_valid=int(ok.sum()), da_mad=round(float(1.4826 * np.median(np.abs(da[ok]))), 3),
                 dv_noise_p99=round(float(np.percentile(np.abs(dv[ok & (spin < 200)]), 99)), 3))
    return ev, stats, dict(t=t, dv=dv, da=da, a_cmd=a_cmd, v_cmd=v_cmd, spin=spin, f_arms=f_arms,
                           f_motor=f_motor, f_need=f_need, ok=ok, x=D["x"], swing=swing)


if __name__ == "__main__":
    thr = float(sys.argv[1]) if len(sys.argv) > 1 else 0.08
    p = sf.Params(**json.load(open(f"{ANA}/oe_fit.json"))["params"])
    allev, allst = [], []
    for run in RUNS:
        ev, st, arr = scan(run, p, thr)
        np.savez_compressed(f"{ANA}/dragscan_{run}.npz", **arr)
        allev += ev; allst.append(st)
        print(json.dumps(st), flush=True)
        for e in ev:
            print("  ", json.dumps(e), flush=True)
    json.dump(dict(events=allev, stats=allst, thr=thr), open(f"{ANA}/drag_events.json", "w"), indent=1)
