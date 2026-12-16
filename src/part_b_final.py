"""Final November discovery model and frozen transfer evaluator.
Discrete competing hazards + low-dimensional winner mark. No new archive.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit,logsumexp
from scipy.optimize import minimize
from competing_relaxation import CONTROLS,CAUSES,J,T,mark_data,covars,nll,prep
from joint_tilt import midpoint
from outcome_coupling import fit
from competing_relaxation import features as old_features

MODES=("constant","single","two","flexible")
PAIRS=[(a,b) for a in (5.,10.,20.,30.) for b in (20.,40.,60.,100.) if b>=1.75*a]
SINGLES=[(a,) for a in (5.,10.,20.,40.,80.)]
RIDGE=1e-6

def sha(p):
    with open(p,"rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def code_hashes():
    return {f:sha(Path(__file__).parent/f) for f in ("part_b_final.py","competing_relaxation.py","joint_tilt.py","outcome_coupling.py")}
def mark_features(x,mode,taus=()):
    if mode=="flexible":return old_features(x,"flexible")
    base=old_features(x,"constant")
    r,g,t,L,I,C,K,_=covars(x)
    A=np.column_stack((np.ones(len(r)),r,L,I,C,C*r[:,None]))
    return np.column_stack([base]+[A*(g*(1-np.exp(-t/tau)))[:,None] for tau in taus])
def fit_mark(x,w,n,mode,taus=()):
    X=mark_features(x,mode,taus);N=n.sum()
    scale=np.maximum(np.sqrt((n[:,None]*X**2).sum(axis=0)/N),1e-4)
    X=X/scale
    def fun(b):
        v=X@b
        loss=(np.dot(w,np.logaddexp(0,-v))+np.dot(n-w,np.logaddexp(0,v)))/N
        grad=X.T@(n*expit(v)-w)/N
        return loss+RIDGE*np.dot(b,b)/2,grad+RIDGE*b
    res=minimize(fun,np.zeros(X.shape[1]),jac=True,method="L-BFGS-B",options=dict(ftol=1e-12,gtol=1e-7,maxiter=1500,maxls=50))
    if not np.isfinite(res.fun) or np.max(abs(fun(res.x)[1]))>3e-5:raise RuntimeError("mark optimization "+str(res.message))
    return res.x/scale
def choose_mark(x,w,n,mode):
    if mode not in ("single","two"):return (),fit_mark(x,w,n,mode),[]
    valid=np.isin(x[:,1],np.unique(x[:,1])[1::3])
    scores=[]
    for taus in SINGLES if mode=="single" else PAIRS:
        b=fit_mark(x[~valid],w[~valid],n[~valid],mode,taus)
        score=nll(expit(mark_features(x[valid],mode,taus)@b),w[valid],n[valid])/n[valid].sum()
        scores.append((score,taus))
    scores.sort()
    taus=scores[0][1]
    return taus,fit_mark(x,w,n,mode,taus),scores

def hazard_design(rows):
    x=[]
    for row in rows:
        c=CONTROLS.index(row["control"]);r=(row["band"]+100-1700)/500;g=row["g"]/4
        K=np.array([c==k for k in range(1,6)],float)
        for j,t in enumerate(T):
            z=(t-33)/30
            # Time-specific intercept, smooth rating/control/gap effects with time interactions.
            H=np.array([z,max(z,0),max(z-1,0),np.log(t/33)])
            base=np.r_[r,r*r,max(r,0),g,g*g,K]
            x.append(np.r_[np.eye(J)[j],base,np.outer(H,base).ravel()])
    return np.asarray(x)
def hazard_data(rows):
    X=hazard_design(rows)
    events=np.asarray([r["n"].sum(axis=2) for r in rows])
    at=np.cumsum(events.sum(axis=2)[:,::-1],axis=1)[:,::-1]
    survive=at-events.sum(axis=2)
    Y=np.concatenate([events,survive[:,:,None]],axis=2).reshape(-1,6)
    return X,Y
def fit_hazard(rows):
    X,Y=hazard_data(rows);n=Y.sum(axis=1);N=n.sum()
    sc=np.maximum(np.sqrt((n[:,None]*X**2).sum(axis=0)/N),1e-4);X=X/sc
    d=X.shape[1]
    # Last category = continue. In final overflow, predict causes conditional on termination.
    final=np.arange(len(X))%J==J-1
    def fn(b):
        B=b.reshape(d,5)
        e=np.column_stack([X@B,np.zeros(len(X))])
        e[final,5]=-1e6
        lp=e-logsumexp(e,axis=1,keepdims=True)
        loss=-np.sum(Y*lp)/N+RIDGE*np.dot(b,b)/2
        grad=(X.T@(np.exp(lp[:,:5])*n[:,None]-Y[:,:5])/N).ravel()+RIDGE*b
        return loss,grad
    res=minimize(fn,np.zeros(d*5),jac=True,method="L-BFGS-B",options=dict(ftol=1e-12,gtol=1e-7,maxiter=1500,maxls=50))
    if not np.isfinite(res.fun) or np.max(abs(fn(res.x)[1]))>3e-5:raise RuntimeError("hazard "+str(res.message))
    return res.x.reshape(d,5)/sc[:,None]
def hazard_predict(rows,B):
    X=hazard_design(rows)
    e=np.column_stack([X@B,np.zeros(len(X))]).reshape(-1,J,6)
    e[:,-1,5]=-1e6
    p=np.exp(e-logsumexp(e,axis=2,keepdims=True))
    surv=np.concatenate([np.ones((len(rows),1)),np.cumprod(p[:,:-1,5],axis=1)],axis=1)
    out=surv[:,:,None]*p[:,:,:5]
    if not np.allclose(out.sum(axis=(1,2)),1):raise ValueError("hazard normalization")
    return out
def empirical(train,test):
    pooled={}
    for r in train:
        key=(r["control"],r["band"]);pooled[key]=pooled.get(key,0)+r["n"].sum(axis=2)
    p=[]
    for r in test:
        key=(r["control"],r["band"])
        if key not in pooled:
            # interpolate missing rating-band empirical distribution using closest training band.
            near=min((k for k in pooled if k[0]==key[0]),key=lambda k:abs(k[1]-key[1]))
            key=near
        z=pooled[key]+.5;p.append(z/z.sum())
    return np.asarray(p)
def mark_grid(rows,b,mode,taus):
    x=np.array([[CONTROLS.index(r["control"]),r["band"],r["g"],j,c] for r in rows for j in range(J) for c in (0,1,3)])
    return expit(mark_features(x,mode,taus)@b).reshape(len(rows),J,3)
def score(rows,p,q):
    n=np.asarray([r["n"] for r in rows]);a=n.sum(axis=3);v=n[:,:,[0,1,3],:]
    pm=p.sum(axis=2);N=int(n.sum());D=int(v.sum())
    dur=float(-np.sum(a.sum(axis=2)*np.log(np.maximum(pm,1e-300))))/N
    cause=float(-np.sum(a*np.log(np.maximum(p/pm[:,:,None],1e-300))))/N
    mark=nll(q,v[:,:,:,1],v.sum(axis=3))/D
    return dict(n=N,decisive=D,duration=dur,cause=cause,mark=mark,joint=dur+cause+D/N*mark)
def interval_rows(rows,b,mode,taus):
    # No slope fitted to target for predictions; empirical estimates use matched gap support.
    out=[]
    for ctrl,band in sorted({(r["control"],r["band"]) for r in rows}):
        a=[r for r in rows if r["control"]==ctrl and r["band"]==band]
        g=np.array([r["g"] for r in a]);n=np.asarray([r["n"] for r in a])
        for c in (0,1,3):
            for j,k in ((2,5),(3,9),(5,9)):
                # retain cells with adequate cause-specific sample at both times
                ok=(n[:,[j,k],c,:].sum(axis=2)>=100).all(axis=1)
                ok=np.array([ok[i] and np.any(ok&np.isclose(g,-v)) for i,v in enumerate(g)])
                if ok.sum()<6:continue
                gg=g[ok];v=n[ok,:,c,:]
                X=np.column_stack((np.ones(len(gg)),gg))
                observed=[]
                for i in (j,k):
                    coef,_=fit(X,v[:,i,1],v[:,i,:].sum(axis=1));observed.append(coef[1])
                x=np.array([[CONTROLS.index(ctrl),band,g0,i,c] for i in (j,k) for g0 in (0,1)])
                z=mark_features(x,mode,taus)@b
                pred=(z[3]-z[2])-(z[1]-z[0])
                out.append(dict(control=ctrl,band=band,cause=CAUSES[c],t1=int(T[j]),t2=int(T[k]),observed=observed[1]-observed[0],predicted=float(pred),weight=int(v[:,[j,k],:].sum())))
    return out
def support(rows):
    return [[r["control"],r["band"],r["g"]] for r in rows]
def all_target(h,keys):
    # Use only training-defined support; no target count filtering for score.
    d=h[h.cause.isin(CAUSES[:3]+("clock",))&h.result.isin(("1-0","0-1","1/2-1/2"))&(h.gap>=-400)&(h.gap<400)].copy()
    d["band"]=d.rating//200*200;d["moves"]=(d.plies+1)//2
    d=d[d.moves>=1].copy();den=int(d["count"].sum())
    d["j"]=np.minimum((d.moves-1)//5,J-1);d["c"]=d.cause.replace({"clock":"clock_win"})
    d.loc[(d.cause=="clock")&(d.result=="1/2-1/2"),"c"]="clock_draw"
    d["y"]=(d.result=="1-0").astype(int);d["g"]=midpoint(d.gap.to_numpy())
    want={tuple(k) for k in keys};rows=[]
    for (ctrl,band,g),a in d.groupby(["control","band","g"]):
        if (ctrl,int(band),float(g)) not in want:continue
        n=np.zeros((J,5,2));np.add.at(n,(a.j.to_numpy(),np.array([CAUSES.index(c) for c in a.c]),a.y.to_numpy()),a["count"].to_numpy())
        rows.append(dict(control=ctrl,band=int(band),g=float(g),n=n))
    if not rows:raise ValueError("No target overlap")
    return rows,den
def main():
    action=sys.argv[1];p=Path(sys.argv[2]);out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
    manifest=json.loads((p/"checkpoint_manifest.json").read_text())
    assert manifest["compressed_sha256"]==(p/"stream.sha256").read_text().split()[0]
    h=pd.read_csv(p/"extended_hist.csv")
    if action=="evaluate":
        frozen=json.loads(Path(sys.argv[4]).read_text())
        assert frozen["code"]==code_hashes() and frozen["source"]["compressed_sha256"]!=manifest["compressed_sha256"]
        rows,den=all_target(h,frozen["support"])
        hp=hazard_predict(rows,np.array(frozen["hazard"]))
        pool={tuple(x["key"]):np.array(x["p"]) for x in frozen["empirical"]}
        ep=np.array([pool[(r["control"],r["band"])] for r in rows])
        metrics=[];intervals=[]
        for mode,par in frozen["marks"].items():
            b=np.array(par["b"]);taus=par["taus"];q=mark_grid(rows,b,mode,taus)
            for label,pred in (("hazard",hp),("empirical",ep)):metrics.append(dict(mode=mode,baseline=label,**score(rows,pred,q)))
            intervals.extend(dict(mode=mode,**v) for v in interval_rows(rows,b,mode,taus))
        df=pd.DataFrame(metrics);df["coverage"]=df.n/den
        df.to_csv(out/"target_scores.csv",index=False);pd.DataFrame(intervals).to_csv(out/"target_intervals.csv",index=False)
        print(df.to_string(index=False));return
    rows,zero=prep(h);bands=sorted({r["band"] for r in rows})
    records=[];intervals=[];profiles=[]
    for split in ("gap","rating"):
        for fold in (0,1):
            def test(r):return r["fold"]==fold if split=="gap" else bands.index(r["band"])%2==fold
            tr=[r for r in rows if not test(r)];te=[r for r in rows if test(r)]
            x,w,n=mark_data(tr)
            H=fit_hazard(tr);hp=hazard_predict(te,H);ep=empirical(tr,te)
            for mode in MODES:
                taus,b,pr=choose_mark(x,w,n,mode)
                profiles.extend(dict(split=split,fold=fold,mode=mode,taus=str(t),loss=v) for v,t in pr)
                q=mark_grid(te,b,mode,taus)
                for label,pred in (("hazard",hp),("empirical",ep)):
                    records.append(dict(split=split,fold=fold,mode=mode,baseline=label,taus=str(taus),**score(te,pred,q)))
                if split=="rating":intervals.extend(dict(mode=mode,fold=fold,**v) for v in interval_rows(te,b,mode,taus))
                print("FIT",split,fold,mode,taus,records[-2],flush=True)
    df=pd.DataFrame(records);df.to_csv(out/"final_cv.csv",index=False)
    pd.DataFrame(profiles).to_csv(out/"timescale_profiles.csv",index=False)
    iv=pd.DataFrame(intervals);iv.to_csv(out/"interval_cv.csv",index=False)
    summary=[]
    for key,a in df.groupby(["split","mode","baseline"]):
        summary.append(dict(split=key[0],mode=key[1],baseline=key[2],n=int(a.n.sum()),**{k:np.average(a[k],weights=a.decisive if k=="mark" else a.n) for k in ("duration","cause","mark","joint")}))
    s=pd.DataFrame(summary);s.to_csv(out/"final_summary.csv",index=False);print(s.to_string(index=False))
    if not iv.empty:
        iv["error"]=abs(iv.observed-iv.predicted);iv["sign"]=np.sign(iv.observed)==np.sign(iv.predicted)
        summary2=[]
        for mode,a in iv.groupby("mode"):
            summary2.append(dict(mode=mode,mae=np.average(a.error,weights=a.weight),sign=np.average(a.sign,weights=a.weight),cells=len(a)))
        print("INTERVALS",pd.DataFrame(summary2).to_string(index=False))
        pd.DataFrame(summary2).to_csv(out/"interval_summary.csv",index=False)
    # Fit every prespecified candidate on all November, not a selection on unseen data.
    x,w,n=mark_data(rows);H=fit_hazard(rows);marks={}
    for mode in MODES:
        taus,b,pr=choose_mark(x,w,n,mode);marks[mode]=dict(taus=taus,b=b.tolist())
        print("FROZEN",mode,taus,flush=True)
    pool={}
    for r in rows:
        key=(r["control"],r["band"]);pool[key]=pool.get(key,0)+r["n"].sum(axis=2)
    frozen=dict(schema=1,source=manifest,code=code_hashes(),support=support(rows),hazard=H.tolist(),marks=marks,empirical=[dict(key=k,p=((v+.5)/(v+.5).sum()).tolist()) for k,v in pool.items()],excluded_zero=zero)
    f=out/"part_b_frozen.json";f.write_text(json.dumps(frozen,sort_keys=True,indent=2));print("FROZEN SHA256",sha(f))
if __name__=="__main__":main()
