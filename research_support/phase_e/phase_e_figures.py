"""Generate publication-working figures from phase_e_scaling.py outputs."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"svg.fonttype":"none","font.size":10,"axes.spines.top":False,"axes.spines.right":False})
inp, out = map(Path,sys.argv[1:])
d=pd.read_csv(inp/"oct_duration.csv").query("cohort=='near_equal'")
fig,ax=plt.subplots(1,2,figsize=(10,4),layout="constrained")
colors=plt.cm.viridis(np.linspace(.05,.95,11))
for col,(b,z) in zip(colors,[(b,z) for b,z in d.groupby("band_lower") if z["count"].sum()>=2400]):
    x=z.plies.to_numpy();w=z["count"].to_numpy(float);w/=w.sum()
    mu=x@w;sd=np.sqrt((x-mu)**2@w)
    for a,u in [(ax[0],x),(ax[1],(x-mu)/sd)]:
        a.step(u,np.cumsum(w),where="post",color=col,lw=1.1,label=f"{b}–{b+200}")
ax[0].set(xlim=(0,170),xlabel="Duration (plies)",ylabel="Empirical cumulative probability",title="A. Original duration")
ax[1].set(xlim=(-3,5),xlabel="Standardized duration",title="B. Target-moment normalization")
ax[1].legend(loc="lower right",fontsize=6,ncol=2,title="Rating band")
fig.suptitle("October 2026: near-equal-strength decisive board endings, 3+0")
fig.savefig(out/"duration_collapse.svg");plt.close(fig)

s=pd.read_csv(out/"response_cv_summary.csv")
order=["zero_change","one_mode","common_scaled","two_unscaled","two_clock_fixed","two_scaled"]
labels=["Zero change","Single mode","Shared shape, scaled","Two modes, unscaled","Two modes, fixed clock scale","Two modes, fitted scale"]
fig,ax=plt.subplots(figsize=(8,4),layout="constrained")
for i,f in enumerate(["control","rating"]):
    a=s[s.family==f].set_index("model").loc[order]
    ax.barh(np.arange(len(order))+(i-.5)*.32,a.weighted_mae,height=.30,label="Withheld "+f,color=["#2a6c92","#ce8453"][i])
ax.set(yticks=np.arange(len(order)),yticklabels=labels,xlabel="Information-weighted MAE of slope changes",title="Blocked internal cross-validation")
ax.invert_yaxis();ax.legend()
fig.savefig(out/"response_scaling_cv.svg");plt.close(fig)
