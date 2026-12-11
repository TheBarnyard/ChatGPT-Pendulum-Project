"""PythonMaster3_swingup_1209.py - COPY of PythonMaster3_swingup_A18.py (fcb0ec5) that imports
PythonMaster3_triple_1209.py, so it gets the 2026-12-09 SLOT GUARD (hand-nudge slot check before the hanging
calibration, flip-flop guard). --no-slot-check skips the nudges.

Original header: PythonMaster3_swingup_A18.py - swing the TRIPLE pendulum up from hanging, catch it and balance it.

NEW script (2026-12-02), for the 2026-12-02 three-arm model (aluminum arm 1, ABS-printed arms 2 and 3;
the same values as PythonMaster3_triple_A18.py --arms a18). No team file is changed.

It is the team's double swing-up method (PythonMaster2_swingup.py / V2b) written for three arms:
  1. PLAN (made offline, stored in triple_swingup_A18_4.5s.json): a 4.5 s cart motion that takes all three
     arms from hanging to upright, inside the rig limits used for the double plans: track +/-0.25 m,
     0.75 m/s, 8 m/s^2 (this plan peaks at 6.1 m/s^2), motor top speed 1.0 m/s.
  2. SWING: the cart plays the plan; a time-varying LQR corrects it every 10 ms from the measured angles.
     The observer predicts with the nonlinear three-arm model (nlink_cart.py) and trusts each reading
     less when the arm is fast (radio timing), skips stale readings and moves fresh ones by their age.
  3. CATCH + BALANCE: at the end of the plan the balance LQR (same weights as the double swing-up) holds
     it upright until Ctrl+C.
  4. One attempt per run. Off the plan by more than 35 deg, cart past 0.36 m, balance lost (30 deg) or a
     radio gap -> the cart brakes to a stop and the run ends. Run it again to retry (calibration again).

Cart acceleration: every command is checked AFTER the Arduino timer rounding so the speed never changes
by more than CART_ACCEL_HARD_M_S2 = 17.5 m/s^2 per 10 ms (rig limit 18, decision 0005); the controller
itself is capped at 16 and slows its pushes as the motor nears its top speed.

Run on the Pi from the folder that holds this file, PythonMaster3_triple_A18.py, nlink_cart.py,
angle_protocol.py, angle_packet_fallback.py, run_csv_logger.py and triple_swingup_A18_4.5s.json:
    python3 PythonMaster3_swingup_A18.py                 swing up, catch, balance (Ctrl+C stops)
    python3 PythonMaster3_swingup_A18.py --fine-timing   same, with the Arduino's /8 timer (needs
                                                         ArduinoSlave_Fine.ino; checked at start)
    python3 PythonMaster3_swingup_A18.py --dry           load the plan and gains, print them, open no ports
Prompts:
    1. motor power OFF, cart centred, all three arms hanging still -> hanging calibration
    2. motor power ON, arms hanging still, hands and cables clear  -> Enter: it swings up by itself
Receiver slots and encoder signs: same flags as the balance script (--slots 1,2,3, --joint2-sign,
--joint3-sign). Check them first with  python3 PythonMaster3_triple_A18.py --check.

[SIM] Checked only in simulation (nonlinear three-arm model, rig-fitted radio model, encoder noise,
Arduino timing). Not run on the rig yet. Everything depends on the arm values; arms 2 and 3 were not weighed.
CSV: run_logs/swingup_triple_*.csv (the "accel" column is the cart acceleration command, m/s^2).
"""

import argparse
import atexit
import json
import math
import struct
import sys
import time
import traceback
from collections import deque
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.linalg import solve_discrete_are

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import PythonMaster3_triple_1209 as pm3    # noqa: E402  receiver, Arduino, calibration helpers (not changed)
import nlink_cart as nl                   # noqa: E402  nonlinear n-arm cart model
from run_csv_logger import RunCsvLogger   # noqa: E402
from angle_protocol import TELEMETRY_COLUMNS, AnglePacketReader, packet_csv_values   # noqa: E402
from angle_packet_fallback import MissingAnglePacketError, collect_valid_samples      # noqa: E402

