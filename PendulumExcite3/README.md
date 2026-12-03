# PendulumExcite3: triple excitation logger with auto-push (2026-12-02)

A copy of `PendulumExcite/PendulumExcite.py` (2026-10-27). The original file was not changed.
It moves the cart in random ways (steps, kicks, pulses, sines, chirps, multisines, PRBS, noise,
sweeps, resonance, rests) with the three arms hanging, logs every 10 ms cycle, and pushes each
finished run to GitHub so it can be read from a Claude thread.

## On the Pi (only `PendulumExcite3.py` is needed: numpy + pyserial)

| Command | What |
|---|---|
| `~/PythonLibraries/bin/python PendulumExcite3.py` | excite + log until Ctrl+C, then push |
| `... --push-test` | checks the token by pushing `excite_triple/push_test.txt` |
| `... --push-pending` | pushes runs that are not pushed yet (no motor) |
| `... --no-push` | run without pushing |
| `... --seed 7`, `--only chirp,rest`, `--arms 1,3,2` | as in the original; the default arms are slots 1,2,3 (since 2026-12-03) |

To start: turn motor power OFF, centre the cart, let the arms hang still, and press Enter. Then turn motor power ON and press Enter again.
Ctrl+C once brakes the cart and saves the files, then the push runs. Ctrl+C during the push skips it,
and the run goes up next time.

## Where the logs go

- Local copy (always kept): `run_logs/excite_<date>_<time>/` next to the script. It holds samples.csv, segments.csv,
  events.csv, metadata.json, esp32_raw.bin, terminal.log, columns.txt and the script as it ran.
- GitHub: `TheBarnyard/ChatGPT-Pendulum-Project`, branch `rig-logs`, folder `excite_triple/<run>/`. The branch holds
  only logs and is created by the first push. There is one commit per run. Files over 1 MB are gzipped (`.gz`), and
  anything over 10 MB after gzip is split into `.part01`, `.part02` and so on (join them with `cat`).
- The repository is **public**, so the logs are public. A `.pushed` file in the run folder records the commit.

## One-time token setup

1. On github.com, go to Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token.
   Set Repository access to *Only select repositories*: ChatGPT-Pendulum-Project. Under Permissions → Contents, choose
   *Read and write*. Pick an expiry, generate the token, and copy it.
2. On the Pi, run the command below and paste the token at the prompt (nothing is shown as you paste):
   `bash -c 'mkdir -p ~/.config && read -rsp "Paste token: " T && echo && printf %s "$T" > ~/.config/pendulum_push_token && chmod 600 ~/.config/pendulum_push_token && echo saved'`
3. Run `--push-test`. The script never prints or logs the token.

## Changes from the original (triple)

- Arms come from receiver slots 1,2,3 (arm 1, joint 2, joint 3). **2026-12-03:** the rig logs prove slot 2 = joint 2 and
  slot 3 = joint 3. Runs logged before then used 1,3,2, so their `arm2_abs_deg` is arm 1 + joint 3 (wrong); their raw
  and unwrapped slot columns and `arm3_abs_deg` are right, so the logs stay usable. Each arm's absolute angle is the sum of the joint
  angles up to that arm. The first resonance guess is 0.68 Hz, the slowest hanging mode of the three-arm model; the
  others are 1.42 and 2.51 Hz [SIM].
- **Adaptive amplitude.** Arm 3 swings far more than arm 1, so the oscillating motions are scaled by a gain. It
  starts at 0.4, is multiplied by 0.75 after each swing hold, and by 1.1 after a motion that stays under 45 deg,
  within 0.2-1.0. The gain is in the segment params.
- **Gentler swing hold.** The hold still triggers when any arm passes 90 deg. It now brakes at 1.5 m/s^2 (in the sim,
  a hard stop flung arm 3 over the top) and resumes after every arm has stayed inside 60 deg for 3 s.
- The limits are unchanged: plan +/-0.15 m, soft 0.20 m, abort 0.25 m, 0.6 m/s, 6 m/s^2.

## Checks [SIM only, not run on the rig yet]

- Fake rig (`tools/fake_excite3.py`, `tools/batch_excite3.py`): the real script on a virtual clock, with the
  nonlinear three-arm plant (2026-12-02 model) and the rig-fitted radio model. Four 5-minute runs all finished
  cleanly. Peak commanded cart accel was 5.9 m/s^2, travel was within 0.13 m, and there were 1-2 swing holds per run.
  Holds took 10-41 % of the time, because the triple keeps swinging for a long time at the fitted pivot damping.
  After a hold triggers, arm 3 can still swing to 140-160 deg as energy moves between the arms; the hold only stops
  adding energy.
