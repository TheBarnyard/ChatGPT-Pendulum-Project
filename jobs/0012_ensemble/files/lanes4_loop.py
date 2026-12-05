"""
LOOP COPY (Claude train loop, 2026-12-05) of lanes4.py: copy lanes run imitate_rig_loop.py (slip-aware teacher options
pass through as extra arguments). The original lanes4.py is unchanged.

FOUR RIG LANES (2026-12-03, 18 m/s^2 version 2026-12-04): four trainings side by side, each triple BALANCE first,
then triple SWING-UP, all in RIG MODE: what the rig logs of 2026-12-02/03 showed is inside the simulator
(pendulum_env.py docstring): the rig-fitted three-arm model, a cart drive that SLIPS when asked for more force than
it has (and never makes the lost distance up), the /8 timer, 2-6 ms command latency, Pi loop stalls, radio sample
loss/age, encoder quantisation and calibration error, the RigObserver estimate, and the step-count cart position.

  python lanes4.py                                   # new: lanes rig18_env, rig18_accel, rig18_gentle, rig18_robust
  python lanes4.py --resume                          # continue after Ctrl+C (each lane where it stopped)
  python lanes4.py --imitate                         # COPY lanes rig18i_*: each phase copies the rig controller
  python lanes4.py --imitate --resume                #   (imitate_rig.py, see "Copy lanes" below)
  python dashboard.py --port 8000 --lane env         # one dashboard per lane (8001 accel, 8002 gentle, 8003 robust)

The four lanes differ only in how they live with the 18 m/s^2 rule (everything else is the same, seeds differ):
  env      speed command, every 10 ms step clamped to |a| <= 17.5 m/s^2 (the 18 rule less 0.5 for timer rounding)
  accel    the policy commands the cart ACCELERATION (at most 17.5 m/s^2), integrated to a speed, same clamp
  gentle   as env, and the reward is scaled down when the commanded acceleration strays more than 2 m/s^2 from
           the plan's own acceleration at that step (x0.5 at 6 m/s^2 off; 0 after the plan): no chatter
  robust   as env, in 'hard' rig worlds (more latency, worse radio, bigger model error, weaker drive down to
           ~22 N at 0.8 m/s, so asking for 18 m/s^2 at speed can slip)
All lanes: the 'healthy' drive (the November 2026 cart: clean reversals at 20-28 m/s^2 through 0.78 m/s) and
balance starts with each joint within +-0.03 rad of straight. The Pi script that runs a lane's policy must do
what the lane did: RigObserver for the inputs, the step count for x, and the same envelope_clamp (17.5, flat);
accel integrates the output.

Why 18 and not 8 (2026-12-04): the first rig run (prefix rig, 2 h on Barney's PC) used the 12-03 motor envelope
8 (1 - (v/1.0)^2) and the weak 12-03 drive. All four balance lanes failed for 2M steps: every episode fell within
about 0.45 s with the command pinned at 8 m/s^2. Even the LQR caught only 2 of 24 of those starts. Barney: "the
max acceleration is 18 not 8" (PUC decision 0005). The 12-03 envelope and drive stay available (--env-a 8
--env-vtop 1.0 --rig-drive weak) for a rig whose cart still slips (set screw / belt, PUC open question 32).

Why every lane has the clamp on from the start (2026-12-03, turbo6 report): the 4 v2j seeds learned the swing-up
in the ideal sim in 1.6-2.4M steps by banging the cart at whatever limit there was (95th percentile of the
commanded acceleration during the swing 15-74 m/s^2, peaks 67-195). Clamped afterwards they fail: 18 m/s^2 cap
9 of 16 episodes held, 12 m/s^2 7 of 16, 8 m/s^2 0 of 16.

Copy lanes (--imitate, 2026-12-04, the backup if RL in rig mode stays slow): each phase COPIES a controller that
already works in the rig simulator into the lane's network (imitate_rig.py, DAgger, as imitate.py did for the swing-up
on 2026-11-15) instead of learning by reward: balance = the balance LQR with the cart position averaged over 4 s as an
extra input (fights the calibration offsets that walk a plain LQR into the rail), swing-up = the 5.0 s plan +
time-varying LQR, then that LQR. Copy lanes add --rig-obs-s 5 (calmer estimator: s=20 rate noise x the policy's gains
saturated the command) and --x-lp-obs 4 (the averaged position input), so their policies have one more input than
RL-lane policies and the Pi runner must compute it the same way. About 15 min (balance) + 30-60 min (swing-up) per lane on
a CPU; --resume restarts an unfinished copy phase. Copy lanes run env and accel by default: 'gentle' differs from env
only in its reward, which copying does not use, and in 'hard' rig worlds the controllers themselves fail (balance LQR
6 of 24, planned swing-up 2 of 16 [SIM]), so a 'robust' copy would copy failures (--lanes can still ask for them).
No RL after the copy: plain SAC fine-tuning wrecked the copied balance within 10k steps (as in November).
Cloud check 2026-12-04 [SIM] (new starts, strict test): balance copies 19 and 18 of 24 (the LQR 19), swing-up copies
34 (env) and 30 (accel) of 40 (the controller 34, with the time-varying LQR's cart weight 0.10 m; README).
Each lane:
  1. triple_balance from scratch, until it passes 3 evals in a row (all 3 episodes held 10 s, >= 95 % upright,
     commanded acceleration <= 18 m/s^2, cart slip <= 10 mm) or --balance-steps run out.
  2. then triple_swingup, warm-started from that lane's balance best.zip: the v2j follow-the-plan reward
     (model/triple_swingup_plan.json: 5.0 s, 0.26 m, 0.70 m/s, 6.8 m/s^2, slow catch, planned on the rig-fitted
     model inside the 12-03 envelope, so well inside 18 m/s^2) + hold bonus, 60 % plan starts. Stops after 5 passing evals in a row (swing up within
     6 s, hold >= 6 s, <= 18 m/s^2 commanded, slip <= 10 mm).
A lane moves on to its swing-up as soon as its own balance is done; the lanes never stop each other.

Ctrl+C pauses every lane (policy, replay buffer and counters saved). Runs: runs/<prefix>_<lane>_balance and
runs/<prefix>_<lane>_swingup. Diagnostic zip of everything: python report.py --prefix rig18
"""
import argparse, json, math, os, subprocess, sys, time
import signal
signal.signal(signal.SIGINT, signal.default_int_handler)
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RUNS = ROOT / 'runs'

