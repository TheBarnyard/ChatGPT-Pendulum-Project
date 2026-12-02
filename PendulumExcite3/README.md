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
| `... --seed 7`, `--only chirp,rest`, `--arms 1,2,3` | as in the original; the default arms are slots 1,3,2 |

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

- Arms come from receiver slots 1,3,2 (arm 1, joint 2, joint 3). Each arm's absolute angle is the sum of the joint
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
