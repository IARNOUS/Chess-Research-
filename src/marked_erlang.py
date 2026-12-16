"""November-only marked two-route continuous-time Markov absorption model.
Each route is an Erlang chain, distinct rates; exact full-move bin masses.
Joint likelihood is conditional on decisive normal board endings.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import gammainc,gammaincc,expit,logit
from scipy.optimize import minimize
from outcome_coupling import fit,design,standardize
from stage_model import fit_duration, gamma_mass
from joint_tilt import midpoint

CAP=201
T=np.arange(1,CAP+1,dtype=float)
GRID=(2,3,4,5,6,7,8,10,12)
FLOOR=1e-300
def pmf(k,theta):
    p=np.r_[gamma_mass(T[:-1],k,theta),gammaincc(k,(CAP-1)/theta)]
    if not np.isfinite(p).all() or not np.isclose(p.sum(),1,atol=1e-9):raise ValueError("Invalid Erlang probabilities")
    return p
def route(x,k,l):
    theta=np.exp(x[0]);scale2=theta*np.exp(x[1]);w=expit(x[2])
    p1=pmf(k,theta);p2=pmf(l,scale2)
    return p1,p2,w
def joint(x,k,l,g):
    p1,p2,w=route(x,k,l)
    q1=expit(x[3]+x[4]*g);q2=expit(x[5]+x[6]*g)
    a=np.stack((1-q1,q1),axis=1);b=np.stack((1-q2,q2),axis=1)
    return (1-w)*p1[None,:,None]*a[:,None,:]+w*p2[None,:,None]*b[:,None,:]
def loss(p,n):
    return -float(np.sum(n*np.log(np.maximum(p,FLOOR))))
def scores(p,n):
    q=p.sum(axis=2);dur=loss(q,n.sum(axis=2))
    mark=loss(np.divide(p,q[:,:,None],out=np.full_like(p,.5),where=q[:,:,None]>0),n)
    return dur,mark
def mark_matrix(g,z,mode):
    G=len(g);J=len(z)
    gg=np.broadcast_to(g[:,None],(G,J));zz=np.broadcast_to(z[None,:],(G,J))
    if mode=="hinge":
        h=np.maximum(zz,0)
        return np.stack([np.ones_like(gg),gg,zz,gg*zz,h,gg*h],axis=-1)
    return design(gg.ravel(),zz.ravel(),mode).reshape(G,J,-1)
def logistic_joint(p,g,z,coef,mode):
    X=mark_matrix(g,z,mode);q=expit(X@coef)
    return p[None,:,None]*np.stack((1-q,q),axis=-1)
def fit_logistic(g,n,z,mode):
    X=mark_matrix(g,z,mode)
    return fit(X.reshape(-1,X.shape[-1]),n[:,:,1].ravel(),n.sum(axis=2).ravel())[0]
def fit_routes(g,n,distinct=True):
    counts=n.sum(axis=(0,2));N=counts.sum()
    mu=max(1.,np.average(T-.5,weights=counts))
    # First estimate duration from all training games (no mark leakage).
    candidates=[]
    for k in GRID:
        for l in GRID:
            if l<k or (not distinct and l==k):continue
            def obj(x):
                a,b,w=route(x,k,l)
                return loss((1-w)*a+w*b,counts)/N
            bound=[(-3,5),(0,2.1) if distinct else (0,0),(-7,7)]
            starts=[[np.log(mu/((k+l)/2))-.2,.2 if distinct else 0,0],
                    [np.log(mu/max(k,l)),.5 if distinct else 0,-1.5]]
            best=None
            for start in starts:
                r=minimize(obj,start,method="L-BFGS-B",bounds=bound,options=dict(ftol=1e-10,maxiter=150,maxls=40))
                if np.isfinite(r.fun) and (best is None or r.fun<best.fun):best=r
            if best is not None:candidates.append((best.fun,k,l,best.x))
    if not candidates:raise RuntimeError("No valid duration fits")
    candidates.sort(key=lambda x:x[0])
    # Refine three duration-selected models jointly, allowing marks to influence routes.
    pooled=fit_logistic(g,n,np.zeros(CAP),0)
    a,s=pooled;best=None
    for _,k,l,x in candidates[:3]:
        bounds=[(-3,5),(0,2.1) if distinct else (0,0),(-7,7),(-5,5),(0,5),(-5,5),(0,5)]
        for b1,b2 in ((s*.7,s*1.3),(s*1.3,s*.7)):
            init=np.r_[x,a,max(0,b1),a,max(0,b2)]
            def obj(y):return loss(joint(y,k,l,g),n)/N
            r=minimize(obj,init,method="L-BFGS-B",bounds=bounds,options=dict(ftol=2e-12,gtol=2e-7,maxiter=400,maxls=50))
            if np.isfinite(r.fun) and (best is None or r.fun<best[0]):best=(r.fun,k,l,r.x,r.success)
    if best is None:raise RuntimeError("No joint route fits")
    return best
def tensor(a):
    gaps=np.array(sorted(a.gap.unique()))
    n=np.zeros((len(gaps),CAP,2))
    np.add.at(n,(np.searchsorted(gaps,a.gap),np.minimum(a.moves.to_numpy(),CAP)-1,(a.result=="1-0").to_numpy(dtype=int)),a["count"].to_numpy())
    return gaps,n
def diagnostics(x,k,l):
    a,b,w=route(x,k,l);mu1=k*np.exp(x[0]);mu2=l*np.exp(x[0]+x[1])
    # Continuous near-zero covariance under color-symmetric marks (actual fits allow color).
    cov=w*(1-w)*(mu2-mu1)*(x[6]-x[4])
    return dict(k1=k,k2=l,theta1=float(np.exp(x[0])),theta2=float(np.exp(x[0]+x[1])),weight2=float(w),mu1=float(mu1),mu2=float(mu2),
        alpha1=float(x[3]),alpha2=float(x[5]),beta1=float(x[4]),beta2=float(x[6]),cov_mu_beta=float(cov),duration_tv=float(.5*np.sum(abs(a-b))))
def main():
    p=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
    h=pd.read_csv(p)
    d=h[(h.control=="180+0")&h.cause.isin(["checkmate","normal_decisive_nonmate"])&h.result.isin(["1-0","0-1"])&(h.gap>=-400)&(h.gap<400)].copy()
    d["band"]=d.rating//200*200;d["moves"]=(d.plies+1)//2
    d=d[d.moves>=1]
    rows=[];params=[]
    for band,a in d.groupby("band"):
        gaps,n=tensor(a);g=midpoint(gaps);N=n.sum(axis=(1,2));ok=N>=2400
        mag={round(abs(v),8) for v in g[ok] if np.any(ok&np.isclose(g,-v))}
        if len(mag)<4:continue
        keep=np.array([round(abs(v),8) in mag for v in g]);g=g[keep];n=n[keep]
        ix=np.searchsorted(sorted(mag),np.round(abs(g),8))
        for fold in (0,1):
            tr=ix%2!=fold;te=~tr
            gt,nt=g[tr],n[tr];gv,nv=g[te],n[te];cnt=nt.sum(axis=(0,2))
            mu,sd=standardize(T,cnt);z=(T-mu)/sd
            # Same exact top-coded support, gamma and empirical duration baseline.
            gamma,_=fit_duration(T[cnt>0],cnt[cnt>0])
            gp=pmf(*gamma);ep=(cnt+.5)/(cnt.sum()+.5*CAP)
            b2=fit_logistic(gt,nt,z,2);bh=fit_logistic(gt,nt,z,"hinge")
            models={"gamma_interaction":logistic_joint(gp,gv,z,b2,2),"empirical_hinge":logistic_joint(ep,gv,z,bh,"hinge")}
            for distinct in (False,True):
                name="two_route_distinct_rates" if distinct else "two_route_shared_rate"
                _,k,l,x,conv=fit_routes(gt,nt,distinct)
                models[name]=joint(x,k,l,gv)
                row=dict(band=int(band),fold=fold,model=name,optimizer_success=bool(conv),**diagnostics(x,k,l))
                params.append(row)
                print("ROUTES",row,flush=True)
            for name,pp in models.items():
                if not np.allclose(pp.sum(axis=(1,2)),1):raise ValueError("Joint PMF not normalized")
                dur,mark=scores(pp,nv)
                rows.append(dict(band=int(band),fold=fold,model=name,n_test=int(nv.sum()),duration_nll=dur,outcome_nll=mark,
                    floor_games=int(nv[pp<FLOOR].sum())))
    if not rows:raise ValueError("No supported bands")
    r=pd.DataFrame(rows);p=pd.DataFrame(params)
    r.to_csv(out/"marked_erlang_cv.csv",index=False);p.to_csv(out/"marked_erlang_parameters.csv",index=False)
    s=r.groupby("model")[["n_test","duration_nll","outcome_nll","floor_games"]].sum()
    s["duration_nll"]/=s.n_test;s["outcome_nll"]/=s.n_test;s["joint_nll"]=s.duration_nll+s.outcome_nll
    s.to_csv(out/"marked_erlang_summary.csv")
    print(s.to_string())
    print(p[["band","fold","model","weight2","duration_tv","mu1","mu2","beta1","beta2","cov_mu_beta","optimizer_success"]].to_string(index=False))
if __name__=="__main__":main()