# =====================================================================================
# SETTINGS
# =====================================================================================
PLAN_FILE = HERE / "triple_swingup_A18_4.5s.json"
SAMPLE_PERIOD_S = 0.01
CART_ACCEL_MAX_M_S2 = 16.0        # controller cap (the double swing-up's value)
CART_ACCEL_HARD_M_S2 = 17.5       # never exceeded per 10 ms, checked after the timer rounding (rig limit 18)
CART_SPEED_MAX_M_S = 1.0
MOTOR_TOP_SPEED_M_S = 1.0         # pushes get weaker toward this speed (stepper torque falls with speed)
ABORT_PLAN_DEG = 35.0             # an arm this far off the plan -> brake, end the run
ABORT_CART_M = 0.36               # cart this far from the centre during the swing -> brake, end the run
LOST_DEG = 30.0                   # balancing: an arm this far from upright -> brake, end the run
TRACK_SOFT_LIMIT_M = 0.40         # always
STOP_BRAKE_M_S2 = 8.0
SPEED_DEADBAND_M_S = 0.0003
SWING_TIMING_NOISE_MS = 2.0       # radio timing jitter left after the age correction (V2b idea)
RADIO_LATENCY_MS = 0.0            # swing: typical radio delay before the receiver gets a reading (not in its age)
SWING_DISTURBANCE_RAD_S2 = None   # swing observer disturbance; None = the plan file's value
ENCODER_NOISE_COUNTS = 3.0
SKIP_STALE = True                 # a reading the receiver already sent (age >= STALE_AGE_MS) is not used
STALE_AGE_MS = 10
AGE_CORRECTION = True             # a fresh reading is moved forward by (age - NOMINAL_AGE_MS)
NOMINAL_AGE_MS = 3.0
GATE = False                      # swing (off: did not help in sim): a reading far from the prediction (late radio delivery) is skipped ...
GATE_MIN_DEG = 1.5                #   ... if it is off by more than this
GATE_MS = 6.0                     #   ... plus the joint speed times this
GATE_MAX_RUN = 3                  #   ... but never more than this many frames in a row
MAX_CONSECUTIVE_UNUSABLE = 30     # SWING: per angle, frames in a row without a fresh reading -> brake, end the run
#                                   (was 8; 30 asked by Barney 2026-12-02 after rig run 171127 stopped on angle 3; --max-gap)
MAX_CONSECUTIVE_UNUSABLE_BALANCE = 8   # BALANCE: a triple falls in well under 0.3 s, so a long gap still stops it
HANG_STILL_DEG = 1.5              # before the swing: every arm within this of hanging ...
HANG_STILL_SPREAD_COUNTS = 25     # ... and this still over HANG_CHECK_FRAMES frames
HANG_CHECK_FRAMES = 30
HANG_WAIT_S = 20.0                # wait up to this long (cart held) for the arms to hang still
STATUS_INTERVAL_S = 0.5
SAVE_RUN_CSV = True
RUN_LOG_DIRECTORY = HERE / "run_logs"

FINE_TIMER_STEP_HZ = 1000000.0    # 16 MHz / 8 / 2 (--fine-timing, ArduinoSlave_Fine.ino)
TIMER_MAX_TOP = 65535
FINE_TIMER_FLAG = 0x10000         # bit 16 of the command's magnitude selects /8
FINE_TIMER_PROBE = 0x2FFFF        # ArduinoSlave_Fine answers "TMR8" and does not move
FINE_TIMER_REPLY = b"TMR8"
FINE_TIMING = False

N = 3
NZ = 2 * N + 2
COLUMNS = (
    "record_type", "elapsed_s", "cycle", "mode", "plan_k",
    "raw_arm1", "raw_joint2", "raw_joint3", "age_arm1_ms", "age_joint2_ms", "age_joint3_ms",
    "theta1_deg", "theta2_deg", "theta3_deg", "cart_used_m", "cart_steps",
    "est_theta1_rad", "est_w1_rad_s", "est_theta2_rad", "est_w2_rad_s", "est_theta3_rad", "est_w3_rad_s",
    "est_cart_m", "est_cart_velocity_m_s",
    "plan_theta1_rad", "plan_theta2_rad", "plan_theta3_rad", "plan_cart_m",
    "accel_ref_m_s2", "accel_m_s2", "cart_velocity_command_m_s", "cart_velocity_sent_m_s", "motor_timer_command",
    "unusable", "loop_ms", "cycle_period_ms", *TELEMETRY_COLUMNS, "message",
)

log = pm3.log


# ------------------------------------------------------------------ plan, model, gains
ANY_MODEL = False                 # --any-model: accept a plan made with another arm model (it is used for prediction too)


