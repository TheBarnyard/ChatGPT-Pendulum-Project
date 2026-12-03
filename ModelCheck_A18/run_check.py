import sys, json, time, numpy as np
from multiprocessing import Pool
sys.path.insert(0, ".")
import model_check as mc
RUN = "rl/excite_triple_hot/hot_20261202_181835"
if __name__ == "__main__":
    variant = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    tag = sys.argv[2] if len(sys.argv) > 2 else "base"
    d = mc.load(RUN)
    starts = mc.windows(d)
    with Pool(8, initializer=mc._init, initargs=(RUN,)) as p:
        res = p.map(mc.eval_case, [(i, variant, 2.0) for i in starts], chunksize=8)
    json.dump(res, open(f"res_{tag}.json", "w"))
    print(tag, len(res), "windows")
