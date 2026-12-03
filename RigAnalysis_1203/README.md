# RigAnalysis_1203: what the 2026-12-02/03 triple rig logs show

Analysis of the 8 triple excitation runs on branch `rig-logs` (`excite_triple/`, `excite_triple_hot/`,
`excite_triple_accel/`; 41 min). Full write-up with charts: the Claude Doc "Triple rig logs 2026-12-02/03: real
motion, model and motor drag". Cloud analysis, Python 3 + numpy/scipy/pandas; paths inside the scripts point at
the cloud session's scratch folders (`/tmp/claude-0/rig/...`), change them to run elsewhere.

## Findings

1. **Receiver slots are 1, 2, 3 = arm 1, joint 2, joint 3** [HW]. The triple scripts read 1, 3, 2, so the logged
   `arm2_abs_deg` was arm 1 + joint 3. Raw slot angles and `arm3_abs_deg` were right; `rigdata.py` rebuilds
   everything from the raw slots. Fixed in the scripts in commit fcb0ec5.
2. **The arms follow the CAD three-arm model** to 0.59/0.56/0.69 deg 0.5 s ahead (median, swings under 90 deg,
   951 windows not used in the fit). **Fitted model: 0.23/0.28/0.44 deg** (`fit_oe.py`, `oe_fit.json`):
   Pg 5.175/3.680/1.531 (CAD 5.177/3.776/1.675), H22 0.880 (0.907), H33 0.407 (0.446), joint damping
   0.083/0.003/0.018 1/s (CAD 0.010/0.008/0.008), joint 1 dry friction 0.153 rad/s^2 (0.0024 N m), cart travel
   0.982 of the step count, cart lag 4.6 ms (all per J1 = 0.0156 kg m^2) [HW].
3. **Motor drag** (`pulse_follow.py`, 1,036 pulses of 3+ m/s^2 for 30+ ms, arms under 450 deg/s): the cart made
   at least 85 % of the commanded speed change in 94-96 % of pulses up to 9 m/s^2, 40 % at 9-11 m/s^2. Pulses of
   7+ m/s^2 failed 0 % below 0.3 m/s, 3 % at 0.3-0.5, 29 % at 0.5-0.65 and 100 % at 0.65+ m/s (n = 7); by drive
   force needed: 12 % at 8-11 N, 52 % at 11-14 N, 75 % above 14 N. Slowing down fails like speeding up. Lost
   distance is never made up [HW]. Cause not known: torque at speed, or a slip outside the motor's encoder
   (pulley set screw, belt teeth) [HYP]; rig checks in the doc.
4. **Data quality** (`quality.py`): radio 99.6-100 % valid per joint, sample age p99 13-31 ms (max 50), Pi loop
   10.0 ms (p99 10.3, up to 17 stalls over 15 ms per run, worst 169 ms), Arduino reply p99 4.7 ms. The hot runs
   ran on the coarse timer, the accel chirp on the fine /8 timer (ArduinoSlave_Fine on the Mega).

## Scripts (run in this order)

| Script | Does |
|---|---|
| `load_runs.py` | Reads every run (`samples.csv`, `.csv.gz`, `.csv.gz.partNN`) into a cached `.npz` |
| `quality.py` | Per-run radio, loop, Arduino and status statistics |
| `rigdata.py` | Rebuilds arm angles from the raw slots (1, 2, 3) on the receiver clock, 100 Hz grid, filters |
| `sysid_ls.py` | Equation-error least squares of the ratio model (first look, robust IRLS) |
| `simfit.py` | Batched simulator of the ratio model (joint damping + dry friction, cart lag) |
| `fit_oe.py` | Output-error fit (1 s windows, 700 fitted, 951 held out) |
| `cart_smoother.py` | Extended Kalman (RTS) smoother: arms as accelerometers, cart acceleration error as a state |
| `drag.py`, `drag_scan.py` | Force budget and every span where the cart did not follow (noisy at high arm spin) |
| `pulse_follow.py` | Following ratio for each hard pulse: the cleanest drag measure |
| `plot_events.py` | Chart of six drag events: commanded vs actual cart acceleration, speed and position (`results/drag_events.png`) |

`results/`: `oe_fit.json` + `oe_fit.log` (fitted model and its validation), `ls_fit.json` (first-look least squares),
`quality.json` (per-run data quality), `pulse_follow.json` (all 1,036 pulses), `drag_events.png`.

The fitted model went into the new training ([`RL_Triple_Rig`](../RL_Triple_Rig), `model/params.json` 'triple' and
`model/triple_pendulum.xml`), with a rig-mode simulator built from findings 1-4.
