"""November-only competing termination model with shared skill relaxation.
Empirical time/cause hazard baseline, parametric winner mark.
Discovery; no causal interpretation, no new archive."""
import sys,json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit
from scipy.optimize import minimize
from joint_tilt import midpoint

CONTROLS=("60+0","180+0","180+2","300+0","600+0","600+5")
CAUSES=("checkmate","normal_decisive_nonmate","board_draw","clock_win","clock_draw")
J=25
T=np.r_[np.arange(3,119,5),123]
TAUS=(10.,20.,40.,80.)
def hazard_pmf(counts):
    # A conditional distribution for normal/time exits within the selected cohort.
    # Dirichlet smoothing per time-cause cell. Final category is absorbing overflow.
    x=counts+.5
    at=np.cumsum(x.sum(axis=1)[::-1])[::-1]
    h=x/at[:,None]
    surv=np.r_[1.,np.cumprod(1-h.sum(axis=1)[:-1])]
    p=surv[:,None]*h
    assert np.isclose(p.sum(),1)
    return p
def prep(h):
    d=h[h.cause.isin(CAUSES[:3]+("clock",))&h.result.isin(("1-0","0-1","1/2-1/2"))&(h.gap>=-400)&(h.gap<400)].copy()
    d["band"]=d.rating//200*200
    d["moves"]=(d.plies+1)//2
    zero=int(d.loc[d.moves<1,"count"].sum())
    d=d[d.moves>=1].copy()
    d["j"]=np.minimum((d.moves-1)//5,J-1)
    d["c"]=d.cause.replace({"clock":"clock_win"})
    d.loc[(d.cause=="clock")&(d.result=="1/2-1/2"),"c"]="clock_draw"
    d["y"]=(d.result=="1-0").astype(int)
    rows=[]
    for (control,band),a in d.groupby(["control","band"]):
        gaps=np.array(sorted(a.gap.unique()))
        g=midpoint(gaps)
        n=np.zeros((len(g),J,5,2))
        np.add.at(n,(np.searchsorted(gaps,a.gap),a.j.to_numpy(),np.array([CAUSES.index(c) for c in a.c]),a.y.to_numpy()),a["count"].to_numpy())
        N=n.sum(axis=(1,2,3));ok=N>=2400
        mag={round(abs(v),8) for v in g[ok] if np.any(ok&np.isclose(g,-v))}
        if len(mag)<4:continue
        keep=np.array([round(abs(v),8) in mag for v in g])
        g,n=g[keep],n[keep]
        folds=np.searchsorted(sorted(mag),np.round(abs(g),8))%2
        for i in range(len(g)):
            rows.append(dict(control=control,band=int(band),g=float(g[i]),fold=int(folds[i]),n=n[i]))
    if not rows:raise ValueError("No eligible data")
    return rows,zero
def mark_data(rows):
    a=[]
    for r in rows:
        # Winner marks only defined for decisive causes.
        for c in (0,1,3):
            for j,t in enumerate(T):
                v=r["n"][j,c]
                if v.sum():a.append((CONTROLS.index(r["control"]),r["band"],r["g"],j,c,v[1],v.sum()))
    a=np.asarray(a,dtype=float)
    return a[:,:5],a[:,5],a[:,6]
def covars(x):
    ctrl=x[:,0].astype(int);r=(x[:,1]+100-1700)/500;g=x[:,2];t=T[x[:,3].astype(int)]
    c=x[:,4].astype(int)
    b=np.array([60,180,180,300,600,600])[ctrl]
    inc=np.array([0,0,2,0,0,5])[ctrl]
    L=np.log((b+40*inc)/180)
    I=40*inc/(b+40*inc)
    C=np.column_stack((c==1,c==3)).astype(float)
    K=np.column_stack([ctrl==k for k in range(1,6)]).astype(float)
    # baseline per cause, control and rating, flexible rating dependence
    base=np.column_stack((np.ones(len(r)),r,r*r,np.maximum(r,0),C,K,C*r[:,None]))
    return r,g,t,L,I,C,K,base
def features(x,mode,tau=20.):
    r,g,t,L,I,C,K,base=covars(x)
    z=(t-33)/30
    h=1-np.exp(-t/tau)
    # Color intercept can vary with time identically across alternatives.
    color=np.column_stack((base,z,z*C[:,0],z*C[:,1],z*r))
    # Initial skill sensitivity can vary with rating, cause and control.
    cols=[color,base*g[:,None]]
    if mode=="shared":
        # Shared relaxation amplitude; no cause-specific crossover.
        A=np.column_stack((np.ones(len(r)),r,L,I))
        cols.append(A*(g*h)[:,None])
    elif mode=="cause":
        # Cause-dependent shifts, including differential rating dependence.
        A=np.column_stack((np.ones(len(r)),r,L,I,C,C*r[:,None]))
        cols.append(A*(g*h)[:,None])
    elif mode=="two_modes":
        A=np.column_stack((np.ones(len(r)),r,L,I,C,C*r[:,None]))
        cols.extend([A*(g*h)[:,None],A*(g*(1-np.exp(-t/(tau*3))))[:,None]])
    elif mode=="flexible":
        A=np.column_stack((np.ones(len(r)),r,r*r,L,I,C,C*r[:,None],K))
        for f in (z,np.maximum(z,0),np.maximum(z-1,0)):
            cols.append(A*(g*f)[:,None])
    elif mode!="constant":raise ValueError(mode)
    return np.column_stack(cols)
def fit_model(x,w,n,mode,tau=20.):
    X=features(x,mode,tau);N=n.sum()
    # Scale columns; fixed ridge on standardized parameters.
    scale=np.sqrt((n[:,None]*X**2).sum(axis=0)/N);scale=np.maximum(scale,1e-4)
    X=X/scale
    ridge=1e-6
    def fn(b):
        v=X@b
        loss=(np.dot(w,np.logaddexp(0,-v))+np.dot(n-w,np.logaddexp(0,v)))/N
        grad=X.T@(n*expit(v)-w)/N
        return loss+ridge*np.dot(b,b)/2,grad+ridge*b
    fit=minimize(fn,np.zeros(X.shape[1]),jac=True,method="L-BFGS-B",options=dict(ftol=1e-12,gtol=1e-7,maxiter=1200,maxls=50))
    if not np.isfinite(fit.fun) or np.max(abs(fn(fit.x)[1]))>3e-5:raise RuntimeError(f"{mode}: {fit.message}")
    return fit.x/scale
def nll(p,w,n):
    p=np.clip(p,1e-12,1-1e-12)
    return float(-np.sum(w*np.log(p)+(n-w)*np.log1p(-p)))
def predict(x,b,mode,tau):
    return expit(features(x,mode,tau)@b)
def select(x,w,n,mode):
    # Choose tau by inner held-out entire rating bands, never on outer test.
    if mode not in ("shared","cause","two_modes"):
        return 20.,fit_model(x,w,n,mode,20.)
    unique=np.unique(x[:,1])
    valid=np.isin(x[:,1],unique[1::3])
    if not valid.any() or valid.all():raise ValueError("Inner split lacks support")
    values=[]
    for tau in TAUS:
        b=fit_model(x[~valid],w[~valid],n[~valid],mode,tau)
        values.append((nll(predict(x[valid],b,mode,tau),w[valid],n[valid]),tau))
    tau=min(values)[1]
    return tau,fit_model(x,w,n,mode,tau)
def mark_contrast(ctrl,band,c,b,mode,tau):
    # Exact derivative of fitted log odds: features are affine in gap.
    x=np.array([[ctrl,band,g,j,c] for j in (3,9) for g in (0.,1.)])
    v=features(x,mode,tau)@b
    return float((v[3]-v[2])-(v[1]-v[0]))
def joint_scores(train,test,b,mode,tau):
    base={}
    for row in train:
        key=(row["control"],row["band"])
        base[key]=base.get(key,0)+row["n"].sum(axis=2)
    base={k:hazard_pmf(v) for k,v in base.items()}
    results=[]
    for row in test:
        key=(row["control"],row["band"])
        if key not in base:continue
        p=base[key];n=row["n"]
        dur=float(-np.sum(n.sum(axis=(1,2))*np.log(p.sum(axis=1))))
        cause=float(-np.sum(n.sum(axis=2)*np.log(p/p.sum(axis=1)[:,None])))
        x=np.array([[CONTROLS.index(row["control"]),row["band"],row["g"],j,c] for j in range(J) for c in (0,1,3)])
        q=predict(x,b,mode,tau).reshape(J,3)
        v=n[:,[0,1,3],:];mark=nll(q,v[:,:,1],v.sum(axis=2))
        results.append(dict(control=row["control"],band=row["band"],n_all=int(n.sum()),n_decisive=int(v.sum()),duration_nll=dur,cause_nll=cause,mark_nll=mark))
    return results
def main():
    h=pd.read_csv(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
    rows,zero=prep(h)
    modes=("constant","shared","cause","two_modes","flexible")
    scores=[];curves=[];joint=[];parameters=[]
    for split in ("gap","rating"):
        bands=sorted({r["band"] for r in rows})
        for fold in (0,1):
            def test(r):return (r["fold"]==fold) if split=="gap" else (bands.index(r["band"])%2==fold)
            tr=[r for r in rows if not test(r)];te=[r for r in rows if test(r)]
            x,w,n=mark_data(tr);xt,wt,nt=mark_data(te)
            for mode in modes:
                tau,b=select(x,w,n,mode)
                p=predict(xt,b,mode,tau)
                parameters.append(dict(split=split,fold=fold,model=mode,tau=tau,coefficients=b.tolist()))
                for control in range(6):
                    for c in (0,1,3):
                        a=(xt[:,0]==control)&(xt[:,4]==c)
                        if a.any():
                            scores.append(dict(split=split,fold=fold,model=mode,tau=tau,control=CONTROLS[control],cause=CAUSES[c],n=int(nt[a].sum()),nll=nll(p[a],wt[a],nt[a])))
                if split=="gap":
                    for row in joint_scores(tr,te,b,mode,tau):joint.append(dict(fold=fold,model=mode,**row))
                # Curves only for rating-held-out predictions, not fit to those bands.
                if split=="rating":
                    for control,band in sorted({(r["control"],r["band"]) for r in te}):
                        for c in (0,1,3):
                            curves.append(dict(model=mode,fold=fold,control=control,band=band,cause=CAUSES[c],contrast=mark_contrast(CONTROLS.index(control),band,c,b,mode,tau)))
                print("FIT",split,fold,mode,"tau",tau,"mark score",nll(p,wt,nt)/nt.sum(),flush=True)
    df=pd.DataFrame(scores);df.to_csv(out/"relaxation_cv.csv",index=False)
    s=df.groupby(["split","model"])[["n","nll"]].sum();s["nll_per_game"]=s.nll/s.n
    s.to_csv(out/"relaxation_summary.csv");print(s.to_string())
    j=pd.DataFrame(joint);j.to_csv(out/"competing_joint_cells.csv",index=False)
    s2=j.groupby("model")[["n_all","n_decisive","duration_nll","cause_nll","mark_nll"]].sum()
    s2["joint_nll_per_game"]=(s2.duration_nll+s2.cause_nll+s2.mark_nll)/s2.n_all
    s2.to_csv(out/"competing_joint_summary.csv");print(s2.to_string())
    pd.DataFrame(curves).to_csv(out/"heldout_rating_contrasts.csv",index=False)
    (out/"relaxation_parameters.json").write_text(json.dumps(dict(excluded_zero=zero,parameters=parameters),indent=2))
    print("Excluded zero moves:",zero)
if __name__=="__main__":main()
