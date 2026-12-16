"""Penalized residual field on the rating-duration lattice.
Development exclusively on November and October. No changes to Model A.
"""
import sys,json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.special import expit,logit
from scipy.optimize import minimize
from model_b import (SPECS,features,fit_mark,grid,merge_rows,rowkey,check_source,
                     empirical_hazard,empirical_mark,interval_grid)
from part_b_final import all_target,score,sha,fit_hazard,hazard_predict
from competing_relaxation import CONTROLS,CAUSES,J,T,mark_data

# Fixed candidate strengths in effective games. Residual gap coordinate = g/4.
# Nodes independent across control and cause. Nearest rating/time neighbors.
SETTINGS={
    "B_local_affine":(2,100.,0.,0.),
    "B_smooth_affine_weak":(2,100.,500.,500.),
    "B_smooth_affine":(2,300.,2000.,2000.),
    "B_smooth_affine_strong":(2,1000.,8000.,8000.),
    "B_smooth_cubic":(4,300.,2000.,2000.),
    "B_smooth_cubic_weak":(4,100.,500.,500.)
}
BASE=SPECS["B_clock_slow"]
def make_nodes(support):
    return sorted({(CONTROLS.index(c),int(b),j,k) for c,b,g in support for j in range(J) for k in (0,1,3)})
def design(x,nodes,d):
    idx={v:i for i,v in enumerate(nodes)}
    ids=np.array([idx[(int(c),int(b),int(j),int(k))] for c,b,g,j,k in x])
    g=x[:,2]/4
    v=np.column_stack([g**p for p in range(d)])
    return sparse.csr_matrix((v.ravel(),(np.repeat(np.arange(len(x)),d),(ids[:,None]*d+np.arange(d)).ravel())),shape=(len(x),len(nodes)*d))
def laplacian(nodes,lam,lt,lr,d):
    ix={k:i for i,k in enumerate(nodes)}
    edges=[]
    for i,(c,b,t,k) in enumerate(nodes):
        # Tail is an overflow category, not an ordinary duration point.
        for q,v in [((c,b,t+1,k),lt if t<J-2 else 0.),((c,b+200,t,k),lr)]:
            if q in ix and v>0:edges.append((i,ix[q],v))
    if edges:
        a,b,w=map(np.asarray,zip(*edges));a=a.astype(int);b=b.astype(int)
        L=sparse.coo_matrix((np.r_[w,w,-w,-w],(np.r_[a,b,a,b],np.r_[a,b,b,a])),shape=(len(nodes),len(nodes))).tocsr()
    else:L=sparse.csr_matrix((len(nodes),len(nodes)))
    # Extra shrinkage on high powers of gap. All coefficients positive ridge.
    return sparse.kron(L+lam*sparse.eye(len(nodes)),sparse.diags([1.,1.,4.,4.][:d]),format="csr")
def residual_fit(x,w,n,offset,nodes,setting):
    d,lam,lt,lr=setting
    X=design(x,nodes,d);P=laplacian(nodes,lam,lt,lr,d)
    p=expit(offset)
    diag=np.asarray(X.power(2).T@(n*p*(1-p))).ravel()+P.diagonal()
    sc=1/np.sqrt(np.maximum(diag,1.))
    # Whiten by diagonal Hessian; objective normalized by parameter count
    # rather than total games to avoid stopping on tiny per-game gradients.
    X=X@sparse.diags(sc);P=sparse.diags(sc)@P@sparse.diags(sc)
    N=len(sc)
    base=np.sum(w*np.logaddexp(0,-offset)+(n-w)*np.logaddexp(0,offset))
    def fun(z):
        v=offset+X@z
        loss=np.sum(w*np.logaddexp(0,-v)+(n-w)*np.logaddexp(0,v))-base
        grad=X.T@(n*expit(v)-w)+P@z
        return (loss+.5*z@(P@z))/N,np.asarray(grad).ravel()/N
    res=minimize(fun,np.zeros(N),jac=True,method="L-BFGS-B",options=dict(ftol=1e-13,gtol=1e-8,maxiter=1200,maxls=50))
    err=np.max(abs(fun(res.x)[1]))
    if not np.isfinite(res.fun) or err>2e-5:raise RuntimeError(f"residual fit: {res.message}, grad={err}")
    return sc*res.x
def lattice_grid(rows,b,nodes,delta,setting):
    x=np.array([[CONTROLS.index(r["control"]),r["band"],r["g"],j,c] for r in rows for j in range(J) for c in (0,1,3)])
    return expit(features(x,BASE)@b+design(x,nodes,setting[0])@delta).reshape(len(rows),J,3)
