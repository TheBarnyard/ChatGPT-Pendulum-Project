import sys, glob, json, time
import numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, '/home/user/work')
from replay import load_csv, P_cad, P_fit, sf
files = [f for f in sorted(glob.glob('/home/user/work/logs1209/swingup_triple_20261209_1*.csv'))
         if '172940' <= f.split('_')[3] <= '173745']
items = [load_csv(f) for f in files]
W = sf.Windows(items, horizon=0.5, step=0.1, max_rate_deg=None)
amp = np.degrees(np.abs(W.meas - W.meas[:, :1]).max((1, 2)))
idx = np.where(amp < 150)[0]
rng = np.random.default_rng(0); rng.shuffle(idx); fit_idx, val_idx = np.sort(idx[::2]), np.sort(idx[1::2])
print('files', len(files), 'windows', len(W), 'fit', len(fit_idx), 'val', len(val_idx), flush=True)
L1, L2 = 0.20, 0.25
FREE = ["Pg1", "Pg2", "Pg3", "H22", "H33", "k_cart", "b1", "b2", "b3", "c1", "tau"]
def to_P(x):
    v = dict(zip(FREE, x))
    return sf.Params(H22=v['H22'], H33=v['H33'], H12=L1*v['Pg2'], H13=L1*v['Pg3'], H23=L2*v['Pg3'], Pg1=v['Pg1'], Pg2=v['Pg2'], Pg3=v['Pg3'],
                     Pa1=v['k_cart']*v['Pg1'], Pa2=v['k_cart']*v['Pg2'], Pa3=v['k_cart']*v['Pg3'], b1=v['b1'], b2=v['b2'], b3=v['b3'], c1=v['c1'], tau=v['tau'])
def ev(P, ii): e = W.errors(P, ii); return np.median(np.abs(e[:, -1]), 0).round(2), np.sqrt((e[:, -1]**2).mean(0)).round(2)
print('CAD  val', ev(P_cad, val_idx)); print('FIT  val', ev(P_fit, val_idx), flush=True)
fv = P_fit.v
x0 = np.array([fv['Pg1'], fv['Pg2'], fv['Pg3'], fv['H22'], fv['H33'], 0.98, fv['b1'], fv['b2'], fv['b3'], fv['c1'], fv['tau']])
lo = np.array([3, 2, 0.8, 0.5, 0.2, 0.8, 0, 0, 0, 0, 0.001]); hi = np.array([7, 5, 2.5, 1.3, 0.7, 1.2, 0.5, 0.5, 0.5, 0.4, 0.04])
def resid(x):
    e = W.errors(to_P(x), fit_idx)[:, 1:]
    return np.clip(e, -20, 20).reshape(-1)
t0 = time.time()
r = least_squares(resid, x0, bounds=(lo, hi), x_scale=np.maximum(np.abs(x0), 0.01), max_nfev=60, verbose=0)
print('fit done', round(time.time() - t0), 's')
print(dict(zip(FREE, np.round(r.x, 4))))
print('WEIGHTED val', ev(to_P(r.x), val_idx))
print('CAD ratios', {k: round(P_cad.v[k], 4) for k in ('Pg1', 'Pg2', 'Pg3', 'H22', 'H33')})
json.dump(dict(zip(FREE, r.x.tolist())), open('/home/user/work/fit_weighted.json', 'w'))
