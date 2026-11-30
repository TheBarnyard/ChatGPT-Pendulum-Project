"""usage: python3 make_fine.py PythonMaster2_swingup_V2b_D_NewArms.py PythonMaster2_swingup_V2b_D_NewArms_Fine.py
Make the fine-timing double script from the NewArms one (which stays unchanged). Adds --fine-timing:
the Arduino's Timer3 /8 prescaler (bit 16 of the 4-byte command, ArduinoSlave_Fine.ino) for every
speed command, including the stop brake. Without --fine-timing the commands are byte-for-byte the same.
Ported from the friend's PythonMaster_fine.py (a V2b + Sensor Server copy); only the timer part is taken."""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding="utf-8").read()


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:80])
    s = s.replace(old, new)


rep('# PythonMaster2_swingup_V2b_D_NewArms.py: COPY of', '''# PythonMaster2_swingup_V2b_D_NewArms_Fine.py: COPY of PythonMaster2_swingup_V2b_D_NewArms.py with
# optional fine motor timing (2026-11-30; the NewArms file is not changed). Changes only:
#   - --fine-timing: speed commands use the Arduino's Timer3 /8 prescaler (1 MHz step clock instead of
#     125 kHz, 8x finer speed steps) whenever the step rate is >= 1e6/65536 Hz (about 1.5 mm/s); bit 16 of
#     the command's magnitude selects /8. Needs ArduinoSlave_Fine.ino; the script checks it first
#     (probe 0x2FFFF, reply "TMR8") while motor power is still off, and stops if it is missing,
#   - the model, the cart travel estimate, the swing/balance commands and the stop brake all use the
#     speed the motor really gets (speed_of_timer knows /8); the two hold commands (+/-65535) stay /64,
#   - without --fine-timing every command is the same as NewArms (works with either sketch),
#   - CSV config records fine_motor_timing.
# Ported from a friend's PythonMaster_fine.py (V2b based); only the timer part was taken.
# PythonMaster2_swingup_V2b_D_NewArms.py: COPY of''')

rep('TIMER_STEP_HZ = 125000.0\n', '''TIMER_STEP_HZ = 125000.0         # 16 MHz / 64 / 2 toggles per step
FINE_TIMER_STEP_HZ = 1000000.0   # 16 MHz / 8 / 2 toggles per step (--fine-timing)
TIMER_MAX_TOP = 65535
FINE_TIMER_FLAG = 0x10000        # bit 16 of the command's magnitude selects /8
FINE_TIMER_PROBE = 0x2FFFF       # "do you have /8?"; ArduinoSlave_Fine answers TMR8 and does not move
FINE_TIMER_REPLY = b"TMR8"
FINE_TIMING = False              # set by --fine-timing
''')

rep('''def speed_of_timer(timer):
    """Cart speed, m/s, that a timer command gives (0 for the two hold commands)."""
    if timer in (65535, -65535):
        return 0.0
    return -math.copysign(TIMER_STEP_HZ / (abs(timer) + 1), timer) * M_PER_STEP
''', '''def speed_of_timer(timer):
    """Cart speed, m/s, that a timer command gives (0 for the two hold commands; bit 16 = /8 timer)."""
    magnitude = abs(int(timer))
    if magnitude == TIMER_MAX_TOP:
        return 0.0
    fine = magnitude >= FINE_TIMER_FLAG
    top = magnitude - FINE_TIMER_FLAG if fine else magnitude
    hz = FINE_TIMER_STEP_HZ if fine else TIMER_STEP_HZ
    return -math.copysign(hz / (top + 1), timer) * M_PER_STEP


def verify_fine_timing(arduino):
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
''')

rep('''    step_hz = -v / M_PER_STEP
    icr = max(1, min(65535, int(round(TIMER_STEP_HZ / abs(step_hz))) - 1))
    return (icr if step_hz > 0 else -icr), step_hz
''', '''    step_hz = -v / M_PER_STEP
    fine = FINE_TIMING and abs(step_hz) >= FINE_TIMER_STEP_HZ / (TIMER_MAX_TOP + 1)
    hz = FINE_TIMER_STEP_HZ if fine else TIMER_STEP_HZ
    icr = max(1, min(TIMER_MAX_TOP, int(round(hz / abs(step_hz))) - 1))
    if fine:
        icr += FINE_TIMER_FLAG
    return (icr if step_hz > 0 else -icr), step_hz
''')

rep('''    motor_command_sent = False
    cycle = 0
''', '''    motor_command_sent = False
    motor_probe_sent = False       # Fine: the /8 probe went out (send the stop command at the end)
    cycle = 0
''')

rep('''        log("CAL", f"arm 1 hanging {down1:.1f} counts (upright {upright1:.1f}); arm 2 aligned {aligned2:.1f} counts")
''', '''        log("CAL", f"arm 1 hanging {down1:.1f} counts (upright {upright1:.1f}); arm 2 aligned {aligned2:.1f} counts")

        if FINE_TIMING:            # Fine: check the sketch while motor power is still off
            stage = "checking Arduino /8 timing (--fine-timing)"
            motor_probe_sent = True
            verify_fine_timing(arduino)
            log("START", "Arduino confirmed /8 timing: fine motor timing ON")
        else:
            log("START", "fine motor timing OFF (/64 timer, as NewArms)")
''')

rep('''"swing_timing_noise_ms": SWING_TIMING_NOISE_MS,''',
    '''"swing_timing_noise_ms": SWING_TIMING_NOISE_MS, "fine_motor_timing": FINE_TIMING,''')

rep('''                if motor_command_sent:
                    try:
                        arduino.write(struct.pack("<i", -1))''', '''                if motor_command_sent or motor_probe_sent:
                    try:
                        arduino.write(struct.pack("<i", -1))''')

rep('''    args = ap.parse_args()
''', '''    ap.add_argument("--fine-timing", action="store_true",
                    help="use the Arduino's /8 timer (8x finer speeds); needs ArduinoSlave_Fine.ino, checked at start")
    args = ap.parse_args()
    FINE_TIMING = args.fine_timing
''')

rep('description="Double pendulum swing-up and balance (V2 arms), cart commands every 5 ms (method D).")',
    'description="Double pendulum swing-up and balance (V2 arms), cart commands every 5 ms (method D), optional /8 fine timing.")')

open(dst, "w", encoding="utf-8").write(s)
print("wrote", dst)
