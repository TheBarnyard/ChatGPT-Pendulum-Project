"""AngleDiag3.py - triple angle diagnostic, motor OFF (2026-12-09; copy-style replacement for
AngleSensorDiagnostic.py, which is not changed).

Uses the SAME slot assignment as PythonMaster3_triple_1209.py / PythonMaster3_swingup_1209.py:
  * the slots found by the last slot check (slot_map_last.json in this folder), or
  * --find : run the 3-step hand-nudge slot check now (same code as the run scripts), or
  * --slots 1,2,3 : force them.
Then it prints ONE line every 0.5 s in the --check layout, plus per-arm health:
  miss = % of frames missing in the last 0.5 s, jumps = frames where that slot jumped > 20 deg in one
  frame (since start). A slot whose value flip-flops between two arms (two transmitters on one
  SENDER_ID) shows growing jumps and a FLIP! flag.

    python3 AngleDiag3.py            (slots from the last slot check, else 1,2,3)
    python3 AngleDiag3.py --find     (find the slots by nudging first)
    python3 AngleDiag3.py --raw      (no calibration: raw value, status and radio age of every slot)
"""
import argparse
import json
import math
import time

import PythonMaster3_triple_1209 as pm3
from angle_protocol import AngleProtocolError, VALID

JUMP_DEG = 20.0
PRINT_S = 0.5


def raw_status(esp32):
    """No calibration: one line per 0.5 s with every slot's raw value, status and radio age."""
    from angle_protocol import STATUS_NAMES
    while True:
        t_end = time.monotonic() + PRINT_S
        ok, n, pkt = [0, 0, 0], 0, None
        while time.monotonic() < t_end:
            try:
                pkt = pm3.angle_reader.read_latest(esp32)
            except AngleProtocolError:
                continue
            n += 1
            for i in range(3):
                ok[i] += pkt.statuses[i] == VALID
        if pkt is None:
            pm3.log("RAW", "no receiver frames at all (receiver unplugged / wrong firmware?)")
            continue
        pm3.log("RAW", "  ".join(
            f"slot{i + 1}: {'----' if pkt.angles[i] == 0xFFFF else pkt.angles[i]:>5} {STATUS_NAMES[pkt.statuses[i]]:<16} "
            f"age {pkt.ages_ms[i] if pkt.ages_ms[i] != 0xFFFFFFFF else '-'} ms ok {100 * ok[i] / max(n, 1):3.0f}%"
            for i in range(3)))


def main():
    ap = argparse.ArgumentParser(description="Triple angle diagnostic (motor off)")
    ap.add_argument("--find", action="store_true", help="run the hand-nudge slot check first")
    ap.add_argument("--slots", help="force slots for arm1,joint2,joint3, e.g. 1,2,3")
    ap.add_argument("--raw", action="store_true", help="no calibration: show every slot's raw value/status/age")
    args = ap.parse_args()
    source = "default"
    if args.slots:
        pm3.RECEIVER_SLOTS[:] = [int(v) for v in args.slots.split(",")]
        source = "--slots"
    elif pm3.SLOT_MAP_FILE.exists() and not args.find:
        d = json.loads(pm3.SLOT_MAP_FILE.read_text())
        pm3.RECEIVER_SLOTS[:] = d["slots_arm1_joint2_joint3"]
        source = f"last slot check {d.get('time', '?')[:19]}"
    esp32, _ = pm3.open_ports(need_arduino=False)
    log = pm3.log
    try:
        if args.raw:
            raw_status(esp32)
            return
        if args.find:
            pm3.find_slots(esp32)
            source = "slot check just now"
        pm3.SLOT_CHECK = False
        log("DIAG", f"slots arm1/joint2/joint3 = {pm3.RECEIVER_SLOTS} ({source}). Motor not used.")
        input("Let all three arms hang still, press Enter: ")
        pm3.angle_reader.discard_pending(esp32)
        try:
            refs = pm3.calibrate_hanging(esp32)
        except RuntimeError as exc:
            log("DIAG", f"calibration failed ({exc}). Showing RAW slot status instead (Ctrl+C ends):")
            raw_status(esp32)
            return
        log("DIAG", "Move the arms by hand. Bend ONLY arm 3: only joint3 should change. Ctrl+C ends.")
        idx = [s - 1 for s in pm3.RECEIVER_SLOTS]
        prev = [None] * 3
        jumps = [0] * 3
        frames = 0
        missed = [0] * 3
        flip_now = [False] * 3
        next_print = time.monotonic() + PRINT_S
        last = None
        while True:
            try:
                pkt = pm3.angle_reader.read_latest(esp32)
            except AngleProtocolError as exc:
                log("DIAG", f"no frame: {exc}")
                time.sleep(0.2)
                continue
            frames += 1
            raw = [pkt.angles[i] for i in idx]
            for ch in range(3):
                if raw[ch] == 0xFFFF or pkt.statuses[idx[ch]] != VALID:
                    missed[ch] += 1
                    raw[ch] = 0xFFFF
                    continue
                if prev[ch] is not None and abs(pm3.signed_count_delta(raw[ch], prev[ch])) * 360 / 16384 > JUMP_DEG:
                    jumps[ch] += 1
                    flip_now[ch] = True
                prev[ch] = raw[ch]
            if any(r != 0xFFFF for r in raw):
                last = (raw, pkt)
            if time.monotonic() < next_print:
                continue
            next_print = time.monotonic() + PRINT_S
            names = ("arm1", "joint2", "joint3")
            health = "  ".join(f"{names[c]}:s{idx[c] + 1} miss {100 * missed[c] / max(frames, 1):3.0f}% jumps {jumps[c]}"
                               f"{' FLIP!' if flip_now[c] else ''}" for c in range(3))
            if last is None or any(r == 0xFFFF for r in last[0]):
                log("DIAG", f"MISSING {pkt.missing_message(tuple(idx))} | {health}")
            else:
                r, p = last
                rel = pm3.relative_angles(r, refs, [0.0, 0.0, 0.0])
                hang0 = (rel[0] + 2 * math.pi) % (2 * math.pi) - math.pi
                th = pm3.absolute_angles(rel)
                log("DIAG", f"from hanging: arm1={math.degrees(hang0):+7.1f} joint2={math.degrees(rel[1]):+7.1f} "
                            f"joint3={math.degrees(rel[2]):+7.1f} | from upright: arm1={math.degrees(th[0]):+7.1f} "
                            f"arm2={math.degrees(th[1]):+7.1f} arm3={math.degrees(th[2]):+7.1f} deg | {health}")
            frames = 0
            missed = [0] * 3
            flip_now = [False] * 3
            last = None
    except KeyboardInterrupt:
        log("STOP", "diagnostic ended")
    finally:
        esp32.close()


if __name__ == "__main__":
    main()