# how each lane lives with the drive limit (train.py options, used in both phases)
RIG = ['--rig', '--rig-drive', 'healthy', '--max-speed', '1.0', '--rail-limit', '0.36', '--upright-spread', '0.03']
LANES = {
    'env':    RIG + ['--rig-envelope'],
    'accel':  RIG + ['--rig-envelope', '--action-mode', 'accel', '--max-accel', '17.5'],
    'gentle': RIG + ['--rig-envelope', '--gentle', '--gentle-plan', '--gentle-free', '2', '--gentle-ref', '4'],
    'robust': RIG + ['--rig-envelope', '--rig-world', 'hard'],
}
WHAT = {'env': '18 m/s^2 clamp (17.5)', 'accel': 'policy sets accel, max 17.5', 'gentle': '18 clamp, no chatter off the plan',
        'robust': '18 clamp, hard rig worlds'}
BALANCE = ['--task', 'triple_balance', '--plan-obs']          # plan inputs (all upright) so it can warm-start the swing-up
SWINGUP = ['--task', 'triple_swingup', '--reward', 'track', '--plan-start-prob', '0.6', '--explore-start-prob', '0',
           '--hold-bonus', '1.0']

# copy lanes (--imitate): extra rig options (calmer estimator, averaged cart position input), per-lane teacher options
IMIT_RIG = ['--rig-obs-s', '5', '--x-lp-obs', '4']
IMIT_LANE = {}                                   # per-lane teacher options (none: command weight 1 m/s^2 passed 15 of 24 vs 19 of 24)
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('--prefix', default=None, help='run name prefix (default rig18; with --imitate rig18i)')
p.add_argument('--imitate', action='store_true',
               help='copy lanes: each phase copies the rig controller (imitate_rig.py) instead of learning by RL')
p.add_argument('--lanes', default=None, help='which lanes, comma list (default all four; with --imitate env,accel)')
p.add_argument('--layout', default=None,
               help='device,envs,gradient steps,batch for every run (default cuda,64,8,4096 with a CUDA GPU, '
                    'else cpu,8,8,512)')
