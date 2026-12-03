"""Per-run data quality: radio, timing, Arduino, sensor statuses."""
import sys, json
from pathlib import Path
import numpy as np

def q(f):
    d = np.load(f, allow_pickle=True)
    t = d["t_run_s"]; n = len(t)
    out = dict(run=f.stem, n=n, dur_s=round(float(np.nanmax(t)), 1))
    out["frame_ok_%"] = round(100 * np.nanmean(d["frame_ok"]), 3)
    for k in (1, 2, 3):
        st = d[f"status_{k}"]
        age = d[f"radio_age_{k}_ms"]
        ok = st == "valid"
        out[f"ch{k}_valid_%"] = round(100 * ok.mean(), 3)
        bad = {s: int((st == s).sum()) for s in set(st) if s != "valid"}
        if bad: out[f"ch{k}_bad"] = bad
        a = age[ok & np.isfinite(age) & (age < 1e6)]
        out[f"ch{k}_age_p50/p99/max_ms"] = [round(float(np.percentile(a, p)), 1) for p in (50, 99)] + [round(float(a.max()), 1)]
        # longest run of non-valid
        run = mx = 0
        for v in ok:
            run = 0 if v else run + 1; mx = max(mx, run)
        out[f"ch{k}_longest_gap_frames"] = mx
    cp = d["cycle_period_ms"]
    out["cycle_ms_p50/p99/max"] = [round(float(np.nanpercentile(cp, p)), 1) for p in (50, 99)] + [round(float(np.nanmax(cp)), 1)]
    out["cycles_over_15ms"] = int(np.nansum(cp > 15))
    ar = d["arduino_reply_ms"]
    out["arduino_reply_p50/p99/max_ms"] = [round(float(np.nanpercentile(ar, p)), 2) for p in (50, 99)] + [round(float(np.nanmax(ar)), 2)]
    lp = d["loop_ms"]
    out["loop_ms_p99/max"] = [round(float(np.nanpercentile(lp, 99)), 1), round(float(np.nanmax(lp)), 1)]
    for c in ("sequence_gaps", "superseded_frames", "missing_frames", "step_glitches", "crc_errors", "discarded_bytes", "log_dropped"):
        out[c] = int(np.nanmax(d[c]))
    out["governor_%"] = round(100 * np.nanmean(d["governor"]), 1)
    out["cart_range_mm"] = [round(1000 * float(np.nanmin(d["cart_m"])), 1), round(1000 * float(np.nanmax(d["cart_m"])), 1)]
    out["max|v_sent|"] = round(float(np.nanmax(np.abs(d["v_sent_m_s"]))), 3)
    # receiver sequence: consecutive frames vs gaps
    seq = d["esp32_sequence"]; s = seq[np.isfinite(seq)]
    ds = np.diff(s) % 65536 if s.max() < 65536 else np.diff(s)
    out["seq_step_counts"] = {int(k): int(v) for k, v in zip(*np.unique(ds, return_counts=True)) if v > 2 or k > 3} if len(ds) else {}
    return out

if __name__ == "__main__":
    res = [q(f) for f in sorted(Path(sys.argv[1]).glob("*.npz"))]
    for r in res: print(json.dumps(r))
    json.dump(res, open(Path(sys.argv[2]), "w"), indent=1)
