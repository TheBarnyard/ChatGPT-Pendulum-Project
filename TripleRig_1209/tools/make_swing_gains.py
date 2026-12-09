"""Build triple_swingup_A18_<T>s.json for PythonMaster3_swingup_A18.py [SIM-made, runs on the Pi as-is].
usage (cloud/PC, from TripleRig_A18/): python3 tools/make_swing_gains.py tools/plan_4.5.json ['{"SWING_ANGLE_DEG": 3}' out.json]
The plan comes from tools/make_plan_a18.py (nlink_cart.plan_team_homotopy, rig limits X 0.25 m, V 0.75 m/s,
A 8 m/s^2, motor top 1.0 m/s). Gains = the team's swing-up method (swing_sim.build): stair reference,
TV-LQR along the plan (5 deg, 120 deg/s, 0.25 m, 0.3 m/s, accel 5 m/s^2) ending in the balance cost-to-go,
balance LQR 2 deg, 60 deg/s, 0.05 m, 0.3 m/s, accel 1.3, 9 ms; swing observer disturbance 3 rad/s^2."""
import json, sys, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import nlink_cart as nl
import swing_sim as ss
A18 = dict(mass=[0.144615, 0.146834, 0.160037], com=[0.134722, 0.129220, 0.163433],
           inertia=[7.19212e-4, 1.71578e-3, 2.69704e-3], length=[0.2, 0.25, 0.3],
           friction=[1.62994e-4, 1.23589e-4, 1.23589e-4])
def rig_a18():
    return nl.Rig([nl.Link(A18['mass'][i], A18['com'][i], A18['length'][i], A18['inertia'][i], A18['friction'][i]) for i in range(3)])
if __name__ == '__main__':
    pl = json.load(open(sys.argv[1]))
    Z = np.array(pl['Z'])
    t0 = time.time()
    over = json.loads(sys.argv[2]) if len(sys.argv) > 2 else None
    g = ss.build(rig_a18(), Z, settings=over)
    out = dict(meta=dict(T_s=pl['T'], N=len(g['a_ref']), peak=pl['peak'], limits=pl['limits'], lam=pl['lam'],
                         effort=pl['effort'], model=A18, settings=g['settings'], tau_s=g['tau'],
                         made='2026-12-02 make_swing_gains.py (nlink_cart plan_team_homotopy + swing_sim.build)'),
               Z=Z.tolist(), a_ref=np.asarray(g['a_ref']).tolist(),
               Ks=[np.asarray(K).reshape(-1).tolist() for K in g['Ks']], Ls=np.asarray(g['Ls']).tolist(),
               bal_K=np.asarray(g['bal']['K']).reshape(-1).tolist(), bal_L=np.asarray(g['bal']['L']).tolist())
    name = HERE.parent / (sys.argv[3] if len(sys.argv) > 3 else f"triple_swingup_A18_{pl['T']:.1f}s.json")
    json.dump(out, open(name, 'w'))
    print('wrote', name, f'{time.time() - t0:.1f}s', 'Ks', len(out['Ks']), 'x', len(out['Ks'][0]))
