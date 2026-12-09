"""Triple swing-up (PythonMaster3_swingup_A18.py) on the fake rig [SIM]. usage: python3 batch_swing_a18.py [procs]"""
import sys, json, time, signal
from multiprocessing import Pool
sys.path.insert(0, '.')
import fake_rig as fr
import fake_rig_swing as fs
R = fr.RIG_RADIO
def _alarm(*a): raise TimeoutError()
def case(kw):
    name = kw.pop('name'); signal.signal(signal.SIGALRM, _alarm); signal.alarm(900)
    try: r = fs.run_swing(**kw)
    except BaseException as e: r = dict(held=False, caught=False, stop=[f'harness {type(e).__name__} {e}'])
    signal.alarm(0); return name, r
C = []
def add(name, seeds=(0,), **kw):
    for s in seeds: C.append(dict(name=f'{name} s{s}', seed=s, **kw))
RN = dict(radio=R, noise=2.0)
add('clean', T_end=20.0)
add('rig radio', seeds=(0, 1, 2, 3, 4, 5), T_end=20.0, **RN)
add('rig radio, fine timing', seeds=(0, 1), T_end=20.0, args=('--fine-timing',), **RN)
for nm, sc in (('mass +5%', {i: {'m': 1.05} for i in range(3)}), ('mass -5%', {i: {'m': 0.95} for i in range(3)}),
               ('inertia +10%', {i: {'I': 1.10} for i in range(3)}), ('inertia -10%', {i: {'I': 0.90} for i in range(3)}),
               ('arm 3 CoM +5 mm', {2: {'c': 0.005}}), ('arm 2 CoM -5 mm', {1: {'c': -0.005}})):
    add(f'rig radio, {nm}', seeds=(0, 1), T_end=20.0, scale=sc, **RN)
add('rig radio, +3 ms delay', seeds=(0, 1), T_end=20.0, extra_delay=0.003, **RN)
add('rig radio, encoder zero err 0.5/0.3/-0.3 deg', seeds=(0, 1), T_end=20.0, enc_err_deg=(0.5, 0.3, -0.3), **RN)
add('rig radio, arms 1 deg off hanging', seeds=(0,), T_end=20.0, start_off_deg=(1.0, -0.5, 0.5), **RN)
if __name__ == '__main__':
    t0 = time.time(); out = {}
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as p:
        for name, r in p.imap_unordered(case, C):
            out[name] = r
            print(f"{name:52s} caught={r.get('caught')} held={r['held']} acc={r.get('max_cmd_acc',0):.1f} maxx={r.get('max_x_mm',0):.0f}mm stop={r.get('stop')[:1]}", flush=True)
    json.dump(out, open('batch_swing_a18_results.json', 'w'), indent=1, default=str); print(f'{time.time()-t0:.0f}s')