def load_plan(path):
    d = json.load(open(path))
    m = d["meta"]["model"]
    rig = nl.Rig([nl.Link(m["mass"][i], m["com"][i], m["length"][i], m["inertia"][i], m["friction"][i])
                  for i in range(N)])
    H, p = rig.h(), rig.p()          # constant (upright values), as in the gains design
    rig.h = lambda: H
    rig.p = lambda: p
    plan = dict(
        rig=rig, meta=d["meta"], Z=np.array(d["Z"]), a_ref=np.array(d["a_ref"]),
        Ks=np.array(d["Ks"]), Ls=np.array(d["Ls"]), bal_K=np.array(d["bal_K"]), bal_L=np.array(d["bal_L"]),
        tau=float(d["meta"]["tau_s"]),
    )
    # the plan's model must be the balance script's a18 arm values (unless --any-model: rig-fitted plans)
    for name, a, b in (("mass", m["mass"], pm3.A18_ARMS[0]), ("CoM", m["com"], pm3.A18_ARMS[1]),
                       ("inertia", m["inertia"], pm3.A18_ARMS[2])):
        if max(abs(x - y) / abs(y) for x, y in zip(a, b)) > 1e-4 and not ANY_MODEL:
            raise SystemExit(f"{path.name}: arm {name} {a} differs from PythonMaster3_triple_A18.py A18_ARMS {b}")
    return plan


class SwingKF:
    """Per arm (angle, rate) covariance for the swing observer (V2b's SwingKF for n arms). The nonlinear
    model predicts; this only sets how much each reading is trusted: less when the arms are fast
    (radio timing), not at all for a stale reading, more after a gap."""

    def __init__(self, disturbance):
        T = SAMPLE_PERIOD_S
        self.F = np.array([[1.0, T], [0.0, 1.0]])
        self.Qn = disturbance ** 2 * np.array([[T ** 4 / 4, T ** 3 / 2], [T ** 3 / 2, T * T]])
        self.r_enc = (ENCODER_NOISE_COUNTS * pm3.RAD_PER_COUNT) ** 2
        H = np.array([[1.0, 0.0]])
        P0 = solve_discrete_are(self.F.T, H.T, self.Qn, np.array([[self.r_enc]]))
        self.P = [P0.copy() for _ in range(N)]

    def gains(self, fresh, wrel):
        """fresh[i]: encoder i gave a fresh reading; wrel[i]: estimated speed of joint i (rad/s).
        Absolute angle i = sum of encoders 1..i; it is used when any of them is fresh (the others are
        filled from the prediction)."""
        jt = SWING_TIMING_NOISE_MS / 1000.0
        out = []
        for i in range(N):
            P = self.F @ self.P[i] @ self.F.T + self.Qn
            used = [j for j in range(i + 1) if fresh[j]]
            if used:
                R = len(used) * self.r_enc + jt * jt * sum(wrel[j] ** 2 for j in used)
                S = P[0, 0] + R
                K = P[:, 0] / S
                P = P - np.outer(K, P[0, :])
            else:
                K = np.zeros(2)
            self.P[i] = 0.5 * (P + P.T)
            out.append(K)
        return out


# ------------------------------------------------------------------ Arduino timer
def speed_of_timer(timer):
    magnitude = abs(int(timer))
    if magnitude == TIMER_MAX_TOP:
        return 0.0
    fine = magnitude >= FINE_TIMER_FLAG
    top = magnitude - FINE_TIMER_FLAG if fine else magnitude
    hz = FINE_TIMER_STEP_HZ if fine else pm3.TIMER_STEP_HZ
    return -math.copysign(hz / (top + 1), timer) * pm3.M_PER_STEP


def timer_for_speed(v, hold_error_m):
    if abs(v) < SPEED_DEADBAND_M_S or abs(v) < 2.0 * pm3.M_PER_STEP:
        return (65535 if hold_error_m > 0 else -65535)
    step_hz = -v / pm3.M_PER_STEP
    fine = FINE_TIMING and abs(step_hz) >= FINE_TIMER_STEP_HZ / (TIMER_MAX_TOP + 1)
    hz = FINE_TIMER_STEP_HZ if fine else pm3.TIMER_STEP_HZ
    icr = max(1, min(TIMER_MAX_TOP - 1, int(round(hz / abs(step_hz))) - 1))
    if fine:
        icr += FINE_TIMER_FLAG
    return icr if step_hz > 0 else -icr


def command_for(v_cmd, v_state, hold_error_m):
    """Timer command for v_cmd whose real (rounded) speed changes the cart speed by at most
    CART_ACCEL_HARD_M_S2 * T from v_state. Returns (timer, real speed)."""
    lim = CART_ACCEL_HARD_M_S2 * SAMPLE_PERIOD_S
    target = v_cmd
    for shrink in (1.0, 0.98, 0.9, 0.7):
        timer = timer_for_speed(target, hold_error_m)
        vs = speed_of_timer(timer)
        if abs(vs - v_state) <= lim + 1e-12:
            return timer, vs
        target = v_state + math.copysign(lim * shrink, v_cmd - v_state)
    timer = timer_for_speed(v_state, hold_error_m)      # last resort: keep the speed
    return timer, speed_of_timer(timer)


