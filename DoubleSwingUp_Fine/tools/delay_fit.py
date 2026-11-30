"""usage: python3 delay_fit.py <run.csv> <window_s> <new|fit> [score_until_s]
Replays the CSV cart_m (Mega step count) through the model with the cart motion shifted later by
d = 0..1.2 s and prints the rms angle error for t = 0..window (or ..score_until) after swing start.
Used 2026-11-30: run 111126, window 2 s: arm 2 error 60 deg at d = 0, 7 deg at d = 1.0 s."""
import csv, importlib.util, math, sys
import numpy as np
spec = importlib.util.spec_from_file_location("m", __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "..", "PythonMaster2_swingup_V2b_D_NewArms_Fine.py")); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
f=sys.argv[1]; W=float(sys.argv[2]); model=sys.argv[3]
if model=="fit": m.SYSID_RATIOS=m.FIT_RATIOS
r=m.arm_ratios()
rows=list(csv.DictReader(open(f)))
t0=[float(x["elapsed_s"]) for x in rows if x["record_type"]=="swing"][0]
smp=[x for x in rows if x["record_type"]=="sample"]
def fl(v):
    try: return float(v)
    except: return float("nan")
t=np.array([float(x["elapsed_s"])-t0 for x in smp]); xc=np.array([fl(x["cart_m"]) for x in smp])
th1=np.array([fl(x["measured_angle_1_rad"]) for x in smp]); th2=np.array([fl(x["measured_angle_2_rad"]) for x in smp])
g=np.arange(-2.0, W, 0.005); xg=np.interp(g,t,xc); vg=np.gradient(xg,g)
sel=(t>=0)&(t<=W)
def sim(s,d):
    z=np.array([math.pi,0,math.pi,0,0,0.]); out=[]; vp=0
    for tt in g:
        v=s*np.interp(tt-d,g,vg,left=0); z=m.kick(z,v-vp,r); vp=v; out.append(z.copy()); z=m.coast(z,0.005,r,n=1)
    out=np.array(out); return np.interp(t[sel],g,out[:,0]), np.interp(t[sel],g,out[:,2])
def err(s,d,upto=None):
    a1,a2=sim(s,d); e1=np.array([m.wrap(x) for x in th1[sel]-a1]); e2=np.array([m.wrap(x) for x in th2[sel]-a2])
    ok=~np.isnan(e1)&~np.isnan(e2)
    if upto is not None: ok&=t[sel]<=upto
    return math.degrees(math.sqrt(np.mean(e1[ok]**2)/1)), math.degrees(math.sqrt(np.mean(e2[ok]**2)))
res=[]
for d in np.arange(0,1.21,0.04):
    e=err(1.0,d, upto=float(sys.argv[4]) if len(sys.argv)>4 else None); res.append((d,e))
for d,e in res: print(f"delay {d:4.2f} s  rms arm1 {e[0]:5.1f}  arm2 {e[1]:5.1f}")
