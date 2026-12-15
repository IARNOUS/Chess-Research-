"""Initial empirical replication from aggregate sufficient statistics.
Bootstrap and nonlinear fits are follow-up tasks, not silently omitted claims.
"""
import sys, json, math
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
p=Path(sys.argv[1]); h=pd.read_csv(p/"hist.csv")
def stats(g):
    v=g.groupby("plies",sort=True)["count"].sum()
    x=v.index.to_numpy(dtype=float); n=v.to_numpy(dtype=float); N=n.sum()
    mu=np.dot(x,n)/N; m=[np.dot((x-mu)**j,n)/N for j in (2,3,4)]
    # Unbiased sample probability-weighted moments via sum over tied ranks.
    end=np.cumsum(n); start=end-n
    def choose(z,k):
        ans=np.ones_like(z)
        for j in range(k): ans*=np.maximum(z-j,0)/(j+1)
        return ans
    B=[np.dot(x,choose(end,r+1)-choose(start,r+1))/(N*math.comb(int(N)-1,r)) if N>r else np.nan for r in range(4)]
    l2=2*B[1]-B[0]; l3=6*B[2]-6*B[1]+B[0]; l4=20*B[3]-30*B[2]+12*B[1]-B[0]
    sd=math.sqrt(m[0])
    return dict(n=int(N),mean=mu,sd=sd,cv=sd/mu if mu else np.nan,
                skew=m[1]/sd**3 if sd else np.nan,kurtosis=m[2]/sd**4-3 if sd else np.nan,
                l_skew=l3/l2 if l2 else np.nan,l_kurtosis=l4/l2 if l2 else np.nan,
                mean_gap=g.gap_sum.sum()/N)
d=h[(h.termination=="board")&h.result.isin(["1-0","0-1"])].copy()
def grouped(df,keys):
    return pd.DataFrame([dict(zip(keys,k if isinstance(k,tuple) else (k,)),**stats(g)) for k,g in df.groupby(keys)])
if d.empty: raise ValueError("No decisive board games")
bins=grouped(d,["rating","gap"]); bins.to_csv(p/"bins.csv",index=False)
eq=grouped(d[d.equal==1],["rating"]); eq.to_csv(p/"equal.csv",index=False)
good=bins[bins.n>=2400]
counts=pd.read_csv(p/"counts.csv").set_index("stage")["count"].to_dict()
counts["populated_bins"]=int(good.n.sum())
targets=dict(zip(["all","no_bots","no_tournaments","normal_or_time","180+0","board","decisive","gap_lt_400","populated_bins"],[95146393,94617991,86912017,86525996,15277614,11196293,10684588,10661862,10357554]))
pd.DataFrame([dict(stage=k,reported=v,measured=counts.get(k),difference=counts.get(k,0)-v) for k,v in targets.items()]).to_csv(p/"replication_counts.csv",index=False)
metrics=["skew","kurtosis","l_skew","l_kurtosis","cv"]
valid=eq[eq.n>=2400]
summary={k:float(np.average(valid[k],weights=valid.n)) for k in metrics} if len(valid) else {}
(p/"summary.json").write_text(json.dumps({"counts":{k:int(v) for k,v in counts.items()},"weighted_equal_bins":summary},indent=2))
for field in ["mean","cv","skew","kurtosis"]:
    fig,ax=plt.subplots();ax.scatter(valid.rating+25,valid[field],s=10);ax.set(xlabel="Mean rating",ylabel=field,title="Near-equal-strength decisive on-board games");fig.savefig(p/f"equal_{field}.png",dpi=150);plt.close(fig)
# Preserve outcome distributions and full-move conditional durations by rating band.
d["band"]=(d.rating//200)*200
d["moves"]=(d.plies+1)//2
# Aggregate signed gaps, color and outcome separately before estimating effects.
rows=[]
for (b,g),z in d.groupby(["band","gap"]):
    w=z[z.result=="1-0"]; black=z[z.result=="0-1"]
    nw=w["count"].sum(); nb=black["count"].sum()
    if min(nw,nb)==0:continue
    rows.append(dict(band=b,gap=g,n_white=int(nw),n_black=int(nb),mean_gap=z.gap_sum.sum()/(nw+nb),
        white_win_share=nw/(nw+nb),white_moves=np.average(w.moves,weights=w["count"]),black_moves=np.average(black.moves,weights=black["count"])))
pd.DataFrame(rows).to_csv(p/"outcomes.csv",index=False)
print("Analysis complete",summary)
