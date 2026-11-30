#!/usr/bin/env python3
"""Closed-loop bench test of the real single swing-up script, no rig [SIM].
Runs PythonMasterUpExpClaudeImproved_Fine.py unchanged except for its two serial paths, against
  - a fake ESP32 receiver (protocol v1 frames, 100 Hz, angle 1 from the plant),
  - a fake Mega (ArduinoSlave_Fine.ino by default, --legacy = the old ArduinoSlave.ino),
  - a pendulum plant driven by the cart's step rate (same model as PUC Math/Single/sims/single_sim.py).
Everything runs in real time.

usage: python3 hil_single.py [--fine-timing] [--legacy] [--seconds 40] [--w0 7.34] [--angle-delay 0]
                             [--seed 0] [--script ../PythonMasterUpExpClaudeImproved_Fine.py]
Prints the script's IDENTIFY / CATCH / LOST lines and a RESULT line."""
import argparse, binascii, collections, math, os, pty, random, re, select, signal, struct
import subprocess, sys, tempfile, time, tty

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--fine-timing", action="store_true", help="pass --fine-timing to the script")
ap.add_argument("--legacy", action="store_true", help="fake Mega behaves like the old ArduinoSlave.ino")
ap.add_argument("--seconds", type=float, default=40.0, help="run time after the motor-on Enter")
ap.add_argument("--w0", type=float, default=7.34, help="true hanging natural frequency, rad/s (V2 arm 1: 7.34)")
ap.add_argument("--damping", type=float, default=0.20)
ap.add_argument("--angle-delay", type=float, default=0.0, help="angle data reaches the Pi this late, s")
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--script", default=os.path.join(HERE, "..", "PythonMasterUpExpClaudeImproved_Fine.py"))
a = ap.parse_args()
rng = random.Random(a.seed)

G, M_PER_STEP, COUNTS = 9.81, 0.638175 / 6400, 16384
HANG_RAW = 3302 + rng.randint(-50, 50)


class Plant:                                    # theta = 0 upright, pi hanging (script convention)
    def __init__(self):
        self.th, self.thd, self.v = math.pi - 0.002 * rng.uniform(-1, 1), 0.0, 0.0

    def set_speed(self, v):
        self.thd += (a.w0 ** 2 / G) * math.cos(self.th) * (v - self.v)
        self.v = v

    def advance(self, dt, h=0.0005):
        n = max(1, int(math.ceil(dt / h)))
        h = dt / n
        f = lambda th, thd: (thd, a.w0 ** 2 * math.sin(th) - a.damping * thd)
        for _ in range(n):
            k1 = f(self.th, self.thd); k2 = f(self.th + h / 2 * k1[0], self.thd + h / 2 * k1[1])
            k3 = f(self.th + h / 2 * k2[0], self.thd + h / 2 * k2[1]); k4 = f(self.th + h * k3[0], self.thd + h * k3[1])
            self.th += h / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
            self.thd += h / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])

    def raw(self):
        return int(round(HANG_RAW + (self.th - math.pi) * COUNTS / (2 * math.pi))) % COUNTS


def frame(seq, ms, raw1):
    payload = struct.pack(">II", seq, ms & 0xFFFFFFFF) + struct.pack(">HBI", raw1, 0, rng.randint(1, 12))
    payload += struct.pack(">HBI", 0xFFFF, 3, 0xFFFFFFFF) * 2
    body = bytes((1, len(payload))) + payload
    return b"\xa5\x5a\xc3\x3c" + body + binascii.crc_hqx(body, 0xFFFF).to_bytes(2, "big")


def open_pty():
    master, slave = pty.openpty()
    tty.setraw(slave)
    return master, slave, os.ttyname(slave)


esp_m, esp_s, esp_path = open_pty()
mega_m, mega_s, mega_path = open_pty()
src = open(a.script, encoding="utf-8").read()
for old, new in (("'/dev/ttyUSB0'", repr(esp_path)), ("'/dev/ttyACM0'", repr(mega_path))):
    assert src.count(old) == 1, old
    src = src.replace(old, new)
src = src.replace("arduino.dtr = False", "pass  # test: no DTR on a pty").replace("arduino.dtr = True", "pass")
src = src.replace("time.sleep(3)", "time.sleep(0.2)")      # test: the fake Mega needs no boot time
tmpdir = tempfile.mkdtemp(prefix="hil_single_")
for name in os.listdir(os.path.dirname(os.path.abspath(a.script))):
    if name.endswith(".py") and not name.startswith("PythonMaster"):
        os.symlink(os.path.join(os.path.dirname(os.path.abspath(a.script)), name), os.path.join(tmpdir, name))
script = os.path.join(tmpdir, os.path.basename(a.script))
open(script, "w").write(src)
cmd = [sys.executable, "-u", script] + (["--fine-timing"] if a.fine_timing else [])
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                        text=True, cwd=tmpdir,
                        preexec_fn=lambda: signal.signal(signal.SIGINT, signal.SIG_DFL))  # background shells ignore SIGINT