def verify_fine_timing(arduino):
    arduino.reset_input_buffer()
    arduino.write(struct.pack("<i", FINE_TIMER_PROBE))
    arduino.flush()
    data = bytearray()
    deadline = time.monotonic() + 0.5
    while len(data) < len(FINE_TIMER_REPLY) and time.monotonic() < deadline:
        data.extend(arduino.read(len(FINE_TIMER_REPLY) - len(data)))
    if bytes(data) != FINE_TIMER_REPLY:
        raise RuntimeError(f"Arduino did not confirm /8 timing (reply {bytes(data)!r}). Flash ArduinoSlave_Fine.ino "
                           "or run without --fine-timing.")


# ------------------------------------------------------------------ helpers
def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


gate_run = [0] * N


def read_angles(esp32, refs, x_pred, extra_ms=0.0, gate=False):
    """One receiver frame -> (absolute angles, fresh flags, raw, ages, joint speeds). A missing or stale
    encoder is filled from the prediction; a fresh one is moved forward by (age - NOMINAL_AGE_MS)."""
    try:
        raw = pm3.read_frame(esp32)
    except MissingAnglePacketError:
        raw = (None, None, None)
    pkt = pm3.latest_angle_packet
    ages = [pkt.ages_ms[s - 1] for s in pm3.RECEIVER_SLOTS] if pkt is not None else [None] * N
    pth = [float(x_pred[2 * i]) for i in range(N)]
    pw = [float(x_pred[2 * i + 1]) for i in range(N)]
    prel = [pth[0]] + [pth[i] - pth[i - 1] for i in range(1, N)]
    pwrel = [pw[0]] + [pw[i] - pw[i - 1] for i in range(1, N)]
    rel, fresh = [], []
    for i in range(N):
        ok = raw[i] is not None and raw[i] != 0xFFFF
        if ok and not (SKIP_STALE and ages[i] is not None and ages[i] >= STALE_AGE_MS):
            r = -pm3.ENCODER_SIGNS[i] * pm3.signed_count_delta(raw[i], refs[i]) * pm3.RAD_PER_COUNT
            if AGE_CORRECTION and ages[i] is not None:
                r += pwrel[i] * (ages[i] + extra_ms - NOMINAL_AGE_MS) / 1000.0
            # same turn as the prediction (the arms make full turns during the swing)
            r = prel[i] + wrap(r - prel[i])
            if gate and abs(r - prel[i]) > math.radians(GATE_MIN_DEG) + abs(pwrel[i]) * GATE_MS / 1000.0 \
                    and gate_run[i] < GATE_MAX_RUN:
                gate_run[i] += 1
                rel.append(prel[i])
                fresh.append(False)
                continue
            gate_run[i] = 0
            rel.append(r)
            fresh.append(True)
        else:
            rel.append(prel[i])
            fresh.append(False)
    th = list(np.cumsum(rel))
    return th, fresh, raw, ages, pwrel


def gap_reason(i):
    """Receiver status and age of angle i (0..2) in the newest frame, for the stop message."""
    pkt = pm3.latest_angle_packet
    if pkt is None:
        return "no receiver frame"
    sl = pm3.RECEIVER_SLOTS[i] - 1
    from angle_protocol import STATUS_NAMES
    return f"slot {sl + 1} status {STATUS_NAMES[pkt.statuses[sl]]}, age {pkt.ages_ms[sl]} ms"


def wait_hanging_still(esp32, arduino, refs, steps_zero):
    """Cart held; wait until all three arms hang still. Returns the step count."""
    t_end = time.monotonic() + HANG_WAIT_S
    told = False
    steps = steps_zero
    while True:
        readings = []
        while len(readings) < HANG_CHECK_FRAMES:
            try:
                readings.append(pm3.read_required(esp32))
            except MissingAnglePacketError:
                pass
            pm3.send_motor_command(arduino, -65535)
            steps = pm3.read_steps(arduino)
            if time.monotonic() > t_end:
                raise RuntimeError(f"arms did not hang still within {HANG_WAIT_S:.0f} s; stop them with a light touch and restart")
        r = np.asarray(readings, dtype=float)
        spread = max(float(np.ptp(pm3.signed_count_delta(r[:, ch], r[0, ch]))) for ch in range(N))
        rel = np.median(np.asarray([[-pm3.ENCODER_SIGNS[i] * pm3.signed_count_delta(x[i], refs[i]) * pm3.RAD_PER_COUNT
                                     for i in range(N)] for x in readings]), axis=0)
        th = np.cumsum(rel)
        off = max(abs(wrap(v - math.pi)) for v in th)
        if spread <= HANG_STILL_SPREAD_COUNTS and off <= math.radians(HANG_STILL_DEG):
            log("SWING", f"arms hanging still (spread {spread:.0f} counts, worst {math.degrees(off):.2f} deg from hanging)")
            return steps
        if not told:
            log("SWING", f"waiting for the arms to hang still (spread {spread:.0f} counts, "
                         f"{math.degrees(off):.1f} deg from hanging) ...")
            told = True


