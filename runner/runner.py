"""
TRAIN LOOP RUNNER (2026-12-05): runs training jobs that Claude queues on GitHub, on this PC, and pushes the results back.

  python runner.py --setup        first time: writes trainloop.json, checks the token, GitHub and the GPU
  python runner.py                start the loop (leave the window open; Ctrl+C stops it cleanly)
  python runner.py --pause        finish the current job, then start nothing new   (= create the file PAUSE)
  python runner.py --resume       allow new jobs again                             (= delete PAUSE and STOP)
  python runner.py --stop         stop the current job now (it saves first), then start nothing new (= file STOP)
  python runner.py --status       print what the runner is doing
  python runner.py --reset-limits set the job / hour counters back to 0

How it works
  * Claude pushes jobs to branch `train-queue` of the repo in trainloop.json: jobs/<id>/job.json + jobs/<id>/files/**.
  * The runner checks that branch every poll_s seconds. It takes the lowest job id it has not run yet, copies the
    job's files over a WORK COPY of the base folder (work/<workspace>/, made once from the folder named in
    trainloop.json; your original folder is never written), runs the job's command with the job's time cap, runs
    its report commands, and pushes report.md, status.json, the console log and the files the job asked for to
    branch `train-results`, folder results/<id>/. While a job runs it also pushes a progress snapshot every
    progress_min minutes, and status/runner.json says what the runner is doing.
  * It only ever runs `python <script>.py ...` from inside the work copy, only from that one repo, never anything
    else from outside, and it never updates itself (a new runner.py is something you download yourself).

Guardrails (all local in trainloop.json, Claude cannot change them): max hours per job, max jobs and total hours
(then it pauses until --reset-limits), PAUSE / STOP files, Ctrl+C.
SAFETY WATCHDOG, checked every minute while a job runs:
  GPU too hot (gpu_temp_max_c for gpu_hot_minutes)  -> job saves and stops, 30 min cool-down; twice in 24 h -> HALT
  CPU too hot (cpu_temp_max_c, only if Windows reports it) -> same as GPU
  RAM over ram_max_pct for 3 min                     -> job stops
  Disk free under disk_min_free_gb                   -> job stops + HALT
  GitHub traffic over net_max_mb_per_day             -> no new jobs or pushes until tomorrow (results kept)
  3 jobs in a row crash                              -> HALT
  Claude's emergency stop (control.json "halt")      -> job saves and stops + HALT
HALT = stop the job, push why, write the file HALT, and CLOSE the runner. Nothing runs again until you look at it
and run  python runner.py --resume  then  python runner.py.  Claude can soft-pause the queue (control.json
"paused") and undo that, but can never undo your PAUSE / STOP / HALT files.

Python 3.9+ standard library only. Works on Windows (and Linux for testing).
"""
import argparse, base64, fnmatch, glob, gzip, hashlib, json, os, platform, re, shutil, signal, subprocess, sys, time
import urllib.error, urllib.request
from pathlib import Path

VERSION = '2026-12-05.3'
HERE = Path(__file__).resolve().parent
CFG_FILE = HERE / 'trainloop.json'
STATE_FILE = HERE / 'state.json'
PAUSE_FILE, STOP_FILE, HALT_FILE = HERE / 'PAUSE', HERE / 'STOP', HERE / 'HALT'
JOBS_DIR, WORK_DIR = HERE / 'jobs', HERE / 'work'
IS_WIN = os.name == 'nt'

DEFAULT_CFG = {
    'repo': 'TheBarnyard/ChatGPT-Pendulum-Project',
    'queue_branch': 'train-queue',
    'results_branch': 'train-results',
    'token_file': 'token.txt',
    'api': 'https://api.github.com',
    'bases': {'triple_rig': r'C:\Users\Offic\Downloads\engt481_rl_triple_rig\engt481_rl_triple_rig'},
    'base_skip': ['runs', '.venv', 'venv', '__pycache__', '.git'],
    'max_job_hours': 24,
    'max_jobs': 60,
    'max_total_hours': 500,
    'gpu_temp_max_c': 85,
    'gpu_hot_minutes': 5,
    'cpu_temp_max_c': 95,
    'ram_max_pct': 95,
    'disk_min_free_gb': 15,
    'net_max_mb_per_day': 2000,
    'max_crashes_in_row': 3,
    'cooldown_min': 30,
    'poll_s': 120,
    'idle_heartbeat_h': 3,
    'max_push_mb': 300,
}
JOB_DEFAULTS = {'title': '', 'workspace': 'triple_rig', 'fresh': False, 'seed_runs': [], 'delete': [],
                'time_cap_h': 1.0, 'grace_min': 3, 'post': [], 'post_cap_min': 20, 'collect': [],
                'progress_collect': [], 'progress_min': 60, 'next_check_h': None, 'notes': ''}
ID_RE = re.compile(r'^[0-9]{4}[A-Za-z0-9_.-]{0,60}$')


def now_s():
    return time.strftime('%Y-%m-%d %H:%M:%S')


def log(msg):
    print(f'[{now_s()}] {msg}', flush=True)


def jload(p, default=None):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8'))
    except Exception:
        return default


def jsave(p, obj):
    p = Path(p); tmp = p.with_suffix(p.suffix + '.tmp')
    tmp.write_text(json.dumps(obj, indent=1), encoding='utf-8'); os.replace(tmp, p)


