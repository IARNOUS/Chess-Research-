"""Freeze November candidate models; evaluate on a different archive without refitting.
Conditional on selected decisive 180+0 games and supported training gap cells.
Durations are full moves, top-coded at 201. No test-set normalization.
"""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit,gammaincc
from stage_model import fit_duration, gamma_mass, mixture, fit_mark, prob, mark_loss
from outcome_coupling import design,fit,score,standardize

CAP=201
SUPPORT=np.arange(1,CAP+1,dtype=float)
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def source(path):
    m=json.loads((path/"checkpoint_manifest.json").read_text())
    assert m["compressed_sha256"]==(path/"stream.sha256").read_text().split()[0]
    return m
def grouped(path):
    h=pd.read_csv(path/"hist.csv")
    d=h[(h.termination=="board")&h.result.isin(["1-0","0-1"])].copy()
    d["band"]=d.rating//200*200
    d["moves"]=(d.plies+1)//2
    zero=int(d.loc[d.moves<1,"count"].sum())
    d=d[d.moves>=1].copy()
    q=d.groupby(["band","gap","moves","result"])["count"].sum().unstack(fill_value=0).reset_index()
    q["w"]=q.get("1-0",0);q["n"]=q.w+q.get("0-1",0)
    return q,zero
def gap_value(g):
    g=np.asarray(g);return (g+np.where((g>=-200)&(g<200),12.5,25))/100
def pmf(gamma,stage):
    k,theta=gamma
    gp=np.r_[gamma_mass(SUPPORT[:-1],k,theta),gammaincc(k,(CAP-1)/theta)]
    k,m,theta,w=stage
    sp,r=mixture(SUPPORT[:-1],k,m,theta,w)
    a=(1-w)*gammaincc(k,(CAP-1)/theta);b=w*gammaincc(k+m,(CAP-1)/theta)
    sp=np.r_[sp,a+b];r=np.r_[r,b/(a+b) if a+b>0 else w]
    for p in (gp,sp):
        if not np.isclose(p.sum(),1):raise ValueError("PMF normalization")
    return gp,sp,r
def cap_table(q):
    q=q.copy();q["moves"]=q.moves.clip(upper=CAP)
    return q.groupby(["band","gap","moves"],as_index=False)[["n","w"]].sum()
def train_model(q):
    models={}
    for band,a in q.groupby("band"):
        counts=a.groupby("gap").n.sum();gaps=sorted(counts[counts>=2400].index)
        if len(gaps)<8:continue
        a=a[a.gap.isin(gaps)]
        t=a.moves.to_numpy(dtype=float);n=a.n.to_numpy(dtype=float)
        tt,ix=np.unique(t,return_inverse=True);nn=np.bincount(ix,weights=n)
        gamma,stage=fit_duration(tt,nn)
        gp,sp,r=pmf(gamma,stage)
        b=cap_table(a);g=gap_value(b.gap);t=b.moves.to_numpy(dtype=float)
        w=b.w.to_numpy(dtype=float);n=b.n.to_numpy(dtype=float)
        mu,sd=standardize(t,n);z=(t-mu)/sd
        betas=[fit(design(g,z,i),w,n)[0].tolist() for i in (0,2)]
        marks=fit_mark(g,r[t.astype(int)-1],w,n)
        emp=np.bincount(t.astype(int)-1,weights=n,minlength=CAP)+.5
        emp/=emp.sum()
        models[str(int(band))]=dict(gaps=[int(v) for v in gaps],gamma=list(map(float,gamma)),stage=list(map(float,stage)),
            mu=float(mu),sd=float(sd),beta0=betas[0],beta2=betas[1],mark=marks.tolist(),emp=emp.tolist(),n_train=int(n.sum()))
    if not models:raise ValueError("No training support")
    return models
