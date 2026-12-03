import sys, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, ".")
import model_check as mc
RUN = "rl/excite_triple_hot/hot_20261202_181835"
VARIANTS = {
 "base": {}, "cart_flip": {"cart_sign": -1.0},
 "b1x10": {"dscale": (10, 1, 1)}, "b1x100": {"dscale": (100, 1, 1)}, "b1x1000": {"dscale": (1000, 1, 1)},
 "ball_x10": {"dscale": (10, 10, 10)}, "b23x10": {"dscale": (1, 10, 10)},
 "coul1_5mNm": {"coulomb": (0.005, 0, 0)}, "coul1_20mNm": {"coulomb": (0.02, 0, 0)}, "coul_all_5mNm": {"coulomb": (0.005, 0.005, 0.005)},
 "delay+20ms": {"delay": 0.02}, "delay+50ms": {"delay": 0.05}, "tau50ms": {"tau": 0.05},
 "I1x2": {"iscale": (2, 1, 1)}, "m1x1.5": {"mscale": (1.5, 1, 1)},
}
if __name__ == "__main__":
    names = sys.argv[1].split(",") if len(sys.argv) > 1 else list(VARIANTS)
    d = mc.load(RUN)
    base = json.load(open("res_base.json"))
    starts = [r["i0"] for r in base if r["amp"] < 90]
    with Pool(4, initializer=mc._init, initargs=(RUN,)) as p:
        for nm in names:
            res = p.map(mc.eval_case, [(i, VARIANTS[nm], 1.0) for i in starts], chunksize=8)
            out = []
            for hs in (0.1, 0.25, 0.5, 1.0):
                rms = np.array([r["res"][hs]["rms"] for r in res]); mot = np.array([r["res"][hs]["mot"] for r in res])
                out.append(f"{hs}s err {np.median(rms,0).round(1).tolist()} ratio {np.median(rms.mean(1)/np.maximum(mot.mean(1),0.5)):.2f}")
            print(f"{nm:14s} n={len(res)} | " + " | ".join(out), flush=True)