def scrub(text):
    """Keep the PC's user folder out of what gets pushed (the results branch may be public)."""
    for h in {str(Path.home()), str(Path.home()).replace('\\', '/'), str(Path.home()).replace('\\', '\\\\')}:
        if len(h) > 3:
            text = text.replace(h, '~')
    return text


# --------------------------------------------------------------------------------------------------- GitHub
class GitHub:
    def __init__(self, cfg):
        self.api = cfg['api'].rstrip('/'); self.repo = cfg['repo']
        tf = Path(cfg['token_file']); tf = tf if tf.is_absolute() else HERE / tf
        self.token = tf.read_text(encoding='utf-8-sig').strip() if tf.exists() else ''
        self.bytes = 0                                 # up + down traffic, for the daily network cap

    def req(self, method, path, body=None, tries=5, ok404=False):
        url = path if path.startswith('http') else f'{self.api}/repos/{self.repo}' + (f'/{path}' if path else '')
        data = json.dumps(body).encode() if body is not None else None
        for k in range(tries):
            r = urllib.request.Request(url, data=data, method=method)
            r.add_header('Accept', 'application/vnd.github+json')
            r.add_header('X-GitHub-Api-Version', '2022-11-28')
            r.add_header('User-Agent', 'trainloop-runner')
            if self.token:
                r.add_header('Authorization', f'Bearer {self.token}')
            if data is not None:
                r.add_header('Content-Type', 'application/json')
            try:
                with urllib.request.urlopen(r, timeout=120) as resp:
                    raw = resp.read()
                    self.bytes += len(raw) + len(data or b'') + 800
                    return json.loads(raw) if raw else {}
            except urllib.error.HTTPError as e:
                if e.code in (404, 409) and ok404:
                    return None
                msg = e.read().decode(errors='replace')[:300]
                if e.code in (401, 403, 404, 422) and not (e.code == 403 and 'rate limit' in msg.lower()):
                    raise RuntimeError(f'GitHub {method} {url}: HTTP {e.code} {msg}')
                err = f'HTTP {e.code} {msg}'
            except Exception as e:                       # network trouble
                err = repr(e)
            time.sleep(min(60, 5 * 2 ** k))
        raise RuntimeError(f'GitHub {method} {path} failed after {tries} tries: {err}')

    def ref(self, branch):
        r = self.req('GET', f'git/ref/heads/{branch}', ok404=True)
        return r['object']['sha'] if r else None

    def tree(self, commit_sha):
        c = self.req('GET', f'git/commits/{commit_sha}')
        t = self.req('GET', f"git/trees/{c['tree']['sha']}?recursive=1")
        return {e['path']: e['sha'] for e in t['tree'] if e['type'] == 'blob'}

    def blob(self, sha):
        b = self.req('GET', f'git/blobs/{sha}')
        return base64.b64decode(b['content']) if b.get('encoding') == 'base64' else b['content'].encode()

    def commit_files(self, branch, files, message):
        """files: {repo path: bytes}. One commit on branch (created if missing). Retries on a moving branch."""
        blobs = {}
        for p, data in files.items():
            blobs[p] = self.req('POST', 'git/blobs', {'content': base64.b64encode(data).decode(),
                                                     'encoding': 'base64'})['sha']
        items = [{'path': p, 'mode': '100644', 'type': 'blob', 'sha': s} for p, s in blobs.items()]
        for k in range(6):
            head = self.ref(branch)
            body = {'tree': items}
            if head:
                body['base_tree'] = self.req('GET', f'git/commits/{head}')['tree']['sha']
            tree = self.req('POST', 'git/trees', body)['sha']
            c = self.req('POST', 'git/commits', {'message': message, 'tree': tree, 'parents': [head] if head else []})
            try:
                if head:
                    self.req('PATCH', f'git/refs/heads/{branch}', {'sha': c['sha'], 'force': False}, tries=2)
                else:
                    self.req('POST', 'git/refs', {'ref': f'refs/heads/{branch}', 'sha': c['sha']}, tries=2)
                return c['sha']
            except RuntimeError as e:
                if '422' not in str(e) and '409' not in str(e):
                    raise
                time.sleep(3 + 2 * k)                  # someone else moved the branch: rebuild on the new head
        raise RuntimeError(f'could not update {branch}')


# --------------------------------------------------------------------------------------------------- helpers
def gpu_query():
    """(temp C, util %, mem MiB) of GPU 0, or None."""
    try:
        out = subprocess.run(['nvidia-smi', '--query-gpu=temperature.gpu,utilization.gpu,memory.used',
                              '--format=csv,noheader,nounits'], capture_output=True, text=True, timeout=20)
        t, u, m = [float(x) for x in out.stdout.strip().splitlines()[0].split(',')]
        return t, u, m
    except Exception:
        return None


