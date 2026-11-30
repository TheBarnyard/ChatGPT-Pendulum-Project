"""Speed quantisation in a run CSV: |speed really sent - speed wanted| and balance cart wobble.
usage: python3 csv_quant.py run.csv [...]"""
import csv, sys, math, importlib.util, os
spec = importlib.util.spec_from_file_location("fine", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "PythonMaster2_swingup_V2b_D_NewArms_Fine.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
for f in sys.argv[1:]:
    rows = [r for r in csv.DictReader(open(f)) if r["record_type"] == "sample" and r["motor_timer_command"]]
    err = []; vb = []
    for r in rows:
        t = int(float(r["motor_timer_command"])); v = float(r["cart_velocity_command_m_s"])
        if abs(t) != 65535:
            err.append(m.speed_of_timer(t) - v)
    tail = rows[-1000:]
    xs = [float(r["cart_m"]) for r in tail]; mu = sum(xs) / len(xs)
    print(f"{os.path.basename(f):28s} speed error rms {1000*math.sqrt(sum(e*e for e in err)/len(err)):.2f} mm/s, max {1000*max(map(abs,err)):.1f} mm/s; "
          f"last 10 s cart rms {1000*math.sqrt(sum((x-mu)**2 for x in xs)/len(xs)):.1f} mm")
