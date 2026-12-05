"""Train loop helper (Claude, 2026-12-05, round 14): run with another swing-up plan without touching
model/triple_swingup_plan.json. use_plan('t20_h') makes plan_expert.load_plan (used by PlanExpert AND by the env's
plan inputs) read loop_plans/t20_h.json; use_plan(None) restores the original. Call it before building envs."""
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent


def use_plan(name=None):
    import plan_expert as pe
    if not hasattr(pe, '_orig_load_plan'):
        pe._orig_load_plan = pe.load_plan
    if not name:
        pe.load_plan = pe._orig_load_plan
        return None
    path = Path(name) if str(name).endswith('.json') else ROOT / 'loop_plans' / f'{name}.json'
    if not path.exists():
        raise FileNotFoundError(f'plan {path} not found')

    def _lp(model_dir='model', kind='triple', _p=path):
        doc = json.load(open(_p))
        return np.array(doc['z'], float), np.array(doc['a'], float), float(doc['dt']), doc
    pe.load_plan = _lp
    return path