def ram_pct():
    try:
        if IS_WIN:
            import ctypes
            class MS(ctypes.Structure):
                _fields_ = [('len', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in
                            ('tp', 'ap', 'tf', 'af', 'tv', 'av', 'ae')]
            m = MS(); m.len = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return float(m.load)
        info = dict(l.split(':', 1) for l in open('/proc/meminfo'))
        tot, av = int(info['MemTotal'].split()[0]), int(info['MemAvailable'].split()[0])
        return round(100 * (1 - av / tot), 1)
    except Exception:
        return None


def disk_free_gb():
    try:
        return shutil.disk_usage(HERE).free / 1e9
    except Exception:
        return None


_cpu_temp_ok = [None]
def cpu_temp():
    """CPU temperature from Windows (ACPI thermal zone). Many PCs do not report it: then None and the check is off."""
    if _cpu_temp_ok[0] is False:
        return None
    try:
        if IS_WIN:
            out = subprocess.run(['powershell', '-NoProfile', '-Command',
                                  '(Get-CimInstance -Namespace root/wmi -ClassName MSAcpi_ThermalZoneTemperature '
                                  '-ErrorAction Stop | Measure-Object CurrentTemperature -Maximum).Maximum'],
                                 capture_output=True, text=True, timeout=30)
            t = float(out.stdout.strip()) / 10 - 273.15
        else:
            t = max(int(open(f).read()) / 1000 for f in glob.glob('/sys/class/thermal/thermal_zone*/temp'))
        _cpu_temp_ok[0] = True
        return round(t, 1) if 0 < t < 150 else None
    except Exception:
        _cpu_temp_ok[0] = False
        return None


def keep_awake(on):
    """Stop Windows sleeping while a job runs (no settings changed; ends when the runner exits)."""
    if IS_WIN:
        try:
            import ctypes
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | (0x00000001 if on else 0))
        except Exception:
            pass


def kill_tree(proc):
    if proc.poll() is not None:
        return
    try:
        if IS_WIN:
            subprocess.run(['taskkill', '/PID', str(proc.pid), '/T', '/F'], capture_output=True, timeout=60)
        else:
            os.killpg(proc.pid, signal.SIGKILL)
    except Exception:
        proc.kill()


def tail(path, n=80):
    try:
        with open(path, 'rb') as f:
            f.seek(0, 2); size = f.tell(); f.seek(max(0, size - 200_000))
            lines = f.read().decode('utf-8', errors='replace').replace('\r', '\n').splitlines()
        return '\n'.join([l for l in lines if l.strip()][-n:])
    except Exception:
        return ''


def safe_rel(p):
    p = str(p).replace('\\', '/')
    if not p or p.startswith('/') or re.match(r'^[A-Za-z]:', p) or '..' in p.split('/'):
        raise ValueError(f'path not allowed: {p}')
    return p


def pack_file(rel, data, out):
    """Add a file to the push dict: gzip if > 1 MB (unless already compressed), split if > 20 MB."""
    if len(data) > 1_000_000 and not rel.lower().endswith(('.gz', '.zip', '.png', '.jpg', '.mp4', '.7z')):
        data = gzip.compress(data, 6); rel += '.gz'
    part = 20_000_000
    if len(data) <= part:
        out[rel] = data; return len(data)
    for i in range(0, len(data), part):
        out[f'{rel}.part{i // part:02d}'] = data[i:i + part]
    return len(data)


def collect(ws, patterns, since, budget, out, prefix):
    """Files in the work copy matching the job's globs, changed since `since`, into out[prefix + rel]."""
    listing, used = [], 0
    for pat in patterns:
        pat = safe_rel(pat)
        for f in sorted(glob.glob(str(ws / pat), recursive=True)):
            f = Path(f)
            if not f.is_file() or f.stat().st_mtime < since - 1:
                continue
            rel = f.relative_to(ws).as_posix()
            if any(x['path'] == rel for x in listing):
                continue
            size = f.stat().st_size
            if used + size > budget:
                listing.append({'path': rel, 'bytes': size, 'skipped': 'push size limit'}); continue
            data = f.read_bytes()
            if rel.lower().endswith(('.txt', '.log', '.md', '.csv', '.json', '.jsonl')):
                data = scrub(data.decode('utf-8', errors='replace')).encode()
            used += pack_file(prefix + rel, data, out)
            listing.append({'path': rel, 'bytes': size})
    return listing


