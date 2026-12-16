"""Archive-block sensitivity, not independent-player or time-series inference."""
import sys,json
from pathlib import Path
import numpy as np
import pandas as pd
from joint_tilt import midpoint
from outcome_coupling import fit

BANDS=(800,1000,2200,2400)
CAUSES=("board","checkmate","normal_decisive_nonmate","all_decisive")
def count(path):
    h=pd.read_csv(path,compression="gzip")
    d=h[(h.control=="180+0")&h.cause.isin(["checkmate","normal_decisive_nonmate","clock"])&h.result.isin(["1-0","0-1"])&(h.gap>=-200)&(h.gap<200)].copy()
    d["band"]=d.rating//200*200
    d=d[d.band.isin(BANDS)].copy()
    d["moves"]=(d.plies+1)//2
    d=d[((d.moves>=16)&(d.moves<=20))|((d.moves>=46)&(d.moves<=50))].copy()
    d["late"]=(d.moves>=46).astype(int)
    return d.groupby(["band","gap","cause","result","late"])["count"].sum().reset_index()
def slopes(d):
    rows=[]
    for band in BANDS:
        for cause in CAUSES:
            a=d[d.band==band]
            if cause=="board":a=a[a.cause!="clock"]
            elif cause!="all_decisive":a=a[a.cause==cause]
            a=a.groupby(["gap","late","result"])["count"].sum().unstack(fill_value=0)
            # use fixed 16 near-zero signed gap bins, include zero counts via 0.5
            idx=pd.MultiIndex.from_product([range(-200,200,25),(0,1)],names=["gap","late"])
            a=a.reindex(index=idx,columns=["0-1","1-0"],fill_value=0).fillna(0)
            X=np.column_stack((np.ones(16),midpoint(np.arange(-200,200,25))))
            n=a.to_numpy().reshape(16,2,2)
            if n.sum()<200:continue
            vals=[fit(X,n[:,i,1]+.5,n[:,i,:].sum(axis=1)+1)[0][1] for i in (0,1)]
            rows.append(dict(band=band,cause=cause,contrast=float(vals[1]-vals[0]),n=int(n.sum())))
    return rows
def main():
    root=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
    manifest=json.loads((root/"complete.json").read_text())
    assert manifest["total"]==95146393 and manifest["parts"]==48
    parts=sorted(root.glob("part-*/extended_hist.csv.gz"));assert len(parts)==48
    tab=[];all_counts=[]
    for p in parts:
        d=count(p);all_counts.append(d)
        tab.extend(dict(block=p.parent.name,**v) for v in slopes(d))
    a=pd.DataFrame(tab);a.to_csv(out/"block_contrasts.csv",index=False)
    big=pd.DataFrame([dict(block=f"group-{i//4:02}",**v) for i in range(0,len(all_counts),4) for v in slopes(pd.concat(all_counts[i:i+4],ignore_index=True))]);big.to_csv(out/"group_contrasts.csv",index=False)
    pool=slopes(pd.concat(all_counts,ignore_index=True))
    summary=[]
    for v in pool:
        for size,tab in [(1,a),(4,big)]:
            q=tab[(tab.band==v["band"])&(tab.cause==v["cause"])]
            x=q.contrast.to_numpy()
            summary.append(dict(**v,blocks_per_group=size,blocks=len(x),same_sign=int((np.sign(x)==np.sign(v["contrast"])).sum()),block_median=float(np.median(x)) if len(x) else np.nan,q10=float(np.quantile(x,.1)) if len(x) else np.nan,q90=float(np.quantile(x,.9)) if len(x) else np.nan))
    s=pd.DataFrame(summary);s.to_csv(out/"block_summary.csv",index=False);print(s.to_string(index=False))
if __name__=="__main__":main()
