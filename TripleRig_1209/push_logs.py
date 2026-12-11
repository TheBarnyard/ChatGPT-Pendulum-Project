"""push_logs.py - push every run_logs/*.csv not pushed yet to TheBarnyard/ChatGPT-Pendulum-Project branch
rig-logs, folder triple_1209/ (one commit). Same token as PendulumExcite3: ~/.config/pendulum_push_token.
Pushed names are listed in run_logs/.pushed_logs.  usage: ~/PythonLibraries/bin/python push_logs.py
"""
import gzip
import json
import sys
import time
from pathlib import Path


def log(tag, msg):
    print(f"[{tag}] {msg}", flush=True)


GITHUB_API = "https://api.github.com"
GITHUB_REPO = "TheBarnyard/ChatGPT-Pendulum-Project"
GITHUB_BRANCH = "rig-logs"             # logs-only branch, made by the first push
GITHUB_FOLDER = "triple_1209"
TOKEN_FILE = Path.home() / ".config" / "pendulum_push_token"
PUSHED_MARKER = ".pushed"
PUSH_PART_BYTES = 10 * 1024 * 1024     # compressed files bigger than this go up in parts (.part01, ...)
GZIP_SUFFIXES = (".csv", ".log", ".bin", ".txt")  # gzipped when bigger than GZIP_OVER_BYTES
GZIP_OVER_BYTES = 1024 * 1024          # smaller files stay plain so they open on github.com
LAST_RUN_DIR = None


class PushError(RuntimeError):
    pass


def _token():
    try:
        tok = TOKEN_FILE.read_text().strip()
    except OSError:
        tok = ""
    if not tok:
        raise PushError(f"no GitHub token in {TOKEN_FILE} (one-time setup in the README)")
    return tok


def _gh(method, path, token, body=None, ok_404=False):
    import urllib.error
    import urllib.request
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(GITHUB_API + path, data=data, method=method, headers={
        "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "pendulum-rig-logger",
        **({"Content-Type": "application/json"} if data is not None else {})})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                raw = r.read()
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as exc:
            if exc.code == 404 and ok_404:
                return None
            detail = exc.read()[:300].decode("utf-8", "replace")
            if exc.code in (500, 502, 503, 504) and attempt < 3:
                time.sleep(2 * (attempt + 1))
                continue
            hint = {401: " (token wrong or expired)", 403: " (token lacks Contents: write on this repository?)",
                    404: " (repository not visible to the token?)"}.get(exc.code, "")
            raise PushError(f"GitHub {method} {path.split('?')[0]}: HTTP {exc.code}{hint}: {detail}") from None
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            if attempt < 3:
                time.sleep(2 * (attempt + 1))
                continue
            raise PushError(f"GitHub not reachable: {exc}") from None


def _branch_head(token):
    """Commit sha of GITHUB_BRANCH, or None if the branch does not exist yet."""
    ref = _gh("GET", f"/repos/{GITHUB_REPO}/git/ref/heads/{GITHUB_BRANCH}", token, ok_404=True)
    return None if ref is None else ref["object"]["sha"]


def _commit_files(token, files, message):
    """files: {repo path: bytes}. One commit on GITHUB_BRANCH. Returns the commit sha."""
    import base64
    entries = []
    for path, data in files.items():
        blob = _gh("POST", f"/repos/{GITHUB_REPO}/git/blobs", token,
                   {"content": base64.b64encode(data).decode(), "encoding": "base64"})
        entries.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    for attempt in range(3):
        head = _branch_head(token)
        body = {"tree": entries}
        if head is not None:
            body["base_tree"] = _gh("GET", f"/repos/{GITHUB_REPO}/git/commits/{head}", token)["tree"]["sha"]
        tree = _gh("POST", f"/repos/{GITHUB_REPO}/git/trees", token, body)
        commit = _gh("POST", f"/repos/{GITHUB_REPO}/git/commits", token,
                     {"message": message, "tree": tree["sha"], "parents": [] if head is None else [head]})
        try:
            if head is None:        # first push: a new branch that holds only the logs
                _gh("POST", f"/repos/{GITHUB_REPO}/git/refs", token,
                    {"ref": f"refs/heads/{GITHUB_BRANCH}", "sha": commit["sha"]})
                log("PUSH", f"created branch {GITHUB_BRANCH} (logs only)")
            else:
                _gh("PATCH", f"/repos/{GITHUB_REPO}/git/refs/heads/{GITHUB_BRANCH}", token,
                    {"sha": commit["sha"], "force": False})
            return commit["sha"]
        except PushError as exc:
            if "HTTP 422" in str(exc) and attempt < 2:      # someone pushed in between: redo on the new head
                continue
            raise


def _run_files(run_dir):
    import gzip
    out = {}


def _lock(run_logs, wait_s=300):
    """One push at a time (the scripts start one in the background at every run's end)."""
    import fcntl
    fh = open(run_logs / ".push_lock", "w")
    t0 = time.time()
    while True:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return fh
        except OSError:
            if time.time() - t0 > wait_s:
                raise PushError("another push is still running")
            time.sleep(1.0)


def main():
    run_logs = Path(__file__).resolve().parent / "run_logs"
    if not run_logs.is_dir():
        log("PUSH", "no run_logs folder yet")
        return
    lock = _lock(run_logs)   # noqa: F841  held until the script ends
    log("PUSH", time.strftime("%Y-%m-%d %H:%M:%S"))
    marker = run_logs / ".pushed_logs"
    done = set(marker.read_text().split()) if marker.exists() else set()
    todo = [f for f in sorted(run_logs.glob("*.csv")) if f.name not in done]
    if not todo:
        log("PUSH", "nothing new to push")
        return
    files = {}
    for f in todo:
        data = f.read_bytes()
        name = f.name
        if len(data) > GZIP_OVER_BYTES:
            data, name = gzip.compress(data, compresslevel=6, mtime=0), name + ".gz"
        files[f"{GITHUB_FOLDER}/{name}"] = data
        log("PUSH", f"{name} ({len(data) / 1024:.0f} kB)")
    sha = _commit_files(_token(), files, f"Rig logs TripleRig_1209: {len(files)} run(s)")
    with open(marker, "a") as fh:
        fh.write("".join(f.name + "\n" for f in todo))
    log("PUSH", f"pushed {len(files)} file(s) to rig-logs/{GITHUB_FOLDER}/ (commit {sha[:7]})")


if __name__ == "__main__":
    try:
        main()
    except PushError as exc:
        sys.exit(f"[PUSH] FAILED: {exc}")
