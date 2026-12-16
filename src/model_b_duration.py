"""Normalized exponential tilt of an interpolated empirical termination law.
Development only on October and November, conditional on A's fixed support.
"""
import sys,json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.special import logsumexp
from scipy.optimize import minimize
from model_b import rowkey,merge_rows,check_source,empirical_hazard
from model_b_smooth import laplacian
from part_b_final import all_target,fit_hazard,hazard_predict,sha
from competing_relaxation import CONTROLS,J
SETTINGS={"tilt_weak":(3,100.,500.,500.),"tilt_medium":(3,300.,2000.,2000.),"tilt_strong":(3,1000.,8000.,8000.)}
def nodes_for(support):
    return sorted({(CONTROLS.index(c),int(b),j,k) for c,b,g in support for j in range(J) for k in range(5)})
def pool_counts(rows):
    p={}
    for r in rows:
        k=rowkey(r)[:2];p[k]=p.get(k,0)+r["n"].sum(axis=2)
    return p
def reference(pool,rows):
    cache={}
    for r in rows:
        c,b=rowkey(r)[:2]
        if (c,b) in cache:continue
        bands=sorted(k[1] for k in pool if k[0]==c)
        if not bands:raise ValueError("Missing training control")
        lo=max([v for v in bands if v<=b],default=bands[0])
        hi=min([v for v in bands if v>=b],default=bands[-1])
        z=pool[c,lo]+.5;lp=np.log(z/z.sum())
        if hi!=lo:
            z=pool[c,hi]+.5;v=(b-lo)/(hi-lo)
            lp=(1-v)*lp+v*np.log(z/z.sum())
        cache[c,b]=np.exp(lp-logsumexp(lp))
    return np.array([cache[rowkey(r)[:2]] for r in rows])
def design(rows,nodes):
    ix={k:i for i,k in enumerate(nodes)}
    ids=[];values=[]
    for r in rows:
        c,b,g=rowkey(r);c=CONTROLS.index(c);g=g/4
        for j in range(J):
            for k in range(5):
                ids.append(ix[c,b,j,k]);values.append([1.,g,g*g])
    ids=np.array(ids);v=np.array(values)
    return sparse.csr_matrix((v.ravel(),(np.repeat(np.arange(len(ids)),3),(ids[:,None]*3+np.arange(3)).ravel())),shape=(len(ids),len(nodes)*3))
def tilt_fit(rows,pool,nodes,setting):
    a=np.array([r["n"].sum(axis=2) for r in rows]).reshape(len(rows),-1);n=a.sum(axis=1)
    lp=np.log(reference(pool,rows)).reshape(len(rows),-1)
    X=design(rows,nodes);P=laplacian(nodes,*setting[1:],3)
    diag=np.asarray(X.power(2).T@(n[:,None]*np.exp(lp)).ravel()).ravel()+P.diagonal()
    sc=1/np.sqrt(np.maximum(diag,1.));D=sparse.diags(sc);X=X@D;P=D@P@D
    N=len(sc);base=-np.sum(a*lp)
    def fun(z):
        v=lp+(X@z).reshape(a.shape);l=v-logsumexp(v,axis=1,keepdims=True)
        loss=-np.sum(a*l)-base+.5*z@(P@z)
        grad=X.T@(n[:,None]*np.exp(l)-a).ravel()+P@z
        return loss/N,np.asarray(grad).ravel()/N
    opt=minimize(fun,np.zeros(N),jac=True,method="L-BFGS-B",options=dict(ftol=1e-13,gtol=1e-8,maxiter=1500,maxls=50))
    err=np.max(abs(fun(opt.x)[1]))
    if not np.isfinite(opt.fun) or err>2e-5:raise RuntimeError(f"tilt: {opt.message}, grad={err}")
    return sc*opt.x
def tilt_predict(rows,pool,nodes,b):
    z=np.log(reference(pool,rows))+(design(rows,nodes)@b).reshape(len(rows),J,5)
    p=np.exp(z-logsumexp(z,axis=(1,2),keepdims=True))
    assert np.allclose(p.sum(axis=(1,2)),1)
    return p
