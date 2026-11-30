"""Bench test of the Fine script's Arduino side against fake_mega_fine.py [SIM, no rig].
usage: python3 fake_mega_test.py ../PythonMaster2_swingup_V2b_D_NewArms_Fine.py"""
import importlib.util, math, os, subprocess, sys, time
import serial
spec = importlib.util.spec_from_file_location("fine", sys.argv[1])
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
here = os.path.dirname(os.path.abspath(__file__))
ok = True
def check(name, cond, extra=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name, extra)

# 1. commands: flag off = NewArms formula, flag on = /8 above 15.26 Hz
m.FINE_TIMING = False
same = all(m.timer_for_speed(v, 0, 0)[0] == (lambda hz: (max(1, min(65535, int(round(125000 / abs(hz))) - 1)) * (1 if hz > 0 else -1)))(-v / m.M_PER_STEP)
           for v in [x / 1000 for x in range(-1000, 1001, 7) if abs(x) >= 1])
check("flag off: commands identical to NewArms timer_for_speed", same)
worst64 = worst8 = 0.0
for v in [x / 1000 for x in range(5, 1001)]:
    m.FINE_TIMING = False; t64 = m.timer_for_speed(v, 0, 0)[0]
    m.FINE_TIMING = True;  t8 = m.timer_for_speed(v, 0, 0)[0]
    worst64 = max(worst64, abs(m.speed_of_timer(t64) - v)); worst8 = max(worst8, abs(m.speed_of_timer(t8) - v))
    if v >= 0.0016 and abs(t8) < 0x10000: check(f"fine flag set at {v} m/s", False)
check("flag on: speed error 8x smaller", worst8 < worst64 / 6, f"worst error /64 {worst64*1000:.1f} mm/s, /8 {worst8*1000:.2f} mm/s (0.005..1 m/s)")
m.FINE_TIMING = True
check("hold commands stay /64", m.timer_for_speed(0.0, 0.01, 0.02)[0] == 65535 and m.timer_for_speed(0.0, -0.01, 0.02)[0] == -65535)
check("slow speed below 15.26 Hz stays /64", abs(m.timer_for_speed(-0.001, 0, 0)[0]) < 0x10000)
check("sign convention kept", m.speed_of_timer(m.timer_for_speed(0.5, 0, 0)[0]) > 0 and m.timer_for_speed(0.5, 0, 0)[0] < 0)

def fake(*a):
    p = subprocess.Popen([sys.executable, os.path.join(here, "fake_mega_fine.py"), *a], stdout=subprocess.PIPE, text=True)
    return p, serial.Serial(p.stdout.readline().strip(), 115200, timeout=0.003, write_timeout=0.2)

# 2. probe against the fine and the legacy sketch
p, port = fake()
try:
    m.verify_fine_timing(port); check("probe: fine sketch answers TMR8", True)
except Exception as e:
    check("probe: fine sketch answers TMR8", False, e)
# 3. streamed fine commands: the travel model matches the fake's step count
port.write(m.struct.pack("<i", -65535)); steps0 = m.struct.unpack(">h", m.read_exact(port, 2))[0]
link = m.CartStream(port, steps0)
t0 = time.monotonic(); v = 0.0; n = 0
while time.monotonic() - t0 < 1.0:
    v = 0.6 * math.sin(math.pi * (time.monotonic() - t0))
    link.send_at(t0 + n * 0.005, m.timer_for_speed(v, 0, 0)[0]); n += 1
    link.poll()
time.sleep(0.05); link.poll()
pred = link.travel_since_count(time.monotonic()) / m.M_PER_STEP + link.steps - steps0
port.write(m.struct.pack("<i", 65535)); time.sleep(0.02); port.reset_input_buffer()
port.write(m.struct.pack("<i", 65535)); real = m.struct.unpack(">h", m.read_exact(port, 2))[0] - steps0
check("streamed /8 commands: travel model vs fake steps", abs(pred - real) < 25, f"model {pred:.0f}, fake {real} steps, {n} sends, {link.late_count} late")
port.write(m.struct.pack("<i", -1)); p.kill()
p, port = fake("--legacy")
try:
    m.verify_fine_timing(port); check("probe: legacy sketch refused", False)
except RuntimeError as e:
    check("probe: legacy sketch refused with a clear message", "ArduinoSlave_Fine" in str(e), str(e)[:90])
p.kill()
print("ALL PASS" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
