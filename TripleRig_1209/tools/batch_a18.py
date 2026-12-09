"""Triple balance, a18 three-arm model, on the fake rig [SIM]. usage: python3 batch_a18.py [procs] (from tools/)"""
import sys, json, time, signal
from multiprocessing import Pool
sys.path.insert(0, '.')
import fake_rig as fr
R = fr.RIG_RADIO
def _alarm(*a): raise TimeoutError()
def case(kw):
    name = kw.pop('name'); signal.signal(signal.SIGALRM, _alarm); signal.alarm(400)
    try: r = fr.run_case(**kw)
    except BaseException as e: r = dict(held=False, stop=[f'harness {type(e).__name__} {e}'])
    signal.alarm(0); return name, r
C = []
def add(name, seeds=(0,), **kw):
    for s in seeds: C.append(dict(name=f'{name} s{s}', seed=s, arm3_true='a18', **kw))
CD = ('--countdown', '3')
add('a18 clean', args=CD, seeds=(0,))
add('a18 rig radio', args=CD, radio=R, noise=2.0, T_end=40.0, seeds=(0, 1, 2, 3))
add('a18 rig radio, truth mass/I +15%', args=CD, radio=R, noise=2.0, T_end=40.0, seeds=(0, 1),
    scale={0: {'m': 1.15, 'I': 1.15}, 1: {'m': 1.15, 'I': 1.15}, 2: {'m': 1.15, 'I': 1.15}})
add('a18 rig radio, truth mass/I -15%', args=CD, radio=R, noise=2.0, T_end=40.0, seeds=(0, 1),
    scale={0: {'m': 0.85, 'I': 0.85}, 1: {'m': 0.85, 'I': 0.85}, 2: {'m': 0.85, 'I': 0.85}})
add('a18 rig radio, truth CoM +10mm (arms 2,3)', args=CD, radio=R, noise=2.0, T_end=40.0, seeds=(0, 1),
    scale={1: {'c': 0.010}, 2: {'c': 0.010}})
add('a18 rig radio, enc err 1/0.5/0.5 deg', args=CD, radio=R, noise=2.0, T_end=40.0, seeds=(0, 1), enc_err_deg=(1.0, 0.5, -0.5))
add('a18 rig radio, release 0.10 s', args=CD, radio=R, noise=2.0, T_end=40.0, seeds=(0, 1), release_s=0.10)
add('a18 rig radio, stall 18', args=CD, radio=R, noise=2.0, T_end=40.0, seeds=(0,), stall_accel=18.0)
if __name__ == '__main__':
    t0 = time.time(); out = {}
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as p:
        for name, r in p.imap_unordered(case, C):
            out[name] = r
            print(f"{name:50s} held={r['held']} maxx={r.get('max_x_mm',0):.0f}mm maxth={r.get('max_th_deg',0):.1f} stall={r.get('stalled')} stop={r.get('stop')[:1]}", flush=True)
    json.dump(out, open('batch_a18_results.json', 'w'), indent=1, default=str); print(f'{time.time()-t0:.0f}s')
