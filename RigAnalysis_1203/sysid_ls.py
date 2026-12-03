"""Equation-error (inverse dynamics) identification of the triple pendulum from every rig run.

The arms' equations of motion are linear in the parameters, so with measured angles, rates and angular
accelerations (Savitzky-Golay) and the cart acceleration that the sent commands give, all ~250 000 samples
x 3 equations go into one robust (Huber IRLS) least-squares fit. Everything is divided by J1 = H11 (the
team's ratio form), so the result plugs straight into nlink_cart.Rig.from_ratios.

Unknowns (20): H22 H33 H12 H13 H23 | Pg1-3 (gravity) | Pa1-3 (cart coupling) | b1-3 viscous | c1-3 Coulomb |
D1-3 gravity zero offsets (Pg*delta). Pa/Pg != 1 would mean the cart moves more/less than the step count says.
"""
import json, sys
from pathlib import Path
import numpy as np
import rigdata as rd

G = 9.81
EPS = 0.05          # rad/s, Coulomb smoothing
NAMES = ["H22", "H33", "H12", "H13", "H23", "Pg1", "Pg2", "Pg3", "Pa1", "Pa2", "Pa3",
         "b1", "b2", "b3", "c1", "c2", "c3", "D1", "D2", "D3"]
A18 = [(0.144615, 0.134722, 7.19212e-4, 0.2), (0.146834, 0.129220, 1.71578e-3, 0.25), (0.160037, 0.163433, 2.69704e-3, 0.3)]
DAMP_A18 = [1.62994e-4, 1.23589e-4, 1.23589e-4]


def a18_ratios():
    m = [l[0] for l in A18]; c = [l[1] for l in A18]; I = [l[2] for l in A18]; L = [l[3] for l in A18]
    p = [m[0] * c[0] + L[0] * (m[1] + m[2]), m[1] * c[1] + L[1] * m[2], m[2] * c[2]]
    H11 = I[0] + m[0] * c[0] ** 2 + L[0] ** 2 * (m[1] + m[2])
    H22 = I[1] + m[1] * c[1] ** 2 + L[1] ** 2 * m[2]
    H33 = I[2] + m[2] * c[2] ** 2
    r = dict(J1=H11, H22=H22 / H11, H33=H33 / H11, H12=L[0] * p[1] / H11, H13=L[0] * p[2] / H11,
             H23=L[1] * p[2] / H11, Pg1=p[0] / H11, Pg2=p[1] / H11, Pg3=p[2] / H11)
    r.update(Pa1=r["Pg1"], Pa2=r["Pg2"], Pa3=r["Pg3"], b1=DAMP_A18[0] / H11, b2=DAMP_A18[1] / H11,
             b3=DAMP_A18[2] / H11, c1=0.0, c2=0.0, c3=0.0, D1=0.0, D2=0.0, D3=0.0)
    return r


def rows(D, mask=None):
    """Regressor matrices for the three equations: returns (X[3, n, 20], y[3, n])."""
    ok = D["valid"] if mask is None else (D["valid"] & mask)
    ph, w, dw, a = D["th"][ok], D["w"][ok], D["dw"][ok], D["a"][ok]
    n = len(a)
    rel = np.c_[w[:, 0], w[:, 1] - w[:, 0], w[:, 2] - w[:, 1]]
    th_ = np.tanh(rel / EPS)
    c = lambda i, j: np.cos(ph[:, i] - ph[:, j])
    s = lambda i, j: np.sin(ph[:, i] - ph[:, j])
    term = lambda i, j: c(i, j) * dw[:, j] + s(i, j) * w[:, j] ** 2
    X = np.zeros((3, n, 20)); y = np.zeros((3, n))
    k = {nm: i for i, nm in enumerate(NAMES)}
    # equation 1 (H11 = 1 on the right-hand side)
    y[0] = -dw[:, 0]
    X[0, :, k["H12"]] = term(0, 1); X[0, :, k["H13"]] = term(0, 2)
    # equation 2
    X[1, :, k["H12"]] = term(1, 0); X[1, :, k["H22"]] = dw[:, 1]; X[1, :, k["H23"]] = term(1, 2)
    # equation 3
    X[2, :, k["H13"]] = term(2, 0); X[2, :, k["H23"]] = term(2, 1); X[2, :, k["H33"]] = dw[:, 2]
    for i in range(3):
        X[i, :, k[f"Pg{i+1}"]] = G * np.sin(ph[:, i])
        X[i, :, k[f"D{i+1}"]] = G * np.cos(ph[:, i])
        X[i, :, k[f"Pa{i+1}"]] = -np.cos(ph[:, i]) * a
        X[i, :, k[f"b{i+1}"]] = rel[:, i]
        X[i, :, k[f"c{i+1}"]] = th_[:, i]
        if i < 2:
            X[i, :, k[f"b{i+2}"]] = -rel[:, i + 1]
            X[i, :, k[f"c{i+2}"]] = -th_[:, i + 1]
    return X, y, ok


