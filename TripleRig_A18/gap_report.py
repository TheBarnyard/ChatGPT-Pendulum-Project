"""gap_report.py - why did an angle go missing? Summary of a TripleRig_A18 run CSV (swing-up or balance).

    python3 gap_report.py                  newest run_logs/swingup_triple_*.csv
    python3 gap_report.py run_logs/X.csv   that file

Per angle (arm1 / joint2 / joint3 and its receiver slot): receiver status counts (valid, encoder_read_failed =
the transmitter could not read its MT6701, wireless_timeout = no radio packet for 50 ms, never_received),
radio age percentiles, frames with age >= 10 ms (stale), the longest run of unusable frames and when it
happened, then the last 25 control cycles.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
    else:
        files = sorted((HERE / "run_logs").glob("swingup_triple_*.csv"), key=lambda p: p.stat().st_mtime)
        if not files:
            sys.exit("no run_logs/swingup_triple_*.csv found")
        path = files[-1]
    rows = list(csv.DictReader(open(path, newline="")))
    samples = [r for r in rows if r["record_type"] == "sample"]
    print(f"{path.name}: {len(samples)} control cycles")
    for r in rows:
        if r["record_type"] in ("config", "sample"):
            continue
        print(f"  event {r['record_type']}: {r['message'][:300]}")
    if not samples:
        return
    import json
    slots = [1, 2, 3]   # 2026-12-03: rig logs prove slot 2 = joint 2, slot 3 = joint 3 (was 1,3,2)
    for r in rows:
        if r["record_type"] == "config":
            try:
                slots = json.loads(r["message"]).get("slots", slots)
            except ValueError:
                pass
    names = ("arm1", "joint2", "joint3")
    print(f"slots arm1/joint2/joint3 = {slots}")
    for i, nm in enumerate(names):
        sl = slots[i]
        st = [r.get(f"angle_status_{sl}", "") for r in samples]
        ages = [int(r[f"radio_age_{sl}_ms"]) for r in samples if r.get(f"radio_age_{sl}_ms", "") not in ("", None)]
        counts = {k: st.count(k) for k in sorted(set(st))}
        unus = [str(i + 1) in (r.get("unusable") or "").split(",") for r in samples]
        run, best, best_end = 0, 0, -1
        for j, u in enumerate(unus):
            run = run + 1 if u else 0
            if run > best:
                best, best_end = run, j
        ages_s = sorted(ages)
        pct = (lambda q: ages_s[min(len(ages_s) - 1, int(q * len(ages_s)))]) if ages_s else (lambda q: "")
        stale = sum(a >= 10 for a in ages)
        where = ""
        if best:
            r0, r1 = samples[best_end - best + 1], samples[best_end]
            where = (f" from {float(r0['elapsed_s']):.2f} s to {float(r1['elapsed_s']):.2f} s "
                     f"(mode {r1['mode']}, plan t={int(r1['plan_k']) * 0.01:.2f} s)")
        print(f"{nm} (slot {sl}): status {counts}; age p50 {pct(0.5)} p90 {pct(0.9)} p99 {pct(0.99)} max "
              f"{ages_s[-1] if ages_s else ''} ms; stale (>=10 ms) {stale}; longest unusable run {best} frames{where}")
    print("last 25 cycles: t_s mode k | raw arm1 joint2 joint3 | status slot1 slot2 slot3 | age slot1 slot2 slot3 ms | unusable | theta deg")
    for r in samples[-25:]:
        print(f"{float(r['elapsed_s']):7.2f} {r['mode']:7s} {r['plan_k']:>4s} | {r['raw_arm1']:>5s} {r['raw_joint2']:>5s} {r['raw_joint3']:>5s} | "
              f"{r['angle_status_1'][:8]:8s} {r['angle_status_2'][:8]:8s} {r['angle_status_3'][:8]:8s} | "
              f"{r['radio_age_1_ms']:>4s} {r['radio_age_2_ms']:>4s} {r['radio_age_3_ms']:>4s} | {r['unusable']:5s} | "
              f"{float(r['theta1_deg']):+7.1f} {float(r['theta2_deg']):+7.1f} {float(r['theta3_deg']):+7.1f}")


if __name__ == "__main__":
    main()
