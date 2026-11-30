#!/usr/bin/env python3
"""Fake Mega on a pseudo-terminal, for testing without the rig. Prints the pty path.
Default: behaves like ArduinoSlave_Fine.ino (probe 0x2FFFF -> b"TMR8", bit 16 = /8 timer, motor enabled
by the first motion command). --legacy: like the team's ArduinoSlave.ino (no probe, /64 only).
Counts steps from the timer value over real time (CartJolt/tools/fake_mega.py extended)."""
import os, pty, struct, sys, time, tty

legacy = "--legacy" in sys.argv
logf = next((a for a in sys.argv[1:] if not a.startswith("--")), None)
master, slave = pty.openpty()
tty.setraw(slave)
print(os.ttyname(slave), flush=True)
buf = bytearray()
pos, rate, enabled, awaiting = 0.0, 0.0, legacy, True
last = time.monotonic()
log = open(logf, "w") if logf else None
while True:
    buf.extend(os.read(master, 64))
    while len(buf) >= 4:
        n = struct.unpack("<i", bytes(buf[:4]))[0]
        del buf[:4]
        now = time.monotonic()
        pos += rate * (now - last)
        last = now
        if not legacy and n == 0x2FFFF:
            os.write(master, b"TMR8")
            if log:
                log.write(f"{now:.4f},probe,{int(round(pos))}\n")
            continue
        if n == -1:
            enabled, rate, awaiting = False, 0.0, False
        else:
            if not legacy and awaiting:
                enabled, awaiting = True, False
            mag = abs(n)
            if legacy:
                top, hz = mag & 0xFFFF, 125000.0
            elif mag > 0x1FFFF:
                top = 0
            else:
                top, hz = mag & 0xFFFF, (1000000.0 if mag >= 0x10000 else 125000.0)
            if enabled and n != 0 and top:
                f = hz / (top + 1)
                rate = -f if n > 0 else f     # timer > 0 -> direction -1
        p = int(round(pos))
        if log:
            log.write(f"{now:.4f},{n},{p}\n")
        os.write(master, struct.pack(">h", ((p + 32768) & 0xFFFF) - 32768))
