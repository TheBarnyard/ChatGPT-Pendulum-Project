"""Triple balance, aluminum arm 1, on the fake rig [SIM]. usage: python3 batch_alu.py (from tools/)"""
import sys, json, time, signal
from multiprocessing import Pool
sys.path.insert(0, '.')
import fake_rig as fr
R = fr.RIG_RADIO
def _alarm(*a): raise TimeoutError()
def case(kw):
    name = kw.pop('name'); signal.signal(signal.SIGALRM, _alarm); signal.alarm(200)
    try: r = fr.run_case(**kw)
    except BaseException as e: r = dict(held=False, stop=[f'harness {type(e).__name__} {e}'])
    signal.alarm(0); return name, r
C = []
def add(name, seeds=(0,), **kw):
    for s in seeds: C.append(dict(name=f'{name} s{s}', seed=s, **kw))
add('script alu | truth alu, clean', args=('--arms', 'alu'), arm3_true='alu', seeds=(0, 1))
add('script alu | truth alu, rig radio', args=('--arms', 'alu'), arm3_true='alu', radio=R, noise=2.0, T_end=40.0, seeds=(0, 1, 2, 3))
add('script new (unchanged) | truth alu, clean', arm3_true='alu', seeds=(0, 1))
add('script new (unchanged) | truth alu, rig radio', arm3_true='alu', radio=R, noise=2.0, T_end=40.0, seeds=(0, 1, 2, 3))
add('script new | truth new, rig radio (baseline)', arm3_true='new', radio=R, noise=2.0, T_end=40.0, seeds=(0, 1, 2, 3))
if __name__ == '__main__':
    t0 = time.time(); out = {}
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as p:
        for name, r in p.imap_unordered(case, C):
            out[name] = r
            print(f"{name:50s} held={r['held']} maxx={r.get('max_x_mm',0):.0f}mm stop={r.get('stop')[:1]}", flush=True)
    json.dump(out, open('batch_alu_results.json', 'w'), indent=1, default=str); print(f'{time.time()-t0:.0f}s')