p.add_argument('--reserve-cores', type=int, default=2, help='CPU cores left free for you (default 2)')
p.add_argument('--balance-steps', type=int, default=2_000_000, help='balance budget per lane (default 2M)')
p.add_argument('--swingup-steps', type=int, default=60_000_000, help='swing-up budget per lane (default 60M)')
p.add_argument('--balance-eval-every', type=int, default=20_000)
p.add_argument('--swingup-eval-every', type=int, default=100_000)
p.add_argument('--resume', action='store_true', help='continue the paused lanes of --prefix')
p.add_argument('--dry-run', action='store_true', help='print the train.py commands and exit')
a, extra = p.parse_known_args()
extra = [x for x in extra if x != '--']
a.prefix = a.prefix or ('rig18i' if a.imitate else 'rig18')
a.lanes = a.lanes or ('env,accel' if a.imitate else 'env,accel,gentle,robust')
RUNS.mkdir(exist_ok=True)
STATE = RUNS / f'{a.prefix}_lanes.json'
names = [x.strip() for x in a.lanes.split(',') if x.strip()]
bad = [n for n in names if n not in LANES]
if bad:
    raise SystemExit(f'Unknown lane {bad}; choose from {", ".join(LANES)}')


def lower_priority():
    if os.name == 'nt':
        return dict(creationflags=getattr(subprocess, 'BELOW_NORMAL_PRIORITY_CLASS', 0))
    return dict(preexec_fn=lambda: os.nice(10))


def has_cuda():
    try:
        out = subprocess.run([sys.executable, '-c', 'import torch; print(torch.cuda.is_available())'],
                             capture_output=True, text=True, timeout=120)
        return out.stdout.strip().endswith('True')
    except Exception:
        return False


def jload(path, default=None):
    try:
        return json.load(open(path))
    except Exception:
        return default


def jsave(path, obj):
    tmp = Path(str(path) + '.tmp')
    json.dump(obj, open(tmp, 'w'), indent=1)
    for _ in range(40):
        try:
            os.replace(tmp, path); return
        except PermissionError:
            time.sleep(0.25)


# ------------------------------------------------------------------ state
state = jload(STATE) if a.resume else None
if a.resume and not state:
    raise SystemExit(f'Nothing to resume: {STATE.name} not found. Start new lanes with:  python lanes4.py --prefix {a.prefix}')
if not a.resume:
    clash = [n for n in names if (RUNS / f'{a.prefix}_{n}_balance').exists()]
    if clash:
        raise SystemExit(f'runs/{a.prefix}_{clash[0]}_balance already exists. Continue it with  python lanes4.py --prefix {a.prefix} --resume'
                         f'  or start fresh lanes with another name:  python lanes4.py --prefix rig18b')
    if a.layout:
        d, e, g, b = a.layout.split(',')
        layout = [d, int(e), int(g), int(b)]
    else:
        layout = ['cuda', 64, 8, 4096] if has_cuda() else ['cpu', 8, 8, 512]
    state = dict(prefix=a.prefix, layout=layout, created=time.strftime('%Y-%m-%d %H:%M'), imitate=a.imitate,
                 lanes={n: dict(phase='balance', balance=f'{a.prefix}_{n}_balance', swingup=f'{a.prefix}_{n}_swingup',
                                seed=1000 * (i + 1), balance_result=None) for i, n in enumerate(names)})
    if not a.dry_run:
        jsave(STATE, state)
else:
    names = list(state['lanes'])
    layout = state['layout']
