"""Board-only common-support diffusion benchmark, November discovery.
Exact bin integration by spectral survival; explicit small uniform contamination.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit,gammainc,gammaincc
from scipy.optimize import minimize
from competing_relaxation import prep,J
from part_b_final import fit_hazard,hazard_predict,mark_data,choose_mark,mark_grid

EDGE=np.arange(0.,121.,5.)
K=2*np.arange(128)+1
SIGN=(-1.)**np.arange(128)
def exit_survival(x,p):
    # x dimensionless; p signed drift. At x<=.015, hitting probability
    # is bounded by 4 normal-tail((1-|p|x)/sqrt(x)), negligible for |p|<=4.
    x=np.asarray(x);p=np.asarray(p)
    rate=np.pi**2*K**2/8+p[...,None]**2/2
    coef=(np.pi/2)*K*SIGN*np.cosh(p[...,None])/rate
    v=np.sum(coef[:,None,:]*np.exp(-rate[:,None,:]*np.maximum(x[...,None],.015)),axis=-1)
    return np.where(x<=.015,1.,np.clip(v,0,1))
def duration(g,t0,tau,c,delta):
    p=c*(g+delta)
    S=exit_survival(np.broadcast_to((EDGE-t0)/tau,(len(g),len(EDGE))),p)
    d=np.maximum(np.column_stack((S[:,:-1]-S[:,1:],S[:,-1])),0.)
    return d/d.sum(axis=1,keepdims=True)
def diffusion(g,a,eps,decoupled):
    t0,tau,c,delta=a[:4];cw=a[4] if decoupled else c
    d=duration(g,t0,tau,c,delta)
    q=expit(2*cw*(g+delta))
    p=d[:,:,None]*np.stack((1-q,q),axis=1)[:,None,:]
    return (1-eps)*p+eps/(2*J)
def objective(p,n):
    return float(-np.sum(n*np.log(np.maximum(p,1e-300))))
def fit_diff(g,n,eps,decoupled):
    N=n.sum()
    mean=np.dot(n.sum(axis=(0,2)),np.r_[np.arange(3,119,5),123])/N
    bounds=[(0,25),(1,100), (0,.8),(-1,1)]+([(0,.8)] if decoupled else [])
    best=None
    for shift in (0.,5.,10.):
        a=[shift,max(5,mean-shift),.2,.22]+([.2] if decoupled else [])
        res=minimize(lambda a:objective(diffusion(g,a,eps,decoupled),n)/N,a,method="L-BFGS-B",bounds=bounds,options=dict(ftol=1e-12,maxiter=500,maxls=50))
        if res.success and np.isfinite(res.fun) and (best is None or res.fun<best.fun):best=res
    if best is None:raise RuntimeError("Diffusion fit failed")
    return best.x
def main():
    h=pd.read_csv(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
    rows,_=prep(h);rows=[r for r in rows if r["control"]=="180+0"]
    result=[];parameters=[]
    for fold in (0,1):
        train=[r for r in rows if r["fold"]!=fold];test=[r for r in rows if r["fold"]==fold]
        # Fit unified model on same control, training all causes; compare conditional board probabilities.
        H=fit_hazard(train);hp=hazard_predict(test,H)
        x,w,n=mark_data(train);taus,b,_=choose_mark(x,w,n,"two")
        q=mark_grid(test,b,"two",taus)[:,:,:2]
        mark=np.stack((1-q,q),axis=3)
        joint=(hp[:,:,:2,None]*mark).sum(axis=2);joint/=joint.sum(axis=(1,2),keepdims=True)
        for band in sorted({r["band"] for r in test}):
            tr=[r for r in train if r["band"]==band];idx=[i for i,r in enumerate(test) if r["band"]==band]
            te=[test[i] for i in idx]
            g=np.array([r["g"] for r in tr]);gt=np.array([r["g"] for r in te])
            n=np.array([r["n"][:,:2,:].sum(axis=1) for r in tr]);nt=np.array([r["n"][:,:2,:].sum(axis=1) for r in te])
            if n.sum()==0 or nt.sum()==0:continue
            pp={"competing_two_mode":joint[idx]}
            for eps in (.001,.01):
                for dec in (False,True):
                    name=("decoupled" if dec else "coherent")+f"_diffusion_eps{eps}"
                    a=fit_diff(g,n,eps,dec);pp[name]=diffusion(gt,a,eps,dec)
                    parameters.append(dict(band=band,fold=fold,model=name,params=str(a.tolist())))
            for name,p in pp.items():
                if not np.allclose(p.sum(axis=(1,2)),1):raise ValueError("Invalid distribution")
                total=objective(p,nt);dur=objective(p.sum(axis=2),nt.sum(axis=2))
                result.append(dict(band=band,fold=fold,model=name,n=int(nt.sum()),duration_nll=dur,mark_nll=total-dur,joint_nll=total))
    d=pd.DataFrame(result);d.to_csv(out/"diffusion_cv.csv",index=False)
    pd.DataFrame(parameters).to_csv(out/"diffusion_parameters.csv",index=False)
    s=d.groupby("model")[["n","duration_nll","mark_nll","joint_nll"]].sum()
    for k in ("duration_nll","mark_nll","joint_nll"):s[k]/=s.n
    s.to_csv(out/"diffusion_summary.csv");print(s.to_string())
if __name__=="__main__":main()
