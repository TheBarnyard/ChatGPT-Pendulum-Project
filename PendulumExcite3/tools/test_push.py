"""Offline test of PendulumExcite3's GitHub push against a mock of the GitHub git-data API.

Covers: first push creates a logs-only branch, later pushes add to it, a concurrent push (HTTP 422)
is redone on the new head, a bad token stops without markers, big files go up in parts, unfinished
or empty runs are skipped, a second push-pending finds nothing.
"""
import base64, gzip, hashlib, json, shutil, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import PendulumExcite3 as px  # noqa: E402

OBJ, REFS = {}, {}
STATE = {"race_once": False, "calls": []}


def put(o):
    sha = hashlib.sha1(json.dumps(o, sort_keys=True).encode()).hexdigest()
    OBJ[sha] = o
    return sha


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body=None):
        raw = b"" if body is None else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _route(self, method):
        STATE["calls"].append((method, self.path))
        if self.headers.get("Authorization") != "Bearer good":
            return self._send(401, {"message": "Bad credentials"})
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"null")
        pre = "/repos/TheBarnyard/ChatGPT-Pendulum-Project/git/"
        if not self.path.startswith(pre):
            return self._send(404, {"message": "Not Found"})
        p = self.path[len(pre):]
        if method == "GET" and p.startswith("ref/heads/"):
            b = p[len("ref/heads/"):]
            return self._send(200, {"object": {"sha": REFS[b]}}) if b in REFS else self._send(404, {"message": "Not Found"})
        if method == "POST" and p == "blobs":
            return self._send(201, {"sha": put({"blob": body["content"]})})
        if method == "GET" and p.startswith("commits/"):
            return self._send(200, {"tree": {"sha": OBJ[p[8:]]["tree"]}})
        if method == "POST" and p == "trees":
            files = dict(OBJ[body["base_tree"]]["files"]) if "base_tree" in body else {}
            for e in body["tree"]:
                files[e["path"]] = e["sha"]
            return self._send(201, {"sha": put({"files": files})})
        if method == "POST" and p == "commits":
            return self._send(201, {"sha": put({"tree": body["tree"], "parents": body["parents"], "msg": body["message"]})})
        if method == "POST" and p == "refs":
            b = body["ref"][len("refs/heads/"):]
            if b in REFS:
                return self._send(422, {"message": "Reference already exists"})
            REFS[b] = body["sha"]
            return self._send(201, {"ref": body["ref"]})
        if method == "PATCH" and p.startswith("refs/heads/"):
            b = p[len("refs/heads/"):]
            if STATE["race_once"]:          # someone else pushed a file just before us
                STATE["race_once"] = False
                old = OBJ[OBJ[REFS[b]]["tree"]]["files"]
                t = put({"files": {**old, "other/teammate.txt": put({"blob": "eA=="})}})
                REFS[b] = put({"tree": t, "parents": [REFS[b]], "msg": "teammate"})
            if OBJ[body["sha"]]["parents"] != [REFS[b]] and not body.get("force"):
                return self._send(422, {"message": "Update is not a fast forward"})
            REFS[b] = body["sha"]
            return self._send(200, {"object": {"sha": body["sha"]}})
        return self._send(404, {"message": "Not Found"})

    def do_GET(self):
        self._route("GET")

    def do_POST(self):
        self._route("POST")

    def do_PATCH(self):
        self._route("PATCH")


def tree_files():
    return OBJ[OBJ[REFS["rig-logs"]]["tree"]]["files"]


