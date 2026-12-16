"""Discovery-only joint duration/outcome test of a relaxed moving-boundary restriction.
Discrete/coarse duration model is a diagnostic, not exact continuous diffusion likelihood.
"""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import logsumexp,expit
from scipy.optimize import minimize
from outcome_coupling import design,fit,score,standardize

# 24 five-move groups plus 121+ overflow; same support for every model.
J=25
T=np.r_[np.arange(3,119,5),123]
assert len(T)==J
Z=(T-33)/30
Y=np.array([-1.,1.])
# Fixed piecewise linear duration functions; training and test share them.
B=np.column_stack([np.ones(J),Z,np.maximum(Z,0),np.maximum(Z-1,0)])
# Smooth nonlinear terms in geometric-mean tilt, excluding irrelevant constant.
H=B[:,1:]
def midpoint(g):
    g=np.asarray(g)
    return (g+np.where((g>=-200)&(g<200),12.5,25))/100
def make_tensor(a):
    gaps=np.array(sorted(a.gap.unique()))
    idx=np.searchsorted(gaps,a.gap)
    t=np.minimum((a.moves.to_numpy()-1)//5,J-1).astype(int)
    y=(a.result=="1-0").to_numpy(dtype=int)
    n=np.zeros((len(gaps),J,2))
    np.add.at(n,(idx,t,y),a["count"].to_numpy())
    return gaps,n
def features(g,mode):
    # Saturated baseline time intercept, reference final category.
    G=len(g);shape=(G,J,2)
    cols=[]
    def add(x):cols.append(np.broadcast_to(x,shape))
    for j in [k for k in range(J) if k!=5]:add((np.arange(J)==j)[None,:,None])
    for k in range(B.shape[1]):add(B[None,:,k,None]*Y[None,None,:])
    for k in range(B.shape[1]):add(g[:,None,None]*B[None,:,k,None]*Y[None,None,:])
    if mode=="linear":
        add(g[:,None,None]*Z[None,:,None])
        add(-g[:,None,None]**2*Z[None,:,None])
    elif mode=="nonlinear":
        for k in range(H.shape[1]):add(g[:,None,None]*H[None,:,k,None])
        for k in range(H.shape[1]):add(g[:,None,None]**2*H[None,:,k,None])
    else:raise ValueError(mode)
    return np.stack(cols,axis=-1)
def logp(x,b):
    e=x@b
    return e-logsumexp(e,axis=(1,2),keepdims=True)
def fit_joint(g,n,mode):
    x=features(g,mode);total=n.sum();ng=n.sum(axis=(1,2))
    flat=x.reshape(-1,x.shape[-1]);obs=n.reshape(-1)
    init=np.zeros(x.shape[-1]);base=n.sum(axis=(0,2))+.5
    init[:J-1]=np.log(np.delete(base,5)/base[5])
    def obj(b):
        lp=logp(x,b)
        resid=(np.exp(lp)*ng[:,None,None]-n).reshape(-1)
        loss=-np.dot(obs,lp.reshape(-1))/total
        # Numerically stabilizing ridge, fixed, tiny, excludes baseline.
        reg=1e-9*np.dot(b[J-1:],b[J-1:])
        grad=flat.T@resid/total
        grad[J-1:]+=2e-9*b[J-1:]
        return loss+reg,grad
    bounds=[(-35,35)]*(J-1)+[(-20,20)]*(len(init)-(J-1))
    if mode=="linear":bounds[-1]=(0,20)
    r=minimize(obj,init,jac=True,method="L-BFGS-B",bounds=bounds,options=dict(ftol=1e-12,gtol=1e-7,maxiter=6000,maxls=80))
    gr=obj(r.x)[1];pg=r.x-np.clip(r.x-gr,[b[0] for b in bounds],[b[1] for b in bounds])
    if not np.isfinite(r.fun) or np.max(abs(pg))>3e-5:raise RuntimeError(f"{mode}: {r.message}, gradient {np.max(abs(pg))}")
    if not r.success:print(f"Approximate optimizer convergence {mode}: {r.message}; projected gradient {np.max(abs(pg)):.3g}",flush=True)
    return r.x
def separate(g,n,gt,nt):
    # Independent marginal duration with flexible conditional mark.
    base=n.sum(axis=(0,2))+.5;base/=base.sum()
    def markx(g):
        return np.concatenate([np.broadcast_to(B,(len(g),J,B.shape[1])),g[:,None,None]*B[None,:,:]],axis=-1).reshape(-1,2*B.shape[1])
    x=markx(g);nn=n.sum(axis=2).ravel();w=n[:,:,1].ravel()
    beta,_=fit(x,w,nn)
    e=(markx(gt)@beta).reshape(len(gt),J)
    lp=np.stack([-np.logaddexp(0,e),-np.logaddexp(0,-e)],axis=-1)+np.log(base)[None,:,None]
    return lp,beta
def losses(lp,n):
    # Joint NLL decomposes into marginal duration and conditional outcome.
    lm=logsumexp(lp,axis=2)
    dur=-np.sum(n.sum(axis=2)*lm)
    mark=-np.sum(n*(lp-lm[:,:,None]))
    return float(dur),float(mark)
def analyze(h):
    d=h[h.cause.isin(["checkmate","normal_decisive_nonmate"])&h.result.isin(["1-0","0-1"])&(h.gap>=-400)&(h.gap<400)].copy()
    d["band"]=d.rating//200*200;d["moves"]=(d.plies+1)//2
    zero=int(d.loc[d.moves<1,"count"].sum());d=d[d.moves>=1]
    rows=[];curves=[]
    # Pooled normal endings all controls; 3+0 separately by ending label.
    groups=[("board",d)]+[(c,d[(d.control=="180+0")&(d.cause==c)]) for c in ("checkmate","normal_decisive_nonmate")]
    for cause,df in groups:
        for (control,band),a in df.groupby(["control","band"]):
            gaps,n=make_tensor(a);g=midpoint(gaps);N=n.sum(axis=(1,2))
            ok=(N>=2400)
            # Matched signed gaps; all held-out magnitudes unseen on both signs.
            good={round(abs(v),8) for v in g[ok] if np.any(ok&np.isclose(g,-v))}
            keep=np.array([round(abs(v),8) in good for v in g])
            g=g[keep];n=n[keep]
            if len(good)<4:continue
            magnitudes=sorted(good);ix=np.searchsorted(magnitudes,np.round(abs(g),8))
            # Full-data outcome curve: separate marginal fit is diagnostic only.
            _,beta=separate(g,n,g,n)
            slope=B@beta[B.shape[1]:]
            for j,v in enumerate(T):
                curves.append(dict(control=control,band=int(band),cause=cause,moves=int(v),gap_logit_slope=float(slope[j])))
            for fold in (0,1):
                train=ix%2!=fold;test=~train
                lp0,_=separate(g[train],n[train],g[test],n[test])
                for mode in ("separate","linear","nonlinear"):
                    if mode=="separate":lp=lp0;kappa=np.nan
                    else:
                        b=fit_joint(g[train],n[train],mode)
                        lp=logp(features(g[test],mode),b)
                        kappa=float(b[-1]/30) if mode=="linear" else np.nan
                    dur,mark=losses(lp,n[test])
                    rows.append(dict(control=control,band=int(band),cause=cause,fold=fold,model=mode,n_test=int(n[test].sum()),duration_nll=dur,outcome_nll=mark,kappa=kappa))
    if not rows:raise ValueError("No supported strata")
    return pd.DataFrame(rows),pd.DataFrame(curves),zero
def main():
    p=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
    d,c,zero=analyze(pd.read_csv(p))
    d.to_csv(out/"joint_tilt_cv.csv",index=False);c.to_csv(out/"gap_sensitivity_curves.csv",index=False)
    s=d.groupby(["control","cause","model"])[["n_test","duration_nll","outcome_nll"]].sum().reset_index()
    for k in ["duration_nll","outcome_nll"]:s[k]/=s.n_test
    s["joint_nll"]=s.duration_nll+s.outcome_nll
    s.to_csv(out/"joint_tilt_summary.csv",index=False)
    print("Excluded zero lengths",zero);print(s.to_string(index=False))
    # Gap sensitivity contrast between 18 and 48 full moves (bin representatives).
    a=c[c.moves.isin([18,48])].pivot(index=["control","cause","band"],columns="moves",values="gap_logit_slope")
    a["contrast"]=a[48]-a[18];a.to_csv(out/"sensitivity_contrast.csv")
    print(a.reset_index().to_string(index=False))
if __name__=="__main__":main()