- Push (`tools/test_push.py`): tested against a mock of the GitHub git-data API, all passed. Covered: no token, bad
  token (stops, no markers), first push creating the logs-only branch, a second run added to it, a teammate's push
  in between (redone on the new head), gzip and parts rejoining byte-exact, unfinished or empty runs skipped, and a
  second `--push-pending` doing nothing.
- The read calls also worked against the real GitHub API. Write calls could not be tested against real GitHub from
  the cloud (the proxy blocks API writes), so the first real write is your `--push-test`.

# PendulumExcite3_hot.py: high-energy version (2026-12-02)

It is a copy of PendulumExcite3.py (unchanged), for big motions, chaos and rattle. It runs in the same folder, with the same token and the same push.
- Cart limits: 1.0 m/s and 12 m/s^2. Every sent speed changes by at most 15 m/s^2 per 10 ms, after timer rounding. Plan +/-0.25 m, soft brake 0.30 m, abort 0.36 m.
  **Centre the cart before starting.** The limit switches and the stop button freeze the Arduino as before.
- Energy level: 0.35 at the start, rising to 1.0 over 10 min. It scales every motion's speed and accel. Flags: `--start-level`, `--ramp-s`, `--accel`, `--speed` (these can only lower the caps).
- New motions: pump (closed-loop swing pumping that takes the arms over the top), shake (2.5-8 Hz square shaking at full accel), bang (random full-range moves with reversals at speed).
- Energy hold instead of the 90 deg hold: the arms' energy is capped at 1.4 x level x E_UP (all arms upright = 3.26 J). Above the cap the cart brakes at 4 m/s^2 and holds until the energy is under 80 % of the cap and the arms are under 1500 deg/s for 1 s. Any arm over 3000 deg/s also triggers a hold.
- Logs: `run_logs/hot_<stamp>/`, pushed to rig-logs `excite_triple_hot/`.
- [SIM] Two 12-minute runs with rig radio: clean, sent accel <= 13.9 m/s^2, travel <= 0.26 m. Holds took 39-47 % of the time (the arms keep their energy a long time at the fitted damping). Pump takes the arms over the top in 1-3 s at full level. Not run on the rig yet.

## Also in this folder
`AngleSensorDiagnostic.py` (unchanged copy from TripleRig_A18 / DoubleSwingUp_Alu, needs `angle_protocol.py`): live receiver status and ages for the three angles.

# PendulumExcite3_accel.py: acceleration limit only (2026-12-03)
A copy of PendulumExcite3_hot.py (unchanged). Barney: no max energy or velocity, only a max acceleration.
- It has no arm energy hold, no spin hold and no ramp (full level from the start), and no cart speed limit in the motions.
  The speed ceilings that remain are physical: the track (soft brake from sqrt(2 x accel x distance to 0.30 m)) and the
  Arduino timer (3.0 m/s with ArduinoSlave_Fine, detected at start by its TMR8 probe; 1.2 m/s with the old sketch).
- Accel limit 8 m/s^2 by default, `--accel` up to 12. The sent speed changes by at most 1.25 x that per 10 ms.
- Kept: plan +/-0.25 m, soft 0.30 m, abort 0.36 m, missing-angle pause and stop, limit switches, stop button, Ctrl+C.
- Logs: `run_logs/accel_<stamp>/`, pushed to rig-logs `excite_triple_accel/`.
- [SIM] With the joint friction fitted from the 2026-12-02 rig run (ModelCheck_A18), the energy chokes off by itself:
  at 8 m/s^2 the peak was 5.2 J (1.6 x all-upright) and 1650 deg/s; at 12 m/s^2 it was 18.7 J and 2550 deg/s. Cart up to
  1.9 m/s (8) / 2.4 m/s (12), sent accel <= 9.7 / 14.8 m/s^2, travel <= 0.26 m. With the model's original low friction the
  sim runs away (arms > 15000 deg/s), so the real friction is what limits it.

## 2026-12-03 fix: pump starter (hot + accel)
First rig run accel_20261203_152335 drew pump first and the cart sat still for 27 s: the rig's encoders read 0 counts of
noise at rest, so arm 1's rate was exactly 0 and the closed loop `sgn(w1 cos th1)` never gave a drive (the sim had 1 count
of noise, which hid it). Now, while arm 1 swings less than ~3 deg, the pump drives an open-loop square wave at the hanging
frequency (0.68 Hz) until the swing passes ~8 deg, then pumps closed-loop as before. Falling back to the starter after
closed-loop pumping counts as a wrong sign and flips it. [SIM] quiet encoders (tools/run_hot.py ... quiet): the pump now
starts and confirms its sign. Not yet run on the rig.
