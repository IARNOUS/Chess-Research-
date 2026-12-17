"""Phase G: November-fit joint terminal-law benchmark, retrospective Oct/Sep.
Uses Phase E2 exact histograms only; no raw IDs or frozen model modifications.
"""
from pathlib import Path
import sys,hashlib
import numpy as np
import pandas as pd
from scipy.special import ndtr,gammainc
from numpy.polynomial.legendre import leggauss
from scipy.stats import wasserstein_distance
MONTHS=("nov","oct","sep")
HASH=dict(nov="b30548367b9d3d663d811fab41374769b7bde2051ebb61d756d6b6fd93fe8bd6",oct="92f18ffbd83493c5c619f3ceef8e5d610578de41526141d6a2b65a52cea47442",sep="3a4cc3410f67d19f6e3ec7f8ec0cbd5821535a014d41a0a2cc56244d9de37bf2")
CATS=("mate_B","mate_W","nonmate_B","nonmate_W","clock_B","clock_W","board_draw","clock_draw")
# 25 bins of 5 full moves, last >=121; boundary on rounded ply count
EDGES=np.arange(10,241,10)+.5
NODES,WEIGHTS=leggauss(64)
CONTROL="180+0"

def read(root,m):
    path=root/m/"extended_hist.csv"
    with path.open("rb") as f: assert hashlib.file_digest(f,"sha256").hexdigest()==HASH[m]
    d=pd.read_csv(path,usecols=["control","rating","gap","equal","cause","result","plies","count"])
    d=d[(d.plies>0)&d.gap.between(-400,399)].copy()
    d["band"]=d.rating//200*200
    d["time"]=np.minimum((d.plies-1)//10,24)
    cat=np.full(len(d),-1,dtype=int)
    for j,cause in enumerate(("checkmate","normal_decisive_nonmate","clock")):
        for k,y in enumerate(("0-1","1-0")):
            cat[(d.cause==cause)&(d.result==y)]=2*j+k
    cat[(d.cause=="board_draw")&(d.result=="1/2-1/2")]=6
    cat[(d.cause=="clock")&(d.result=="1/2-1/2")]=7
    assert (cat>=0).all();d["cat"]=cat
    group=d.groupby(["control","band","gap","time","cat"])["count"].sum().reset_index()
    counts={}
    for key,z in group.groupby(["control","band","gap"]):
        a=np.zeros((25,8),dtype=np.int64)
        a[z.time,z.cat]=z["count"];counts[key]=a
    board=d[(d.control==CONTROL)&(d.cat<4)]
    near=board[board.equal==1]
    exact={}
    for key,z in board.groupby(["band","gap"]):
        q=z.groupby("plies")["count"].sum();exact[key]=mom(q.index.to_numpy(float),q.to_numpy(float))
    ne={}
    for b,z in near.groupby("band"):
        q=z.groupby("plies")["count"].sum()
        ne[b]=(q.index.to_numpy(float),q.to_numpy(float))
    return counts,exact,ne

def mom(x,w):
    p=w/w.sum();mu=x@p;s=np.sqrt((x-mu)**2@p);return mu,s,((x-mu)/s)**3@p if s>0 else 0

def drift_cdf(z,lam):
    """CDF of exit from (-1,1), standard BM with dimensionless drift lam.
    Image series integrated against exponential tilt for small z;
    eigen-series survival for large z. Drift sign does not affect exit time.
    """
    z=np.asarray(z,float);shape=z.shape;z=z.ravel();f=np.zeros_like(z)
    l=abs(lam);small=(z>0)&(z<.20);large=z>=.20
    if small.any():
        t=z[small];k=np.arange(16);a=(2*k+1)[:,None];r=np.sqrt(t)[None,:]
        integ=np.exp(-a*l)*ndtr(l*r-a/r)+np.exp(a*l)*ndtr(-l*r-a/r)
        f[small]=2*np.cosh(l)*np.sum((-1.)**k[:,None]*integ,axis=0)
    if large.any():
        t=z[large];k=np.arange(32);a=2*k+1;q=a*a*np.pi**2/8+l*l/2
        f[large]=1-np.cosh(l)*np.pi/2*np.sum(((-1.)**k*a/q)[:,None]*np.exp(-q[:,None]*t),axis=0)
    assert np.min(f)>=-1e-10 and np.max(f)<=1+1e-10
    return np.clip(f,0,1).reshape(shape)

def mass(cdf):
    p=np.diff(np.r_[0,cdf,1]);assert p.min()>-1e-10
    p=np.maximum(p,0);return p/p.sum()

def brown(mu,sd,skew,lam,kind):
    if kind=="fixed":
        tau=sd*np.sqrt(1.5);lo=mu-tau
        if lo<0:return None
        c=drift_cdf((EDGES-lo)/tau,lam)
    else:
        tau=sd*(15*skew/16)**(1/3) if skew>0 else 0
        v=sd**2-2*tau*tau/3
        if tau<=0 or v<0:return None
        half=np.sqrt(v*(3 if kind=="uniform" else 1));lo=mu-tau-half
        if lo<0:return None
        if kind=="twopoint":
            c=.5*(drift_cdf((EDGES-lo)/tau,lam)+drift_cdf((EDGES-lo-2*half)/tau,lam))
        else:
            delay=lo+half*(1+NODES)
            c=.5*(WEIGHTS@drift_cdf((EDGES[None,:]-delay[:,None])/tau,lam))
    return mass(c)

def pnorm(a):
    assert a.sum()>0
    return a/a.sum()
def smooth(a,eps=1e-6):
    return (1-eps)*pnorm(a)+eps/a.size

def board(a):
    return np.stack([a[:,0]+a[:,2],a[:,1]+a[:,3]],axis=1)

def compact(a):
    return np.column_stack([board(a),a[:,4:]])
def nll(a,p):
    assert np.all(p>0) and np.isclose(p.sum(),1)
    return float(-np.sum(a*np.log(p))/a.sum())

def per_cell(a,b):
    """Empirical information gain on held months from cause, duration and their interaction.
    All probabilities learned on the same November cell. Beta backoff with 50 prior games.
    """
    A=a[:,:6].reshape(25,3,2);B=b[:,:6].reshape(25,3,2)
    N=A.sum();p=(A[:,:,1].sum()+.5)/(N+1)
    t=(A[:,:,1].sum(axis=1)+50*p)/(A.sum(axis=(1,2))+50)
    c=(A[:,:,1].sum(axis=0)+50*p)/(A.sum(axis=(0,2))+50)
    tc=(A[:,:,1]+50*c[None,:])/(A.sum(axis=2)+50)
    Y=B[:,:,1];n=B.sum(axis=2)
    def score(q):return float(-(Y*np.log(q)+(n-Y)*np.log1p(-q)).sum()/n.sum())
    return dict(n=int(n.sum()),constant=score(p),time=score(t[:,None]),cause=score(c[None,:]),time_cause=score(tc),
        unconditional_time_gain=score(p)-score(t[:,None]),within_cause_time_gain=score(c[None,:])-score(tc))

def main(root,out):
    out.mkdir(parents=True,exist_ok=True)
    data={};exact={};near={}
    for m in MONTHS:
        data[m],exact[m],near[m]=read(root,m);print(m,len(data[m]),flush=True)
    # Support determined exclusively by November; score both target months wherever present.
    nov=data["nov"];support={k for k,a in nov.items() if a.sum()>=1000 and a[:,:6].sum()>=500}
    bsupport={k for k in support if k[0]==CONTROL and nov[k][:,:4].sum()>=500 and k[1] in near["nov"] and near["nov"][k[1]][1].sum()>=2400}
    result=[];info=[];cov=[];cal=[];param=[]
    for k in sorted(support):
        ctrl,band,gap=k;a=nov[k]
        for m in ("oct","sep"):
            b=data[m].get(k)
            if b is None or b[:,:6].sum()==0:continue
            info.append(dict(month=m,control=ctrl,band=band,gap=gap,**per_cell(a,b)))
        if k not in bsupport:continue
        A=board(a);nb=A.sum();p=(A[:,1].sum()+.5)/(nb+1);lam=.5*np.log(p/(1-p));dt=A.sum(axis=1)
        p_t=(A[:,1]+50*p)/(dt+50)
        mu,sd,skew=mom(*near["nov"][band]);muc,sdc,skc=exact["nov"][band,gap]
        nrx,nrw=near["nov"][band]
        nt=np.bincount(np.minimum((nrx.astype(int)-1)//10,24),weights=nrw,minlength=25)
        tau_ref=sd*np.sqrt(1.5)
        tilted_w=nrw*np.exp(-lam*lam*nrx/(2*tau_ref))
        nt_tilt=np.bincount(np.minimum((nrx.astype(int)-1)//10,24),weights=tilted_w,minlength=25)
        models={"empirical_near_equal_tilt":pnorm(nt_tilt+.5),"empirical_cell_independent":pnorm(dt+.5),"empirical_cell_time_mark":pnorm(dt+.5),
                "empirical_near_equal":pnorm(nt+.5),"gamma_near_equal":mass(gammainc(mu*mu/sd**2,EDGES*mu/sd**2)),
                "gamma_cell":mass(gammainc(muc*muc/sdc**2,EDGES*muc/sdc**2))}
        for kind in ("fixed","twopoint","uniform"):
            for label,drift in (("tilted",lam),("zero_drift",0)):
                v=brown(mu,sd,skew,drift,kind)
                if v is not None:models[f"brownian_{kind}_{label}"]=v
        param.append(dict(control=ctrl,band=band,gap=gap,training_board=int(nb),white_probability=p,lambda_drift=lam,near_mu=mu,near_sd=sd,near_skew=skew,cell_mu=muc,cell_sd=sdc,uniform_available="brownian_uniform_tilted" in models))
        ca=compact(a);pboard=(nb+.5)/(a.sum()+1)
        non=pnorm(ca[:,2:]+.5)
        for m in ("oct","sep"):
            b=data[m].get(k)
            if b is None or board(b).sum()==0:continue
            B=board(b);C=compact(b);N=B.sum()
            for name,d in models.items():
                pm=p_t if name=="empirical_cell_time_mark" else np.repeat(p,25)
                joint=d[:,None]*np.column_stack([1-pm,pm])
                full=np.column_stack([pboard*joint,(1-pboard)*non])
                for eps in (1e-6,1e-3):
                    j=smooth(joint,eps);f=smooth(full,eps)
                    result.append(dict(month=m,band=band,gap=gap,model=name,epsilon=eps,n_board=int(N),n_all=int(C.sum()),
                        board_nll=nll(B,j),full_nll=nll(C,f),duration_nll=nll(B.sum(axis=1),j.sum(axis=1)),
                        duration_w1_bins=float(abs(np.cumsum(pnorm(B.sum(axis=1)))-np.cumsum(j.sum(axis=1))).sum()),
                        zero_probability_observations=int(B[joint==0].sum())))
            # Calibration of mean response & drift-predicted time trend
            t0=pnorm(B.sum(axis=1));t1=np.arange(25)@t0
            cal.append(dict(month=m,band=band,gap=gap,n=int(N),white_observed=B[:,1].sum()/N,
                white_predicted=p,mean_observed_bin=t1,mean_nov_near_bin=np.arange(25)@pnorm(nt),
                mu_observed=exact[m][band,gap][0],mu_nov_near=mu,mu_nov_cell=muc,
                mu_fixed_drift=mu+tau_ref*(np.tanh(lam)/lam-1) if lam!=0 else mu,
                mu_two_point_drift=mu+sd*(15*skew/16)**(1/3)*(np.tanh(lam)/lam-1) if lam!=0 and skew>0 else mu,
                lambda_drift=lam,
                mean_brownian_tilted_bin=np.arange(25)@models["brownian_twopoint_tilted"] if "brownian_twopoint_tilted" in models else np.nan,
                mean_brownian_zero_bin=np.arange(25)@models["brownian_twopoint_zero_drift"] if "brownian_twopoint_zero_drift" in models else np.nan))
    for m in ("oct","sep"):
        for ctrl in sorted({k[0] for k in data[m]}):
            for label,S in (("information",support),("joint",bsupport)):
                if label=="joint" and ctrl!=CONTROL:continue
                z={k:a for k,a in data[m].items() if k[0]==ctrl}
                cov.append(dict(month=m,control=ctrl,analysis=label,total=sum(a.sum() for a in z.values()),included=sum(a.sum() for k,a in z.items() if k in S),cells=sum(k in S for k in z),all_cells=len(z)))
    r=pd.DataFrame(result);i=pd.DataFrame(info);cv=pd.DataFrame(cov);P=pd.DataFrame(param)
    r.to_csv(out/"joint_cells.csv",index=False);i.to_csv(out/"information_cells.csv",index=False);cv.to_csv(out/"coverage.csv",index=False)
    P.to_csv(out/"parameters.csv",index=False);pd.DataFrame(cal).to_csv(out/"calibration.csv",index=False)
    # Primary all-model comparison, on cells with every candidate. Secondary all feasible.
    keys=["month","band","gap","epsilon"];mx=r.model.nunique()
    common=r.groupby(keys).model.nunique();common=common[common==mx].reset_index()[keys]
    summ=[]
    for label,z in (("available",r),("all_models",r.merge(common,on=keys))):
        for (month,eps,model),q in z.groupby(["month","epsilon","model"]):
            summ.append(dict(support=label,month=month,epsilon=eps,model=model,cells=len(q),n_board=q.n_board.sum(),n_all=q.n_all.sum(),
                board_nll=np.average(q.board_nll,weights=q.n_board),full_nll=np.average(q.full_nll,weights=q.n_all),
                duration_nll=np.average(q.duration_nll,weights=q.n_board),duration_w1_bins=np.average(q.duration_w1_bins,weights=q.n_board),
                zero_probability_observations=q.zero_probability_observations.sum()))
    s=pd.DataFrame(summ);s.to_csv(out/"joint_summary.csv",index=False)
    si=[]
    for group in (["month"],["month","control"],["month","control","band"]):
        for key,z in i.groupby(group):
            key=key if isinstance(key,tuple) else (key,)
            si.append(dict(**dict(zip(group,key)),level=len(group),n=z.n.sum(),cells=len(z),**{c:np.average(z[c],weights=z.n) for c in ("constant","time","cause","time_cause","unconditional_time_gain","within_cause_time_gain")}))
    pd.DataFrame(si).to_csv(out/"information_summary.csv",index=False)
    print("JOINT",s[(s.support=="all_models")&(s.epsilon==1e-6)].to_string(index=False),flush=True)
    print("INFO",pd.DataFrame(si).query("level==1").to_string(index=False),flush=True)
    ca=pd.DataFrame(cal);ca["abs_gap"]=abs(ca.gap+np.where(ca.gap.between(-200,199),12.5,25))
    ca["gap_range"]=pd.cut(ca.abs_gap,[0,50,100,200,400],right=False)
    meanrows=[]
    for (m,g),z in ca.groupby(["month","gap_range"],observed=True):
        row=dict(month=m,gap_range=str(g),n=int(z.n.sum()),cells=len(z))
        for name in ("mu_nov_near","mu_nov_cell","mu_fixed_drift","mu_two_point_drift"):
            dif=z[name]-z.mu_observed
            row[name+"_mae"]=np.average(abs(dif),weights=z.n)
            row[name+"_bias"]=np.average(dif,weights=z.n)
        row["actual_change_from_near"]=np.average(z.mu_observed-z.mu_nov_near,weights=z.n)
        row["predicted_fixed_change_from_near"]=np.average(z.mu_fixed_drift-z.mu_nov_near,weights=z.n)
        meanrows.append(row)
    pd.DataFrame(meanrows).to_csv(out/"mean_calibration_summary.csv",index=False)


def test():
    z=np.linspace(0,30,200001)
    for l in (0,.1,.7,1.5,3):
        f=drift_cdf(z,l);assert np.all(np.diff(f)>=-1e-10) and f[-1]>1-1e-12
        mean=np.trapezoid(1-f,z);expected=np.tanh(l)/l if l else 1
        assert abs(mean-expected)<1e-7,(l,mean,expected)
    # lambda=0 continuity known moments
    f=drift_cdf(z,0);assert abs(np.trapezoid(3*z*z*(1-f),z)-61/15)<1e-7
    print("drift CDF normalization, monotonicity and five analytical mean checks passed",flush=True)
if __name__=="__main__":
    test()
    if len(sys.argv)>1:main(Path(sys.argv[1]),Path(sys.argv[2]))
