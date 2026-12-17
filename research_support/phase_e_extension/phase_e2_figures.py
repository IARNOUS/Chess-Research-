"""Working scientific figures from Phase E2 output tables."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
plt.rcParams.update({"svg.fonttype":"none","font.size":10,"axes.spines.top":False,"axes.spines.right":False})
p=Path(sys.argv[1])
s=pd.read_csv(p/"duration_shape_summary.csv")
a=s[(s.level=="month_test_model")&(s.test=="shape_oracle")]
models=["same_cell_oracle","within_control_oracle","across_control_same_cause_oracle","across_control_all_causes_oracle"]
labels=["Same cell","Across rating bands","Across controls","Across controls / mixed causes"]
fig,ax=plt.subplots(figsize=(8,4),layout="constrained")
for i,m in enumerate(["oct","sep"]):
    z=a[a.month==m].set_index("model").loc[models]
    ax.barh(np.arange(4)+(i-.5)*.32,z.weighted_nw1,height=.30,label={"oct":"October","sep":"September"}[m],color=["#266b92","#c47845"][i])
ax.set(yticks=np.arange(4),yticklabels=labels,xlabel="Wasserstein distance / target standard deviation",title="Duration-shape similarity across competitive conditions")
ax.invert_yaxis();ax.legend();fig.savefig(p/"duration_shape_hierarchy.svg");plt.close(fig)
b=pd.read_csv(p/"risk_common_summary.csv")
a=b[(b.level=="month_control_band")&(b.weighting=="nov_weight")&(b.control=="180+0")]
fig,ax=plt.subplots(1,2,figsize=(10,4),sharey=True,layout="constrained")
for i,band in enumerate([1000,2200]):
    z=a[a.band==band].set_index("month").loc[["nov","oct","sep"]]
    for j,(col,label,clr) in enumerate([("within","Within category","#266b92"),("duration_mix","Duration composition","#c47845"),("gap_mix","Gap composition","#6b9b6e")]):
        ax[i].bar(np.arange(3)+(j-1)*.22,z[col],width=.21,color=clr,label=label)
    ax[i].plot(np.arange(3),z.total,"ko",label="Total")
    ax[i].axhline(0,color="black",lw=.6);ax[i].set(xticks=np.arange(3),xticklabels=["Nov","Oct","Sep"],title=f"{band}–{band+200} mean rating")
ax[0].set_ylabel("Change in finite-gap probability sensitivity")
ax[1].legend(fontsize=8,loc="lower left")
fig.suptitle("3+0 crossover, 16–20 versus 46–50 full moves; matched cells / fixed November weights")
fig.savefig(p/"risk_crossover_components.svg");plt.close(fig)
a=b[(b.level=="month_control_band")&(b.weighting=="nov_weight")]
controls=["60+0","180+0","180+2","300+0","600+0","600+5"]
bands=sorted(a.band.unique())
lim=max(abs(a.total))
fig,axs=plt.subplots(1,3,figsize=(13,4.5),sharey=True,layout="constrained")
for m,ax in zip(["nov","oct","sep"],axs):
    z=a[a.month==m].pivot(index="control",columns="band",values="total").reindex(index=controls,columns=bands)
    im=ax.imshow(z,aspect="auto",cmap="RdBu_r",vmin=-lim,vmax=lim)
    ax.set(xticks=np.arange(len(bands)),xticklabels=[int(x+100) for x in bands],title=m.capitalize(),yticks=np.arange(len(controls)),yticklabels=controls)
    ax.tick_params(axis="x",rotation=60)
fig.colorbar(im,ax=axs,label="Change in sensitivity")
fig.supxlabel("Mean rating band center");fig.supylabel("Control (seconds + increment)")
fig.suptitle("Statistical crossover map (blank = insufficient common support)")
fig.savefig(p/"risk_regime_map.svg");plt.close(fig)