def blob(sha):
    return base64.b64decode(OBJ[sha]["blob"])


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    px.GITHUB_API = f"http://127.0.0.1:{srv.server_port}"
    tmp = Path(tempfile.mkdtemp())
    px.RUN_LOG_DIRECTORY = tmp / "run_logs"
    px.TOKEN_FILE = tmp / "token"
    src = sorted((HERE / "batch_logs").glob("s*/excite_*"))[:2]
    assert len(src) == 2, "run batch_excite3.py first"
    runs = []
    for i, s in enumerate(src):
        d = px.RUN_LOG_DIRECTORY / f"excite_2026120{i + 1}_120000"
        shutil.copytree(s, d)
        runs.append(d)
    # an unfinished (recent, no summary) and an empty run: both skipped
    for name, meta in (("excite_20261203_000000", {"script": "x"}),
                       ("excite_20261204_000000", {"summary": {"cycles": 0}})):
        (px.RUN_LOG_DIRECTORY / name).mkdir()
        (px.RUN_LOG_DIRECTORY / name / "metadata.json").write_text(json.dumps(meta))
    import os
    os.environ.pop("https_proxy", None); os.environ.pop("HTTPS_PROXY", None)
    os.environ["NO_PROXY"] = "127.0.0.1"; os.environ["no_proxy"] = "127.0.0.1"
    ok = True

    def check(cond, what):
        nonlocal ok
        print(("PASS " if cond else "FAIL ") + what)
        ok &= bool(cond)

    # 1. no token file
    check(px.push_pending() == 1 and not REFS, "no token: nothing pushed, exit 1")
    # 2. bad token
    px.TOKEN_FILE.write_text("bad\n")
    check(px.push_pending() == 1 and not any((d / ".pushed").exists() for d in runs), "bad token: 401, no markers")
    # 3. good token, parts on, race on the second commit
    px.TOKEN_FILE.write_text("good\n")
    px.PUSH_PART_BYTES = 400 * 1024
    STATE["race_once"] = False
    orig_commit = px._commit_files
    n = {"c": 0}

    def commit_with_race(*a, **k):
        n["c"] += 1
        STATE["race_once"] = n["c"] == 2
        return orig_commit(*a, **k)
    px._commit_files = commit_with_race
    check(px.push_pending() == 0, "good token: push_pending exit 0")
    px._commit_files = orig_commit
    check(all((d / ".pushed").exists() for d in runs), "both runs have .pushed markers")
    files = tree_files()
    check("other/teammate.txt" in files, "concurrent push kept (422 redone on new head)")
    root = OBJ[REFS["rig-logs"]]
    first = root
    while first["parents"]:
        first = OBJ[first["parents"][0]]
    check(set(OBJ[first["tree"]]["files"]) <= {k for k in files if k.startswith(f"excite_triple/{runs[0].name}/")},
          "branch starts with a logs-only root commit")
    for d in runs:
        for f in d.iterdir():
            if f.name == ".pushed":
                continue
            gz = f.suffix in px.GZIP_SUFFIXES and f.stat().st_size > px.GZIP_OVER_BYTES
            base = f"excite_triple/{d.name}/{f.name}" + (".gz" if gz else "")
            if base in files:
                data = blob(files[base])
            else:
                parts = sorted(k for k in files if k.startswith(base + ".part"))
                data = b"".join(blob(files[k]) for k in parts)
                if not parts:
                    check(False, f"missing {base}")
                    continue
            if base.endswith(".gz"):
                data = gzip.decompress(data)
            if data != f.read_bytes():
                check(False, f"content differs {base}")
    check(any(".part02" in k for k in files), "big files split into parts and rejoin to the original")
    check(not any("20261203" in k or "20261204" in k for k in files), "unfinished and empty runs skipped")
    print("  files on branch:", len(files), " example:", sorted(files)[:3])
    # 4. nothing left
    calls0 = len(STATE["calls"])
    check(px.push_pending() == 0 and len(STATE["calls"]) == calls0, "second push-pending: nothing to push, no calls")
    # 5. push test
    check(px.push_test() == 0 and "excite_triple/push_test.txt" in tree_files(), "push_test writes push_test.txt")
    srv.shutdown()
    shutil.rmtree(tmp)
    print("ALL PASS" if ok else "SOME FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
