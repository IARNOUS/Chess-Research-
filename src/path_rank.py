"""Probability-space rank diagnostic for gap-independent latent pathways.
Weighted least-squares matrix completion; held-out duration/gap cells in November.
Not a likelihood-ratio significance test, not an independent-month test.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

def estimate(w,n,mask,rank,seed=1):
    y=np.divide(w,n,out=np.zeros_like(n,dtype=float),where=n>0)
    weights=n*mask
    scale=weights.sum()
    wt=weights/scale
    a=(w*mask).sum(axis=0)/weights.sum(axis=0)
    if rank==0:return np.broadcast_to(a,n.shape).copy(),0.
    rng=np.random.default_rng(seed)
    best=None
    # ALS with weighted ridge solely for numerical stability.
    for start in range(4):
        if start==0:
            centered=(y-a)*mask
            u,s,v=np.linalg.svd(centered,full_matrices=False)
            U=u[:,:rank]*np.sqrt(s[:rank]);V=v[:rank].T*np.sqrt(s[:rank])
        else:U=rng.normal(0,.05,(n.shape[0],rank));V=rng.normal(0,.05,(n.shape[1],rank))
        old=np.inf;ridge=1e-9
        for _ in range(200):
            X=np.column_stack((np.ones(len(U)),U))
            for j in range(n.shape[1]):
                v=wt[:,j]
                coef=np.linalg.solve(X.T@(v[:,None]*X)+np.diag([ridge*.01]+[ridge]*rank),X.T@(v*y[:,j]))
                a[j]=coef[0];V[j]=coef[1:]
            for i in range(n.shape[0]):
                v=wt[i]
                U[i]=np.linalg.solve(V.T@(v[:,None]*V)+ridge*np.eye(rank),V.T@(v*(y[i]-a)))
            m=U.mean(axis=0);a+=V@m;U-=m
            q=a+U@V.T
            obj=np.sum(wt*(y-q)**2)+ridge*(np.sum(U**2)+np.sum(V**2))
            if abs(old-obj)<1e-12:break
            old=obj
        raw=a+U@V.T
        if best is None or obj<best[0]:best=(obj,raw.copy())
    q=best[1]
    return q,best[0]
def metric(q,w,n,mask):
    clip=(q<1e-6)|(q>1-1e-6)
    p=np.clip(q,1e-6,1-1e-6)
    return dict(n_test=int((n*mask).sum()),nll=float(-np.sum(mask*(w*np.log(p)+(n-w)*np.log1p(-p)))),
        excess_brier=float(np.sum(mask*n*(np.divide(w,n,out=np.zeros_like(n,dtype=float),where=n>0)-p)**2)),
        clipped_games=int(np.sum(n*mask*clip)))
def masks(n,seed):
    rng=np.random.default_rng(seed)
    for _ in range(200):
        f=rng.integers(0,5,n.shape)
        if all(np.all((f!=k).sum(axis=0)>=3) and np.all((f!=k).sum(axis=1)>=3) and np.any(f==k) for k in range(5)):return f
    raise ValueError("Cannot make supported folds")
def table(a):
    # Full-move groups 11–15,...,56–60, common duration support.
    a=a[(a.moves>=11)&(a.moves<=60)].copy()
    a["tbin"]=(a.moves-11)//5
    g=a.groupby(["tbin","gap","result"])["count"].sum().unstack(fill_value=0).reset_index()
    g["w"]=g.get("1-0",0);g["n"]=g.w+g.get("0-1",0)
    n=g.pivot(index="tbin",columns="gap",values="n").reindex(index=range(10)).fillna(0)
    w=g.pivot(index="tbin",columns="gap",values="w").reindex(index=range(10),columns=n.columns).fillna(0)
    good=n.columns[(n>=100).all(axis=0)]
    # Require gaps paired about zero; exact bin midpoint pairing in [-400,400).
    good=[x for x in good if (-x-(25 if -200<=x<200 else 50)) in good]
    return w[good].to_numpy(dtype=float),n[good].to_numpy(dtype=float),good
def main():
    h=pd.read_csv(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
    d=h[h.cause.isin(["checkmate","normal_decisive_nonmate"])&h.result.isin(["1-0","0-1"])&(h.gap>=-400)&(h.gap<400)].copy()
    d["band"]=d.rating//200*200;d["moves"]=(d.plies+1)//2
    rows=[];spectra=[]
    for (control,band),a in d.groupby(["control","band"]):
        w,n,gaps=table(a)
        if len(gaps)<8:continue
        q=w/n;q-=q.mean(axis=0)
        sv=np.linalg.svd(q,compute_uv=False)
        spectra.append(dict(control=control,band=int(band),gaps=len(gaps),n=int(n.sum()),s1=float(sv[0]),s2=float(sv[1]),ratio=float(sv[1]/sv[0]) if sv[0]>0 else np.nan))
        f=masks(n,20261216+int(band))
        for k in range(5):
            train=f!=k
            for rank in (0,1,2):
                p,_=estimate(w,n,train,rank,20261216+k)
                rows.append(dict(control=control,band=int(band),fold=k,rank=rank,**metric(p,w,n,~train)))
    r=pd.DataFrame(rows);s=pd.DataFrame(spectra)
    if r.empty:raise ValueError("No supported matrices")
    r.to_csv(out/"rank_cv.csv",index=False);s.to_csv(out/"rank_spectra.csv",index=False)
    v=r.groupby(["control","rank"])[["n_test","nll","excess_brier","clipped_games"]].sum().reset_index()
    v["nll_per_game"]=v.nll/v.n_test;v["brier_error"]=v.excess_brier/v.n_test
    v.to_csv(out/"rank_summary.csv",index=False)
    print(v[["control","rank","n_test","nll_per_game","brier_error","clipped_games"]].to_string(index=False))
if __name__=="__main__":main()
