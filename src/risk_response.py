"""Exact finite-gap sensitivity decomposition across competing decisive causes."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from joint_tilt import midpoint
CAUSES=("checkmate","normal_decisive_nonmate","clock")
def decompose(n,g):
    # n[time early/late, gap negative/positive, cause, winner B/W]
    N=n.sum(axis=3);w=N/N.sum(axis=2,keepdims=True);q=n[:,:,:,1]/N
    s=(q[:,1]-q[:,0])/(2*g)
    dw=(w[:,1]-w[:,0])/(2*g)
    wbar=w.mean(axis=1);qbar=q.mean(axis=1)
    level=np.sum(wbar*s+qbar*dw,axis=1)
    direct=(np.sum(w[:,1]*q[:,1],axis=1)-np.sum(w[:,0]*q[:,0],axis=1))/(2*g)
    assert np.allclose(level,direct)
    within=float(np.dot(wbar.mean(axis=0),s[1]-s[0]))
    duration_mix=float(np.dot(wbar[1]-wbar[0],s.mean(axis=0)))
    gap_mix=float(np.dot(qbar[1],dw[1])-np.dot(qbar[0],dw[0]))
    total=float(direct[1]-direct[0])
    assert np.isclose(total,within+duration_mix+gap_mix)
    ans=dict(total=total,within=within,duration_mix=duration_mix,gap_mix=gap_mix)
    for i,c in enumerate(CAUSES):ans[c+"_change"]=float(s[1,i]-s[0,i])
    return ans
def main():
    h=pd.read_csv(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
    d=h[h.cause.isin(CAUSES)&h.result.isin(("1-0","0-1"))&(h.gap>=-400)&(h.gap<400)].copy()
    d["moves"]=(d.plies+1)//2;d["band"]=d.rating//200*200
    d=d[((d.moves>=16)&(d.moves<=20))|((d.moves>=46)&(d.moves<=50))].copy()
    d["window"]=(d.moves>=46).astype(int)
    rows=[];cov=[]
    for (control,band),a in d.groupby(["control","band"]):
        gaps=np.array(sorted(a.gap.unique()));g=midpoint(gaps)
        n=np.zeros((2,len(g),3,2))
        np.add.at(n,(a.window.to_numpy(),np.searchsorted(gaps,a.gap),np.array([CAUSES.index(c) for c in a.cause]),(a.result=="1-0").to_numpy(dtype=int)),a["count"].to_numpy())
        paired=0;kept=0
        for i,v in enumerate(g):
            if v<=0:continue
            neg=np.where(np.isclose(g,-v))[0]
            if len(neg)!=1:continue
            x=n[:,[neg[0],i],:,:];weight=int(x.sum());paired+=weight
            # Require >=25 wins per side in every cause, time and gap sign.
            if x.min()<25:continue
            kept+=weight
            rows.append(dict(control=control,band=int(band),gap_abs=float(v),weight=weight,**decompose(x,v)))
        cov.append(dict(control=control,band=int(band),all_games=int(n.sum()),paired=paired,kept=kept))
    r=pd.DataFrame(rows);coverage=pd.DataFrame(cov)
    if r.empty:raise ValueError("No supported cells")
    r.to_csv(out/"risk_response_cells.csv",index=False)
    res=[]
    for (control,band),a in r.groupby(["control","band"]):
        row=dict(control=control,band=int(band),weight=int(a.weight.sum()))
        for k in ["total","within","duration_mix","gap_mix",*[c+"_change" for c in CAUSES]]:
            row[k]=float(np.average(a[k],weights=a.weight))
        assert np.isclose(row["total"],row["within"]+row["duration_mix"]+row["gap_mix"])
        res.append(row)
    s=pd.DataFrame(res).merge(coverage,on=["control","band"]);s["coverage"]=s.kept/s.all_games
    s.to_csv(out/"risk_response_summary.csv",index=False);coverage.to_csv(out/"risk_response_coverage.csv",index=False)
    print(s.to_string(index=False))
if __name__=="__main__":main()
