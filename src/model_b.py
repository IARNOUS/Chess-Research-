"""Model B development: November and October only. Original Model A untouched.
Compare identical-support mark models, clock-rescaled modes, nonlinear amplitudes,
and empirical shrinkage. No September access.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit,logsumexp
from scipy.optimize import minimize
from competing_relaxation import CONTROLS,CAUSES,J,T,mark_data,covars,nll
from part_b_final import all_target,mark_features,fit_hazard,hazard_predict,score,sha
from outcome_coupling import fit

# tau values fixed to A, or three-stage candidate. kL, kC are clock scaling.
# These are candidate models, not yet locked September choices.
SPECS={
    "A_refit":dict(taus=[20.,40.],shape="original",kL=0.,kC=0.),
    "B_curvature":dict(taus=[20.,40.],shape="curved",kL=0.,kC=0.),
    "B_interactions":dict(taus=[20.,40.],shape="interact",kL=0.,kC=0.),
    "B_clock_slow":dict(taus=[20.,40.],shape="interact",kL=.35,kC=.35),
    "B_clock_fast":dict(taus=[20.,40.],shape="interact",kL=.35,kC=-.35),
    "B_clock_inverse":dict(taus=[20.,40.],shape="interact",kL=-.35,kC=.35),
    "B_three":dict(taus=[8.,24.,72.],shape="interact",kL=0.,kC=0.),
    "flexible":dict(taus=[],shape="flexible",kL=0.,kC=0.)
}
RIDGE=1e-6
KEY=["control","band","cause","t1","t2"]
def rowkey(r):return (r["control"],r["band"],r["g"])
def merge_rows(*sets):
    d={}
    for rows in sets:
        for r in rows:
            k=rowkey(r)
            if k not in d:d[k]={**r,"n":r["n"].copy()}
            else:d[k]["n"]+=r["n"]
    return [d[k] for k in sorted(d)]
def features(x,spec):
    if spec["shape"]=="flexible":return mark_features(x,"flexible")
    base=mark_features(x,"constant")
    r,g,t,L,I,C,K,_=covars(x)
    A=np.column_stack((np.ones(len(r)),r,L,I,C,C*r[:,None]))
    if spec["shape"] in ("curved","interact"):
        A=np.column_stack((A,r*r,np.maximum(r,0),C*r[:,None]**2))
    if spec["shape"]=="interact":
        A=np.column_stack((A,r*L,r*I,C*L[:,None],C*I[:,None],K))
    u=t*np.exp(-spec["kL"]*L-spec["kC"]*C[:,1])
    return np.column_stack([base]+[A*(g*(-np.expm1(-u/tau)))[:,None] for tau in spec["taus"]])
def fit_mark(x,w,n,spec):
    X=features(x,spec);N=n.sum()
    sc=np.maximum(np.sqrt((n[:,None]*X**2).sum(axis=0)/N),1e-4);X=X/sc
    def fn(b):
        v=X@b
        loss=(np.dot(w,np.logaddexp(0,-v))+np.dot(n-w,np.logaddexp(0,v)))/N
        grad=X.T@(n*expit(v)-w)/N
        return loss+RIDGE*np.dot(b,b)/2,grad+RIDGE*b
    res=minimize(fn,np.zeros(X.shape[1]),jac=True,method="L-BFGS-B",options=dict(ftol=1e-12,gtol=1e-7,maxiter=2000,maxls=50))
    if not np.isfinite(res.fun) or np.max(abs(fn(res.x)[1]))>3e-5:raise RuntimeError(str(res.message))
    return res.x/sc
def grid(rows,b,spec):
    x=np.array([[CONTROLS.index(r["control"]),r["band"],r["g"],j,c] for r in rows for j in range(J) for c in (0,1,3)])
    return expit(features(x,spec)@b).reshape(len(rows),J,3)
def empirical_hazard(train,test,k):
    # Dirichlet shrinkage to pooled gap-independent distribution at same rating/control.
    # For held-out bands use nearest training band. k is prior effective games.
    pool={};cell={}
    for r in train:
        key=rowkey(r);z=r["n"].sum(axis=2)
        cell[key]=z;pool[key[:2]]=pool.get(key[:2],0)+z
    ans=[]
    for r in test:
        key=rowkey(r);b=key[:2]
        if b not in pool:b=min((v for v in pool if v[0]==key[0]),key=lambda v:abs(v[1]-key[1]))
        z=pool[b]+.5;p=z/z.sum()
        if k>0:
            a=cell.get((*b,key[2]),np.zeros_like(z))
            p=(a+k*p)/(a.sum()+k)
        ans.append(p)
    return np.asarray(ans)
def empirical_mark(train,test,prior,k):
    # Shrink individual observed winner fractions toward a smooth model.
    # Missing covariate cells use prior exactly. No target counts used.
    lookup={rowkey(r):r["n"][:,[0,1,3],:] for r in train}
    ans=[]
    for r,q in zip(test,prior):
        a=lookup.get(rowkey(r))
        ans.append(q if a is None else (a[:,:,1]+k*q)/(a.sum(axis=2)+k))
    return np.asarray(ans)
def interval_grid(rows,q):
    # Same interval support and observed logistic projection as Model A.
    # Also project predicted probabilities on EXACT same gap cells and target
    # design weights; this is an evaluation functional, not model refitting.
    # Parametric marks affine in gap => projection is exactly its slope.
    # Empirical probabilities need the projection to define comparable estimand.
    out=[]
    for ctrl,band in sorted({(r["control"],r["band"]) for r in rows}):
        ix=[i for i,r in enumerate(rows) if (r["control"],r["band"])==(ctrl,band)]
        g=np.array([rows[i]["g"] for i in ix]);n=np.array([rows[i]["n"] for i in ix])
        for ci,c in enumerate((0,1,3)):
            for j,k in ((2,5),(3,9),(5,9)):
                ok=(n[:,[j,k],c,:].sum(axis=2)>=100).all(axis=1)
                ok=np.array([ok[i] and np.any(ok&np.isclose(g,-v)) for i,v in enumerate(g)])
                if ok.sum()<6:continue
                gg=g[ok];v=n[ok,:,c,:];p=q[ix][ok,:,ci]
                X=np.column_stack((np.ones(len(gg)),gg));obs=[];pred=[]
                for i in (j,k):
                    N=v[:,i,:].sum(axis=1)
                    obs.append(fit(X,v[:,i,1],N)[0][1])
                    pred.append(fit(X,N*p[:,i],N)[0][1])
                out.append(dict(control=ctrl,band=band,cause=CAUSES[c],t1=int(T[j]),t2=int(T[k]),observed=obs[1]-obs[0],predicted=pred[1]-pred[0],weight=int(v[:,[j,k],:].sum())))
    return out
def measure(rows,q,p):
    s=score(rows,p,q);return s
def check_source(p,expected):
    m=json.loads((p/"checkpoint_manifest.json").read_text())
    assert m["compressed_sha256"]==expected==(p/"stream.sha256").read_text().split()[0]
    return m
def run_fold(name,train,test,records,intervals,hazards):
    x,w,n=mark_data(train);xt,wt,nt=mark_data(test)
    H=fit_hazard(train);hp=hazard_predict(test,H)
    ps={"hazard":hp,"pool":empirical_hazard(train,test,0)}
    for k in (1000,10000,100000):ps["shrink_"+str(k)]=empirical_hazard(train,test,k)
    qs={};parameters={}
    for mode,spec in SPECS.items():
        b=fit_mark(x,w,n,spec);qs[mode]=grid(test,b,spec);parameters[mode]=b
    for k in (50,200,1000,5000):
        qs["empirical_"+str(k)]=empirical_mark(train,test,qs["A_refit"],k)
    for mode,q in qs.items():
        s=score(test,ps["pool"],q)
        iv=interval_grid(test,q)
        intervals.extend(dict(split=name,model=mode,**v) for v in iv)
        a=pd.DataFrame(iv)
        mae=float(np.average(abs(a.observed-a.predicted),weights=a.weight))
        sign=float(np.average(np.sign(a.observed)==np.sign(a.predicted),weights=a.weight))
        records.append(dict(split=name,model=mode,parameters=len(parameters[mode]) if mode in parameters else -1,interval_mae=mae,interval_sign=sign,**s))
        print("MARK",name,mode,"nll",s["mark"],"mae",mae,"sign",sign,flush=True)
    for mode,p in ps.items():
        s=score(test,p,qs["A_refit"])
        hazards.append(dict(split=name,model=mode,**s))
        print("HAZARD",name,mode,"joint",s["joint"],"duration+cause",s["duration"]+s["cause"],flush=True)
def main():
    nov,octo,out,af=map(Path,sys.argv[1:5]);out.mkdir(parents=True,exist_ok=True)
    manifests=[check_source(nov,"6e38c29d29932374257debcf3cf8aab1c19d4aa4f5cccb798a370b9771530774"),check_source(octo,"043906ebfade1bfeb7c00087590fac505370936c028525e4722e2dbd4986ae86")]
    assert sha(af)=="78fcb0d070a730161ff6eb96f58ba3bd0db12b67bcfc1e2c541473d84d82ad9f"
    A=json.loads(af.read_text());support=A["support"]
    nr,nd=all_target(pd.read_csv(nov/"extended_hist.csv"),support)
    orr,od=all_target(pd.read_csv(octo/"extended_hist.csv"),support)
    common={rowkey(r) for r in nr}&{rowkey(r) for r in orr}
    nr=[r for r in nr if rowkey(r) in common];orr=[r for r in orr if rowkey(r) in common]
    assert len(common)==len(support), "Missing common support"
    pooled=merge_rows(nr,orr);bands=sorted({r["band"] for r in pooled})
    records=[];intervals=[];hazards=[]
    run_fold("nov_to_oct",nr,orr,records,intervals,hazards)
    run_fold("oct_to_nov",orr,nr,records,intervals,hazards)
    for fold in (0,1):
        train=[r for r in pooled if bands.index(r["band"])%2!=fold];test=[r for r in pooled if bands.index(r["band"])%2==fold]
        run_fold("rating_"+str(fold),train,test,records,intervals,hazards)
    df=pd.DataFrame(records);df.to_csv(out/"mark_cv.csv",index=False)
    pd.DataFrame(intervals).to_csv(out/"interval_cv.csv",index=False)
    hd=pd.DataFrame(hazards);hd.to_csv(out/"hazard_cv.csv",index=False)
    # Development summary; selection will explicitly account for interpolation vs transfer.
    for split,sub in (("month",df[df.split.str.contains("_to_")]),("rating",df[df.split.str.startswith("rating")])):
        print("SUMMARY",split,flush=True)
        print(sub.groupby("model")[["mark","interval_mae","interval_sign"]].mean().sort_values("mark").to_string(),flush=True)
    # Fit and retain all candidates, not an automatic selection.
    x,w,n=mark_data(pooled);models={}
    for mode,spec in SPECS.items():
        b=fit_mark(x,w,n,spec);models[mode]=dict(spec=spec,coefficients=b.tolist())
    H=fit_hazard(pooled);pool={}
    for r in pooled:
        k=(r["control"],r["band"]);pool[k]=pool.get(k,0)+r["n"].sum(axis=2)
    frozen=dict(schema=1,sources=manifests,support=support,models=models,hazard=H.tolist(),training_counts=[dict(key=rowkey(r),n=r["n"].tolist()) for r in pooled],original_sha=sha(af),code_sha=sha(__file__))
    p=out/"model_b_candidates.json";p.write_text(json.dumps(frozen,sort_keys=True,separators=(",",":")));print("CANDIDATE SHA",sha(p),flush=True)
if __name__=="__main__":main()
