"""Phase E1 exploratory scaling: archived Part C counts only; no frozen-model changes.

Usage: OPENBLAS_NUM_THREADS=1 python phase_e_scaling.py INPUT_DIR OUTPUT_DIR
Inputs and SHA-256 hashes are pinned in the accompanying report. No raw PGNs.
"""
import hashlib
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit

CAUSES = {0: "checkmate", 1: "normal_decisive_nonmate", 3: "clock_win"}
TIMES = np.arange(13, 49, 5)
KEY = ["control", "band", "cause"]
SCALES = list(itertools.product((-.35, 0., .35), (-.35, 0., .35, .70), (0., .35, .70)))
ANGLES = np.arange(16) * np.pi / 16
MODELS = ["zero_change", "one_mode", "two_unscaled", "two_clock_fixed", "common_unscaled", "common_scaled", "two_scaled"]

def slope(g, counts):
    """Grouped binomial logistic slope and profiled observed Fisher information."""
    x = np.column_stack((np.ones(len(g)), g))
    n = counts.sum(axis=1)
    w = counts[:, 1]
    b = np.zeros(2)
    for _ in range(100):
        p = expit(x @ b)
        info = x.T @ ((n * p * (1-p))[:, None] * x)
        step = np.linalg.solve(info, x.T @ (w - n*p))
        b += step
        if max(abs(step)) < 1e-10:
            break
    else:
        raise RuntimeError("slope did not converge")
    p = expit(x @ b)
    info = x.T @ ((n * p * (1-p))[:, None] * x)
    return b[1], 1 / np.linalg.inv(info)[1, 1]

def profiles(frozen):
    groups = {}
    f = json.loads(frozen.read_text())
    assert len(f["training_counts"]) == 870
    for row in f["training_counts"]:
        ctrl, band, g = row["key"]
        groups.setdefault((ctrl, band), []).append((g, np.asarray(row["n"], float)))
    rows = []
    for (ctrl, band), group in sorted(groups.items()):
        g = np.array([r[0] for r in group])
        assert len(g) == len(set(g))
        arr = np.stack([r[1] for r in group])[:, 2:10]
        for c, cause in CAUSES.items():
            ns = arr[:, :, c, :]
            ok = (ns.sum(axis=-1) >= 100).all(axis=1)
            ok = np.array([v and np.any(ok & np.isclose(g, -z)) for z,v in zip(g,ok)])
            if ok.sum() < 6:
                continue
            n = ns[ok]
            # Fixed mirrored support throughout 13–48 full-move window.
            ss = np.array([slope(g[ok], n[:, j]) for j in range(len(TIMES))])
            count = n.sum(axis=(0,2))
            for j, t in enumerate(TIMES):
                rows.append(dict(control=ctrl, band=band, cause=cause, t=t, slope=ss[j,0],
                    info=ss[j,1], count=int(count[j]), gaps=int(ok.sum()),
                    delta=ss[j,0]-ss[0,0], weight=float(1/(1/ss[j,1]+1/ss[0,1]))))
    p = pd.DataFrame(rows)
    # No inferred or fabricated zero-time observation is used for fitting.
    return p

def covars(p):
    r = (p.band.to_numpy()+100-1700)/500
    base, inc = np.array([list(map(float, c.split("+"))) for c in p.control]).T
    L = np.log((base+40*inc)/180)
    I = np.log1p(inc)
    C = (p.cause=="clock_win").to_numpy(float)
    K = np.column_stack([p.cause==c for c in CAUSES.values()]).astype(float)
    x = np.column_stack([np.ones(len(p)), r, r*r, L, I, r*L])
    # 6 continuous covariates × 3 separate ending categories, no control dummy.
    X = (K[:,:,None]*x[:,None,:]).reshape(len(p),-1)
    return X, r, L, C

