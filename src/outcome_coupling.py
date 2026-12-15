"""Joint duration/outcome diagnostic from existing aggregated histograms."""
import sys,json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit
from scipy.optimize import minimize
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def design(g,z,model):
    cols=[np.ones_like(g),g]
    if model>=1:cols.append(z)
    if model>=2:cols.append(g*z)
    return np.column_stack(cols)

def fit(X,w,n):
    # Normalize by N for numerical stability; analytic gradient.
    N=n.sum()
    def fun(b):
        v=X@b
        return np.sum(n*np.logaddexp(0,v)-w*v)/N, X.T@(n*expit(v)-w)/N
    res=minimize(fun,np.zeros(X.shape[1]),jac=True,method="BFGS",options={"gtol":1e-10,"maxiter":500})
    if not res.success and np.linalg.norm(res.jac,np.inf)>1e-7:
        raise RuntimeError(res.message)
    p=expit(X@res.x)
    H=X.T@((n*p*(1-p))[:,None]*X)
    se=np.sqrt(np.diag(np.linalg.pinv(H)))
    return res.x,se

def score(X,b,w,n):
    v=X@b
    return float(np.sum(n*np.logaddexp(0,v)-w*v))

def standardize(t,n):
    mu=np.average(t,weights=n);sd=np.sqrt(np.average((t-mu)**2,weights=n))
    if sd<=0:raise ValueError("Zero duration spread")
    return mu,sd

def main():
    src=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
    h=pd.read_csv(src/"hist.csv")
    d=h[(h.termination=="board")&h.result.isin(["1-0","0-1"])].copy()
    d["band"]=d.rating//200*200
    d["moves"]=(d.plies+1)//2
    q=d.groupby(["band","gap","moves","result"])["count"].sum().unstack(fill_value=0).reset_index()
    q["w"]=q.get("1-0",0);q["n"]=q.w+q.get("0-1",0)
    rows=[];folds=[]
    for band,a in q.groupby("band"):
        counts=a.groupby("gap").n.sum()
        gaps=sorted(counts[counts>=2400].index)
        if len(gaps)<8:continue
        a=a[a.gap.isin(gaps)].copy()
        gap=a.gap.to_numpy()
        g=(gap+np.where((gap>=-200)&(gap<200),12.5,25))/100
        t=a.moves.to_numpy(dtype=float);w=a.w.to_numpy(dtype=float);n=a.n.to_numpy(dtype=float)
        mu,sd=standardize(t,n);z=(t-mu)/sd
        b,se=fit(design(g,z,2),w,n)
        row=dict(band=int(band),n=int(n.sum()),gaps=len(gaps),mean_moves=mu,sd_moves=sd)
        for j,k in enumerate(["alpha","beta","gamma","eta"]):
            row[k]=b[j];row["se_"+k]=se[j]
        rows.append(row)
        idx=np.searchsorted(gaps,gap)
        for fold in [0,1]:
            train=idx%2!=fold;test=~train
            m,s=standardize(t[train],n[train]);zz=(t-m)/s
            r=dict(band=int(band),fold=fold,n_test=int(n[test].sum()))
            for model in range(3):
                X=design(g,zz,model);coef,_=fit(X[train],w[train],n[train])
                r["nll_"+str(model)]=score(X[test],coef,w[test],n[test])
            folds.append(r)
    if not rows:raise ValueError("No qualifying bands")
    tab=pd.DataFrame(rows);cv=pd.DataFrame(folds)
    tab.to_csv(out/"coupling_coefficients.csv",index=False)
    cv.to_csv(out/"coupling_cross_validation.csv",index=False)
    n=cv.n_test.sum()
    summary=dict(n_test_total=int(n),nll_per_game={str(i):float(cv["nll_"+str(i)].sum()/n) for i in range(3)},
                 note="Held-out alternating gap bins within one month; nominal Hessian errors assume independent games.")
    (out/"coupling_summary.json").write_text(json.dumps(summary,indent=2))
    print(tab.to_string(index=False));print(json.dumps(summary,indent=2))
    fig,ax=plt.subplots();ax.axhline(0,color="gray")
    ax.errorbar(tab.band+100,tab.eta,yerr=1.96*tab.se_eta,fmt="o-")
    ax.set(xlabel="Mean rating",ylabel="Gap-by-duration logit coefficient",title="Outcome-duration coupling (nominal 95% intervals)")
    fig.savefig(out/"coupling.png",dpi=160);plt.close(fig)

if __name__=="__main__":main()
