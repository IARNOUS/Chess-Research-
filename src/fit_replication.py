"""Second-stage replication: fixed-boundary fits and outcome-duration tests.

Consumes the aggregate histogram from the original streaming run.
All resampling here is conditional on observed bins and assumes independent games.
"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import least_squares, minimize
from scipy.special import expit
from scipy.stats import kstwobign
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def relative_moments(p):
    p=np.asarray(p,dtype=float)
    x=np.abs(p)
    mu=np.ones_like(x)
    var=np.full_like(x,2/3)
    small=x<1e-2
    y=x[small]**2
    mu[small]=1-y/3+2*y*y/15
    var[small]=2/3-8*y/15+34*y*y/105
    z=x[~small]
    mu[~small]=np.tanh(z)/z
    var[~small]=(np.tanh(z)-z/np.cosh(z)**2)/z**3
    return mu,var

def shape(p):
    # Spectral density at unit tau, exponentially tilted by drift.
    # Raw moments of order >=1 converge absolutely.
    n=np.arange(256); k=2*n+1
    coef=np.pi/2*(-1.)**n*k*np.cosh(p)
    rate=np.pi**2*k*k/8+p*p/2
    from math import factorial
    m=np.array([np.sum(coef*factorial(j)/rate**(j+1)) for j in range(1,5)])
    u,m2,m3,m4=m
    v=m2-u*u
    return ((m3-3*u*m2+2*u**3)/v**1.5,
            (m4-4*u*m3+6*u*u*m2-3*u**4)/v**2-3)

def moments(x,n):
    N=n.sum(axis=-1); mu=(n@x)/N
    dx=x-np.expand_dims(mu,-1)
    v=(n*dx**2).sum(axis=-1)/N
    skew=(n*dx**3).sum(axis=-1)/N/np.maximum(v,1e-20)**1.5
    kurt=(n*dx**4).sum(axis=-1)/N/np.maximum(v,1e-20)**2-3
    return np.stack([mu,v,skew,kurt],axis=-1)

def fit_band(g,delta,obs=None):
    x=g.mean_gap.to_numpy()+delta
    y=g[["mean","var"]].to_numpy() if obs is None else obs
    se=np.maximum(g[["se_mean","se_var"]].to_numpy(),1e-8)
    def residual(a):
        t0,tau,c=a
        m,v=relative_moments(c*x/1000)
        return ((np.column_stack((t0+tau*m,tau*tau*v))-y)/se).ravel()
    a=least_squares(residual,[max(0,y[:,0].mean()-30),32,1],bounds=([0,1e-6,0],[300,300,30]))
    return a.x,np.sum(a.fun**2)

def fit_wins(g):
    # Scale the color edge in units of 100 Elo and normalize the loss.
    # Analytic gradient avoids finite-difference cancellation on millions of games.
    bands=sorted(g.band.unique()); ix=np.searchsorted(bands,g.band)
    x=g.mean_gap.to_numpy()/100; w=g.n_white.to_numpy(dtype=float); N=g.n.to_numpy(dtype=float)
    total=N.sum()
    def obj(a):
        z=x+a[0]; c=a[1:][ix]
        eta=.2*c*z
        resid=N*expit(eta)-w
        loss=np.sum(w*np.logaddexp(0,-eta)+(N-w)*np.logaddexp(0,eta))/total
        grad=np.r_[np.dot(resid,.2*c),np.bincount(ix,weights=resid*.2*z,minlength=len(bands))]/total
        return loss,grad
    bounds=[(-3,3)]+[(0,30)]*len(bands)
    res=minimize(obj,[.2]+[2]*len(bands),jac=True,method="L-BFGS-B",bounds=bounds,
                 options={"ftol":1e-14,"gtol":1e-9,"maxiter":2000,"maxls":50})
    # Check projected first-order optimality rather than ignoring solver errors.
    grad=obj(res.x)[1]
    proj=res.x-np.clip(res.x-grad,[b[0] for b in bounds],[b[1] for b in bounds])
    if not np.isfinite(res.fun) or np.max(abs(proj))>1e-6:
        raise RuntimeError(f"Outcome optimizer failed: {res.message}; projected gradient {np.max(abs(proj))}")
    return 100*res.x[0],dict(zip(bands,res.x[1:]))

def main():
    src=Path(sys.argv[1]); out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(20261215)
    h=pd.read_csv(src/"hist.csv")
    d=h[(h.termination=="board")&h.result.isin(["1-0","0-1"])].copy()
    d["band"]=d.rating//200*200
    rows=[]; boots={}
    for (b,gap),g in d.groupby(["band","gap"]):
        N=int(g["count"].sum())
        if N<2400:continue
        hist=g.groupby("plies")["count"].sum()
        x=hist.index.to_numpy(dtype=float); n=hist.to_numpy(dtype=np.int64)
        m=moments(x,n)
        draw=rng.multinomial(N,n/N,size=1000)
        B=moments(x,draw)
        se=B.std(axis=0,ddof=1); boots[b,gap]=B
        w=g[g.result=="1-0"]; k=g[g.result=="0-1"]
        nw=int(w["count"].sum()); nk=N-nw
        row=dict(band=b,gap=gap,n=N,mean_gap=g.gap_sum.sum()/N,n_white=nw,n_black=nk,
                 mean=m[0],var=m[1],skew=m[2],kurtosis=m[3],
                 se_mean=se[0],se_var=se[1],se_skew=se[2],se_kurtosis=se[3],
                 equal_count=int(g.loc[g.equal==1,"count"].sum()))
        if min(nw,nk)>1:
            xm=np.arange((int(g.plies.max())+1)//2+1)
            def counts(z):
                return np.bincount((z.plies.to_numpy()+1)//2,weights=z["count"],minlength=len(xm))
            a,bb=counts(w),counts(k)
            wa,wb=moments(xm,a),moments(xm,bb)
            diff=wb[0]-wa[0]
            sd=np.sqrt(wa[1]/(nw-1)+wb[1]/(nk-1))
            ks=np.max(np.abs(np.cumsum(a)/nw-np.cumsum(bb)/nk))
            ne=nw*nk/N
            row.update(black_minus_white=diff,se_difference=sd,ks=ks,
                       ks_nominal_p=float(kstwobign.sf((np.sqrt(ne)+.12+.11/np.sqrt(ne))*ks)))
        rows.append(row)
    g=pd.DataFrame(rows)
    # A 200-point band needs a populated near-equal gap bin and >=8 populated gap bins.
    good=[b for b,z in g.groupby("band") if len(z)>=8 and (z.equal_count>=2400).any()]
    g=g[g.band.isin(good)].copy()
    if not good: raise ValueError("No qualifying rating bands")
    delta,win=fit_wins(g)
    g["pe_win"]=g.apply(lambda r:win[r.band]*(r.mean_gap+delta)/1000,axis=1)
    g["favorite_white"]=g.mean_gap+delta>0
    g["upset_minus_favorite"]=np.where(g.favorite_white,g.black_minus_white,-g.black_minus_white)
    g[["pred_skew","pred_kurtosis"]]=np.array([shape(p) for p in g.pe_win])
    # Independent outcome fit uncertainty via parametric binomial bootstrap.
    winboot=[]
    for i in range(200):
        z=g.copy()
        z["n_white"]=rng.binomial(z.n.to_numpy(dtype=int),expit(2*z.pe_win.to_numpy()))
        de,co=fit_wins(z);winboot.append([de]+[co[b] for b in good])
    winse=np.std(winboot,axis=0,ddof=1)
    results=[]; upset=[]
    for i,(b,z) in enumerate(g.groupby("band")):
        par,chi=fit_band(z,delta)
        draws=[]
        for j in range(200):
            obs=np.array([boots[b,k][j,:2] for k in z.gap])
            draws.append(fit_band(z,delta,obs)[0])
        err=np.std(draws,axis=0,ddof=1)
        results.append(dict(band=int(b),n_bins=len(z),t0=par[0],tau=par[1],c_length_x1000=par[2],
            se_t0=err[0],se_tau=err[1],se_c_length=err[2],c_win_x1000=win[b],se_c_win=winse[i+1],
            chi2=chi,dof=2*len(z)-3))
        mask=(np.abs(z.mean_gap+delta)>50)&(z.se_difference>0)
        a=z[mask]
        if len(a)<3 or a.favorite_white.nunique()<2:continue
        X=np.column_stack((np.ones(len(a)),np.where(a.favorite_white,1,-1)))
        W=1/a.se_difference.to_numpy()**2
        V=np.linalg.inv(X.T@(W[:,None]*X))
        coeff=V@(X.T@(W*a.black_minus_white))
        upset.append(dict(band=int(b),color=coeff[0],upset=coeff[1],se_color=np.sqrt(V[0,0]),se_upset=np.sqrt(V[1,1]),n_bins=len(a)))
    params=pd.DataFrame(results); ups=pd.DataFrame(upset)
    params.to_csv(out/"parameter_fits.csv",index=False);g.to_csv(out/"band_statistics.csv",index=False)
    ups.to_csv(out/"upset_fits.csv",index=False)
    info=dict(delta_white=float(delta),se_delta_white=float(winse[0]),bands=[int(b) for b in good],bins=len(g),
              chi2_per_dof=float(params.chi2.sum()/params.dof.sum()),
              nominal_ks_rejections=int((g.ks_nominal_p<.05).sum()),
              bootstrap_note="1000 bin multinomial draws; 200 conditional length refits and binomial outcome refits; no player-cluster correction.")
    (out/"fit_summary.json").write_text(json.dumps(info,indent=2))
    print(json.dumps(info,indent=2))
    print(params.to_string(index=False));print(ups.to_string(index=False))
    for field, pred in [("skew","pred_skew"),("kurtosis","pred_kurtosis")]:
        fig,ax=plt.subplots()
        ax.scatter(g.pe_win,g[field],s=10,label="Measured")
        t=np.linspace(g.pe_win.min(),g.pe_win.max(),200)
        ix=0 if field=="skew" else 1
        ax.plot(t,[shape(v)[ix] for v in t],label="Fixed-boundary prediction")
        ax.set(xlabel="Outcome-implied Pe",ylabel=field);ax.legend()
        fig.savefig(out/f"{field}_test.png",dpi=160);plt.close(fig)
    fig,ax=plt.subplots()
    ax.errorbar(params.band+100,params.c_length_x1000,yerr=params.se_c_length,fmt="o",label="Length")
    ax.errorbar(params.band+100,params.c_win_x1000,yerr=params.se_c_win,fmt="s",label="Outcome")
    ax.set(xlabel="Mean rating",ylabel="Drift per 1000 rating points");ax.legend()
    fig.savefig(out/"drift_comparison.png",dpi=160);plt.close(fig)
    if not ups.empty:
        fig,ax=plt.subplots()
        ax.axhline(0,color="gray",lw=1)
        for f in ["color","upset"]:ax.errorbar(ups.band+100,ups[f],yerr=ups["se_"+f],fmt="o-",label=f)
        ax.set(xlabel="Mean rating",ylabel="Difference in full moves");ax.legend()
        fig.savefig(out/"upset_reversal.png",dpi=160);plt.close(fig)

if __name__=="__main__":main()