def features(p, model, scale=(0.,0.,0.), theta=0.):
    X,r,L,C = covars(p)
    t = p.t.to_numpy()
    a = np.exp(-scale[0]*r-scale[1]*L-scale[2]*C)
    f = np.exp(-13*a/20)-np.exp(-t*a/20)
    h = np.exp(-13*a/40)-np.exp(-t*a/40)
    if model=="zero_change": return np.zeros((len(p),1))
    if model=="one_mode": return X*f[:,None]
    if model.startswith("common"):
        return X*(np.cos(theta)*f+np.sin(theta)*h)[:,None]
    return np.column_stack((X*f[:,None], X*h[:,None]))

def fit(X,y,w):
    # Normalized ridge on RMS-scaled columns; same weak penalty for all candidates.
    w = w / w.sum()
    scale = np.sqrt(np.sum(w[:,None]*X*X,axis=0)).clip(1e-6)
    Z = X/scale
    b = np.linalg.solve(Z.T @ (w[:,None]*Z) + 1e-7*np.eye(Z.shape[1]), Z.T @ (w*y))
    b = b/scale
    return b, np.sum(w*(y-X@b)**2)

def settings(model):
    if model=="two_clock_fixed":
        return [((0.,.35,.35),0.)]
    if model=="common_scaled":
        return itertools.product(SCALES,ANGLES)
    if model=="common_unscaled":
        return [((0.,0.,0.),a) for a in ANGLES]
    if model=="two_scaled":
        return [(s,0.) for s in SCALES]
    return [((0.,0.,0.),0.)]

def train(train,model):
    y,w = train.delta.to_numpy(),train.weight.to_numpy()
    best = None
    for scale,theta in settings(model):
        X=features(train,model,scale,theta)
        b,loss=fit(X,y,w)
        if best is None or loss<best[0]:
            best=(loss,tuple(scale),float(theta),b)
    return best

def predict(p,model,param):
    _,s,t,b=param
    return features(p,model,s,t) @ b

def metrics(p, observed="delta", predicted="pred"):
    err = p[predicted]-p[observed]
    w = p.weight
    return dict(n=len(p),mae=float(abs(err).mean()),weighted_mae=float(np.average(abs(err),weights=w)),
                weighted_rmse=float(np.sqrt(np.average(err**2,weights=w))),
                weighted_sign=float(np.average(np.sign(p[predicted])==np.sign(p[observed]),weights=w)))

