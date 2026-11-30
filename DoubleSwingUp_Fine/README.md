# Double swing-up with optional fine motor timing (2026-11-30)

`PythonMaster2_swingup_V2b_D_NewArms_Fine.py` = the NewArms double swing-up (`DoubleSwingUp_NewArms/`, 2026-11-20, the newest double script) plus `--fine-timing`. `ArduinoSlave_Fine/ArduinoSlave_Fine.ino` = the team's `ArduinoSlave.ino` plus the /8 timer and an ISR fix. Neither original is changed. `tools/make_fine.py` makes the Python copy from NewArms, so every change can be checked.

Ported from a friend's `PythonMaster_fine.py` / `ArduinoSlave_fine.ino` (their Python was a V2b + Sensor Server copy; only the timer part was taken).

## What changed

Python (`--fine-timing` off = byte-for-byte the same commands as NewArms, works with either sketch):
- `--fine-timing`: every speed command whose step rate is >= 1e6/65536 Hz (about 1.5 mm/s) uses the /8 prescaler (1 MHz step clock instead of 125 kHz). Bit 16 of the command's magnitude selects it. Speed steps get 8x finer: worst speed error 41 mm/s -> 4.7 mm/s at 0-1 m/s.
- Same for the swing, balance, streamed 5 ms parts and the stop brake (all go through `timer_for_speed`). The two hold commands (+/-65535) stay /64.
- `speed_of_timer` knows /8, so the model, the cart travel estimate and the CSV use the speed really sent.
- At start (after calibration, motor power still OFF) it sends probe `0x2FFFF` and needs the reply `TMR8`; otherwise it stops with "Flash ArduinoSlave_Fine.ino or run without --fine-timing".
- CSV config has `fine_motor_timing`.

Arduino:
- Magnitude 1..65535 = /64 as before; 0x10000 + top = /8. Switching prescaler keeps the elapsed count (x8 or /8).
- `0x2FFFF` answers `TMR8` and does not enable or move the motor.
- Motor enabled by the first motion/hold command (old sketch: by any first 4 bytes). `-1` still disables.
- Fix: `direction` and `position` are shared with the INT3 step ISR. Now `volatile int8_t direction` (one-byte write, atomic) and `volatile int16_t position`, copied inside `noInterrupts()/interrupts()`. Before, a step landing between the two byte reads could send a wrong cart count.
- Old Pi scripts work unchanged with this sketch.

Note: if `--fine-timing` is used with the OLD sketch, the old sketch takes the probe as a very slow step command (~2 steps/s) until the script sends `-1` a moment later. Motor power is off at that point, so nothing moves.

## Angle diagnostic

`AngleSensorDiagnostic.py` is an unchanged copy of the one in `DoubleSwingUp_V2/` (the Pi's `SinglePendulum/AngleSensorDiagnostic.py`, ba019f9). Motor power OFF; it reads only the receiver and prints all 3 slots five times a second. Ctrl+C stops it.
```
$HOME/PythonLibraries/bin/python AngleSensorDiagnostic.py
```

## Tests [SIM]

- Compiles for ATmega2560 (avr-gcc 7.3 + ArduinoCore-avr, same core as `arduino:avr:mega`): 3838 B flash, 207 B RAM. arduino-cli's own compile was not possible here (download site blocked); it runs on the Pi in the steps below.
- `tools/fake_mega_test.py` against `tools/fake_mega_fine.py` (fake Mega on a pty, fine or `--legacy`): flag-off commands identical to NewArms, /8 above 15.26 Hz, holds stay /64, signs kept, probe passes on fine / refused on legacy, streamed /8 commands: travel model = fake step count (3834 = 3834 steps). ALL PASS.
- Digital twin (`tools/twin_fine_check.py`, twin Mega patched by `tools/twin_fine.py` to behave like the new sketch; NA same_3.5s, true arms = new values, 40 s runs, paired seeds): see table below. Results in `tools/res_fine_check*.json`.
- `tools/csv_quant.py` on twin CSVs (clean, seed 61): speed error rms 2.40 mm/s -> 0.31 mm/s with `--fine-timing`; balance cart wobble 2.2 -> 2.1 mm.

| Case (48 rig-radio seeds, 8 clean) | Clean radio | Rig-like radio: catches / attempts | First try |
|---|---|---|---|
| Old sketch, flag off (= NewArms today) | 4/4 first try | 5/28 (12 seeds only) | 3/12 |
| New sketch, flag off | 8/8 first try | 15/115 (13 %) | 9/48 |
| New sketch, `--fine-timing` | 8/8 first try | 16/125 (13 %) | 8/48 |

New sketch with the flag off gave exactly the same runs as the old sketch (same seeds, same results). `--fine-timing` catches as often as without; the radio, not the speed steps, limits the catch rate in the twin. One `--fine-timing` run (seed 135) braked 4 mm past the 0.40 m soft limit after a cart-limit abort at -0.368 m (the flag-off run of the same seed stopped just inside); the run stopped safely. Abort 0.36 m vs soft limit 0.40 m leaves little braking room either way.

## Still needs the rig
- Flash and the probe on the real Mega; the cart's step count staying right while switching /64 <-> /8.
- Whether finer speed steps make the swing smoother or quieter (the twin's motor model does not show resonance or stalls).
- Which arm model to run is still open (PUC open question 25): default `--model new`, or `--model fit`.

## Rig results 2026-11-30 [HW]

- Mega step counts match the commanded speeds within 5 mm, with and without `--fine-timing`.
- Runs 102541, 103523 (flag on) and 111126 (flag off) all fail the same way: both angles stay still for ~0.9 s after the swing starts while the Mega has driven the cart 0.3 m out and back. The arm motion then matches the cart motion shifted ~0.9-1.0 s later (`tools/delay_fit.py`: 111126 arm 2 rms 80 deg at 0 s, 12 deg at 0.96 s; 103523 16 deg at 0.84 s). Cause open: cart lags its pulses, or angle data is late.
- Arm 1 (slot 1) reading also sticks: within 0.2 deg for 4 s while arm 2 swings +/-90 deg, then moves in jumps. Not caused by this script.

## Pi commands
See the thread reply / PUC session; short version:
```
mkdir -p ~/Desktop/DoubleSwingUpFine && cd ~/Desktop/DoubleSwingUpFine
B=https://raw.githubusercontent.com/TheBarnyard/ChatGPT-Pendulum-Project/8e1a054d662a50258ad287894b3c67f6cead44a3/DoubleSwingUp_Fine
for f in $(curl -fsSL $B/FILES); do curl -fsSL --create-dirs -o $f $B/$f; done
sha256sum -c SHA256SUMS
$HOME/bin/arduino-cli core install arduino:avr
$HOME/bin/arduino-cli compile -b arduino:avr:mega ArduinoSlave_Fine
$HOME/bin/arduino-cli upload -b arduino:avr:mega -p /dev/ttyACM0 ArduinoSlave_Fine
$HOME/PythonLibraries/bin/python PythonMaster2_swingup_V2b_D_NewArms_Fine.py
$HOME/PythonLibraries/bin/python PythonMaster2_swingup_V2b_D_NewArms_Fine.py --fine-timing
```
