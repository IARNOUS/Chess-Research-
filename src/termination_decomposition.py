"""Descriptive symmetric composition decomposition on matched signed-gap strata.
Uses extended_hist.csv. Not a causal mediation analysis.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

CAUSES=("checkmate","normal_decisive_nonmate")
def decompose(n,u):
    """n and u: 2 x C count and duration sum, row order U,F."""
    n=np.asarray(n,dtype=float);u=np.asarray(u,dtype=float)
    if n.shape!=u.shape or n.ndim!=2 or n.shape[0]!=2 or np.any(n<=0):raise ValueError("Both outcomes need support in every cause")
    p=n/n.sum(axis=1,keepdims=True)
    mu=u/n
    direct=(p*mu).sum(axis=1)
    within=np.dot(p.mean(axis=0),mu[0]-mu[1])
    composition=np.dot(p[0]-p[1],mu.mean(axis=0))
    total=direct[0]-direct[1]
    assert np.isclose(total,within+composition,atol=1e-9)
    return dict(total=float(total),within=float(within),composition=float(composition))

def analyze(h,min_count=50):
    d=h[h.cause.isin(CAUSES)&h.result.isin(["1-0","0-1"])&(h.equal==0)].copy()
    # Only gap bins entirely outside +/-50 are eligible, avoiding ambiguities near equal strength.
    d=d[(d.gap>=50)|(d.gap<=-75)].copy()
    d["band"]=d.rating//200*200
    # Raw-rating favorite, not inferred effective color edge.
    d["outcome"]=np.where(((d.gap>0)&(d.result=="1-0"))|((d.gap<0)&(d.result=="0-1")),"F","U")
    d["duration_sum"]=d["count"]*((d.plies+1)//2)
    cells=d.groupby(["control","band","gap","outcome","cause"],as_index=False)[["count","duration_sum"]].sum()
    allrows=[];coverage=[]
    for (control,band,gap),g in cells.groupby(["control","band","gap"]):
        n=g.pivot(index="outcome",columns="cause",values="count").reindex(index=["U","F"],columns=CAUSES).fillna(0).to_numpy()
        u=g.pivot(index="outcome",columns="cause",values="duration_sum").reindex(index=["U","F"],columns=CAUSES).fillna(0).to_numpy()
        weight=int(n.sum());ok=bool(np.min(n)>=min_count)
        coverage.append(dict(control=control,band=int(band),gap=int(gap),weight=weight,eligible=ok))
        if not ok:continue
        row=dict(control=control,band=int(band),gap=int(gap),weight=weight,**decompose(n,u))
        for j,cause in enumerate(CAUSES):
            row[cause+"_difference"]=u[0,j]/n[0,j]-u[1,j]/n[1,j]
        allrows.append(row)
    detail=pd.DataFrame(allrows)
    cov=pd.DataFrame(coverage)
    out=[]
    if not cov.empty:
        for (control,band),g in cov.groupby(["control","band"]):
            total=int(g.weight.sum());kept=int(g.loc[g.eligible,"weight"].sum())
            row=dict(control=control,band=int(band),all_games=total,matched_games=kept,coverage=kept/total)
            if kept:
                x=detail[(detail.control==control)&(detail.band==band)]
                for k in ["total","within","composition",*[c+"_difference" for c in CAUSES]]:
                    row[k]=np.average(x[k],weights=x.weight)
                assert np.isclose(row["total"],row["within"]+row["composition"])
            out.append(row)
    return detail,pd.DataFrame(out),cov

def main():
    p=argparse.ArgumentParser();p.add_argument("input");p.add_argument("output");p.add_argument("--min-count",type=int,default=50)
    a=p.parse_args();out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
    h=pd.read_csv(a.input);detail,summary,coverage=analyze(h,a.min_count)
    detail.to_csv(out/"termination_cells.csv",index=False)
    summary.to_csv(out/"termination_summary.csv",index=False)
    coverage.to_csv(out/"termination_coverage.csv",index=False)
    print(summary.to_string(index=False))
if __name__=="__main__":main()
