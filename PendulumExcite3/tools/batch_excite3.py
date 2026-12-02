"""4 x 300 s runs of PendulumExcite3.py on the fake rig (rig radio), summary of holds and limits."""
import csv, sys
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent


def one(seed):
    sys.path.insert(0, str(HERE))
    import io, contextlib
    import fake_excite3 as fx
    import fake_rig as fr
    logdir = HERE / "batch_logs" / f"s{seed}"
    logdir.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fx.run(float(sys.argv[1]) if len(sys.argv) > 1 else 300.0, radio=fr.RIG_RADIO, seed=seed,
                   args=["--seed", str(seed)], logdir=logdir)
    segs = list(csv.DictReader(open(Path(r["run_dir"]) / "segments.csv")))
    hold = sum(float(s["duration_s"]) for s in segs if s["motion"] == "governor_hold")
    tot = sum(float(s["duration_s"]) for s in segs)
    gains = [s["params_json"] for s in segs if "excite_gain" in s["params_json"]]
    import json
    g = [json.loads(x)["excite_gain"] for x in gains]
    return dict(seed=seed, code=r["code"], acc=round(r["max_cmd_acc"], 2), x=round(float(r["max_x"]), 3),
                v=round(float(r["max_v"]), 3), segs=len(segs), holds=sum(s["motion"] == "governor_hold" for s in segs),
                hold_frac=round(hold / tot, 2), gains=g, maxswing=max(float(s["max_swing_deg"]) for s in segs))


if __name__ == "__main__":
    with Pool(4, maxtasksperchild=1) as p:
        for res in p.map(one, [1, 2, 3, 4]):
            print(res)