# ------------------------------------------------------------------ main loop
def run_swingup(dry=False):
    plan = load_plan(PLAN_FILE)
    rig, Z, aref, Ks, Ls = plan["rig"], plan["Z"], plan["a_ref"], plan["Ks"], plan["Ls"]
    bal_K, bal_L, tau = plan["bal_K"], plan["bal_L"], plan["tau"]
    Nk = len(aref)
    T = SAMPLE_PERIOD_S
    pk = plan["meta"]["peak"]
    log("START", f"plan {PLAN_FILE.name}: {Nk * T:.2f} s, cart within +/-{pk['x'] * 1000:.0f} mm, up to {pk['v']:.2f} m/s "
                 f"and {pk['a']:.1f} m/s^2; {Nk} tracking gains; balance K = {np.round(bal_K, 2).tolist()}")
    log("START", f"limits: accel {CART_ACCEL_MAX_M_S2} (hard {CART_ACCEL_HARD_M_S2} after rounding) m/s^2, speed "
                 f"{CART_SPEED_MAX_M_S} m/s (pushes fade to {MOTOR_TOP_SPEED_M_S} m/s), abort {ABORT_PLAN_DEG} deg / {ABORT_CART_M} m, lost {LOST_DEG} deg, "
                 f"radio gap {MAX_CONSECUTIVE_UNUSABLE} frames (balance {MAX_CONSECUTIVE_UNUSABLE_BALANCE}); "
                 f"slots {pm3.RECEIVER_SLOTS} signs {pm3.ENCODER_SIGNS}; fine timing {'ON' if FINE_TIMING else 'OFF'}")
    if dry:
        return
    pm3.angle_reader = AnglePacketReader()
    kf = SwingKF(SWING_DISTURBANCE_RAD_S2 or plan["meta"]["settings"]["SWING_DISTURBANCE_RAD_S2"])

    esp32 = arduino = None
    motor_command_sent = False
    stage = "opening serial ports"
    cycle = 0
    run_logger = None
    run_started_at = None
    stop_reason = "program exit"
    steps = None
    last_command = None
    v_state = 0.0
    mode = "SETUP"
    try:
        esp32, arduino = pm3.open_ports(need_arduino=True)
        if FINE_TIMING:
            stage = "checking Arduino /8 timing"
            verify_fine_timing(arduino)
            log("START", "Arduino confirmed /8 timing: fine motor timing ON")

        stage = "hanging calibration"
        log("READY", "Motor power OFF; centre the cart and let ALL THREE arms hang still")
        input("Press Enter when the arms have stopped swinging: ")
        pm3.angle_reader.discard_pending(esp32)
        refs = pm3.calibrate_hanging(esp32)

        if SAVE_RUN_CSV:
            fn = datetime.now().astimezone().strftime("swingup_triple_%Y%m%d_%H%M%S_%f.csv")
            run_logger = RunCsvLogger(RUN_LOG_DIRECTORY / fn, columns=COLUMNS)
            run_logger.start()
            run_logger.event("config", json.dumps({
                "schema_version": 1, "angle_protocol_version": 1, "pendulum_count": 3,
                "script": Path(__file__).name, "plan_file": PLAN_FILE.name, "plan_meta": plan["meta"],
                "fine_motor_timing": FINE_TIMING, "slots": pm3.RECEIVER_SLOTS, "signs": pm3.ENCODER_SIGNS,
                "references_counts": [float(r) for r in refs],
                "settings": {k: v for k, v in globals().items() if k.isupper() and isinstance(v, (int, float, str, bool))},
            }, separators=(",", ":"), default=str), 0.0)
            log("LOG", f"Recording every control cycle to {run_logger.path}")

        stage = "ready"
        log("READY", "Turn motor power ON. Arms hanging still, hands and cables clear of the cart and arms.")
        input("Press Enter to SWING UP (Ctrl+C stops): ")
        run_started_at = time.monotonic()
        pm3.angle_reader.discard_pending(esp32)
        stage = "holding the cart"
        motor_command_sent = True
        pm3.send_motor_command(arduino, -65535)
        last_command = -65535
        steps_zero = pm3.read_steps(arduino)
        log("START", f"Arduino replied: step count {steps_zero} is the cart's zero")
        steps = wait_hanging_still(esp32, arduino, refs, steps_zero)
        cart_m = (steps - steps_zero) * pm3.M_PER_STEP
        t_reply = time.monotonic()
        if run_logger is not None:
            run_logger.event("start", "swing-up", time.monotonic() - run_started_at)

        # observer state [th1, w1, th2, w2, th3, w3, x, v]; angles continuous (start near pi)
        x_pred = np.zeros(NZ)
        x_pred[0:2 * N:2] = math.pi
        x_pred[2 * N] = cart_m
        a_prev = 0.0
        v_state = 0.0
        k = 0
        mode = "SWING"
        why = ""
        miss_run = [0] * N
        prev_cycle = None
        next_status = time.monotonic()
        max_cycle_ms = 0.0
        first = True
        max_cmd_acc = 0.0
        log("SWING", "GO")

        while True:
            cycle += 1
            stage = f"{mode.lower()} loop"
            c0 = time.monotonic()
            cycle_period_ms = "" if prev_cycle is None else (c0 - prev_cycle) * 1000
            prev_cycle = c0

            th, fresh, raw, ages, pwrel = read_angles(esp32, refs, x_pred, RADIO_LATENCY_MS if mode == "SWING" else 0.0,
                                                      gate=GATE and mode == "SWING")
            cart_now = cart_m + v_state * max(0.0, time.monotonic() - t_reply)
            if first:          # first frame: take the angles as they are (same turn as hanging)
                th_abs = [math.pi + wrap(th[0] - math.pi)]
                for i in range(1, N):
                    th_abs.append(th_abs[-1] + wrap(th[i] - th[i - 1]))
                if all(fresh):
                    x_pred[0:2 * N:2] = th_abs
                first = False
            for i in range(N):
                miss_run[i] = 0 if fresh[i] else miss_run[i] + 1
            unusable = [i + 1 for i in range(N) if not fresh[i]]

            # ---- observer correction
            innov = np.array([wrap(th[i] - x_pred[2 * i]) for i in range(N)] + [cart_now - x_pred[2 * N]])
            if mode == "SWING":
                Kk = kf.gains(fresh, pwrel)
                x_hat = x_pred.copy()
                for i in range(N):
                    x_hat[2 * i] += Kk[i][0] * innov[i]
                    x_hat[2 * i + 1] += Kk[i][1] * innov[i]
                x_hat[2 * N] += Ls[2 * N, N] * innov[N]
            else:
                innov_b = innov.copy()
                for i in range(N):
                    if not any(fresh[: i + 1]):
                        innov_b[i] = 0.0
                x_hat = x_pred + bal_L @ innov_b
            x_hat[2 * N + 1] = v_state

            # ---- control
            a_ref_k = 0.0
            message = ""
            if mode == "SWING":
                e = np.concatenate([x_hat - Z[:, k], [a_prev - (aref[k - 1] if k > 0 else 0.0)]])
                for i in range(N):
                    e[2 * i] = wrap(e[2 * i])
                a_ref_k = float(aref[k])
                a = a_ref_k - float(Ks[k] @ e)
                err = max(abs(e[2 * i]) for i in range(N))
                if err > math.radians(ABORT_PLAN_DEG) or abs(cart_now) > ABORT_CART_M:
                    why = (f"{math.degrees(err):.0f} deg off the plan" if err > math.radians(ABORT_PLAN_DEG)
                           else f"cart at {cart_now * 1000:+.0f} mm") + f" at {k * T:.2f} s"
                    raise RuntimeError(f"swing aborted: {why}")
                if max(miss_run) > MAX_CONSECUTIVE_UNUSABLE:
                    raise RuntimeError(f"swing aborted: angle {miss_run.index(max(miss_run)) + 1} without a fresh reading "
                                       f"for {max(miss_run)} frames (radio gap; {gap_reason(miss_run.index(max(miss_run)))})")
                k += 1
                if k >= Nk:
                    for i in range(N):
                        x_hat[2 * i] = wrap(x_hat[2 * i])
                    mode = "BALANCE"
                    t_caught = time.monotonic()
                    log("CATCH", "end of the plan: balancing (Ctrl+C stops) " +
                                 " ".join(f"arm{i + 1}={math.degrees(x_hat[2 * i]):+.1f}" for i in range(N)) + "deg")
                    if run_logger is not None:
                        run_logger.event("catch", "balance", time.monotonic() - run_started_at)
            else:
                for i in range(N):
                    x_hat[2 * i] = wrap(x_hat[2 * i])
                worst = max(abs(x_hat[2 * i]) for i in range(N))
                if worst > math.radians(LOST_DEG):
                    raise RuntimeError(f"balance lost after {time.monotonic() - t_caught:.1f} s "
                                       f"({math.degrees(worst):.0f} deg)")
                if max(miss_run) > MAX_CONSECUTIVE_UNUSABLE_BALANCE:
                    raise RuntimeError(f"angle {miss_run.index(max(miss_run)) + 1} without a fresh reading for "
                                       f"{max(miss_run)} frames while balancing ({gap_reason(miss_run.index(max(miss_run)))})")
                a = -float(bal_K @ np.concatenate([x_hat, [a_prev]]))
            if abs(cart_now) > TRACK_SOFT_LIMIT_M:
                raise RuntimeError(f"cart at {cart_now:+.3f} m passed TRACK_SOFT_LIMIT_M={TRACK_SOFT_LIMIT_M}")

            # ---- limits (double swing-up script), then the timer, checked after rounding
            a = max(-CART_ACCEL_MAX_M_S2, min(CART_ACCEL_MAX_M_S2, a))
            if a * v_state > 0:
                a_lim = CART_ACCEL_MAX_M_S2 * max(0.05, 1.0 - abs(v_state) / MOTOR_TOP_SPEED_M_S)
                a = max(-a_lim, min(a_lim, a))
            v_cmd = max(-CART_SPEED_MAX_M_S, min(CART_SPEED_MAX_M_S, v_state + a * T))
            timer, v_sent = command_for(v_cmd, v_state, cart_now)
            a = (v_sent - v_state) / T
            max_cmd_acc = max(max_cmd_acc, abs(a))

            stage = "sending motor command"
            pm3.send_motor_command(arduino, timer)
            last_command = timer
            stage = "reading cart position"
            steps = pm3.read_steps(arduino)
            t_reply = time.monotonic()
            cart_m = (steps - steps_zero) * pm3.M_PER_STEP

            # ---- predict the next sample with the nonlinear model (speed lands tau after the sample)
            x_next = nl.stair_step(rig, x_hat, a_prev, a, T, tau)
            x_next[2 * N + 1] = v_sent
            a_prev = a
            v_state = v_sent

            loop_ms = (time.monotonic() - c0) * 1000
            max_cycle_ms = max(max_cycle_ms, loop_ms)
            if run_logger is not None:
                kz = min(k, Nk)
                run_logger.sample((
                    "sample", c0 - run_started_at, cycle, mode, k,
                    *[("" if r is None else r) for r in raw], *[("" if g is None else g) for g in ages],
                    *[math.degrees(v) for v in th], cart_now, steps - steps_zero,
                    *x_hat.tolist(), Z[0, kz], Z[2, kz], Z[4, kz], Z[6, kz],
                    a_ref_k, a, v_cmd, v_sent, timer, ",".join(map(str, unusable)), loop_ms, cycle_period_ms,
                    *packet_csv_values(pm3.latest_angle_packet, pm3.angle_reader), message,
                ))
            x_pred = x_next
            now = time.monotonic()
            if now >= next_status:
                log(mode, f"t={k * T if mode == 'SWING' else now - t_caught:5.2f}s " +
                    " ".join(f"arm{i + 1}={math.degrees(wrap(x_hat[2 * i])):+7.1f}" for i in range(N)) +
                    f"deg cart={cart_now * 1000:+6.0f}mm v={v_sent:+.2f}m/s a={a:+5.1f} max|a|={max_cmd_acc:.1f} "
                    f"max_cycle={max_cycle_ms:.1f}ms")
                next_status = now + STATUS_INTERVAL_S
                max_cycle_ms = 0.0

    except KeyboardInterrupt:
        stop_reason = "Ctrl+C"
        log("STOP", f"Ctrl+C in {stage} after {cycle} cycles")
    except Exception as exc:
        stop_reason = f"{type(exc).__name__}: {exc}"
        if run_logger is not None:
            run_logger.event("fault", f"stage={stage}; cycle={cycle}; mode={mode}; motor_command={last_command}; {stop_reason}",
                             "" if run_started_at is None else time.monotonic() - run_started_at)
        log("FAULT" if not isinstance(exc, RuntimeError) else "STOP", f"{mode} {stage}, cycle={cycle}: {exc}")
        if not isinstance(exc, RuntimeError):
            traceback.print_exc()
    finally:
        try:
            if arduino is not None and arduino.is_open:
                if motor_command_sent:
                    if abs(v_state) > 0.005 and "received" not in stop_reason:
                        try:
                            v = v_state
                            while abs(v) > 0.005:
                                v -= math.copysign(min(abs(v), STOP_BRAKE_M_S2 * SAMPLE_PERIOD_S), v)
                                pm3.send_motor_command(arduino, timer_for_speed(v, 0.0))
                                pm3.read_exact(arduino, 2)
                                arduino.reset_input_buffer()
                                time.sleep(SAMPLE_PERIOD_S * 0.8)
                            log("STOP", f"cart braked to a stop from {v_state:+.2f} m/s")
                        except Exception as exc:   # noqa: BLE001
                            log("FAULT", f"could not brake the cart: {exc}")
                    try:
                        pm3.send_motor_command(arduino, -1)
                        arduino.flush()
                        log("STOP", "Sent Arduino stop command")
                    except OSError as exc:
                        log("FAULT", f"could not send the stop command: {exc}")
                arduino.close()
            if esp32 is not None and esp32.is_open:
                esp32.close()
            log("STOP", "Serial ports closed")
        finally:
            if run_logger is not None:
                warning = run_logger.stop(stop_reason)
                log("STOP", warning or f"CSV saved: {run_logger.path}")