def metrics(name,mode,rows,q,p,records,intervals):
    s=score(rows,p,q)
    iv=interval_grid(rows,q);a=pd.DataFrame(iv)
    mae=np.average(abs(a.observed-a.predicted),weights=a.weight)
    sign=np.average(np.sign(a.observed)==np.sign(a.predicted),weights=a.weight)
    records.append(dict(split=name,model=mode,interval_mae=float(mae),interval_sign=float(sign),**s))
    intervals.extend(dict(split=name,model=mode,**v) for v in iv)
    print("FIT",name,mode,"mark",s["mark"],"mae",mae,"sign",sign,flush=True)
def run_fold(name,train,test,nodes,records,intervals):
    x,w,n=mark_data(train)
    b=fit_mark(x,w,n,BASE);off=features(x,BASE)@b
    p=empirical_hazard(train,test,0)
    q=grid(test,b,BASE)
    metrics(name,"B_clock_slow",test,q,p,records,intervals)
    # Refit A on exactly the same training cohort; separate data-volume control.
    a=fit_mark(x,w,n,SPECS["A_refit"])
    qa=grid(test,a,SPECS["A_refit"])
    metrics(name,"A_refit",test,qa,p,records,intervals)
    for k in (50,200):
        metrics(name,"empirical_"+str(k),test,empirical_mark(train,test,qa,k),p,records,intervals)
    for mode,setting in SETTINGS.items():
        delta=residual_fit(x,w,n,off,nodes,setting)
        metrics(name,mode,test,lattice_grid(test,b,nodes,delta,setting),p,records,intervals)
def main():
    nov,octo,out,af=map(Path,sys.argv[1:5]);out.mkdir(parents=True,exist_ok=True)
    sources=[check_source(nov,"6e38c29d29932374257debcf3cf8aab1c19d4aa4f5cccb798a370b9771530774"),check_source(octo,"043906ebfade1bfeb7c00087590fac505370936c028525e4722e2dbd4986ae86")]
    assert sha(af)=="78fcb0d070a730161ff6eb96f58ba3bd0db12b67bcfc1e2c541473d84d82ad9f"
    A=json.loads(af.read_text());support=A["support"]
    nodes=make_nodes(support)
    nr,_=all_target(pd.read_csv(nov/"extended_hist.csv"),support);orr,_=all_target(pd.read_csv(octo/"extended_hist.csv"),support)
    assert {rowkey(r) for r in nr}=={rowkey(r) for r in orr}=={tuple(k) for k in support}
    pooled=merge_rows(nr,orr);bands=sorted({r["band"] for r in pooled})
    # Gap split pairs both signs, independent of target frequencies.
    mag={}
    for r in pooled:mag.setdefault(rowkey(r)[:2],set()).add(abs(r["g"]))
    def gapfold(r):return sorted(mag[rowkey(r)[:2]]).index(abs(r["g"]))%2
    rec=[];iv=[]
    run_fold("nov_to_oct",nr,orr,nodes,rec,iv);run_fold("oct_to_nov",orr,nr,nodes,rec,iv)
    for typ in ("rating","gap"):
        for fold in (0,1):
            def test(r):return (bands.index(r["band"])%2==fold) if typ=="rating" else (gapfold(r)==fold)
            run_fold(typ+"_"+str(fold),[r for r in pooled if not test(r)],[r for r in pooled if test(r)],nodes,rec,iv)
    df=pd.DataFrame(rec);df.to_csv(out/"smooth_cv.csv",index=False)
    pd.DataFrame(iv).to_csv(out/"smooth_intervals.csv",index=False)
    df["type"]=df.split.map(lambda x:"month" if "_to_" in x else x.split("_")[0])
    s=df.groupby(["type","model"])[["mark","interval_mae","interval_sign"]].mean()
    s.to_csv(out/"smooth_summary.csv");print(s.to_string(),flush=True)
    x,w,n=mark_data(pooled);b=fit_mark(x,w,n,BASE);off=features(x,BASE)@b
    fields={}
    for mode,setting in SETTINGS.items():
        fields[mode]=dict(setting=setting,delta=residual_fit(x,w,n,off,nodes,setting).tolist())
    F=dict(schema=1,sources=sources,original_sha=sha(af),support=support,nodes=nodes,base=BASE,base_coefficients=b.tolist(),fields=fields,code_sha=sha(__file__))
    f=out/"smooth_candidates.json";f.write_text(json.dumps(F,sort_keys=True,separators=(",",":")));print("SMOOTH CANDIDATE SHA",sha(f),flush=True)
if __name__=="__main__":main()
