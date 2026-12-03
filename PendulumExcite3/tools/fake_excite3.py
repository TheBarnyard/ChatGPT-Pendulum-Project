"""Run the real PendulumExcite3.py on the simulated rig of fake_rig.py (a18 triple, hanging) [SIM].
usage: python3 fake_excite3.py [sim seconds] [radio]"""
import importlib.util, io, sys, types, signal, json
from contextlib import redirect_stdout
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fake_rig as fr

SCRIPT = Path(__file__).resolve().parent.parent / 'PendulumExcite3.py'


class ExciteSim(fr.Sim):
    fine = True       # fake Arduino = ArduinoSlave_Fine (/8 timer, TMR8 probe); False = old sketch

    def ard_write(self, data):
        import math, struct
        self.ard_buf.extend(data)
        while len(self.ard_buf) >= 4:
            cmd = struct.unpack('<i', bytes(self.ard_buf[:4]))[0]
            del self.ard_buf[:4]
            self.advance(self.t + self.compute)
            if cmd == 0x2FFFF and self.fine:
                self.ard_ready.append((self.t + 0.0008, b'TMR8'))
                continue
            mag = abs(cmd)
            if cmd == -1 or mag == 65535 or (cmd == 0x2FFFF):
                v = 0.0
            elif mag >= 0x10000 and self.fine:
                v = -math.copysign(1e6 / (mag - 0x10000 + 1), cmd) * fr.M_STEP
            else:
                v = -math.copysign(125000.0 / ((mag & 0xFFFF) + 1), cmd) * fr.M_STEP
            self.pending.append((self.t + self.ard_delay + self.extra, v))
            self.pending.sort()
            steps = int(round(self.z[6] / fr.M_STEP)) + self.steps_offset
            steps = (steps + 32768) % 65536 - 32768
            self.ard_ready.append((self.t + 0.0008, struct.pack('>h', steps)))
        return len(data)

    def on_input(self, prompt):
        self.prompts += 1
        if 'stopped swinging' in prompt:
            self.hold = ('pin', np.array([np.pi, np.pi, np.pi]), np.zeros(3), self.t)
            self.hold_calib = True
            return ''
        self.hold_calib = False
        if 'start' in prompt:
            self.z[0:6:2] = np.pi
            self.z[1:6:2] = 0.0
            self.hold = (None,)
        return ''


def run(T_end=60.0, radio=None, seed=0, args=(), logdir=None, script=None, fine=True, noise=1.0):
    rig = fr.true_rig('a18')
    sim = ExciteSim(rig, seed=seed, noise_counts=noise, radio=radio, T_end=T_end)
    sim.fine = fine
    fake_time = types.SimpleNamespace(monotonic=sim.monotonic, sleep=sim.sleep, time=lambda: 1.7e9 + sim.monotonic(),
                                      perf_counter=sim.monotonic)
    acc = []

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

    spec = importlib.util.spec_from_file_location('pe3', script or SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.time = fake_time
    mod.serial = types.SimpleNamespace(Serial=Port, SerialException=OSError, __version__='fake')
    mod.input = sim.on_input
    mod.started_at = 0.0
    mod.RUN_LOG_DIRECTORY = Path(logdir or (Path(__file__).resolve().parent / 'simlogs'))
    orig_write = sim.ard_write

    def ard_write(data):
        n = orig_write(data)
        if sim.pending:
            acc.append((sim.t, sim.pending[-1][1]))
        return n
    sim.ard_write = ard_write
    buf = io.StringIO()
    old = signal.getsignal(signal.SIGINT)
    try:
        with redirect_stdout(buf):
            try:
                code = mod.main(list(args))
            except BaseException as exc:   # noqa: BLE001
                print(f'[HARNESS] {type(exc).__name__}: {exc}')
                code = None
    finally:
        signal.signal(signal.SIGINT, old)
    v = np.array([b for _, b in acc])
    a = np.abs(np.diff(v)) / 0.01 if len(v) > 2 else np.zeros(1)
    return dict(code=code, log=buf.getvalue(), run_dir=mod.LAST_RUN_DIR, max_cmd_acc=float(a.max()),
                max_x=sim.max['x'], max_v=sim.max['v'])


if __name__ == '__main__':
    T = float(sys.argv[1]) if len(sys.argv) > 1 else 60.0
    hot = 'hot' in sys.argv
    r = run(T, radio=fr.RIG_RADIO if 'radio' in sys.argv else None,
            script=SCRIPT.with_name('PendulumExcite3_hot.py') if hot else None)
    lines = r['log'].splitlines()
    print('\n'.join(lines[:30])); print('...'); print('\n'.join(lines[-15:]))
    print({k: v for k, v in r.items() if k != 'log'})