def evaluate(q,models):
    q=cap_table(q);rows=[]
    for (band,gap),a in q.groupby(["band","gap"]):
        m=models.get(str(int(band)))
        if m is None or int(gap) not in m["gaps"]:continue
        n=a.n.to_numpy(dtype=float);w=a.w.to_numpy(dtype=float);t=a.moves.to_numpy(dtype=float);i=t.astype(int)-1
        g=np.full_like(t,gap_value(gap));z=(t-m["mu"])/m["sd"]
        gp,sp,r=pmf(m["gamma"],m["stage"])
        ep=np.asarray(m["emp"])
        q0=expit(design(g,z,0)@m["beta0"]);q2=expit(design(g,z,2)@m["beta2"]);qs=prob(g,r[i],m["mark"])
        obs=np.bincount(i,weights=n,minlength=CAP)/n.sum()
        def dl(p):return float(-np.dot(n,np.log(np.maximum(p[i],1e-300))))
        def cdf(p):return np.cumsum(p)-np.cumsum(obs)
        def row(k,p,qq):
            diff=cdf(p)
            return dict(model=k,duration_nll=dl(p),outcome_nll=mark_loss(qq,w,n),cdf_max=float(np.max(abs(diff))),wasserstein=float(np.sum(abs(diff[:-1]))),
                mean_error=float(np.dot(SUPPORT,p-obs)),win_share_error=float(np.dot(n,qq)/n.sum()-w.sum()/n.sum()))
        for x in [row("gamma_independent",gp,q0),row("gamma_interaction",gp,q2),row("stage",sp,qs),row("empirical_interaction",ep,q2)]:
            rows.append(dict(band=int(band),gap=int(gap),n=int(n.sum()),**x))
    d=pd.DataFrame(rows)
    if d.empty:raise ValueError("No overlap with training strata")
    out={}
    for k,g in d.groupby("model"):
        n=g.n.sum()
        out[k]=dict(n=int(n),coverage=float(n/q.n.sum()),duration_nll=float(g.duration_nll.sum()/n),outcome_nll=float(g.outcome_nll.sum()/n),
             joint_nll=float((g.duration_nll+g.outcome_nll).sum()/n),
             weighted_cdf_max=float(np.average(g.cdf_max,weights=g.n)),weighted_wasserstein=float(np.average(g.wasserstein,weights=g.n)),
             weighted_abs_mean_error=float(np.average(abs(g.mean_error),weights=g.n)),weighted_abs_win_share_error=float(np.average(abs(g.win_share_error),weights=g.n)))
    return d,out
def main():
    p=argparse.ArgumentParser();p.add_argument("action",choices=["train","evaluate"]);p.add_argument("input",type=Path);p.add_argument("output",type=Path);p.add_argument("--frozen",type=Path)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    src=source(a.input);q,zero=grouped(a.input)
    if a.action=="train":
        models=train_model(q)
        frozen=dict(schema=1,source=src,model_code={f:sha(Path(__file__).parent/f) for f in ("transfer.py","stage_model.py","outcome_coupling.py")},cap=CAP,excluded_zero=zero,models=models)
        f=a.output/"frozen_models.json";f.write_text(json.dumps(frozen,indent=2,sort_keys=True))
        print("FROZEN MODEL SHA256",sha(f),flush=True)
        print("Training bands",list(models),"train games",sum(m["n_train"] for m in models.values()),"zero-length excluded",zero,flush=True)
        # Training scores are explicitly not validation.
        detail,summary=evaluate(q,models);label="training"
    else:
        frozen=json.loads(a.frozen.read_text())
        if src["compressed_sha256"]==frozen["source"]["compressed_sha256"]:raise ValueError("Cannot hold out training archive")
        if frozen["cap"]!=CAP:raise ValueError("Support changed")
        for f,h in frozen["model_code"].items():
            if sha(Path(__file__).parent/f)!=h:raise ValueError("Frozen model code mismatch")
        detail,summary=evaluate(q,frozen["models"]);label="held_out"
    detail.to_csv(a.output/(label+"_cells.csv"),index=False)
    report=dict(label=label,source=src,excluded_zero=zero,models=summary)
    (a.output/(label+"_summary.json")).write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
if __name__=="__main__":main()