os.set_blocking(proc.stdout.fileno(), False)

plant = Plant()
pos = 0.0; rate = 0.0; enabled = a.legacy; awaiting = True
mega_buf = bytearray(); cmds = []; probes = 0
t0 = time.monotonic(); last = t0; seq = 1000; next_frame = t0
delayq = collections.deque()
out_text = ""; motor_on_at = None; prompts = 0; stop_sent = False


def advance_to(now):
    global last, pos
    dt = now - last
    if dt > 0:
        if enabled:
            plant.advance(dt)
        else:
            plant.advance(dt)
        pos += rate * dt
        last = now


while True:
    now = time.monotonic()
    timeout = max(0.0, min(next_frame - now, 0.01))
    r, _, _ = select.select([mega_m], [], [], timeout)
    now = time.monotonic()
    advance_to(now)
    if r:
        try:
            mega_buf.extend(os.read(mega_m, 64))
        except OSError:
            pass
        while len(mega_buf) >= 4:
            n = struct.unpack("<i", bytes(mega_buf[:4]))[0]
            del mega_buf[:4]
            if not a.legacy and n == 0x2FFFF:
                probes += 1
                os.write(mega_m, b"TMR8")
                continue
            cmds.append((now - t0, n))
            if n == -1:
                enabled, awaiting = False, False
                rate = 0.0
            else:
                if not a.legacy and awaiting:
                    enabled, awaiting = True, False
                mag = abs(n)
                if a.legacy:
                    top, hz = mag & 0xFFFF, 125000.0
                elif mag > 0x1FFFF:
                    top = 0
                else:
                    top, hz = mag & 0xFFFF, (1000000.0 if mag >= 0x10000 else 125000.0)
                if enabled and n != 0 and top:
                    f = hz / (top + 1)
                    rate = -f if n > 0 else f
            plant.set_speed(rate * M_PER_STEP if enabled else 0.0)
            p = int(round(pos))
            os.write(mega_m, struct.pack(">h", ((p + 32768) & 0xFFFF) - 32768))
    if now >= next_frame:
        delayq.append((now, plant.raw()))
        while len(delayq) > 1 and delayq[1][0] <= now - a.angle_delay:
            delayq.popleft()
        seq += 1
        try:
            os.write(esp_m, frame(seq, int((now - t0) * 1000), delayq[0][1]))
        except OSError:
            pass
        next_frame += 0.01
        if next_frame < now:
            next_frame = now + 0.01
    try:
        chunk = proc.stdout.read()
    except (IOError, TypeError):
        chunk = None
    if chunk:
        out_text += chunk
        for line in chunk.splitlines():
            if re.search(r"IDENTIFY|CATCH|LOST|FAULT|Error|ABOVE|confirmed|timing OFF|CSV saved|did not confirm|Traceback|STOP", line):
                print("   ", line[:170], flush=True)
    while prompts < out_text.count("press Enter"):
        proc.stdin.write("\n"); proc.stdin.flush(); prompts += 1
        if prompts == 2:
            motor_on_at = time.monotonic()
    if proc.poll() is not None:
        break
    if motor_on_at and not stop_sent and time.monotonic() - motor_on_at > a.seconds:
        proc.send_signal(signal.SIGINT); stop_sent = True
    if time.monotonic() - t0 > a.seconds + 30:
        proc.kill(); break

time.sleep(0.2)
try:
    out_text += proc.stdout.read() or ""
except (IOError, TypeError):
    pass
catches = re.findall(r"\*\*\* CATCH #(\d+) \*\*\*.*", out_text)
catch_t = [float(m.group(1)) for m in re.finditer(r"\[\s*([\d.]+)s\] \[RUN\] \*\*\* CATCH", out_text)]
lost = len(re.findall(r"LOST BALANCE", out_text))
ident = re.search(r"IDENTIFY hanging swing period=([\d.]+) s", out_text)
fine_cmds = sum(1 for _, n in cmds if 0x10000 <= abs(n) <= 0x1FFFF)
csv_path = re.search(r"CSV saved: (\S+)", out_text)
lqg_s = 0.0
if csv_path and os.path.exists(csv_path.group(1)):
    import csv
    rows = [r for r in csv.reader(open(csv_path.group(1))) if r and r[0] == "sample"]
    lqg_s = sum(1 for r in rows if "mode=LQG" in r[-1]) * 0.01
print(f"RESULT fine={a.fine_timing} legacy={a.legacy} w0={a.w0} delay={a.angle_delay}s seed={a.seed}: "
      f"identify_period={ident.group(1) if ident else None} catches={len(catches)} lost={lost} "
      f"balanced={lqg_s:.1f}s of {a.seconds:.0f}s probes={probes} commands={len(cmds)} fine_commands={fine_cmds} "
      f"last_command={cmds[-1][1] if cmds else None} exit={proc.returncode}")
