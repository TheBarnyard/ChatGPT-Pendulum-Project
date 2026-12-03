# TripleRig_A18: triple balance + triple swing-up on the rig (2026-12-02 three-arm model)

**2026-12-03: receiver slots fixed to 1,2,3** (arm 1, joint 2, joint 3). The rig logs prove this order; the scripts used
1,3,2 before, so they read joint 3 as joint 2. Reinstall from the new commit. `--slots` still overrides.

New files, no team file changed. Arm values = the 2026-12-02 three-arm model (aluminum arm 1 from CAD
`arm_1.stp` + hub kit; ABS-printed arms 2 and 3 with the same hub kit, arm 3 without shaft):

| link | mass | CoM from its pivot | inertia about CoM |
|---|---|---|---|
| 1 (200 mm) | 144.6 g | 134.7 mm | 7.192e-4 kg m^2 |
| 2 (250 mm) | 146.8 g | 129.2 mm | 1.716e-3 kg m^2 |
| 3 (300 mm) | 160.0 g | 163.4 mm | 2.697e-3 kg m^2 |

Each joint's shaft assembly is counted in the arm above it. Printed bodies were not weighed [SIM values].

## Files (downloaded to the Pi)

| File | What |
|---|---|
| `PythonMaster3_triple_A18.py` | Triple BALANCE. Copy of `TripleBalance_Alu/PythonMaster3_triple_Alu.py` with `--arms a18` (default) and a countdown-start fix (see below). Same `--check`, `--log`, `--countdown`, `--slots`, sign flags. Cart accel cap 15 m/s^2. |
| `PythonMaster3_swingup_A18.py` | Triple SWING-UP + catch + balance (new). Team method of `PythonMaster2_swingup.py`/V2b for 3 arms: stored plan, time-varying LQR, nonlinear observer (radio-aware), balance LQR after the plan. Uses the balance script's receiver/Arduino helpers. Every command is checked after timer rounding: speed change <= 17.5 m/s^2 per 10 ms (rig limit 18). One attempt per run. Swing stops after 30 frames in a row without a fresh angle (`--max-gap`, was 8; balance phase 8). |
| `triple_swingup_A18_4.5s.json` | Plan + gains: 4.5 s, cart within +/-0.25 m, 0.75 m/s, peak 6.1 m/s^2 (rig limits of the double plans). |
| `gap_report.py` | Summary of a run CSV: per angle receiver status counts, radio ages, longest unusable run, last 25 cycles. `python3 gap_report.py` (newest swing-up CSV). |
| `nlink_cart.py` | Nonlinear n-arm model (PUC `Math/shared/nlink_cart.py`, identical). |
| `angle_protocol.py`, `angle_packet_fallback.py`, `run_csv_logger.py` | Team helpers (unchanged copies). |
| `AngleSensorDiagnostic.py` | Receiver diagnostic (unchanged copy from DoubleSwingUp_Alu). |
| `ArduinoSlave_Fine/ArduinoSlave_Fine.ino` | Mega sketch with optional /8 timer (2026-11-30). Old commands behave exactly as `ArduinoSlave.ino`, so both scripts run with either sketch; `--fine-timing` needs this one. |

## Countdown-start fix (balance)
In the old countdown the filter predicted the held arms as falling (model step while hands held them), so at GO it
believed the arms were already moving and kicked the cart at full 15 m/s^2. Now, during the countdown, the arm speeds
are held at zero and the angles are only filtered. [SIM] Before: 0/2 held (both the Alu and the A18 script) with a
clean radio; after: holds when the arms are let go within ~0.05 s of GO.

## Simulated-rig checks [SIM]
Real scripts on a virtual clock (`tools/fake_rig.py`, `tools/fake_rig_swing.py`): nonlinear three-arm plant, receiver
protocol v1 frames, rig-fitted radio model (2026-11-04: blockages, 30 % failed sends with retries, FIFO queue),
encoder noise, Arduino timing.

Balance (`tools/batch_a18_manual.py`, manual start, 40 s):
- rig radio 4/4, mass and inertia +/-15 % 4/4, arm 2+3 CoM +10 mm 2/2, let go 0.10 s late 2/2, cart 60-84 mm
  (209 mm when let go late);
- fails with encoder zero errors of 1 / 0.5 / -0.5 deg (0/2), as the earlier triple scripts did.
Countdown start (`tools/batch_a18.py`): 7/16, worse than the manual start. Prefer the manual start (one person holds
the arms, a second presses Enter).

Swing-up (`tools/fake_rig_swing.py`, `tools/batch_swing_a18.py`; also the team closed-loop sim `tools/swing_sim.py`):
- Ideal radio (fixed 3 ms delay, no losses): swings up, catches, balances. Peak commanded cart acceleration 10.5 m/s^2
  (16.0 with 2-count encoder noise). Team sim: exact model, noise, mass +/-5 %, pivot friction x3 caught; inertia +10 % did not.
- **Rig-fitted radio model (2026-11-04): 0 catches in about 40 runs** (6 seeds, mass +/-5 %, inertia +/-10 %, CoM +/-5 mm,
  `--fine-timing`, observer and tracking-gain variants, reading gating). Every run aborts at 3.6-4.2 s of the 4.5 s plan,
  35 deg off the plan, with the cart saturating at 16-17.5 m/s^2. Even 10 % lost sends, or the blockages alone, break it;
  a loss-free link (about 2 ms delay) catches. Cause: readings that wait in the transmitter's retry queue arrive several
  ms older than the receiver's age says, which costs 5-8 deg of estimate error at the fast moments; the triple plan has no
  margin left to recover that late in the swing.
- A slower 5.0 s plan (`tools/plan_5.0.json`, peak 6.4 m/s^2) was no better: clean radio catches, rig radio 0/6 (aborts at 3.1-3.3 s).
- So on the rig expect an abort near the end unless the radio link is much cleaner than the 2026-11-04 fit. It is safe
  to try: aborts brake at 8 m/s^2 and every command is <= 17.5 m/s^2.

## Pi commands
See the reply in the project thread (fish shell: every line starts with `bash -c`).
