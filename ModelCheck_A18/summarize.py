import json, sys, numpy as np
def summ(tag, quiet=False):
    R = json.load(open(f"res_{tag}.json"))
    out = {}
    cats = {
        "cart still, small swing (<30 deg)": lambda r: r["vmax"] < 0.01 and r["amp"] < 30,
        "cart still, big swing (30-90)": lambda r: r["vmax"] < 0.01 and 30 <= r["amp"] < 90,
        "cart still, over 90": lambda r: r["vmax"] < 0.01 and r["amp"] >= 90,
        "cart moving, small swing (<30)": lambda r: r["vmax"] >= 0.01 and r["amp"] < 30,
        "cart moving, big swing (30-90)": lambda r: r["vmax"] >= 0.01 and 30 <= r["amp"] < 90,
        "cart moving, over 90": lambda r: r["vmax"] >= 0.01 and r["amp"] >= 90,
    }
    for name, f in cats.items():
        sel = [r for r in R if f(r)]
        if not sel:
            continue
        line = {}
        for hs in ("0.5", "1.0", "2.0"):
            rms = np.array([r["res"][hs]["rms"] for r in sel])
            mot = np.array([r["res"][hs]["mot"] for r in sel])
            line[hs] = (np.median(rms, 0).round(1).tolist(), np.median(mot, 0).round(1).tolist(),
                        round(float(np.median(rms.mean(1) / np.maximum(mot.mean(1), 0.5))), 2))
        out[name] = (len(sel), line)
        if not quiet:
            print(f"{name:34s} n={len(sel):3d} | " + " | ".join(f"{hs}s err {v[0]} vs motion {v[1]} ratio {v[2]}" for hs, v in line.items()))
    return R, out
if __name__ == "__main__":
    summ(sys.argv[1] if len(sys.argv) > 1 else "base")