def residuals(theta, X, y):
    return np.einsum("enp,p->en", X, theta) - y


def fit(Xs, ys, fixed=None, huber=2.0, iters=12, sigma=None):
    """Stack the equations (weights 1/sigma_e), Huber IRLS. fixed = {name: value} pins parameters."""
    X = np.concatenate(Xs, axis=1); y = np.concatenate(ys, axis=1)
    free = [i for i, nm in enumerate(NAMES) if not fixed or nm not in fixed]
    theta = np.zeros(len(NAMES))
    if fixed:
        for nm, v in fixed.items():
            theta[NAMES.index(nm)] = v
    yy = y - np.einsum("enp,p->en", X[:, :, [i for i in range(len(NAMES)) if i not in free]],
                       theta[[i for i in range(len(NAMES)) if i not in free]])
    if sigma is None:     # equation scales from the CAD model's residuals, then FIXED (eq 2/3 are homogeneous)
        ref = np.array([a18_ratios()[nm] for nm in NAMES])
        r0 = residuals(ref, X, y)
        sigma = [1.4826 * np.median(np.abs(r0[e])) for e in range(3)]
    sig = np.asarray(sigma, float)
    wts = np.ones_like(y)
    for it in range(iters):
        A = (X[:, :, free] * (wts / sig[:, None])[:, :, None]).reshape(-1, len(free))
        b = (yy * wts / sig[:, None]).reshape(-1)
        sol, *_ = np.linalg.lstsq(A, b, rcond=None)
        theta[free] = sol
        r = residuals(theta, X, y)
        mad = np.array([1.4826 * np.median(np.abs(r[e])) for e in range(3)])
        z = np.abs(r) / (huber * mad[:, None])
        wts = np.sqrt(np.where(z <= 1, 1.0, 1.0 / np.maximum(z, 1e-12)))
    # parameter standard errors (Huber weights, sandwich-free approximation)
    A = (X[:, :, free] * (wts / sig[:, None])[:, :, None]).reshape(-1, len(free))
    cov = np.linalg.pinv(A.T @ A)
    se = np.zeros(len(NAMES)); se[free] = np.sqrt(np.diag(cov))
    r = residuals(theta, X, y)
    return dict(theta=theta, se=se, sigma=sig, mad=mad, rms=np.sqrt((r ** 2).mean(1)), n=X.shape[1])


def table(res, ref=None):
    out = []
    for i, nm in enumerate(NAMES):
        line = f"{nm:5s} {res['theta'][i]:+10.5f} +/- {res['se'][i]:.5f}"
        if ref is not None:
            rv = ref[nm]
            line += f"   A18 {rv:+10.5f}" + (f"   ratio {res['theta'][i] / rv:6.3f}" if abs(rv) > 1e-9 else "")
        out.append(line)
    return "\n".join(out)


if __name__ == "__main__":
    runs = sys.argv[1].split(",") if len(sys.argv) > 1 else rd.RUNS
    Xs, ys = [], []
    for r in runs:
        D = rd.load(r)
        moving = np.abs(D["w"]).max(1) > np.radians(2)            # skip samples with the arms at rest
        X, y, ok = rows(D, moving)
        Xs.append(X); ys.append(y)
        print(r, X.shape[1], flush=True)
    res = fit(Xs, ys)
    ref = a18_ratios()
    print(table(res, ref))
    print("eq scale", res["sigma"], "residual MAD", res["mad"], "rms", res["rms"], "n", res["n"])
    ref_t = np.array([ref[nm] for nm in NAMES])
    X = np.concatenate(Xs, axis=1); y = np.concatenate(ys, axis=1)
    r0 = residuals(ref_t, X, y)
    print("A18 residual MAD", [1.4826 * np.median(np.abs(r0[e])) for e in range(3)], "rms", np.sqrt((r0 ** 2).mean(1)))
    json.dump(dict(names=NAMES, theta=res["theta"].tolist(), se=res["se"].tolist(), runs=runs), open("/tmp/claude-0/rig/ana/ls_fit.json", "w"), indent=1)