def main():
    global FINE_TIMING, PLAN_FILE, MAX_CONSECUTIVE_UNUSABLE, MOTOR_TOP_SPEED_M_S, CART_SPEED_MAX_M_S, ANY_MODEL, SWING_DISTURBANCE_RAD_S2
    ap = argparse.ArgumentParser(description="Triple pendulum swing-up and balance (2026-12-02 three-arm model).")
    ap.add_argument("--fine-timing", action="store_true", help="Arduino /8 timer (8x finer speeds); needs ArduinoSlave_Fine.ino")
    ap.add_argument("--plan", help=f"plan + gains file (default {PLAN_FILE.name})")
    ap.add_argument("--slots", help="receiver slots for arm1,joint2,joint3 (default %s)" % ",".join(map(str, pm3.RECEIVER_SLOTS)))
    ap.add_argument("--no-slot-check", action="store_true", help="skip the slot-finding nudges (use --slots / default)")
    ap.add_argument("--joint2-sign", type=int, choices=(1, -1))
    ap.add_argument("--joint3-sign", type=int, choices=(1, -1))
    ap.add_argument("--dry", action="store_true", help="load and print the plan and gains, open no ports")
    ap.add_argument("--max-gap", type=int, help=f"swing: frames in a row without a fresh angle before it stops (default {MAX_CONSECUTIVE_UNUSABLE})")
    ap.add_argument("--top-speed", type=float, help=f"speed (m/s) where pushes fade to 5 %% (default {MOTOR_TOP_SPEED_M_S}); higher = more push when fast")
    ap.add_argument("--speed-max", type=float, help=f"cart speed cap, m/s (default {CART_SPEED_MAX_M_S})")
    ap.add_argument("--any-model", action="store_true", help="accept a plan made with another arm model (e.g. the rig-fitted plans)")
    ap.add_argument("--swing-disturbance", type=float, help="swing observer disturbance, rad/s^2 (plan default 3; lower = trust the model more, less radio noise)")
    ap.add_argument("--no-push", action="store_true", help="do not push the new run log to GitHub when the script ends")
    args = ap.parse_args()
    if not args.no_push and not args.dry:
        atexit.register(pm3.auto_push_logs, RUN_LOG_DIRECTORY)
    ANY_MODEL = args.any_model
    if args.swing_disturbance is not None:
        SWING_DISTURBANCE_RAD_S2 = args.swing_disturbance
    FINE_TIMING = args.fine_timing
    if args.top_speed is not None:
        MOTOR_TOP_SPEED_M_S = args.top_speed
    if args.speed_max is not None:
        CART_SPEED_MAX_M_S = args.speed_max
    if args.max_gap is not None:
        MAX_CONSECUTIVE_UNUSABLE = args.max_gap
    if args.plan:
        PLAN_FILE = (HERE / args.plan) if not Path(args.plan).is_absolute() else Path(args.plan)
    if args.slots:
        s = [int(v) for v in args.slots.split(",")]
        if len(s) != 3 or sorted(s) != [1, 2, 3]:
            sys.exit("--slots needs the three slots for arm1,joint2,joint3, e.g. --slots 1,2,3")
        pm3.RECEIVER_SLOTS[:] = s
    if args.no_slot_check:
        pm3.SLOT_CHECK = False
    if args.joint2_sign is not None:
        pm3.ENCODER_SIGNS[1] = args.joint2_sign
    if args.joint3_sign is not None:
        pm3.ENCODER_SIGNS[2] = args.joint3_sign
    log("START", f"{Path(__file__).name} (three-arm model 2026-12-02) [SIM-checked only]")
    run_swingup(dry=args.dry)


if __name__ == "__main__":
    main()
