"""Run the real PythonMaster3_swingup_1209.py against the simulated rig of fake_rig.py [SIM].
Same plant/receiver/radio/Arduino model; the hands only hold the arms still for the hanging calibration,
then let go for the swing. The fake Arduino also knows ArduinoSlave_Fine's /8 timer and TMR8 probe."""
import importlib.util, io, math, re, struct, sys, types
from contextlib import redirect_stdout
from pathlib import Path
import numpy as np
import fake_rig as fr

SCRIPT_DIR = Path(__file__).resolve().parent.parent


class SwingSim(fr.Sim):
    def on_input(self, prompt):
        self.prompts += 1
        if 'stopped swinging' in prompt:
            self.hold = ('pin', np.array([np.pi, np.pi, np.pi]), np.zeros(3), self.t)
            self.hold_calib = True
            return ''
        self.hold_calib = False
        if 'SWING UP' in prompt:
            self.z[0:6:2] = self.hold[1] + self.start_off
            self.z[1:6:2] = 0.0
            self.hold = (None,)
        return ''

    start_off = np.zeros(3)
    cmd_acc = []

    def ard_write(self, data):
        self.ard_buf.extend(data)
        while len(self.ard_buf) >= 4:
            cmd = struct.unpack('<i', bytes(self.ard_buf[:4]))[0]
            del self.ard_buf[:4]
            self.advance(self.t + self.compute)
            if cmd == 0x2FFFF:
                self.ard_ready.append((self.t + 0.0008, b'TMR8'))
                continue
            if cmd == -1:
                v = 0.0
            else:
                mag = abs(cmd)
                if mag == 65535:
                    v = 0.0
                elif mag >= 0x10000:
                    v = -math.copysign(1e6 / (mag - 0x10000 + 1), cmd) * fr.M_STEP
                else:
                    v = -math.copysign(125000.0 / (mag + 1), cmd) * fr.M_STEP
            self.cmd_acc.append((self.t, v))
            self.pending.append((self.t + self.ard_delay + self.extra, v))
            self.pending.sort()
            steps = int(round(self.z[6] / fr.M_STEP)) + self.steps_offset
            steps = (steps + 32768) % 65536 - 32768
            self.ard_ready.append((self.t + 0.0008, struct.pack('>h', steps)))
        return len(data)


def run_swing(scale=None, seed=0, noise=1.0, radio=None, T_end=24.0, enc_err_deg=(0, 0, 0), args=(),
              extra_delay=0.0, start_off_deg=(0, 0, 0), keep_log=False, truth='a18', stall_accel=None, overrides=None):
    rig = fr.true_rig(truth, scale)
    sim = SwingSim(rig, seed=seed, noise_counts=noise, radio=radio, T_end=T_end, enc_err_deg=enc_err_deg,
                   extra_delay=extra_delay, stall_accel=stall_accel)
    sim.start_off = np.radians(start_off_deg)
    sim.cmd_acc = []
    fake_time = types.SimpleNamespace(monotonic=sim.monotonic, sleep=sim.sleep, time=sim.monotonic)

    class Port:
        def __init__(self, port, baud, timeout=None, write_timeout=None):
            self.port, self.is_open = port, True
            self.kind = 'esp' if 'USB' in port else 'ard'

        @property
        def in_waiting(self):
            if self.kind == 'esp':
                sim.esp_fill(); return len(sim.esp_buf)
            return len(sim.ard_avail())

        def read(self, n=1):
            return sim.esp_read(n) if self.kind == 'esp' else sim.ard_read(n)

        def write(self, data):
            return sim.ard_write(data)

        def reset_input_buffer(self):
            if self.kind == 'esp':
                sim.esp_fill(); sim.esp_buf.clear()
            else:
                sim.ard_ready = [(t, b) for t, b in sim.ard_ready if t > sim.t]

        def flush(self):
            pass

        def close(self):
            self.is_open = False

    fake_serial = types.SimpleNamespace(Serial=Port, SerialException=OSError)
    sys.path.insert(0, str(SCRIPT_DIR))
    for m in ('PythonMaster3_triple_1209', 'PythonMaster3_swingup_1209'):
        sys.modules.pop(m, None)
    spec = importlib.util.spec_from_file_location('PythonMaster3_swingup_1209', SCRIPT_DIR / 'PythonMaster3_swingup_1209.py')
    mod = importlib.util.module_from_spec(spec)
    sys.modules['PythonMaster3_swingup_1209'] = mod
    spec.loader.exec_module(mod)
    pm3 = mod.pm3
    for k_, v_ in (overrides or {}).items():
        setattr(mod, k_, v_)
    for target in (mod, pm3, fr.angle_protocol, fr.angle_packet_fallback):
        target.time = fake_time
    pm3.serial = fake_serial
    mod.input = sim.on_input
    pm3.input = sim.on_input
    mod.RUN_LOG_DIRECTORY = Path(__file__).resolve().parent / 'simlogs'
    mod.SAVE_RUN_CSV = keep_log
    pm3.started_at = 0.0
    old_argv = sys.argv
    sys.argv = ['PythonMaster3_swingup_1209.py', *args]
    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            try:
                mod.main()
            except SystemExit:
                pass
            except BaseException as exc:   # noqa: BLE001
                print(f'[HARNESS] exception {type(exc).__name__}: {exc}')
    finally:
        sys.argv = old_argv
    out = buf.getvalue()
    lines = out.splitlines()
    caught = any('[CATCH]' in ln for ln in lines)
    stops = [ln for ln in lines if ('[STOP]' in ln and ('aborted' in ln or 'lost' in ln or 'passed' in ln or 'Ctrl+C' in ln or 'without' in ln)) or '[FAULT]' in ln or '[HARNESS]' in ln]
    held = caught and any('Ctrl+C' in ln for ln in stops) and not any('[FAULT]' in ln or '[HARNESS]' in ln for ln in stops)
    v = [vv for _, vv in sim.cmd_acc]
    acc = np.abs(np.diff(v)) / 0.01 if len(v) > 1 else np.zeros(1)
    acc_cmd = float(acc[:-1].max()) if len(acc) > 1 else 0.0     # last ones = braking/stop
    res = dict(held=held, caught=caught, stop=stops[:2], max_cmd_acc=acc_cmd, max_x_mm=sim.max['x'] * 1000,
               max_v=sim.max['v'])
    if keep_log:
        res['log'] = out
    return res


if __name__ == '__main__':
    r = run_swing(keep_log=True, T_end=float(sys.argv[1]) if len(sys.argv) > 1 else 16.0)
    print('\n'.join(r['log'].splitlines()[:12])); print('...'); print('\n'.join(r['log'].splitlines()[-28:]))
    print({k: v for k, v in r.items() if k != 'log'})
