# TripleRig_1209 (2026-12-09)

Copies of `TripleRig_A18` (commit fcb0ec5) for the 2026-12-09 rig session. Originals not changed.

| File | What |
| --- | --- |
| `PythonMaster3_triple_1209.py` | Triple BALANCE (= `PythonMaster3_triple_A18.py`) + SLOT GUARD |
| `PythonMaster3_swingup_1209.py` | Triple SWING-UP (= `PythonMaster3_swingup_A18.py`), imports the balance copy, so it gets the guard |
| `AngleDiag3.py` | Angle diagnostic, motor off: same slot assignment as the scripts, one line per 0.5 s (`--check` layout) + miss % and jump count per arm |

## Slot guard
Before the hanging calibration every run does a 3-step check (motor off, ~15 s):
1. arms hang still: every slot must be present (>= 80 % frames) and steady (< 1.3 deg). A slot that jumps while still = two transmitters on one SENDER_ID -> refuses.
2. hold arm 2, swing only arm 3: the slot that moves (>= 8 deg, >= 3x any other) = joint 3.
3. hold arm 1, swing arm 2: the moving slot of the other two = joint 2; the last = arm 1.

It USES the slots it found (prints `!!!` if they differ from the default 1,2,3) and saves them in `slot_map_last.json` (AngleDiag3 reads it). Unclear -> stops, no motor command. During a run a slot that jumps > 45 deg in one frame is treated as missing (3 in a row = accepted). `--no-slot-check` skips the nudges and uses `--slots` / 1,2,3.

Fake-rig: balance copy 4/4 held 20 s with rig radio + 18 m/s^2 stall (`--no-slot-check`); guard tested on fake packets (1,2,3 / 1,3,2 / 3,1,2 found; flip-flop and unclear refused) [SIM].

## Start angle for balance [SIM, rig radio, 18 m/s^2 stall, a18 model]
Angle of each arm from vertical at release, others straight up:
- arm 1 alone (whole stack tilted at joint 1, arms 2/3 in line): held up to 4 deg (6 deg: 1 of 4).
- arm 2 alone (bent at joint 2): 1.5 deg held, 1.75 deg falls.
- arm 3 alone (bent at joint 3): 1 deg held; 1.25-1.75 deg 4 of 6.
- all three in one straight line tilted: 4 deg held, 5 deg 1 of 3.
So: keep arms 2 and 3 in line with arm 1 within ~1 deg; the whole straight stack may lean ~3-4 deg.

## 2026-12-09 rig update
- Rig swing-ups (4 runs, after Pi reboot + transmitter resets) follow the plan within 1-3 deg for 1.5 s and abort at 3.55-3.59 s: the cart sits at 0.831 m/s with accel 0 because the next coarse timer step (0.890 m/s) needs 5.9 m/s^2 in one 10 ms step but the push cap at that speed is 16 x (1 - v/MOTOR_TOP_SPEED 1.0) = 2.7 m/s^2.
- Swing-up flags: `--top-speed` (default 1.0; 1.6 gives 7.7 m/s^2 at 0.83 m/s), `--speed-max` (default 1.0). `--fine-timing` (ArduinoSlave_Fine on the Mega) makes the step 0.7 m/s^2.
- `push_logs.py`: pushes new run_logs/*.csv to rig-logs/triple_1209/ (token ~/.config/pendulum_push_token).

## 2026-12-11 update: rig-fitted swing-up plan
- The 12-09 logs (38 runs before the extra weight, 1098 half-second windows) follow the 12-03 FITTED model (median 0.5 s error 0.95/1.06/1.65 deg) much better than the CAD a18 model the default plan uses (1.77/2.04/2.16 deg). The real arm 3 has ~9 % less gravity torque than CAD (Pg3 1.53 vs 1.67) [HW fit]. Extra weight on arm 3 moves the rig toward the CAD plan, which is likely why the weighted runs got further.
- New plan `triple_swingup_rigfit_5.0s_cm0.10.json`: the train-loop plan t20_h_e30 (5.0 s, 0.2 m track, 0.7 m/s, peak 9.4 m/s^2, made with the fitted model), converted with `tools/make_pi_plan_from_loop.py`, TV-LQR cart weight 0.10 m.
- New swing-up flags: `--any-model` (accept a plan made with another arm model), `--swing-disturbance` (swing observer disturbance, plan default 3 rad/s^2; lower = smoother estimate, less radio noise).
- Fake rig with 12-09 radio (`RADIO_1209`: ~4 % unusable/arm, age p99 14 ms), fitted-model truth, `--fine-timing --speed-max 1.5`: rigfit plan + `--swing-disturbance 1.0` held 3 of 6; A18 plan 0 of 4 (fails ~3.6 s like the rig) [SIM]. Remove the extra weight for the rigfit plan.
- 2026-12-11: AUTO-PUSH. When the balance or swing-up script ends (also after Ctrl+C or an abort), it starts `push_logs.py` in the background for any run_logs/*.csv not pushed yet; result in `run_logs/push_last.log`. A failed push (no Wi-Fi) is retried at the next run's end. `--no-push` turns it off for one run. Tested against a mock GitHub API [SIM].
