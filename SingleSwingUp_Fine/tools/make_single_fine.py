"""usage: python3 make_single_fine.py PythonMasterUpExpClaudeImproved.py ../PythonMasterUpExpClaudeImproved_Fine.py
Make the fine-timing single swing-up from the team's best single (etwan007/ENGT480 branch
experiment/legacy-pi-recovery, commit ba019f9, LegacyPi/Code/SinglePendulum/; the original is not changed).
Adds --fine-timing: the Arduino's Timer3 /8 prescaler (bit 16 of the 4-byte command, ArduinoSlave_Fine.ino)
for every speed command at or above 1e6/65536 Hz. Without the flag every command is byte-for-byte the same."""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding="utf-8").read()


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:80])
    s = s.replace(old, new)


rep('import numpy as np\n', '''# PythonMasterUpExpClaudeImproved_Fine.py (2026-11-30): COPY of PythonMasterUpExpClaudeImproved.py
# (etwan007/ENGT480 experiment/legacy-pi-recovery ba019f9) with optional fine motor timing. Changes only:
#   - --fine-timing: speed commands use the Arduino's Timer3 /8 prescaler (1 MHz step clock instead of
#     125 kHz, 8x finer speed steps) whenever the step rate is >= 1e6/65536 Hz (about 1.5 mm/s); bit 16 of
#     the command's magnitude selects /8. Needs ArduinoSlave_Fine.ino; the script checks it first
#     (probe 0x2FFFF, reply "TMR8") while motor power is still off, and stops if it is missing,
#   - the two hold commands (+/-65535) and the start command stay /64,
#   - without --fine-timing every command is the same as the original (works with either sketch),
#   - CSV config records fine_motor_timing and the script name.
import argparse
import numpy as np
''')

rep('''from angle_packet_fallback import (MissingAnglePacketError, collect_valid_samples,
                                   estimate_with_angle)
''', '''from angle_packet_fallback import (MissingAnglePacketError, collect_valid_samples,
                                   estimate_with_angle)

TIMER_MAX_TOP = 65535
FINE_TIMER_STEP_HZ = 1000000.0   # 16 MHz / 8 / 2 toggles per step (--fine-timing)
FINE_TIMER_FLAG = 0x10000        # bit 16 of the command's magnitude selects /8
FINE_TIMER_PROBE = 0x2FFFF       # "do you have /8?"; ArduinoSlave_Fine answers TMR8 and does not move
FINE_TIMER_REPLY = b"TMR8"
_arg_parser = argparse.ArgumentParser(
    description="Single pendulum identify, swing-up and LQG balance; optional /8 fine motor timing.")
_arg_parser.add_argument("--fine-timing", action="store_true",
                         help="use the Arduino's /8 timer (8x finer speeds); needs ArduinoSlave_Fine.ino, checked at start")
FINE_TIMING = _arg_parser.parse_args().fine_timing
''')

rep('''def calibrate_from_hanging(sample_count=50):''', '''def verify_fine_timing(arduino):
    """Ask the Arduino whether it has the /8 timer (ArduinoSlave_Fine.ino). Raises if not."""
    msg = "Arduino did not confirm /8 timing (reply %r). Flash ArduinoSlave_Fine.ino or run without --fine-timing."
    arduino.reset_input_buffer()
    arduino.write(struct.pack("<i", FINE_TIMER_PROBE))
    arduino.flush()
    data = bytearray()
    deadline = time.monotonic() + 0.5
    while len(data) < len(FINE_TIMER_REPLY) and time.monotonic() < deadline:
        data.extend(arduino.read(len(FINE_TIMER_REPLY) - len(data)))
    if bytes(data) != FINE_TIMER_REPLY:
        raise RuntimeError(msg % bytes(data))


def calibrate_from_hanging(sample_count=50):''')

rep('''motor_command_sent = False
''', '''motor_command_sent = False
motor_probe_sent = False       # Fine: the /8 probe went out (send the stop command at the end)
''')

rep('''            if motor_command_sent:
                try:''', '''            if motor_command_sent or motor_probe_sent:
                try:''')

rep('''current_stage = "waiting for motor power on (swing-up mode)"
''', '''if FINE_TIMING:                # Fine: check the sketch while motor power is still off
    current_stage = "checking Arduino /8 timing (--fine-timing)"
    motor_probe_sent = True
    verify_fine_timing(arduino)
    log("START", "Arduino confirmed /8 timing: fine motor timing ON")
else:
    log("START", "fine motor timing OFF (/64 timer, as the original)")
current_stage = "waiting for motor power on (swing-up mode)"
''')

rep('''        "schema_version": 2, "angle_protocol_version": 1, "sample_period_s": Ts,''',
    '''        "schema_version": 2, "angle_protocol_version": 1, "sample_period_s": Ts,
        "script": Path(__file__).name, "fine_motor_timing": FINE_TIMING,''')

rep('''        #convert frequency to timer top value
        if f > 2 or f < -2:''', '''        #convert frequency to timer top value
        if FINE_TIMING and abs(f) >= FINE_TIMER_STEP_HZ / (TIMER_MAX_TOP + 1):
            # Fine: Timer3 /8, step rate = 1e6/(top+1); bit 16 of the magnitude selects /8
            top = max(1, min(TIMER_MAX_TOP, int(round(FINE_TIMER_STEP_HZ / abs(f))) - 1))
            pulses = (top + FINE_TIMER_FLAG) if f > 0 else -(top + FINE_TIMER_FLAG)
        elif f > 2 or f < -2:''')

open(dst, "w", encoding="utf-8").write(s)
print("wrote", dst)
