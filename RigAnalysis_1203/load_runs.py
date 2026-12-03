"""Load every rig-logs excitation run (excite_triple*, any of samples.csv / .csv.gz / .csv.gz.partNN) into a
cached .npz per run. Usage: python load_runs.py <rig-logs checkout> <cache dir>"""
import gzip, io, sys
from pathlib import Path
import numpy as np, pandas as pd

TEXT = ("motion", "phase", "limiters", "status_1", "status_2", "status_3")


def read_samples(run):
    run = Path(run)
    parts = sorted(run.glob("samples.csv.gz.part*"))
    if parts:
        raw = gzip.decompress(b"".join(p.read_bytes() for p in parts))
        return pd.read_csv(io.BytesIO(raw), low_memory=False)
    if (run / "samples.csv.gz").exists():
        return pd.read_csv(run / "samples.csv.gz", low_memory=False)
    return pd.read_csv(run / "samples.csv", low_memory=False)


def runs_in(root):
    root = Path(root)
    return sorted(d for d in root.glob("excite_triple*/*") if d.is_dir() and any(d.glob("samples.csv*")))


def cache(run, out):
    df = read_samples(run)
    arrs = {}
    for c in df.columns:
        if c in TEXT:
            arrs[c] = df[c].fillna("").astype(str).values
        else:
            arrs[c] = pd.to_numeric(df[c], errors="coerce").values.astype(float)
    np.savez_compressed(Path(out) / f"{Path(run).name}.npz", **arrs)
    return len(df)


if __name__ == "__main__":
    root, out = sys.argv[1], sys.argv[2]
    Path(out).mkdir(parents=True, exist_ok=True)
    for r in runs_in(root):
        print(r.name, cache(r, out), flush=True)
