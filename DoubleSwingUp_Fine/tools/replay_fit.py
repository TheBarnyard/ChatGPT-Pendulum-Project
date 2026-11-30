"""Replay a rig CSV's cart motion (Mega step counts) through the arm model and compare with the
measured arm angles during the first part of the swing. Fits a cart-motion scale s (1 = cart moved
as counted) and a delay. usage: python3 replay_fit.py <script.py> <run.csv> [seconds=0.6] [model=new|fit]"""
import csv, importlib.util, math, sys
import numpy as np
spec = importlib.util.spec_from_file_location("m", sys.argv[1]); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
T_WIN = float(sys.argv[3]) if len(sys.argv) > 3 else 0.6
if len(sys.argv) > 4 and sys.argv[4] == "fit":
    m.SYSID_RATIOS = m.FIT_RATIOS
r = m.arm_ratios()
rows = list(csv.DictReader(open(sys.argv[2])))
t0 = [float(x["elapsed_s"]) for x in rows if x["record_type"] == "swing"][0]
smp = [x for x in rows if x["record_type"] == "sample"]
def fl(v):
    try: return float(v)
    except: return float("nan")
t = np.array([float(x["elapsed_s"]) - t0 for x in smp])
xc = np.array([fl(x["cart_m"]) for x in smp])
th1 = np.array([fl(x["measured_angle_1_rad"]) for x in smp])
th2 = np.array([fl(x["measured_angle_2_rad"]) for x in smp])
sel = (t >= -0.05) & (t <= T_WIN)
t, xc, th1, th2 = t[sel], xc[sel], th1[sel], th2[sel]
# cart speed staircase from Mega counts on a 10 ms grid
g = np.arange(-0.05, T_WIN, 0.005)
xg = np.interp(g, t, xc)
vg = np.gradient(xg, g)
def sim(s, d):
    z = np.array([math.pi, 0.0, math.pi, 0.0, 0.0, 0.0])
    out = []; vprev = 0.0
    for i, tt in enumerate(g):
        v = s * np.interp(tt - d, g, vg)
        z = m.kick(z, v - vprev, r); vprev = v
        out.append(z.copy())
        z = m.coast(z, 0.005, r, n=1)
    out = np.array(out)
    return np.interp(t, g, out[:, 0]), np.interp(t, g, out[:, 2])
def err(s, d):
    a1, a2 = sim(s, d)
    e1 = np.array([m.wrap(x) for x in th1 - a1]); e2 = np.array([m.wrap(x) for x in th2 - a2])
    ok = ~np.isnan(e1) & ~np.isnan(e2)
    return math.degrees(math.sqrt(np.mean(e1[ok] ** 2 + e2[ok] ** 2) / 2))
best = min(((err(s, d), s, d) for s in np.arange(0.0, 1.61, 0.05) for d in (0.0, 0.01, 0.02, 0.04, 0.08)))
print(f"{sys.argv[2].split('/')[-1]}: model {'fit' if m.SYSID_RATIOS else 'new'}, window {T_WIN} s")
print(f"  rms error if cart moved as counted (s=1, d=0): {err(1.0, 0.0):.1f} deg; arms not moving at all (s=0): {err(0.0, 0.0):.1f} deg")
print(f"  best: s={best[1]:.2f}, delay {best[2]*1000:.0f} ms -> {best[0]:.1f} deg")
a1, a2 = sim(1.0, 0.0); b1, b2 = sim(best[1], best[2])
for k in range(0, len(t), max(1, len(t) // 12)):
    print(f"  t={t[k]:5.2f} cart {xc[k]*1000:6.0f} mm | arm1 meas {math.degrees(m.wrap(th1[k]-math.pi)):6.1f} sim(s=1) {math.degrees(m.wrap(a1[k]-math.pi)):6.1f} best {math.degrees(m.wrap(b1[k]-math.pi)):6.1f} | arm2 meas {math.degrees(m.wrap(th2[k]-math.pi)):6.1f} sim(s=1) {math.degrees(m.wrap(a2[k]-math.pi)):6.1f} best {math.degrees(m.wrap(b2[k]-math.pi)):6.1f}")
