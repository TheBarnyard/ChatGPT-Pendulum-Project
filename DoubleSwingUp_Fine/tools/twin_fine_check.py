"""Fine-timing double on the twin [SIM], paired A/B (same radio/noise random streams per seed).
usage: TWINPY=<twinpy dir> python3 twin_fine_check.py <pkg dir with the Fine script as PythonMaster2_swingup_V2.py + plans> <out.json>
twinpy = the files in TWIN_FILES of the TwinV3 artifact's twin_worker.js. Needs scipy.
Cases (script model 'new', plan NA same_3.5s, true arms = the new values):
  old sketch, flag off   = exactly NewArms on today's Mega
  fine sketch, flag off  = new sketch, old script behaviour
  fine sketch, flag on   = --fine-timing"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import twin_rig, twin_crn, twin_fine
twin_rig.TW = twin_crn.twin_rig.TW = os.environ.get("TWINPY")
NEW = ({"m": 0.165400, "c": 0.169095, "I": 3.58603e-4, "L": 0.2, "b": 1.62994e-4},
       {"m": 0.174025, "c": 0.209476, "I": 6.69226e-4, "L": 0.25, "b": 1.23589e-4})
ON = [(r'^    FINE_TIMING = args\.fine_timing$', '    FINE_TIMING = True')]
J2 = dict(lam=[8, 3, 0], dmin=4, dmean=10, qmax=8, retries=6, fail=30, a0=0.3, a1=1.8, exp=True)


def job_run(job):
    sys.path.insert(0, twin_rig.TW)
    import twin_hw
    twin_fine.patch(twin_hw, job.pop("sketch") == "fine")
    twin_rig.physical = lambda scale=None: tuple(dict(x) for x in NEW)
    return twin_crn.run_job(job)


PKG, OUT = sys.argv[1:3]
PLAN = os.environ.get("PLAN", "same_3.5s")
CLEAN = [int(x) for x in os.environ.get("CLEAN", "61,62,63,64").split(",")]
RADIO = [int(x) for x in os.environ.get("RADIO", "100,101,102,103,104,105").split(",") if x]
jobs = []
for case, sketch, patches in (("old sketch, flag off", "old", []), ("fine sketch, flag off", "fine", []),
                              ("fine sketch, --fine-timing", "fine", ON)):
    for s in CLEAN:
        jobs.append(dict(pkg=PKG, plan=PLAN, seed=s, seconds=40.0, case=case + " | clean", sketch=sketch, patches=patches))
    for s in RADIO:
        jobs.append(dict(pkg=PKG, plan=PLAN, seed=s, seconds=40.0, case=case + " | rig radio", sketch=sketch,
                         patches=patches, radio_f=J2))
if os.environ.get("NO_OLD"):
    jobs = [j for j in jobs if j["sketch"] != "old"]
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
        print(f"{k:42s} runs {a[5]:2d}: attempts {a[0]:3d} catches {a[1]:3d} ({100*a[1]/max(1,a[0]):.0f}%), first try {a[2]}/{a[5]}, lost {a[3]}, fault runs {a[4]}")