def metrics(rows,p):
    a=np.array([r["n"].sum(axis=2) for r in rows]);N=a.sum();pm=p.sum(axis=2)
    dur=-np.sum(a.sum(axis=2)*np.log(np.maximum(pm,1e-300)))/N
    cause=-np.sum(a*np.log(np.maximum(p/pm[:,:,None],1e-300)))/N
    return dict(n=int(N),duration=float(dur),cause=float(cause),duration_cause=float(dur+cause))
def fold(name,tr,te,nodes,records):
    pool=pool_counts(tr);ps={"parametric_A":hazard_predict(te,fit_hazard(tr)),"nearest_empirical":empirical_hazard(tr,te,0),"interpolated_empirical":reference(pool,te)}
    for k in (1000,10000,100000):ps["gap_shrink_"+str(k)]=empirical_hazard(tr,te,k)
    for mode,setting in SETTINGS.items():
        b=tilt_fit(tr,pool,nodes,setting);ps[mode]=tilt_predict(te,pool,nodes,b)
    for mode,p in ps.items():
        v=metrics(te,p);records.append(dict(split=name,model=mode,**v));print("DURATION",name,mode,v,flush=True)
def main():
    nov,octo,out,af=map(Path,sys.argv[1:5]);out.mkdir(parents=True,exist_ok=True)
    sources=[check_source(nov,"6e38c29d29932374257debcf3cf8aab1c19d4aa4f5cccb798a370b9771530774"),check_source(octo,"043906ebfade1bfeb7c00087590fac505370936c028525e4722e2dbd4986ae86")]
    assert sha(af)=="78fcb0d070a730161ff6eb96f58ba3bd0db12b67bcfc1e2c541473d84d82ad9f"
    A=json.loads(af.read_text());support=A["support"];nodes=nodes_for(support)
    nr,_=all_target(pd.read_csv(nov/"extended_hist.csv"),support);orr,_=all_target(pd.read_csv(octo/"extended_hist.csv"),support)
    assert {rowkey(r) for r in nr}=={rowkey(r) for r in orr}=={tuple(k) for k in support}
    pooled=merge_rows(nr,orr);bands=sorted({r["band"] for r in pooled})
    mag={}
    for r in pooled:mag.setdefault(rowkey(r)[:2],set()).add(abs(r["g"]))
    def gf(r):return sorted(mag[rowkey(r)[:2]]).index(abs(r["g"]))%2
    records=[]
    fold("nov_to_oct",nr,orr,nodes,records);fold("oct_to_nov",orr,nr,nodes,records)
    for typ in ("rating","gap"):
        for f in (0,1):
            def test(r):return bands.index(r["band"])%2==f if typ=="rating" else gf(r)==f
            fold(typ+"_"+str(f),[r for r in pooled if not test(r)],[r for r in pooled if test(r)],nodes,records)
    df=pd.DataFrame(records);df.to_csv(out/"duration_cv.csv",index=False)
    df["type"]=df.split.map(lambda x:"month" if "_to_" in x else x.split("_")[0])
    s=df.groupby(["type","model"])[["duration","cause","duration_cause"]].mean()
    s.to_csv(out/"duration_summary.csv");print(s.to_string(),flush=True)
    pool=pool_counts(pooled);fits={m:dict(setting=v,coefficients=tilt_fit(pooled,pool,nodes,v).tolist()) for m,v in SETTINGS.items()}
    frozen=dict(schema=1,sources=sources,original_sha=sha(af),support=support,nodes=nodes,pool=[dict(key=k,n=v.tolist()) for k,v in pool.items()],models=fits,code_sha=sha(__file__))
    f=out/"duration_candidates.json";f.write_text(json.dumps(frozen,sort_keys=True,separators=(",",":")));print("DURATION CANDIDATE SHA",sha(f),flush=True)
if __name__=="__main__":main()