# --------------------------------------------------------------------------------------------------- runner
class Runner:
    def __init__(self, cfg):
        self.cfg = cfg; self.gh = GitHub(cfg)
        self.state = jload(STATE_FILE, None) or {'done': [], 'jobs_run': 0, 'hours_run': 0.0}
        self.state.setdefault('hot_events', []); self.state.setdefault('crashes_in_row', 0)
        self.state.setdefault('net', {'day': '', 'mb': 0.0})
        self.cool_until = 0; self.halt_reason = None
        self.queue_sha = None; self.queue = {}; self.control = {}
        self.current = None; self.last_beat = 0; self.stop_asked = False
        JOBS_DIR.mkdir(exist_ok=True); WORK_DIR.mkdir(exist_ok=True)

    # ---- state shown on GitHub
    def why_blocked(self):
        c = self.cfg; s = self.state
        if HALT_FILE.exists(): return 'HALTED: ' + HALT_FILE.read_text(errors='replace')[:200]
        if STOP_FILE.exists(): return 'stopped (STOP file on the PC)'
        if PAUSE_FILE.exists(): return 'paused (PAUSE file on the PC)'
        if self.control.get('paused'): return 'paused by Claude (control.json)'
        if time.time() < self.cool_until: return f"cooling down until {time.strftime('%H:%M', time.localtime(self.cool_until))}"
        if self.net_mb() >= c['net_max_mb_per_day']: return f"network cap: {self.net_mb():.0f} MB today (net_max_mb_per_day)"
        bad = self.health_idle()
        if bad: return bad
        if s['jobs_run'] >= c['max_jobs']: return f"limit: {s['jobs_run']} jobs run (max_jobs {c['max_jobs']})"
        if s['hours_run'] >= c['max_total_hours']: return f"limit: {s['hours_run']:.1f} h run (max_total_hours {c['max_total_hours']})"
        return None

    def net_mb(self):
        day = time.strftime('%Y-%m-%d'); n = self.state['net']
        if n['day'] != day:
            n['day'], n['mb'] = day, 0.0
        n['mb'] += self.gh.bytes / 1e6; self.gh.bytes = 0
        return n['mb']

    def health_idle(self):
        d = disk_free_gb()
        if d is not None and d < self.cfg['disk_min_free_gb']:
            return f"low disk: {d:.1f} GB free (disk_min_free_gb {self.cfg['disk_min_free_gb']})"
        return None

    def claude_halt(self):
        """control.json {"halt": "<unique id>", "reason": "..."}: each halt id acts once (so --resume works)."""
        h = self.control.get('halt')
        if h and str(h) != self.state.get('halt_seen'):
            self.state['halt_seen'] = str(h); jsave(STATE_FILE, self.state)
            self.halt('emergency stop from Claude: ' + str(self.control.get('reason', ''))[:150])
            return True
        return False

    def halt(self, reason):
        """Stop everything: HALT file (only Barney clears it with --resume), status pushed, runner closes."""
        self.halt_reason = reason
        HALT_FILE.write_text(f'{now_s()} {reason}')
        log(f'!!! HALT: {reason}. The runner will close. Check the PC, then: python runner.py --resume')

    def safety(self, mon, job_t0):
        """Once a minute during a job. Returns a stop reason or None. mon keeps the counters."""
        c = self.cfg; g = gpu_query()
        if g:
            mon['temps'].append(g)
            mon['gpu_hot'] = mon['gpu_hot'] + 1 if g[0] >= c['gpu_temp_max_c'] else 0
        ct = cpu_temp()
        if ct is not None:
            mon['cpu_max'] = max(mon.get('cpu_max', 0), ct)
            mon['cpu_hot'] = mon['cpu_hot'] + 1 if ct >= c['cpu_temp_max_c'] else 0
        r = ram_pct()
        if r is not None:
            mon['ram_max'] = max(mon.get('ram_max', 0), r)
            mon['ram_hi'] = mon['ram_hi'] + 1 if r >= c['ram_max_pct'] else 0
        if mon['gpu_hot'] >= c['gpu_hot_minutes'] or mon['cpu_hot'] >= c['gpu_hot_minutes']:
            which = 'gpu_hot' if mon['gpu_hot'] >= c['gpu_hot_minutes'] else 'cpu_hot'
            ev = [t for t in self.state['hot_events'] if time.time() - t < 86400] + [time.time()]
            self.state['hot_events'] = ev; self.cool_until = time.time() + 60 * c['cooldown_min']
            if len(ev) >= 2:
                self.halt(f'{which} twice in 24 h (last: GPU {g[0] if g else "?"} C, CPU {ct} C)')
            return which
        if mon['ram_hi'] >= 3:
            return f'ram_high ({r:.0f} %)'
        bad = self.health_idle()
        if bad:
            self.halt(bad); return 'low_disk'
        if self.claude_halt():
            return 'halted_by_claude'
        if self.net_mb() >= c['net_max_mb_per_day'] * 1.5:
            return 'network_cap'
        return None

    def heartbeat(self, extra=None, force=False):
        if not force and time.time() - self.last_beat < self.cfg['idle_heartbeat_h'] * 3600:
            return
        g = gpu_query()
        st = {'time': now_s(), 'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'runner': VERSION,
              'state': 'running' if self.current else (self.why_blocked() or 'idle, waiting for a job'),
              'current_job': self.current, 'done': self.state['done'][-30:], 'jobs_run': self.state['jobs_run'],
              'hours_run': round(self.state['hours_run'], 2),
              'limits': {k: self.cfg[k] for k in ('max_job_hours', 'max_jobs', 'max_total_hours', 'gpu_temp_max_c',
                                                  'cpu_temp_max_c', 'ram_max_pct', 'disk_min_free_gb', 'net_max_mb_per_day')},
              'gpu': {'temp_c': g[0], 'util_pct': g[1], 'mem_mib': g[2]} if g else None,
              'cpu_temp_c': cpu_temp(), 'ram_pct': ram_pct(),
              'disk_free_gb': round(disk_free_gb() or 0, 1), 'net_mb_today': round(self.net_mb(), 1),
              'halt': self.halt_reason,
              'queue_commit': self.queue_sha, 'python': platform.python_version()}
        st.update(extra or {})
        try:
            self.gh.commit_files(self.cfg['results_branch'], {'status/runner.json': json.dumps(st, indent=1).encode()},
                                 f"runner: {st['state'][:60]}")
            self.last_beat = time.time()
        except Exception as e:
            log(f'heartbeat push failed (will retry): {e}')

    # ---- queue
    def poll_queue(self):
        sha = self.gh.ref(self.cfg['queue_branch'])
        if sha and sha != self.queue_sha:
            files = self.gh.tree(sha)
            jobs = {}
            for p, bsha in files.items():
                parts = p.split('/')
                if len(parts) >= 3 and parts[0] == 'jobs' and ID_RE.match(parts[1]):
                    jobs.setdefault(parts[1], {})['/'.join(parts[2:])] = bsha
            self.queue = jobs
            self.control = jload_bytes(self.gh.blob(files['control.json'])) if 'control.json' in files else {}
            self.queue_sha = sha
            log(f"queue {sha[:7]}: {len(jobs)} job(s), {len([j for j in jobs if j not in self.state['done']])} new"
                + (f", control {self.control}" if self.control else ''))
        return sha

    def next_job(self):
        for jid in sorted(self.queue):
            if jid not in self.state['done'] and 'job.json' in self.queue[jid]:
                return jid
        return None

    # ---- work copy
    def workspace(self, job, jdir):
        name = job['workspace']
        if name not in self.cfg['bases']:
            raise ValueError(f"workspace '{name}' is not in trainloop.json bases ({', '.join(self.cfg['bases'])})")
        base = Path(self.cfg['bases'][name]); ws = WORK_DIR / name
        if not base.is_dir():
            raise ValueError(f'base folder for {name} not found (check trainloop.json)')
        if job['fresh'] and ws.exists():
            old = WORK_DIR / f"{name}_old_{time.strftime('%Y%m%d_%H%M%S')}"
            ws.rename(old); log(f'fresh work copy asked: old one kept as {old.name}')
        if not ws.exists():
            log(f'making work copy {ws} from the base folder (your original is not changed)')
            skip = set(self.cfg['base_skip'])
            shutil.copytree(base, ws, ignore=lambda d, names: [n for n in names if n in skip])
        for run in job['seed_runs']:                  # copy chosen run folders from the original (once)
            run = safe_rel(run)
            src, dst = base / 'runs' / run, ws / 'runs' / run
            if src.is_dir() and not dst.exists():
                shutil.copytree(src, dst); log(f'copied runs/{run} from the base folder')
        return ws

    def apply_files(self, jid, ws):
        changed = []
        for rel, bsha in sorted(self.queue[jid].items()):
            if not rel.startswith('files/'):
                continue
            rel = safe_rel(rel[6:]); dst = ws / rel
            data = self.gh.blob(bsha)
            if dst.exists() and dst.read_bytes() == data:
                continue
            dst.parent.mkdir(parents=True, exist_ok=True); dst.write_bytes(data); changed.append(rel)
        return changed

    # ---- one job
    def run_job(self, jid):
        jdir = JOBS_DIR / jid; jdir.mkdir(parents=True, exist_ok=True)
        raw = self.gh.blob(self.queue[jid]['job.json'])
        job = dict(JOB_DEFAULTS); job.update(json.loads(raw))
        (jdir / 'job.json').write_bytes(raw)
        cap_h = min(float(job['time_cap_h']), float(self.cfg['max_job_hours']))
        t0 = time.time(); self.current = jid; self.stop_asked = False
        rec = {'job': jid, 'title': job['title'], 'started': now_s(), 'time_cap_h': cap_h, 'stop_reason': None,
               'exit_code': None, 'post': [], 'gpu': {}, 'changed_files': [], 'error': None,
               'next_check_h': job['next_check_h'], 'runner': VERSION}
        log(f"=== job {jid}: {job['title']}  (cap {cap_h:g} h)")
        ws = None
        try:
            ws = self.workspace(job, jdir)
            for d in job['delete']:
                p = ws / safe_rel(d)
                if p.is_file(): p.unlink()
            rec['changed_files'] = self.apply_files(jid, ws)
            cmd = self.check_cmd(job['cmd'], ws)
            self.heartbeat({'current_title': job['title'], 'job_started': rec['started'],
                            'job_deadline': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(t0 + cap_h * 3600))}, force=True)
            rec['exit_code'], rec['stop_reason'] = self.execute(cmd, ws, jdir / 'stdout.log', t0, cap_h, job, rec)
            for i, pc in enumerate(job['post']):           # report commands, even after a stop
                if rec['stop_reason'] in ('ctrl_c',) or self.halt_reason:
                    break
                pcmd = self.check_cmd(pc, ws)
                code, why = self.execute(pcmd, ws, jdir / f'post_{i}.log', time.time(),
                                         float(job['post_cap_min']) / 60, None, None)
                rec['post'].append({'cmd': pc, 'exit_code': code, 'stop': why})
        except Exception as e:
            rec['error'] = scrub(repr(e)); log(f'job error: {e!r}')
        rec['ended'] = now_s(); rec['hours'] = round((time.time() - t0) / 3600, 3)
        self.state['done'].append(jid); self.state['jobs_run'] += 1; self.state['hours_run'] += rec['hours']
        crashed = rec['error'] or (rec['stop_reason'] == 'finished' and rec['exit_code'] not in (0, None))
        self.state['crashes_in_row'] = self.state['crashes_in_row'] + 1 if crashed else 0
        if self.state['crashes_in_row'] >= self.cfg['max_crashes_in_row'] and not self.halt_reason:
            self.halt(f"{self.state['crashes_in_row']} jobs in a row crashed")
        rec['halt'] = self.halt_reason
        jsave(STATE_FILE, self.state)
        try:
            self.build_results(jid, job, rec, ws, jdir, t0, final=True)
        except Exception as e:                         # never lose a result to a report bug: push the bare status
            log(f'report build failed ({e!r}): pushing the bare status')
            rec['report_error'] = repr(e)
            try:
                self.gh.commit_files(self.cfg['results_branch'], {f'results/{jid}/status.json': json.dumps(
                    rec, indent=1, default=str).encode()}, f'results {jid}: final (bare)')
            except Exception as e2:
                log(f'bare push failed too: {e2!r}')
        self.current = None
        log(f"=== job {jid} finished: {rec['stop_reason'] or rec['error']} after {rec['hours']:.2f} h")

    def check_cmd(self, cmd, ws):
        if isinstance(cmd, str) or not cmd or cmd[0] != 'python' or len(cmd) < 2:
            raise ValueError(f'command must be a list starting with "python", got {cmd!r}')
        script = safe_rel(cmd[1])
        if not script.endswith('.py') or not (ws / script).is_file():
            raise ValueError(f'script {script} not found in the work copy')
        return [sys.executable, '-u', str(ws / script)] + [str(x) for x in cmd[2:]]

    def execute(self, cmd, ws, logpath, t0, cap_h, job, rec):
        env = dict(os.environ, PYTHONUNBUFFERED='1', PYTHONIOENCODING='utf-8',
                   TRAINLOOP_DEADLINE=str(int(t0 + cap_h * 3600)), TRAINLOOP_STOPFILE=str(ws / 'RUNNER_STOP'))
        if job: env['TRAINLOOP_JOB'] = rec['job']
        (ws / 'RUNNER_STOP').unlink(missing_ok=True)
        kw = dict(creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | 0x00004000) if IS_WIN else dict(start_new_session=True)
        with open(logpath, 'ab') as out:
            out.write(f'\n[{now_s()}] $ {" ".join(cmd)}\n'.encode())
            out.flush()
            proc = subprocess.Popen(cmd, cwd=str(ws), stdout=out, stderr=subprocess.STDOUT, env=env, **kw)
        keep_awake(True)
        deadline = t0 + cap_h * 3600; reason = None; stop_at = None; touched = []
        mon = {'temps': [], 'gpu_hot': 0, 'cpu_hot': 0, 'ram_hi': 0}
        next_poll = time.time() + self.cfg['poll_s']; next_prog = time.time() + 60 * float(job['progress_min']) if job else 1e18
        next_gpu = time.time()
        try:
            while proc.poll() is None:
                time.sleep(2); tnow = time.time()
                if reason is None:
                    if tnow >= deadline: reason = 'time_cap'
                    elif STOP_FILE.exists(): reason = 'stop_file'
                    elif self.stop_asked: reason = 'ctrl_c'
                    elif job and self.control.get('stop_job') == rec['job']: reason = 'stopped_by_claude'
                    elif job and mon.get('safety'): reason = mon['safety']
                    if reason:
                        log(f'stopping job ({reason}): asking it to save first')
                        touched = self.ask_stop(ws, t0)
                        grace = 60 * float(job['grace_min']) if job else 60
                        stop_at = tnow + grace
                elif tnow >= stop_at:
                    log('job did not stop in time: killing it'); kill_tree(proc); break
                if job and tnow >= next_gpu and not mon.get('safety'):
                    next_gpu = tnow + 60
                    mon['safety'] = self.safety(mon, t0)
                    if mon['safety']: log(f"SAFETY: {mon['safety']}")
                if job and tnow >= next_poll:
                    next_poll = tnow + self.cfg['poll_s']
                    try: self.poll_queue()
                    except Exception as e: log(f'queue check failed: {e}')
                if job and tnow >= next_prog:
                    next_prog = tnow + 60 * float(job['progress_min'])
                    rec['gpu'] = gpu_stats(mon)
                    self.build_results(rec['job'], job, dict(rec, progress_at=now_s(),
                                       hours=round((tnow - t0) / 3600, 3)), ws, logpath.parent, t0, final=False)
        except KeyboardInterrupt:
            self.stop_asked = True
            reason = reason or 'ctrl_c'; log('Ctrl+C: asking the job to save and stop (Ctrl+C again kills it)')
            touched = touched or self.ask_stop(ws, t0)
            try:
                end = time.time() + (60 * float(job['grace_min']) if job else 30)
                while proc.poll() is None and time.time() < end: time.sleep(1)
            except KeyboardInterrupt:
                pass
            kill_tree(proc)
        finally:
            keep_awake(False)
        try: proc.wait(timeout=30)
        except Exception: kill_tree(proc)
        for p in touched + [ws / 'RUNNER_STOP']:
            try: p.unlink(missing_ok=True)
            except Exception: pass
        if job and rec is not None: rec['gpu'] = gpu_stats(mon)
        return proc.returncode, reason or 'finished'

    def ask_stop(self, ws, t0):
        """Graceful stop: RUNNER_STOP in the work copy (for job scripts), STOP in each run folder (train.py saves)."""
        touched = []
        (ws / 'RUNNER_STOP').write_text('stop'); touched.append(ws / 'RUNNER_STOP')
        for d in (ws / 'runs').glob('*') if (ws / 'runs').is_dir() else []:
            if d.is_dir() and d.stat().st_mtime >= t0 - 60 and not (d / 'STOP').exists():
                (d / 'STOP').write_text('stop'); touched.append(d / 'STOP')
        return touched

    # ---- results
    def build_results(self, jid, job, rec, ws, jdir, t0, final):
        pre = f'results/{jid}/'; out = {}
        budget = self.cfg['max_push_mb'] * 1_000_000
        if ws is not None:
            pats = job['collect'] if final else job['progress_collect']
            rec['files'] = collect(ws, pats, t0, budget, out, pre + 'files/')
        log_tail = scrub(tail(jdir / 'stdout.log', 120))
        if final:
            for name in ['stdout.log'] + [f'post_{i}.log' for i in range(len(job['post']))]:
                p = jdir / name
                if p.exists():
                    pack_file(pre + name, scrub(p.read_text(encoding='utf-8', errors='replace')).encode(), out)
            out[pre + 'job.json'] = json.dumps(job, indent=1).encode()
            out[pre + 'status.json'] = json.dumps(rec, indent=1).encode()
            out[pre + 'report.md'] = report_md(job, rec, log_tail, jdir).encode()
        else:
            out[pre + 'progress.json'] = json.dumps(rec, indent=1).encode()
            out[pre + 'progress_tail.txt'] = log_tail.encode()
        rec_beat = {'last_job_result': jid} if final else {'current_job': jid, 'progress_at': now_s()}
        push_dir = jdir / ('push_final' if final else 'push_progress')
        if push_dir.exists(): shutil.rmtree(push_dir, ignore_errors=True)
        push_dir.mkdir(parents=True)
        for p, data in out.items():                    # kept on disk so a failed push is retried later
            f = push_dir / p; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(data)
        self.push_dir(push_dir, f"results {jid}: {'final, ' + str(rec['stop_reason'] or rec['error']) if final else 'progress'}")
        if final:
            self.heartbeat(rec_beat, force=True)

    def push_dir(self, push_dir, msg):
        files = {f.relative_to(push_dir).as_posix(): f.read_bytes() for f in push_dir.rglob('*') if f.is_file()}
        size = sum(len(v) for v in files.values()) * 1.4 / 1e6
        if self.net_mb() + size > self.cfg['net_max_mb_per_day'] * 1.5:
            log(f'network cap reached: {push_dir.relative_to(HERE)} kept, pushed tomorrow'); return
        try:
            self.gh.commit_files(self.cfg['results_branch'], files, msg)
            shutil.rmtree(push_dir, ignore_errors=True)
            log(f'pushed {len(files)} file(s) to {self.cfg["results_branch"]}: {msg}')
        except Exception as e:
            log(f'push failed, kept in {push_dir.relative_to(HERE)} for a retry: {e}')

    def retry_pushes(self):
        for d in sorted(JOBS_DIR.glob('*/push_final')):
            self.push_dir(d, f'results {d.parent.name}: final (retry)')

    # ---- main loop
    def loop(self):
        log(f'runner {VERSION} started. Repo {self.cfg["repo"]}, queue {self.cfg["queue_branch"]}, '
            f'results {self.cfg["results_branch"]}. Ctrl+C to stop.')
        self.heartbeat(force=True)
        while True:
            try:
                self.retry_pushes()
                self.poll_queue()
                blocked = self.why_blocked()
                jid = None if blocked else self.next_job()
                if jid:
                    self.run_job(jid)
                    if self.stop_asked or self.halt_reason:
                        break
                    continue
                if self.claude_halt():
                    break
                if blocked and blocked != getattr(self, '_last_block', None):
                    log(blocked); self.heartbeat(force=True)
                self._last_block = blocked
                self.heartbeat()
            except KeyboardInterrupt:
                break
            except Exception as e:
                log(f'loop error (retrying in {self.cfg["poll_s"]} s): {e}')
            try:
                time.sleep(self.cfg['poll_s'])
            except KeyboardInterrupt:
                break
        log('runner stopped.')
        self.current = None; jsave(STATE_FILE, self.state)
        closed = f'HALTED, runner closed: {self.halt_reason}' if self.halt_reason else 'runner closed on the PC'
        try: self.heartbeat({'state': closed}, force=True)
        except Exception: pass


