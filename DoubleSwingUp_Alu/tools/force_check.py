"""Belt force each plan asks of the cart motor, PLA vs aluminum arm 1 [SIM, estimate].
F = (cart 0.969 kg + rotor 0.19 kg at the belt) * a + d/dt of the arms' horizontal momentum.
Angles from upright, CoM_x = x + c sin(theta) (same convention as f() in the script).
usage: python3 force_check.py <folder with plans>"""
import sys, json, glob, os
import numpy as np
D = sys.argv[1] if len(sys.argv) > 1 else ".."
MC = 0.969 + 0.19
A2 = (0.174025, 0.209476)
ARMS = {"NA": ((0.165400, 0.169095), A2), "ALU": ((0.269794, 0.142231), A2)}
def force(plan, arms):
    d = json.load(open(plan)); z = np.array(d["z"]); dt = d["dt"]
    th1, w1, th2, w2, x, v = z.T
    a = np.gradient(v, dt); al1 = np.gradient(w1, dt); al2 = np.gradient(w2, dt)
    (m1, c1), (m2, c2) = arms; L = 0.2
    h1 = al1 * np.cos(th1) - w1 ** 2 * np.sin(th1)
    h2 = al2 * np.cos(th2) - w2 ** 2 * np.sin(th2)
    F = MC * a + m1 * (a + c1 * h1) + m2 * (a + L * h1 + c2 * h2)
    return np.abs(F).max(), np.abs(a).max(), np.sqrt(np.mean(F ** 2))
for name in ("same_3.0s", "same_3.5s", "whip_3.0s", "whip_3.5s"):
    row = []
    for pre in ("NA", "ALU"):
        p = os.path.join(D, f"double_swingup_{pre}_{name}.json")
        Fm, am, Fr = force(p, ARMS[pre]); row.append(f"{pre}: peak {Fm:5.1f} N (rms {Fr:4.1f}) at plan accel <= {am:4.1f} m/s^2")
    print(f"{name:10s}", " | ".join(row))
# same 16 m/s^2 reversal with arms hanging still (rigid): force ratio
mp = MC + 0.1654 + 0.174; ma = MC + 0.2698 + 0.174
print(f"rigid moving mass PLA {mp:.3f} kg, ALU {ma:.3f} kg (+{100*(ma/mp-1):.1f} %): 16-18 m/s^2 stall -> {16*mp/ma:.1f}-{18*mp/ma:.1f} m/s^2")
