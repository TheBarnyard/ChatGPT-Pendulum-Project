import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ANA="/tmp/claude-0/rig/ana"
W=[("hot_20261202_181835",173.9,175.6),("hot_20261202_181835",373.2,375.2),("hot_20261202_181835",398.0,400.8),
   ("hot_20261203_152547",358.0,360.0),("accel_20261203_152430",5.6,7.6),("hot_20261203_151458",215.8,217.6)]
fig,ax=plt.subplots(3,len(W),figsize=(4.2*len(W),9),sharex='col')
for c,(run,t0,t1) in enumerate(W):
    A=np.load(f"{ANA}/dragscan_{run}.npz"); S=np.load(f"{ANA}/smoothfit_{run}.npz")
    t=A["t"]; m=(t>=t0)&(t<=t1); i0=np.where(m)[0][0]
    a=A["a_cmd"]; da=A["da"]; v=A["v_cmd"]; sd=S["da_sd"]
    aa=a+da
    va=v[i0]+np.cumsum(aa[m])*0.01; vc=v[i0]+np.cumsum(a[m])*0.01
    xc=np.cumsum(vc)*0.01; xa=np.cumsum(va)*0.01
    ax[0,c].plot(t[m],a[m],'k',lw=1,label='commanded'); ax[0,c].plot(t[m],aa[m],'r',lw=1,label='actual (arms)')
    ax[0,c].fill_between(t[m],aa[m]-2*sd[m],aa[m]+2*sd[m],color='r',alpha=.2)
    ax[0,c].set_title(f"{run[:19]}\n{t0}-{t1}s"); ax[0,c].set_ylabel('cart accel m/s^2' if c==0 else '')
    ax[1,c].plot(t[m],vc,'k',lw=1); ax[1,c].plot(t[m],va,'r',lw=1); ax[1,c].set_ylabel('speed m/s' if c==0 else '')
    ax[2,c].plot(t[m],xc,'k',lw=1); ax[2,c].plot(t[m],xa,'r',lw=1); ax[2,c].set_ylabel('position change m' if c==0 else '')
    ax2=ax[2,c].twinx(); ax2.plot(t[m],A["spin"][m],'b',lw=.6,alpha=.5); ax2.set_ylim(0,1500)
    for r in range(3): ax[r,c].grid(alpha=.3)
ax[0,0].legend(fontsize=8)
plt.tight_layout(); plt.savefig(f"{ANA}/drag_events.png",dpi=70)