def jload_bytes(b):
    try: return json.loads(b.decode('utf-8-sig'))
    except Exception: return {}


def gpu_stats(mon):
    temps = mon['temps']; extra = {k: mon[k] for k in ('cpu_max', 'ram_max') if k in mon}
    if not temps: return extra
    return {**extra, 'temp_max_c': max(t[0] for t in temps), 'temp_avg_c': round(sum(t[0] for t in temps) / len(temps), 1),
            'util_avg_pct': round(sum(t[1] for t in temps) / len(temps), 1), 'mem_max_mib': max(t[2] for t in temps),
            'samples': len(temps)}


def report_md(job, rec, log_tail, jdir):
    L = [f"# Job {rec['job']}: {job['title']}", '',
         f"- Started {rec['started']}, ended {rec.get('ended')}, {rec.get('hours', 0):.2f} h of a {rec['time_cap_h']:g} h cap",
         f"- Stop reason: **{rec['stop_reason']}**, exit code {rec['exit_code']}" + (f", error: {rec['error']}" if rec['error'] else ''),
         f"- Command: `{' '.join(map(str, job['cmd']))}`",
         f"- Files changed in the work copy: {', '.join(rec['changed_files']) or 'none'}"]
    g = rec.get('gpu') or {}
    if 'temp_max_c' in g:
        L.append(f"- GPU: max {g['temp_max_c']:.0f} C, avg {g['temp_avg_c']} C, util {g['util_avg_pct']} %, mem max {g['mem_max_mib']:.0f} MiB")
    if 'cpu_max' in g or 'ram_max' in g:
        L.append(f"- CPU temp max {g.get('cpu_max', 'n/a')} C, RAM max {g.get('ram_max', 'n/a')} %")
    if rec.get('halt'):
        L.append(f"- **HALT: {rec['halt']}** (the runner closed; Barney must check the PC and run --resume)")
    for p in rec['post']:
        L.append(f"- Report command `{' '.join(map(str, p['cmd']))}`: exit {p['exit_code']} ({p['stop']})")
    if rec.get('files'):
        L += ['', '## Collected files', ''] + [f"- {f['path']} ({f['bytes'] / 1e6:.2f} MB){' SKIPPED: ' + f['skipped'] if f.get('skipped') else ''}"
                                              for f in rec['files']]
    if job.get('notes'):
        L += ['', '## Why this job', '', job['notes']]
    L += ['', '## Last lines of the console', '', '```', log_tail, '```']
    for i in range(len(job['post'])):
        t = scrub(tail(jdir / f'post_{i}.log', 30))
        if t:
            L += ['', f'## Report command {i} (last lines)', '', '```', t, '```']
    return '\n'.join(L) + '\n'


