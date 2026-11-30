# Single swing-up with optional fine motor timing (2026-11-30)

`PythonMasterUpExpClaudeImproved_Fine.py` is a copy of the team's best single swing-up,
`LegacyPi/Code/SinglePendulum/PythonMasterUpExpClaudeImproved.py` (etwan007/ENGT480, branch
`experiment/legacy-pi-recovery`, commit ba019f9; the original is not changed). It was made by
`tools/make_single_fine.py` from the unchanged copy in `tools/`.

## What changed
- `--fine-timing`: every speed command at or above 1e6/65536 Hz (about 1.5 mm/s) uses the Mega's Timer3 /8
  prescaler (1 MHz step clock, 8x finer speed steps). Bit 16 of the command's magnitude selects /8.
  It needs `ArduinoSlave_Fine.ino` (the sketch in `../DoubleSwingUp_Fine/ArduinoSlave_Fine/`, already
  flashed on 2026-11-30). After the hanging calibration, with motor power still off, the script sends the
  probe 0x2FFFF and stops unless the Mega answers `TMR8`.
- The start command and the hold commands (+/-65535) stay /64.
- Without `--fine-timing` every command is the same as the original, so it works with either sketch.
- The CSV config records `fine_motor_timing` and the script name.
- Everything else (IDENTIFY, energy pumping, catch, LQG, auto-trim, prompts, CSV columns) is unchanged.
- Helpers (`angle_protocol.py`, `angle_packet_fallback.py`, `run_csv_logger.py`, `live_offset_keys.py`,
  `AngleSensorDiagnostic.py`) are unchanged copies from the same legacy folder (receiver protocol v1).

## Tests [SIM]
- `tools/hil_single.py` runs the real script, with only its two serial paths changed, against a fake ESP32
  receiver (protocol v1, 100 Hz), a fake Mega (fine sketch or `--legacy`) and a pendulum plant driven by the
  cart's step rate, in real time. 30 s runs after the motor-on Enter:

| Run | IDENTIFY period | Catches | Balanced | /8 commands |
| --- | --- | --- | --- | --- |
| fine sketch, `--fine-timing`, w0 7.34 | 0.853 s | 2 (1 loss at cart +0.22 m) | 22.6 s | 1524 of 2974 |
| fine sketch, `--fine-timing`, w0 7.29 | 0.860 s | 1 | 23.5 s | 1435 of 2977 |
| fine sketch, flag off, w0 7.29 | 0.860 s | 1 | 24.5 s | 0 |
| old sketch, flag off, w0 7.34 | 0.854 s | 2 (1 loss at cart +0.23 m) | 22.7 s | 0 |
| old sketch, `--fine-timing` | stops before motor-on: "Arduino did not confirm /8 timing (reply b'\x00\x00')"; stop command sent | | | |
| fine sketch, `--fine-timing`, angle data 1.0 s late | 0.795 s, "swing shrinks -44%" | 0 | 0 s: cart hit the 0.30 m soft limit | |

  Every run ended with the -1 stop command (motor disabled).
- `tools/sim_fine_compare.py` (PUC `Math/Single/sims/single_sim.py`, 20 seeds, 25 s, w0 7.34 +/- 0.15,
  calibration error +/-1.5 deg, one push): /64 caught 20/20, median first catch 5.8 s, balanced 19.2 s;
  /8 caught 20/20, 5.4 s, 19.2 s. Balance noise the same (0.07 deg, 2.8 mm). Fine timing neither helps nor
  hurts the single in sim; its 8x finer speed steps matter most at low speeds.

## Still needs the rig
- Arm 2 off: the single uses slot 1 (arm 1, TX1) only.
- Slot 1 has been sticking (2026-11-30 double runs): if IDENTIFY cannot time the swings, or slot 1 sits on
  one count while arm 1 moves, fix that first.
- If the angle data is about 1 s late (open question from the 2026-11-30 double runs), IDENTIFY gives a
  wrong period with a growing swing ("swing shrinks" negative) and the swing-up runs into the soft limit.

## Pi commands (fish shell: type `bash` first, one line at a time)
```
bash
mkdir -p ~/Desktop/SingleSwingUpFine && cd ~/Desktop/SingleSwingUpFine
B=https://raw.githubusercontent.com/TheBarnyard/ChatGPT-Pendulum-Project/aa06a6fe7b684c5f53404722bca5fb3ce6e4d3db/SingleSwingUp_Fine
for f in $(curl -fsSL $B/FILES); do curl -fsSL --create-dirs -o $f $B/$f; done
sha256sum -c SHA256SUMS
$HOME/PythonLibraries/bin/python PythonMasterUpExpClaudeImproved_Fine.py
$HOME/PythonLibraries/bin/python PythonMasterUpExpClaudeImproved_Fine.py --fine-timing
```