imitate = bool(state.get('imitate'))
dev, envs, gs, bs = layout
cores = os.cpu_count() or 4
thr = max(1, (cores - a.reserve_cores) // max(1, len(names)) - (0 if dev == 'cuda' or imitate else 1))
if imitate:
    print(f"Copy lanes {', '.join(names)}  (imitate_rig.py on the CPU, {thr} thread{'s' if thr > 1 else ''} each)", flush=True)
else:
    print(f"Lanes {', '.join(names)}  ({dev}, {envs} envs, {gs} gradient steps, batch {bs}, {thr} CPU threads each)", flush=True)


def run_status(run):
    return jload(RUNS / run / 'status.json', {}) or {}


def write_lane_files():
    """runs/LANE_<lane>: the run a  dashboard.py --lane <lane>  shows (balance, then swing-up)."""
    for n in names:
        L = state['lanes'][n]
        cur = L['swingup'] if L['phase'] in ('swingup', 'done') else L['balance']
        try:
            jsave(RUNS / f'LANE_{n}', dict(prefix=a.prefix, lane=n, current=cur, balance=L['balance'],
                                           swingup=L['swingup'], phase=L['phase'], updated=time.time()))
        except Exception:
            pass


def cmd_for(n, phase):
    L = state['lanes'][n]
    run = L[phase]
    if imitate:                           # copy lanes: an unfinished copy phase starts again (it is short)
        script = [sys.executable, str(ROOT / 'imitate_rig_loop.py'), '--name', run, '--device', 'cpu', '--threads', str(thr)]
        tail = LANES[n] + IMIT_RIG + IMIT_LANE.get(n, []) + extra
        if phase == 'balance':
            return script + ['--seed', str(L['seed'])] + BALANCE + tail
        return script + ['--seed', str(L['seed'] + 1)] + SWINGUP + tail
    common = ['--device', dev, '--envs', str(envs), '--gradient-steps', str(gs), '--batch-size', str(bs),
              '--threads', str(thr), '--print-every', '30']
    if (RUNS / run / 'latest.zip').exists() and (RUNS / run / 'config.json').exists():
        return [sys.executable, str(ROOT / 'train.py'), '--resume', run, '--threads', str(thr), '--print-every', '30']
    if phase == 'balance':
        return [sys.executable, str(ROOT / 'train.py'), '--name', run, '--seed', str(L['seed'])] + BALANCE + common + \
               ['--steps', str(a.balance_steps), '--eval-every', str(a.balance_eval_every)] + LANES[n] + extra
    init = RUNS / L['balance'] / 'best.zip'
    return [sys.executable, str(ROOT / 'train.py'), '--name', run, '--seed', str(L['seed'] + 1)] + SWINGUP + common + \
           ['--steps', str(a.swingup_steps), '--eval-every', str(a.swingup_eval_every)] + LANES[n] + \
           (['--init-from', str(init)] if init.exists() else []) + extra


procs = {}


def start(n):
    L = state['lanes'][n]
    phase = 'swingup' if L['phase'] == 'swingup' else 'balance'
    run = L[phase]
    cmd = cmd_for(n, phase)
    if a.dry_run:
        print(' '.join(cmd)); return
    (RUNS / run).mkdir(parents=True, exist_ok=True)
    (RUNS / run / 'STOP').unlink(missing_ok=True)          # a STOP left by a pause would end the run at once
    log = open(RUNS / run / 'console.log', 'a')
    procs[n] = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=str(ROOT), **lower_priority())
    how = 'resumed' if '--resume' in cmd else 'started'
    print(f"  {n:8s} {how} {phase:8s} {run}   ({WHAT[n]})   log: runs/{run}/console.log", flush=True)


def advance(n, rc):
    """A lane's train.py ended: move balance -> swing-up -> done, or report a pause / crash."""
    L = state['lanes'][n]
    phase = 'swingup' if L['phase'] == 'swingup' else 'balance'
    st = run_status(L[phase]); ph = st.get('phase')
    if ph == 'paused':
        return 'paused'
    if ph not in ('solved', 'done'):
        tail = ''
        try:
            tail = ''.join(open(RUNS / L[phase] / 'console.log', errors='replace').readlines()[-8:])
        except Exception:
            pass
        print(f'  {n}: {phase} run stopped unexpectedly (exit code {rc}). Last lines of its console.log:\n{tail}', flush=True)
        L['error'] = f'{phase} exit {rc}'
        jsave(STATE, state)
        return 'crashed'
    fin = st.get('final') or {}
    copied = f"copied: {fin.get('passed', '?')}/{fin.get('episodes', '?')} final check episodes pass" if imitate else None
    if phase == 'balance':
        L['balance_result'] = copied or ('passed' if ph == 'solved' else 'budget used up without passing')
        L['phase'] = 'swingup'
        at = '' if imitate else f" at {st.get('steps', 0):,} steps"
        print(f"  {n}: balance {L['balance_result']}{at}; starting its swing-up", flush=True)
        jsave(STATE, state); write_lane_files()
        start(n)
        return 'next'
    L['phase'] = 'done'; L['swingup_result'] = copied or ('passed' if ph == 'solved' else 'budget used up without passing')
    print(f"  {n}: swing-up {L['swingup_result']}" + ('' if imitate else f" at {st.get('steps', 0):,} steps"), flush=True)
    jsave(STATE, state); write_lane_files()
    return 'done'