# --------------------------------------------------------------------------------------------------- CLI
def load_cfg():
    cfg = dict(DEFAULT_CFG); cfg.update(jload(CFG_FILE, {}) or {})
    return cfg


def setup():
    if not CFG_FILE.exists():
        jsave(CFG_FILE, DEFAULT_CFG); print(f'wrote {CFG_FILE.name} (edit it to change limits or folders)')
    cfg = load_cfg(); ok = True
    print(f'runner {VERSION}, python {platform.python_version()}')
    gh = GitHub(cfg)
    print(f"token: {len(gh.token)} characters, starts {gh.token[:11]!r}" if gh.token else 'token: none')
    if not gh.token:
        print(f"!! no token: save it in {HERE / cfg['token_file']} (see the README)"); return
    for name, base in cfg['bases'].items():
        print(f"base '{name}': {base}  {'OK' if Path(base).is_dir() else '!! NOT FOUND'}")
        ok &= Path(base).is_dir()
    try:
        r = gh.req('GET', '', tries=2)
        print(f"repo {cfg['repo']}: OK (push permission: {r.get('permissions', {}).get('push', '?')})")
        q = gh.ref(cfg['queue_branch'])
        print(f"queue branch {cfg['queue_branch']}: {'OK ' + q[:7] if q else '!! missing'}")
        sha = gh.commit_files(cfg['results_branch'], {'status/setup.json': json.dumps(
            {'time': now_s(), 'runner': VERSION, 'python': platform.python_version()}).encode()}, 'runner: setup test')
        print(f"push test to {cfg['results_branch']}: OK ({sha[:7]})")
    except Exception as e:
        ok = False; print(f'!! GitHub check failed: {e}')
    g = gpu_query()
    print(f'GPU: {g[0]:.0f} C, {g[1]:.0f} % busy' if g else 'GPU: nvidia-smi not found (GPU temperature guard off)')
    ct = cpu_temp()
    print(f'CPU temperature: {ct} C' if ct else 'CPU temperature: Windows does not report it here (CPU guard off; GPU guard still on)')
    print(f'RAM in use: {ram_pct()} %   disk free: {disk_free_gb():.0f} GB')
    print('\nSetup OK. Start with:  python runner.py' if ok else '\nFix the !! lines, then run --setup again.')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for f in ('setup', 'pause', 'resume', 'stop', 'status', 'reset_limits'):
        ap.add_argument('--' + f.replace('_', '-'), action='store_true')
    a = ap.parse_args()
    if a.setup: return setup()
    if a.pause: PAUSE_FILE.write_text('pause'); print('PAUSE set: the current job finishes, nothing new starts.'); return
    if a.stop: STOP_FILE.write_text('stop'); print('STOP set: the current job saves and stops, nothing new starts.'); return
    if a.resume:
        for f in (PAUSE_FILE, STOP_FILE, HALT_FILE): f.unlink(missing_ok=True)
        s = jload(STATE_FILE, {}) or {}
        if s: s.update(crashes_in_row=0, hot_events=[]); jsave(STATE_FILE, s)
        print('PAUSE / STOP / HALT cleared. Start the runner with:  python runner.py'); return
    if a.reset_limits:
        s = jload(STATE_FILE, {}) or {}; s.update(jobs_run=0, hours_run=0.0); s.setdefault('done', [])
        jsave(STATE_FILE, s); print('job and hour counters reset.'); return
    if a.status:
        s = jload(STATE_FILE, {}) or {}
        print(json.dumps({'pause_file': PAUSE_FILE.exists(), 'stop_file': STOP_FILE.exists(),
                          'halt': HALT_FILE.read_text() if HALT_FILE.exists() else None, **s}, indent=1)); return
    cfg = load_cfg()
    if HALT_FILE.exists():
        raise SystemExit(f'HALTED: {HALT_FILE.read_text()}\nCheck the PC, then  python runner.py --resume  and start again.')
    if not GitHub(cfg).token:
        raise SystemExit('No token yet: run  python runner.py --setup  (see the README).')
    Runner(cfg).loop()


if __name__ == '__main__':
    main()
