"""Held-out test of a random-stage marked termination model."""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import gammainc,gammaincc,expit,logit
from scipy.optimize import minimize
from outcome_coupling import design,fit,score,standardize

FLOOR=1e-300
def gamma_mass(t,k,theta):
    a=(t-1)/theta;b=t/theta
    c0=gammainc(k,a);c1=gammainc(k,b)
    s0=gammaincc(k,a);s1=gammaincc(k,b)
    return np.maximum(np.where(c0>.5,s0-s1,c1-c0),0.)

def mixture(t,k,m,theta,w):
    a=(1-w)*gamma_mass(t,k,theta);b=w*gamma_mass(t,k+m,theta)
    p=a+b
    return p,np.divide(b,p,out=np.full_like(p,w),where=p>0)

def duration_loss(p,n):
    return float(-np.dot(n,np.log(np.maximum(p,FLOOR))))

def fit_duration(t,n):
    mu=np.average(t-.5,weights=n)
    var=np.average((t-.5-mu)**2,weights=n)
    if var<=0:raise ValueError("Degenerate durations")
    guess=np.clip(mu**2/var,.25,100); N=n.sum()
    def gamma_obj(x):return duration_loss(gamma_mass(t,np.exp(x[0]),np.exp(x[1])),n)/N
    r=minimize(gamma_obj,np.log([guess,mu/guess]),method="L-BFGS-B",bounds=[(np.log(.15),np.log(150)),(np.log(.01),np.log(500))])
    if not r.success:raise RuntimeError(r.message)
    gamma=np.exp(r.x)
    best=None
    for k in range(2,11):
        for m in range(1,5):
            def obj(x):
                th=np.exp(x[0]);w=expit(x[1])
                return duration_loss(mixture(t,k,m,th,w)[0],n)/N
            r=minimize(obj,[np.log(mu/(k+m*.5)),0],method="L-BFGS-B",
                       bounds=[(np.log(.01),np.log(500)),(-9,9)])
            if r.success and (best is None or r.fun<best[0]):
                best=(r.fun,k,m,np.exp(r.x[0]),expit(r.x[1]))
    if best is None:raise RuntimeError("No convergent stage fits")
    return gamma,best[1:]

def prob(g,r,b):
    return (1-r)*expit(b[0]+b[1]*g)+r*expit(b[2]+b[3]*g)

def mark_loss(q,w,n):
    # Probability clipping avoids log(0) in extreme optimizer trials.
    q=np.clip(q,1e-14,1-1e-14)
    return float(-np.sum(w*np.log(q)+(n-w)*np.log1p(-q)))

def fit_mark(g,r,w,n):
    baseline,_=fit(design(g,np.zeros_like(g),0),w,n)
    def obj(b):return mark_loss(prob(g,r,b),w,n)/n.sum()
    a,s=baseline
    starts=[[a,max(0,s*.5),a,max(0,s*1.5)],[a,max(0,s*1.5),a,max(0,s*.5)],[a,max(0,s),a,max(0,s)]]
    fits=[minimize(obj,x,method="L-BFGS-B",bounds=[(-10,10),(0,10),(-10,10),(0,10)],options={"ftol":1e-12,"gtol":1e-8}) for x in starts]
    good=[x for x in fits if x.success]
    if not good:raise RuntimeError("No convergent mark fits")
    return min(good,key=lambda x:x.fun).x

def main():
    src=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
    h=pd.read_csv(src/"hist.csv")
    d=h[(h.termination=="board")&h.result.isin(["1-0","0-1"])].copy()
    d["band"]=d.rating//200*200;d["moves"]=(d.plies+1)//2
    q=d.groupby(["band","gap","moves","result"])["count"].sum().unstack(fill_value=0).reset_index()
    q["w"]=q.get("1-0",0);q["n"]=q.w+q.get("0-1",0)
    rows=[]
    for band,a in q.groupby("band"):
        counts=a.groupby("gap").n.sum();gaps=sorted(counts[counts>=2400].index)
        if len(gaps)<8:continue
        a=a[a.gap.isin(gaps)]
        gap=a.gap.to_numpy();g=(gap+np.where((gap>=-200)&(gap<200),12.5,25))/100
        t=a.moves.to_numpy(dtype=float);w=a.w.to_numpy(dtype=float);n=a.n.to_numpy(dtype=float)
        if np.any(t<1):raise ValueError("Zero-length decisive game: audit before fitting")
        ix=np.searchsorted(gaps,gap)
        for fold in (0,1):
            train=ix%2!=fold;test=~train
            tt,ii=np.unique(t[train],return_inverse=True)
            nn=np.bincount(ii,weights=n[train])
            gamma,stage=fit_duration(tt,nn)
            gp=gamma_mass(t,*gamma);sp,r=mixture(t,*stage)
            b=fit_mark(g[train],r[train],w[train],n[train])
            mu,sd=standardize(t[train],n[train]);z=(t-mu)/sd
            X0=design(g,z,0);X2=design(g,z,2)
            b0,_=fit(X0[train],w[train],n[train]);b2,_=fit(X2[train],w[train],n[train])
            k,m,theta,mix=stage
            row=dict(band=int(band),fold=fold,n_test=int(n[test].sum()),gamma_shape=gamma[0],gamma_scale=gamma[1],
                k=k,m=m,theta=theta,weight_long=mix,alpha_short=b[0],beta_short=b[1],alpha_long=b[2],beta_long=b[3],
                slope_difference=b[3]-b[1],duration_gamma=duration_loss(gp[test],n[test]),duration_stage=duration_loss(sp[test],n[test]),
                outcome_independent=score(X0[test],b0,w[test],n[test]),outcome_interaction=score(X2[test],b2,w[test],n[test]),
                outcome_stage=mark_loss(prob(g[test],r[test],b),w[test],n[test]),
                gamma_floor_games=int(n[test][gp[test]<FLOOR].sum()),stage_floor_games=int(n[test][sp[test]<FLOOR].sum()))
            rows.append(row)
    if not rows:raise ValueError("No qualifying bands")
    df=pd.DataFrame(rows);df.to_csv(out/"stage_cv.csv",index=False)
    N=df.n_test.sum()
    losses={k:float(df[k].sum()/N) for k in ["duration_gamma","duration_stage","outcome_independent","outcome_interaction","outcome_stage"]}
    joint={"gamma_independent":losses["duration_gamma"]+losses["outcome_independent"],
           "gamma_interaction":losses["duration_gamma"]+losses["outcome_interaction"],
           "stage_pathways":losses["duration_stage"]+losses["outcome_stage"]}
    result=dict(n_test_total=int(N),nll_per_game=losses,joint_nll_per_game=joint,
                note="Alternating held-out gap bins, not independent months; lower is better.")
    (out/"stage_summary.json").write_text(json.dumps(result,indent=2))
    print(df[["band","fold","k","m","weight_long","slope_difference"]].to_string(index=False));print(json.dumps(result,indent=2))

if __name__=="__main__":main()
