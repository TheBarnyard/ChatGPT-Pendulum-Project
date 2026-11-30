"""Make the digital twin's Arduino behave like ArduinoSlave_Fine.ino [SIM].
patch(twin_hw) changes the twin's emulated Mega (from the TwinV3 artifact's twin_hw.py):
  - Timer3 runs at 2 MHz (/8) when the command has bit 16 set, else 250 kHz (/64), keeping the
    elapsed count when the prescaler changes (x8 or /8, clamped below TOP), as the sketch does,
  - 0x2FFFF is answered with b"TMR8" and does not enable the motor,
  - the motor is enabled by the first motion/hold command; -1 disables it for good.
Everything else (USB timing, limit switches, motor model) is the twin's own."""
import math
import struct

FLAG = 0x10000
PROBE = 0x2FFFF


def patch(twin_hw, on=True):
    """on=True: the Mega runs ArduinoSlave_Fine.ino; on=False: the twin's own ArduinoSlave.ino."""
    T3, Tw = twin_hw.Timer3, twin_hw.Twin
    if not hasattr(twin_hw, "_FINE_ORIG"):
        twin_hw._FINE_ORIG = (T3.advance, T3.step_hz, Tw._ard_setup, Tw._motor_control, Tw._ard_bytes)
    T3.advance, T3.step_hz, Tw._ard_setup, Tw._motor_control, Tw._ard_bytes = twin_hw._FINE_ORIG
    if not on:
        return
    TICK = twin_hw.TICK_HZ

    def advance(self, dt):
        if not self.running or dt <= 0:
            return 0, 0
        ticks = dt * TICK * (8 if getattr(self, "fine", False) else 1)
        period = self.icr + 1
        rem = period - self.tcnt
        if ticks < rem:
            self.tcnt += ticks
            return 0, 0
        r = ticks - rem
        k = int(r // period)
        n = 1 + k
        self.tcnt = r - k * period
        if self.level:
            falling, rising = (n + 1) // 2, n // 2
        else:
            rising, falling = (n + 1) // 2, n // 2
        self.level ^= (n & 1)
        return falling, rising

    def step_hz(self):
        return TICK * (8 if getattr(self, "fine", False) else 1) / (2.0 * (self.icr + 1)) if self.running else 0.0

    T3.advance, T3.step_hz = advance, step_hz
    orig_setup = Tw._ard_setup

    def _ard_setup(self, epoch):
        self.timer.fine = False
        self.awaiting_first = True
        orig_setup(self, epoch)

    def _motor_control(self, pulses):
        # ArduinoSlave_Fine motorControl(): nothing while disabled, 0, or out of range
        if not self.enable_low or pulses == 0 or pulses < -0x1FFFF or pulses > 0x1FFFF:
            self._update_rate()
            return
        mag = abs(pulses)
        top = mag & 0xFFFF
        if top == 0:
            return
        fine = mag >= FLAG
        if pulses > 0:
            self.dir_pin, self.direction, self.pulse_final = 1, -1, pulses
        else:
            self.dir_pin, self.direction, self.pulse_final = 0, 1, mag
        tm = self.timer
        if bool(getattr(tm, "fine", False)) != fine:
            el = int(tm.tcnt)
            el = el * 8 if fine else el // 8
            tm.fine = fine
            tm.icr = top
            tm.tcnt = float(top - 1 if el > top else el)
        else:
            tm.icr = top
            if int(tm.tcnt) > top:
                tm.tcnt = float(top - 1)
        self._update_rate()

    def _probe_reply(self):
        u = self.cfg["usb"]
        done = self.t + 0.00005 + 4 * twin_hw.ARD_BYTE
        fp = float(u["ard_flush_ms"]) / 1000.0
        flush = self.flush_phase + math.ceil((done - self.flush_phase) / fp) * fp if fp > 0 else done
        arrive = self.usb_phase + math.ceil((flush - self.usb_phase) / 0.001) * 0.001 + 0.00005
        if self.ard_open:
            self.ard_queue.append((arrive, b"TMR8"))

    def _ard_bytes(self, arg):
        epoch, data = arg
        if epoch != self.ard_epoch or self.ard_state in ("boot", "halt"):
            return
        self._phys_to(self.t)
        self.ard_rx.extend(data)
        if self.ard_state == "setup_wait":      # the fine sketch's setup() does not wait for bytes
            self.ard_state = "loop"
        if self.ard_state == "loop" and abs(self.x) >= self.limit:
            self._ard_halt("limit switch pressed at %+.3f m" % self.x)
            return
        while len(self.ard_rx) >= 4 and self.ard_state == "loop":
            msg = struct.unpack("<i", bytes(self.ard_rx[:4]))[0]
            del self.ard_rx[:4]
            if msg == PROBE:
                self.flag("probe", "Arduino answered the /8 probe with TMR8")
                _probe_reply(self)
                continue
            self.cmd_count += 1
            if msg == -1:
                self.timer.running = False
                self.enable_low = False
                self.awaiting_first = False
                self.stop_t = self.t
                self.flag("stop", "Arduino received 0xFFFFFFFF: timer stopped, motor disabled")
            else:
                if getattr(self, "awaiting_first", True):
                    self.awaiting_first = False
                    self.enable_low = True
                    self.tgt, self.tgt_rate = self.x, 0.0
                    if self.hand is not None:
                        rel = float(self.cfg["operator"]["release_s"])
                        self.at(self.t + rel, lambda _: self._hand_release("operator lets go as the motor starts"))
                if self.first_cmd_t is None:
                    self.first_cmd_t = self.t
                    self.motor_on_t = self.t
                    self._schedule_events()
                    self.flag("motor_on", "first motor command (%d): motor enabled, run timer started" % msg)
                self._motor_control(msg)
            self._update_rate()
            self._ard_reply()

    Tw._ard_setup, Tw._motor_control, Tw._ard_bytes = _ard_setup, _motor_control, _ard_bytes
