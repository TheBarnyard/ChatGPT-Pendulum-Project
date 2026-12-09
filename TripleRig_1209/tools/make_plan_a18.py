"""Swing-up plan for the 2026-12-02 three-arm model at the double plans' rig limits [SIM].
usage (needs casadi; cloud/PC, from TripleRig_A18/tools): python3 make_plan_a18.py 4.5   -> plan_4.5.json
Then: python3 make_swing_gains.py plan_4.5.json  (from TripleRig_A18/: python3 tools/make_swing_gains.py tools/plan_4.5.json)"""
import sys, json, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import nlink_cart as nl
from make_swing_gains import A18
T = float(sys.argv[1]); X, V, A, Vtop = 0.25, 0.75, 8.0, 1.0
links = [nl.Link(A18['mass'][i], A18['com'][i], A18['length'][i], A18['inertia'][i], A18['friction'][i]) for i in range(3)]
rig = nl.Rig(links, M=0.969, b_cart=0.5)      # cart values of the RL model params.json (the plan drives the cart by acceleration)
t0 = time.time(); lg = lambda s: print(f'{s} ({time.time()-t0:.0f}s)', flush=True)
loose = (0.6, 2.0, 30.0, 3.0)
first = nl.plan_team(rig, T, *loose, max_iter=3000); lg(f'loose {first["status"]}')
pl = nl.plan_team_homotopy(rig, T, X, V, A, Vtop, start_limits=loose, min_step=1/32, guess=(first['Z'], first['knots']), log=lg)
out = dict(T=T, Z=pl['Z'].tolist(), a=np.asarray(pl['a']).tolist(), peak=pl['peak'], limits=pl.get('limits_reached', pl['limits']),
           lam=pl.get('lam', 1.0), effort=pl['effort'], ok=bool(pl.get('ok', True)))
json.dump(out, open(HERE / f'plan_{T}.json', 'w'))
lg(f"DONE lam {out['lam']} peak {out['peak']}")