def row(n):
    L = state['lanes'][n]
    phase = 'swingup' if L['phase'] in ('swingup', 'done') else 'balance'
    st = run_status(L[phase]); evs = st.get('evals') or []; ev = evs[-1] if evs else {}
    best = st.get('best_eval_return')
    if st.get('imitation') and not evs:   # copy lane, still copying: the last round's test
        r = (st.get('rounds') or [{}])[-1]
        return (f"  {n:8s} {phase:8s} copying, round {r.get('round', '-')}: {r.get('passed', '-')}/{r.get('of', '-')} test "
                f"episodes pass, hold med {r.get('median_hold_s', 0):4.1f}s, cmd acc max {r.get('max_cmd_a', 0):4.1f}  "
                f"({st.get('elapsed_s', 0) / 60:.0f} min)")
    acc = ev.get('max_cmd_a')
    acc_s = f"{acc:4.1f}{'' if ev.get('accel_ok', True) else '!'}" if acc is not None else '  - '
    slip = ev.get('max_slip_mm')
    slip_s = f"{slip:4.0f}{'' if ev.get('slip_ok', True) else '!'}" if slip is not None else '  - '
    return (f"  {n:8s} {phase:8s} {st.get('steps', 0):>11,} st {st.get('steps_per_s', 0):5.0f} st/s  "
            f"eval ret {ev.get('ep_return', float('nan')):7.1f}  up {100 * ev.get('upright_frac', 0):3.0f}%  "
            f"hold {ev.get('best_hold_s', 0):4.1f}s  cmd acc {acc_s}  slip {slip_s}mm  pass {st.get('pass_streak', 0)}/{st.get('patience', '-')}  "
            f"best {best if best is not None else float('nan'):7.1f}  {st.get('phase', 'starting') if L['phase'] != 'done' else 'DONE'}")


# ------------------------------------------------------------------ run
if not a.dry_run:
    write_lane_files()
for n in names:
    if state['lanes'][n]['phase'] != 'done':
        start(n)
if a.dry_run:
    raise SystemExit(0)
print('Dashboards (one window each):  ' + '   '.join(f'python dashboard.py --port {8000 + i} --lane {n}'
                                                  for i, n in enumerate(names)), flush=True)
t0 = time.time(); paused = set()
try:
    while any(pr.poll() is None for pr in procs.values()) or any(
            n not in paused and state['lanes'][n]['phase'] != 'done' and n in procs and procs[n].poll() is not None
            for n in names):
        time.sleep(30)
        for n, pr in list(procs.items()):
            if pr.poll() is not None and n not in paused and state['lanes'][n]['phase'] != 'done':
                r = advance(n, pr.returncode)
                if r in ('paused', 'crashed'):
                    paused.add(n)
        total = sum(run_status(state['lanes'][n]['swingup' if state['lanes'][n]['phase'] in ('swingup', 'done')
                                                  else 'balance']).get('steps_per_s', 0) for n in names)
        print(f"[{time.strftime('%H:%M:%S')}  {(time.time() - t0) / 3600:.2f} h  total {total:.0f} st/s]   "
              f"cmd acc = peak commanded cart accel in the last eval (m/s^2, ! = over 18); slip = most cart travel lost "
              f"to drive slip in an eval episode (! = over 10 mm)", flush=True)
        print('\n'.join(row(n) for n in names), flush=True)
        write_lane_files()
except KeyboardInterrupt:
    print('Pausing all lanes... each saves its policy, replay buffer and counters (up to a minute).', flush=True)
    for n in names:
        L = state['lanes'][n]
        if L['phase'] != 'done':
            (RUNS / L['swingup' if L['phase'] == 'swingup' else 'balance'] / 'STOP').touch()
    t_end = time.time() + 90
    while any(pr.poll() is None for pr in procs.values()) and time.time() < t_end:
        try: time.sleep(0.5)
        except KeyboardInterrupt: break
    print(f'Paused. Continue with:  python lanes4.py --prefix {a.prefix} --resume', flush=True)

print('\nLanes:')
for n in names:
    L = state['lanes'][n]
    print(f"  {n:8s} balance: {L.get('balance_result') or 'not finished'}   swing-up: {L.get('swingup_result') or 'not finished'}"
          f"   -> runs/{L['swingup' if L['phase'] in ('swingup', 'done') else 'balance']}/best.zip")
