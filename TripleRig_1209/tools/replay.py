"""Replay today's swing-up logs through the a18 CAD model and the 12-03 fitted model (0.5 s windows)."""
import sys, csv, json, glob
import numpy as np
sys.path.insert(0, '/home/user/work/ra/RigAnalysis_1203')
import rigdata as rd, simfit as sf
DT = 0.01
def load_csv(f, tau=0.0046):
    R = list(csv.DictReader(open(f)))
    rows = [r for r in R if r['record_type'] == 'sample']
    g = lambda r, c: float(r[c]) if r[c] not in ('', None) else np.nan
    t = np.array([g(r, 'elapsed_s') for r in rows])
    th = np.radians(np.array([[g(r, f'theta{i}_deg') for i in (1, 2, 3)] for r in rows])) - np.pi
    # unwrap each arm
    th = np.unwrap(th, axis=0)
    ages = np.array([[g(r, f'age_{n}_ms') for n in ('arm1', 'joint2', 'joint3')] for r in rows])
    fresh = np.array([r['unusable'] == '' for r in rows])
    loop = np.array([g(r, 'loop_ms') for r in rows])
    vs = np.array([g(r, 'cart_velocity_sent_m_s') for r in rows])
    send = t + np.nan_to_num(loop) / 1000 + rd.ARD_DELAY
    # sample times: t - age (age-corrected), grid
    tg = np.arange(t[0], t[-1], DT)
    q = np.zeros((len(tg), 3))
    for j in range(3):
        ts = t - np.nan_to_num(ages[:, j], nan=5) / 1000
        o = np.argsort(ts); q[:, j] = np.interp(tg, ts[o], th[o, j])
    valid = np.ones(len(tg), bool)
    fine = np.arange(tg[0] - 0.05, tg[-1] + 0.05, 0.0005)
    k = np.searchsorted(send, fine, side='right') - 1
    vcmd = np.where(k >= 0, vs[np.clip(k, 0, len(vs) - 1)], 0.0)
    from scipy.signal import lfilter
    alpha = 1 - np.exp(-0.0005 / tau)
    v = lfilter([0.0, alpha], [1.0, -(1.0 - alpha)], vcmd); x = np.cumsum(v) * 0.0005
    D = dict(name=f, t=tg, th=q, valid=valid, x=np.interp(tg, fine, x), v=np.interp(tg, fine, v),
             motion=np.array(['swing'] * len(tg)))
    def fn(tt):
        kk = np.searchsorted(send, tt, side='right') - 1
        return np.where(kk >= 0, vs[np.clip(kk, 0, len(vs) - 1)], 0.0)
    D['vcmd_fn'] = fn
    return D
fit = json.load(open('/home/user/work/ra/RigAnalysis_1203/results/oe_fit.json'))['params']
P_fit = sf.Params(**{k: v for k, v in fit.items() if k in sf.Params.KEYS})
# a18 CAD in ratio form
sys.path.insert(0, '/home/user/work/TripleRig_1209'); import nlink_cart as nl
A18 = dict(mass=[0.144615, 0.146834, 0.160037], com=[0.134722, 0.129220, 0.163433], inertia=[7.19212e-4, 1.71578e-3, 2.69704e-3], length=[0.2, 0.25, 0.3], friction=[1.62994e-4, 1.23589e-4, 1.23589e-4])
rig = nl.Rig([nl.Link(A18['mass'][i], A18['com'][i], A18['length'][i], A18['inertia'][i], A18['friction'][i]) for i in range(3)])
r = rig.ratios(); H = r['Hn']; Pg = r['P']; B = r['B']
P_cad = sf.Params(H22=H[1,1], H33=H[2,2], H12=H[0,1], H13=H[0,2], H23=H[1,2], Pg1=Pg[0], Pg2=Pg[1], Pg3=Pg[2], Pa1=Pg[0], Pa2=Pg[1], Pa3=Pg[2], b1=B[0], b2=B[1], b3=B[2], tau=0.008)
if __name__ == '__main__':
    files = sys.argv[1:]
    items = [load_csv(f) for f in files]
    for hor in (0.3, 0.5):
        W = sf.Windows(items, horizon=hor, step=0.1, max_rate_deg=None)
        for name, P in (('CAD a18', P_cad), ('fit 12-03', P_fit), ('fit no Coulomb', P_fit.copy(c1=0, c2=0, c3=0)), ('CAD + fit friction', P_cad.copy(b1=fit['b1'], b2=fit['b2'], b3=fit['b3'], c1=fit['c1'], c2=fit['c2'], c3=fit['c3'], tau=fit['tau']))):
            e = W.errors(P)
            print(f'h={hor} {name:20s} windows {len(W)} median end err per arm', np.round(np.median(np.abs(e[:, -1]), 0), 2), 'rms', np.round(np.sqrt((e[:, -1]**2).mean(0)), 2))
