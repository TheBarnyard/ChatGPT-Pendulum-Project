import sys, csv, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fake_excite3 as fx, fake_rig as fr
T = float(sys.argv[1]); seed = int(sys.argv[2]); extra = sys.argv[3:]
radio = fr.RIG_RADIO if "radio" in extra else None
script = "PendulumExcite3_accel.py" if "accel" in extra else "PendulumExcite3_hot.py"
fine = "coarse" not in extra
noise = 0.0 if "quiet" in extra else 1.0   # quiet = encoders with no count noise (the rig reads noise 0.00 at hang)
if "realdamp" in extra:      # joint friction from the 2026-12-02 rig fit (ModelCheck_A18): joint 2 x3.65, joint 3 x166
    fr.DAMP = [1.62994e-4 * 0.5, 1.23589e-4 * 3.65, 1.23589e-4 * 166]
extra = [a for a in extra if a not in ("radio", "accel", "coarse", "realdamp", "quiet")]
logdir = Path(__file__).resolve().parent / "hot_logs" / f"s{seed}_{'_'.join(a.strip('-') for a in extra)[:40]}"
logdir.mkdir(parents=True, exist_ok=True)
r = fx.run(T, radio=radio, seed=seed, args=["--seed", str(seed)] + extra, logdir=logdir,
           script=Path(fx.SCRIPT).with_name(script), fine=fine, noise=noise)
segs = list(csv.DictReader(open(Path(r["run_dir"]) / "segments.csv")))
hold = sum(float(s["duration_s"]) for s in segs if s["motion"] == "governor_hold")
tot = sum(float(s["duration_s"]) for s in segs)
print(json.dumps(dict(seed=seed, extra=extra, code=r["code"], acc=round(r["max_cmd_acc"], 2), x=round(float(r["max_x"]), 3),
      v=round(float(r["max_v"]), 3), holds=sum(s["motion"] == "governor_hold" for s in segs), hold_frac=round(hold / tot, 2),
      motions={m: sum(s["motion"] == m for s in segs) for m in sorted({s["motion"] for s in segs})})))
for s in segs:
    if s["motion"] == "pump":
        pj = json.loads(s["params_json"])
        print("  pump", s["duration_s"], s["end_reason"], "swing", s["max_swing_deg"], {k: pj.get(k) for k in ("sign_start", "sign", "flips", "confirmed", "energy_check", "A", "X")})
tail = [l for l in r["log"].splitlines() if "HARNESS" in l or "FAULT" in l or "abort" in l.lower()]
print("\n".join(tail[-5:]))