def response_scaling(data,sep,out):
    prof=profiles(data)
    prof.to_csv(out/"response_profiles.csv",index=False)
    p=prof[prof.t>13].copy()
    rows=[];params=[];oof=[]
    # Withhold one entire time control. Second test: alternating rating bands.
    folds = [("control",str(c),p.control==c) for c in sorted(p.control.unique())]
    folds += [("rating",str(k),(p.band//200)%2==k) for k in range(2)]
    for family,label,mask in folds:
        tr,te=p[~mask],p[mask]
        assert len(tr) and len(te)
        for m in MODELS:
            par=train(tr,m); pred=predict(te,m,par)
            z=te.assign(pred=pred,model=m,family=family,fold=label)
            oof.append(z)
            rows.append(dict(family=family,fold=label,model=m,**metrics(z)))
            params.append(dict(family=family,fold=label,model=m,loss=par[0],kR=par[1][0],kL=par[1][1],kC=par[1][2],theta=par[2]))
        print("completed fold",family,label,flush=True)
    cv=pd.concat(oof,ignore_index=True)
    pd.DataFrame(rows).to_csv(out/"response_cv_folds.csv",index=False)
    summary=pd.DataFrame([dict(family=f,model=m,**metrics(z)) for (f,m),z in cv.groupby(["family","model"])])
    summary.to_csv(out/"response_cv_summary.csv",index=False)
    pd.DataFrame(params).to_csv(out/"response_cv_scales.csv",index=False)
    # Descriptive September comparison: outcomes were previously inspected for Part C;
    # new profiles use fixed gap support, September stored interval estimates use pair-specific support.
    sep=pd.read_csv(sep)
    a=sep[sep.model=="A"].merge(prof[KEY].drop_duplicates(),on=KEY)
    assert len(a)>0
    srows=[];full=[]
    for m in MODELS:
        par=train(p,m)
        x1=a.assign(t=a.t1)
        x2=a.assign(t=a.t2)
        zz=a.assign(pred=predict(x2,m,par)-predict(x1,m,par))
        srows.append(dict(model=m,**metrics(zz,"observed","pred")))
        full.append(dict(model=m,loss=par[0],scale=par[1],theta=par[2],coefficients=par[3].tolist()))
    for m,z in sep.merge(a[KEY+["t1","t2"]],on=KEY+["t1","t2"]).groupby("model"):
        srows.append(dict(model="locked_"+m,**metrics(z,"observed","predicted")))
    pd.DataFrame(srows).to_csv(out/"response_september_descriptive.csv",index=False)
    (out/"response_full_fit.json").write_text(json.dumps(full,indent=2))
    print("profiles",prof[KEY].drop_duplicates().shape[0],"points",len(prof),"September interval rows",len(a),flush=True)
    print(summary.to_string(index=False),flush=True)
    print(pd.DataFrame(srows).to_string(index=False),flush=True)

def duration_scaling(nov,octo,out):
    # Independent second question: universal duration-distribution shape, not the winner slope.
    def read(path):
        d=pd.read_csv(path)
        d=d[d.cohort=="near_equal"]
        return {int(b):(z.plies.to_numpy(float),z["count"].to_numpy(float)) for b,z in d.groupby("band_lower")}
    nd,od=read(nov),read(octo)
    bands=sorted(b for b,z in nd.items() if z[1].sum()>=2400)
    def mom(z):
        x,w=z;mu=np.average(x,weights=w)
        return mu,np.sqrt(np.average((x-mu)**2,weights=w))
    def dist(pairs,target):
        x=np.concatenate([a for a,b in pairs]);w=np.concatenate([b for a,b in pairs]);w=w/w.sum()
        # Quantize predictions to integer ply; preserve exact full tail.
        x=np.maximum(1,np.rint(x))
        y,v=target;v=v/v.sum()
        hi=int(max(x.max(),y.max()))
        p=np.bincount(x.astype(int),weights=w,minlength=hi+1)
        q=np.bincount(y.astype(int),weights=v,minlength=hi+1)
        dif=abs(np.cumsum(p-q))
        return float(dif.sum()),float(dif.max())
    rows=[]
    for b in bands:
        tr=[z for z in bands if z!=b]
        # Fit on November bands other than b, target October. No target moments.
        r=np.array([(z+100-1700)/500 for z in tr]);rb=(b+100-1700)/500
        mu,sd=np.array([mom(nd[z]) for z in tr]).T
        pmu=np.exp(np.polyval(np.polyfit(r,np.log(mu),2),rb))
        psd=np.exp(np.polyval(np.polyfit(r,np.log(sd),2),rb))
        raw=[];scale=[];affine=[]
        for z,m,s in zip(tr,mu,sd):
            x,w=nd[z];w=w/w.sum()
            raw.append((x,w))
            scale.append((x/m*pmu,w))
            affine.append(((x-m)/s*psd+pmu,w))
        # Strong simple comparison: adjacent training rating distribution interpolation.
        lo=max((z for z in tr if z<b),default=None);hi=min((z for z in tr if z>b),default=None)
        neighbors=[z for z in (lo,hi) if z is not None]
        if len(neighbors)==2: weights=[(hi-b)/(hi-lo),(b-lo)/(hi-lo)]
        else: weights=[1.]
        nearest=[(nd[z][0],weight*nd[z][1]/nd[z][1].sum()) for z,weight in zip(neighbors,weights)]
        if b not in od or od[b][1].sum()<2400:continue
        nm,ns=np.average(np.array([mom(nd[z]) for z in neighbors]),axis=0,weights=weights)
        om,os=mom(od[b])
        # Isolate moment-prediction error from common-shape error. The oracle uses
        # target moments deliberately and is descriptive, never predictive.
        neighbor_affine=[];oracle=[]
        for z,m,s in zip(tr,mu,sd):
            x,w=nd[z];w=w/w.sum()
            neighbor_affine.append(((x-m)/s*ns+nm,w))
            oracle.append(((x-m)/s*os+om,w))
        for m,pairs in [("raw_common",raw),("mean_scaling",scale),("location_scale",affine),
                        ("location_scale_neighbor_moments",neighbor_affine),("location_scale_oracle",oracle),
                        ("adjacent_interpolation",nearest)]:
            w1,ks=dist(pairs,od[b])
            rows.append(dict(band=b,model=m,n=int(od[b][1].sum()),w1_plies=w1,ks=ks,
                             predicted_mean=pmu,predicted_sd=psd,observed_mean=mom(od[b])[0],observed_sd=mom(od[b])[1]))
    d=pd.DataFrame(rows);d.to_csv(out/"duration_held_band.csv",index=False)
    a=pd.DataFrame([dict(model=m,bands=len(z),n=int(z.n.sum()),mean_w1=z.w1_plies.mean(),weighted_w1=np.average(z.w1_plies,weights=z.n),mean_ks=z.ks.mean()) for m,z in d.groupby("model")])
    a.to_csv(out/"duration_summary.csv",index=False);print(a.to_string(index=False),flush=True)

def skewness_audit(nov,octo,out):
    """Exact discrete duration and coarsening sensitivities; not latent-drift tests."""
    rows=[]
    for month,path in [("november",nov),("october",octo)]:
        d=pd.read_csv(path).query("cohort=='near_equal'")
        for band,z in d.groupby("band_lower"):
            w=z["count"].to_numpy(float)
            if w.sum()<2400:continue
            t=z.plies.to_numpy(float)
            full=np.ceil(t/2)
            for unit,x in [("plies",t),("full_moves",full),("five_move_bins",5*np.floor((full-1)/5)+3)]:
                mu=np.average(x,weights=w)
                sd=np.sqrt(np.average((x-mu)**2,weights=w))
                skew=np.average(((x-mu)/sd)**3,weights=w)
                rows.append(dict(month=month,band=int(band),unit=unit,n=int(w.sum()),mean=mu,sd=sd,skew=skew))
    d=pd.DataFrame(rows);d.to_csv(out/"duration_skewness_audit.csv",index=False)
    a=pd.DataFrame([dict(month=m,unit=u,bands=len(z),n=int(z.n.sum()),weighted_skew=np.average(z["skew"],weights=z.n),min_skew=z["skew"].min(),max_skew=z["skew"].max()) for (m,u),z in d.groupby(["month","unit"])])
    a.to_csv(out/"duration_skewness_summary.csv",index=False)
    print(a.to_string(index=False),flush=True)

def main():
    inp,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
    names=["frozen.json","sept_intervals.csv","nov_duration.csv","oct_duration.csv"]
    hashes={n:hashlib.sha256((inp/n).read_bytes()).hexdigest() for n in names}
    assert hashes=={
        "frozen.json":"f9e9f317f569a44766c10820bc6b8e201d683405a70732d6591a7e08c9c60d19",
        "sept_intervals.csv":"fb398a95ce8b19bc444d321e35bdbfbd9189af80c1bcf70c6f14d6ed86e9d397",
        "nov_duration.csv":"3aa1b4cf06fc66b82928ce23e6921f30500c1c25977e760798c1fd0fd29713e9",
        "oct_duration.csv":"4118acb70a3acd41fc93cacd68ab9326d2dbbc2f99263642671b9fad60574047",
    }
    (out/"input_sha256.json").write_text(json.dumps(hashes,indent=2))
    response_scaling(inp/names[0],inp/names[1],out)
    duration_scaling(inp/names[2],inp/names[3],out)
    skewness_audit(inp/names[2],inp/names[3],out)
if __name__=="__main__":main()
