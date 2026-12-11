"""Pi-format plan + gains (for PythonMaster3_swingup_1209.py --plan ... --any-model) from a train-loop rig plan
(TrainLoop/plans/*.json, made 2026-12-05 with the 12-03 rig-fitted model). usage:
python3 tools/make_pi_plan_from_loop.py <loop_plan.json> <out.json> ['{"SWING_CART_M": 0.10}']"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import nlink_cart as nl
import swing_sim as ss
src = json.load(open(sys.argv[1]))
over = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
arms = src['model_arms']
model = dict(mass=[a['mass'] for a in arms], com=[a['com_along'] for a in arms], inertia=[a['I_swing'] for a in arms],
             length=[a['length'] for a in arms], friction=list(src['model_joint_damping']))
rig = nl.Rig([nl.Link(model['mass'][i], model['com'][i], model['length'][i], model['inertia'][i], model['friction'][i]) for i in range(3)])
Z = np.array(src['z']).T
g = ss.build(rig, Z, settings=over)
lim = src['limits']
out = dict(meta=dict(T_s=src['T'], N=len(g['a_ref']), peak=dict(x=src['peak']['track_m'], v=src['peak']['speed_m_s'], a=src['peak']['accel_m_s2']),
                     limits=lim, lam=1.0, effort=src['effort'], model=model, settings=g['settings'], tau_s=g['tau'],
                     source=Path(sys.argv[1]).name, made='2026-12-11 make_pi_plan_from_loop.py (train-loop rig plan + swing_sim.build)'),
           Z=Z.tolist(), a_ref=np.asarray(g['a_ref']).tolist(),
           Ks=[np.asarray(K).reshape(-1).tolist() for K in g['Ks']], Ls=np.asarray(g['Ls']).tolist(),
           bal_K=np.asarray(g['bal']['K']).reshape(-1).tolist(), bal_L=np.asarray(g['bal']['L']).tolist())
json.dump(out, open(sys.argv[2], 'w'))
print('wrote', sys.argv[2], 'N', out['meta']['N'], 'bal_K', np.round(out['bal_K'], 1))
