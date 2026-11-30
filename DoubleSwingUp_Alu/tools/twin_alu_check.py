"""Aluminum arm 1 on the twin [SIM]. usage: TWINPY=<twinpy dir> python3 twin_alu_check.py <pkg dir> <out.json>
<pkg dir> holds PythonMaster2_swingup_V2b_D_Alu.py copied as PythonMaster2_swingup_V2.py + all plans.
twinpy = the files in TWIN_FILES of the TwinV3 artifact's twin_worker.js. Needs scipy.
True arms: new = Barney's 2026-11-20 values; alu = same with the aluminum arm 1 bar (alu_values.py);
fit = the 2026-11-04 fit ratios as physical arms (J1 0.012049, m1 0.1654, m2 0.174); alufit = fit + swap."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import twin_rig, twin_crn
twin_rig.TW = twin_crn.twin_rig.TW = os.environ.get("TWINPY")
B1, B2 = 1.62994e-4, 1.23589e-4
A2 = {"m": 0.174025, "c": 0.209476, "I": 6.69226e-4, "L": 0.25, "b": B2}
NEW = ({"m": 0.165400, "c": 0.169095, "I": 3.58603e-4, "L": 0.2, "b": B1}, A2)
ALU = ({"m": 0.269794, "c": 0.142231, "I": 1.13054e-3, "L": 0.2, "b": B1}, A2)
DP, DJ, DM = 0.0104040, 1.50010e-3, 0.104399


def fit_phys(swap):
    R = {"P1": 5.2253, "P2": 2.0148, "J2r": 0.4506, "H": 0.4027, "B1": 0.0182, "B2": 0.0138}
    J1, L1, m1, m2 = 0.012049, 0.2, 0.1654, 0.174
    c2 = R["P2"] * J1 / m2; I2 = R["J2r"] * J1 - m2 * c2 ** 2
    c1 = (R["P1"] * J1 - m2 * L1) / m1; I1 = J1 - m1 * c1 ** 2 - m2 * L1 ** 2
    if swap:   # add the aluminum swap to link 1
        p, Ip = m1 * c1 + DP, I1 + m1 * c1 ** 2 + DJ
        m1 += DM; c1 = p / m1; I1 = Ip - m1 * c1 ** 2
    return ({"m": m1, "c": c1, "I": I1, "L": L1, "b": R["B1"] * J1}, {"m": m2, "c": c2, "I": I2, "L": 0.25, "b": R["B2"] * J1})


TRUTH = {"new": NEW, "alu": ALU, "fit": fit_phys(False), "alufit": fit_phys(True)}
J2 = dict(lam=[8, 3, 0], dmin=4, dmean=10, qmax=8, retries=6, fail=30, a0=0.3, a1=1.8, exp=True)


def job_run(job):
    t = TRUTH[job.pop("truth")]
    sc = job.pop("scale", {})
    def physical(scale=None):
        a1, a2 = dict(t[0]), dict(t[1])
        for (arm, key), f in sc.items():
            (a1 if arm == 1 else a2)[key] *= f
        return a1, a2
    twin_rig.physical = physical
    return twin_crn.run_job(job)


def M(model):
    return [(r'^ARM_MODEL = "new"$', f'ARM_MODEL = "{model}"')]


PKG, OUT = sys.argv[1:3]
CLEAN = [int(x) for x in os.environ.get("CLEAN", "61,62,63,64").split(",") if x]
RADIO = [int(x) for x in os.environ.get("RADIO", "100,101,102,103,104,105").split(",") if x]
CASES = [  # (name, script model, plan, truth, radio?)
    ("A change nothing: script new, NA plan | truth alu", "new", "same_3.5s", "alu"),
    ("B script alu, ALU plan | truth alu", "alu", "same_3.5s", "alu"),
    ("C baseline: script new | truth new", "new", "same_3.5s", "new"),
    ("D change nothing: script fit, V2 same_4.0s | truth alufit", "fit", "same_4.0s", "alufit"),
    ("E script alufit, ALUFIT plan | truth alufit", "alufit", "same_4.0s", "alufit"),
]
SEL = os.environ.get("CASES", "ABCDE")
jobs = []
for name, model, plan, truth in CASES:
    if name[0] not in SEL:
        continue
    for s in CLEAN:
        jobs.append(dict(pkg=PKG, plan=plan, seed=s, seconds=40.0, case=name + " | clean", truth=truth, patches=M(model)))
    for s in RADIO:
        jobs.append(dict(pkg=PKG, plan=plan, seed=s, seconds=40.0, case=name + " | rig radio", truth=truth,
                         patches=M(model), radio_f=J2))
if __name__ == "__main__":
    from multiprocessing import Pool
    agg, per = {}, []
    with Pool(int(os.environ.get("NPROC", "4")), maxtasksperchild=1) as pool:
        for r in pool.imap_unordered(job_run, jobs, chunksize=1):
            a = agg.setdefault(r["case"], [0, 0, 0, 0, 0, 0]); a[0] += r["attempts"]; a[1] += r["catches"]; a[2] += int(r["first_try"]); a[3] += r["lost"]; a[4] += int(bool(r["faults"])); a[5] += 1
            per.append(r)
            print(r["case"], r["seed"], "att", r["attempts"], "catch", r["catches"], "first", r["first_try"], r["aborts"][:2], r["faults"][:1], flush=True)
    json.dump({"summary": agg, "runs": per}, open(OUT, "w"), indent=1, default=str)
    for k, a in sorted(agg.items()):
        print(f"{k:62s} runs {a[5]:2d}: attempts {a[0]:3d} catches {a[1]:3d} ({100*a[1]/max(1,a[0]):.0f}%), first try {a[2]}/{a[5]}, lost {a[3]}, fault runs {a[4]}")
