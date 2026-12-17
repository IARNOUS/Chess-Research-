"""Brownian first-passage duration comparisons; moment-matched, no Part C changes.
Fit November only and compare exact-duration distribution predictions on Oct/Sep.
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import pandas as pd
from scipy.special import ndtr, gammainc
from numpy.polynomial.legendre import leggauss

MONTHS=("nov","oct","sep")
HASHES=dict(nov="b30548367b9d3d663d811fab41374769b7bde2051ebb61d756d6b6fd93fe8bd6",
            oct="92f18ffbd83493c5c619f3ceef8e5d610578de41526141d6a2b65a52cea47442",
            sep="3a4cc3410f67d19f6e3ec7f8ec0cbd5821535a014d41a0a2cc56244d9de37bf2")
BROWNIAN_BOUND=113*np.sqrt(3538)/3625
BROWNIAN_C3=16/15

def read(p):
    with p.open("rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
    d=pd.read_csv(p,usecols=["control","rating","equal","cause","result","plies","count"])
    assert h==HASHES[p.parent.name]
    d=d[(d.control=="180+0")&(d.equal==1)&d.cause.isin(("checkmate","normal_decisive_nonmate"))&d.result.isin(("1-0","0-1"))&(d.plies>0)].copy()
    d["band"]=d.rating//200*200
    g=d.groupby(["band","plies"])["count"].sum().reset_index()
    return {int(b):(z.plies.to_numpy(float),z["count"].to_numpy(float)) for b,z in g.groupby("band") if z["count"].sum()>=2400}

def mom(x,w):
    p=w/w.sum();mu=x@p;sd=np.sqrt((x-mu)**2@p);skew=((x-mu)/sd)**3@p
    return mu,sd,skew

def exit_cdf(z):
    """Centered standard Brownian exit from (-1,1); image series for small t."""
    z=np.asarray(z,float);f=np.zeros_like(z)
    small=(z>0)&(z<.20);large=z>=.20
    if small.any():
        t=z[small]
        k=np.arange(16);n=2*k+1
        f[small]=4*np.sum((-1.)**k[:,None]*ndtr(-n[:,None]/np.sqrt(t)[None,:]),axis=0)
    if large.any():
        t=z[large]
        k=np.arange(32);n=2*k+1
        f[large]=1-(4/np.pi)*np.sum(((-1.)**k/n)[:,None]*np.exp(-n[:,None]**2*np.pi**2*t[None,:]/8),axis=0)
    return np.clip(f,0,1)

def params(mu,sd,skew):
    # Constant-shift pure Brownian: match first two moments.
    tau=sd*np.sqrt(1.5);s0=mu-tau
    result={"brownian_constant_shift":dict(tau=tau,s0=s0,feasible=s0>=0)}
    if skew>0:
        tau=(skew/BROWNIAN_C3)**(1/3)*sd
        v=sd**2-(2/3)*tau**2
        for name,factor in [("brownian_two_point_shift",1),("brownian_uniform_shift",3)]:
            h=np.sqrt(max(0,v)*factor);s0=mu-tau-h
            result[name]=dict(tau=tau,s0=s0,h=h,feasible=(v>=0 and s0>=0))
    else:
        for name in ("brownian_two_point_shift","brownian_uniform_shift"):result[name]=dict(feasible=False)
    logv=np.log1p((sd/mu)**2)
    result["lognormal"]=dict(log_mu=np.log(mu)-logv/2,log_sd=np.sqrt(logv),feasible=True)
    result["gamma"]=dict(shape=mu**2/sd**2,scale=sd**2/mu,feasible=True)
    return result

nodes,weights=leggauss(64)
def model_cdf(x,name,p):
    if name=="brownian_constant_shift":
        return exit_cdf((x-p["s0"])/p["tau"])
    if name=="brownian_two_point_shift":
        return .5*(exit_cdf((x-p["s0"])/p["tau"])+exit_cdf((x-p["s0"]-2*p["h"])/p["tau"]))
    if name=="brownian_uniform_shift":
        # 64-point Gauss–Legendre integral over a uniform independent delay.
        delays=p["s0"]+p["h"]*(nodes+1)
        z=(x[None,:]-delays[:,None])/p["tau"]
        return .5*(weights @ exit_cdf(z.ravel()).reshape(z.shape))
    if name=="lognormal":return ndtr((np.log(x)-p["log_mu"])/p["log_sd"])
    if name=="gamma":return gammainc(p["shape"],x/p["scale"])
    raise ValueError(name)

def empirical_cdf(data,x):
    t,w=data
    return np.r_[0,np.cumsum(w/w.sum())][np.searchsorted(t,x,side="right")]

def main(inp,out):
    out.mkdir(parents=True,exist_ok=True)
    data={m:read(inp/m/"extended_hist.csv") for m in MONTHS}
    bands=sorted(set.intersection(*(set(d) for d in data.values())))
    results=[];pr=[];bounds=[]
    for b in bands:
        mu,sd,skew=mom(*data["nov"][b]);par=params(mu,sd,skew)
        for name,p in par.items():pr.append(dict(band=b,model=name,training_mu=mu,training_sd=sd,training_skew=skew,**p))
        for m in MONTHS:
            t,w=data[m][b];mm,ss,gg=mom(t,w)
            bounds.append(dict(month=m,band=b,n=int(w.sum()),mu=mm,sd=ss,skew=gg,
                minimum_independent_nonneg_skew_delay_variance_fraction=max(0,1-(max(gg,0)/BROWNIAN_BOUND)**(2/3))))
            if m=="nov":continue
            # CDF of discretized positive integer ply count: F(x+.5), with tail retained.
            # Extend beyond observations until even lognormal tail is <1e-12.
            end=max(int(t.max()),int(data["nov"][b][0].max()),int(100*mu))
            x=np.arange(1,end+1,dtype=float)
            f=empirical_cdf((t,w),x)
            base=empirical_cdf(data["nov"][b],x)
            results.append(dict(month=m,band=b,n=int(w.sum()),model="empirical_nov",w1=float(abs(f-base).sum()),ks=float(abs(f-base).max()),tail=float(1-base[-1])))
            for name,p in par.items():
                if not p["feasible"]:continue
                y=model_cdf(x+.5,name,p)
                assert np.all(np.diff(y)>=-1e-10)
                assert 1-y[-1]<1e-12
                results.append(dict(month=m,band=b,n=int(w.sum()),model=name,w1=float(abs(f-y).sum()),ks=float(abs(f-y).max()),tail=float(1-y[-1])))
    a=pd.DataFrame(results);p=pd.DataFrame(pr);bb=pd.DataFrame(bounds)
    a.to_csv(out/"diffusion_duration_cells.csv",index=False);p.to_csv(out/"diffusion_duration_parameters.csv",index=False);bb.to_csv(out/"delay_variance_bounds.csv",index=False)
    # Compare all models only on support where all are feasible; preserve full feasible support separately.
    count=a.groupby(["month","band"]).model.nunique()
    common=count[count==6].reset_index()[["month","band"]]
    comp=[]
    for support,z in [("available",a),("all_models",a.merge(common,on=["month","band"]))]:
        for (m,k),r in z.groupby(["month","model"]):
            comp.append(dict(support=support,month=m,model=k,bands=len(r),games=int(r.n.sum()),
                weighted_w1=np.average(r.w1,weights=r.n),equal_w1=r.w1.mean(),weighted_ks=np.average(r.ks,weights=r.n)))
    s=pd.DataFrame(comp);s.to_csv(out/"diffusion_duration_summary.csv",index=False)
    print("feasibility",p.groupby("model").feasible.sum().to_dict(),flush=True)
    print(s.to_string(index=False),flush=True)
    for m,z in bb.groupby("month"):
        print(m,"variance fraction",np.average(z.minimum_independent_nonneg_skew_delay_variance_fraction,weights=z.n),flush=True)
    # Check centered Brownian distribution CDF continuity against numerical known moments.
    z=np.linspace(0,30,100001)
    survival=1-exit_cdf(z)
    for k,expected in [(1,1),(2,5/3),(3,61/15)]:
        assert abs(np.trapezoid(k*z**(k-1)*survival,z)-expected)<1e-6

if __name__=="__main__":main(Path(sys.argv[1]),Path(sys.argv[2]))
