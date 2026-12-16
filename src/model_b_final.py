"""Freeze Model B before September, then compare on common unseen support.
No training or hyperparameter selection in evaluate mode.
"""
import sys,json
from pathlib import Path
import numpy as np
import pandas as pd
from model_b import features,grid,empirical_mark,empirical_hazard,interval_grid,rowkey
from model_b_smooth import lattice_grid,design
from model_b_duration import tilt_predict,reference
from part_b_final import all_target,mark_features,mark_grid,hazard_predict,score,sha,interval_rows
from competing_relaxation import CONTROLS,CAUSES,T
from part_c_gate import evaluate as gate_a
KEY=["control","band","cause","t1","t2"]
A_HASH="78fcb0d070a730161ff6eb96f58ba3bd0db12b67bcfc1e2c541473d84d82ad9f"
SOURCES={"6e38c29d29932374257debcf3cf8aab1c19d4aa4f5cccb798a370b9771530774","043906ebfade1bfeb7c00087590fac505370936c028525e4722e2dbd4986ae86"}
def read(p):return json.loads(Path(p).read_text())
def code():
    root=Path(__file__).parent
    return {f:sha(root/f) for f in ("model_b_final.py","model_b.py","model_b_smooth.py","model_b_duration.py","part_b_final.py","competing_relaxation.py","joint_tilt.py","outcome_coupling.py","part_c_gate.py")}
def choose(csv):
    df=pd.read_csv(csv)
    assert set(df.type)=={"month","rating","gap"}
    base=df[df.model=="A_refit"].set_index("type")
    candidates=[]
    for mode,a in df.groupby("model"):
        if mode not in ("local_reference","weak_reference","rating_only_100","rating_only_500","rating_only_2000","anisotropic_20_500","anisotropic_100_500","anisotropic_20_2000"):continue
        a=a.set_index("type")
        assert set(a.index)==set(base.index)
        if (a.mark<base.mark).all() and (a.interval_mae<=base.interval_mae).all():
            candidates.append((float(a.mark.mean()),str(mode)))
    if not candidates:raise ValueError("No admissible B residual field")
    return min(candidates)[1],sorted(candidates)
def direct(F,A,lock):
    x=np.array([[CONTROLS.index(a.control),a.band,g,list(T).index(t),CAUSES.index(a.cause)] for a in lock.itertuples() for t in (a.t1,a.t2) for g in (0.,1.)])
    pa=A["marks"]["two"];va=mark_features(x,"two",pa["taus"])@np.array(pa["b"])
    r=F["refit"];vr=features(x,r["spec"])@np.array(r["coefficients"])
    vb=features(x,F["base"])@np.array(F["base_coefficients"])+design(x,[tuple(k) for k in F["nodes"]],F["field"]["setting"][0])@np.array(F["field"]["delta"])
    def delta(v):
        z=v.reshape(-1,4);return (z[:,3]-z[:,2])-(z[:,1]-z[:,0])
    assert np.allclose(delta(va),lock.predicted,atol=1e-10,rtol=1e-10)
    ans=lock[KEY+["november_reference_weight"]].copy()
    ans["A"]=delta(va);ans["A_refit"]=delta(vr);ans["B"]=delta(vb)
    return ans
def freeze(args):
    old,first,smooth,duration,lockpath,out=map(Path,args);out.mkdir(parents=True,exist_ok=True)
    assert sha(old)==A_HASH
    A=read(old);R=read(first/"model_b_candidates.json");S=read(smooth/"smooth_candidates.json");D=read(duration/"duration_candidates.json")
    assert sha(first/"model_b_candidates.json")=="726e3bf448ea4d1dc7f264e078abb9723b2bbd3075b59a2f5d04abcaa5182c1f"
    assert sha(duration/"duration_candidates.json")=="06c1026b7434a270dcd895a69b94d1703d613eb496abc1af8b13d5b9cd5bfa73"
    for v in (R,S,D):
        assert v["original_sha"]==A_HASH and v["support"]==A["support"]
        assert {m["compressed_sha256"] for m in v["sources"]}==SOURCES
    assert S["code_sha"]==sha(Path(__file__).with_name("model_b_smooth.py"))
    assert D["code_sha"]==sha(Path(__file__).with_name("model_b_duration.py"))
    assert R["code_sha"]==sha(Path(__file__).with_name("model_b.py"))
    mode,rank=choose(smooth/"smooth_summary.csv")
    assert S["fields"][mode]["setting"][0]==2
    F=dict(schema=1,sources=R["sources"],original_sha=A_HASH,support=A["support"],selection=mode,ranking=rank,
        refit=R["models"]["A_refit"],refit_hazard=R["hazard"],base=S["base"],base_coefficients=S["base_coefficients"],
        nodes=S["nodes"],field=S["fields"][mode],duration_nodes=D["nodes"],duration=D["models"]["tilt_weak"],pool=D["pool"],
        training_counts=R["training_counts"],code=code(),original_lock_sha=sha(lockpath),
        inputs={str(p.name):sha(p) for p in (first/"model_b_candidates.json",smooth/"smooth_candidates.json",duration/"duration_candidates.json")},
        thresholds=dict(mark_gain=.0002,joint_gain=.005,mae_gain=.005,sign=.65,coverage=.95,interval_coverage=.8,reference_weight_coverage=.9))
    file=out/"model_b_frozen.json";file.write_text(json.dumps(F,sort_keys=True,separators=(",",":")))
    lock=pd.read_csv(lockpath);pred=direct(F,A,lock);pred.to_csv(out/"predictions.csv",index=False)
    (out/"selection.json").write_text(json.dumps(dict(selected=mode,setting=F["field"]["setting"],ranking=rank,thresholds=F["thresholds"],model_sha256=sha(file),prediction_sha256=sha(out/"predictions.csv")),indent=2))
    print("FINAL SELECTION",json.dumps(read(out/"selection.json")),flush=True)
    print("LOCKED DIRECTIONAL FORECASTS",pred[(pred.control=="180+0")&(pred.cause=="checkmate")&pred.band.isin([2000,2200])].to_string(index=False),flush=True)
def evaluate(args):
    target,old,locked,original_lock,out=map(Path,args);out.mkdir(parents=True,exist_ok=True)
    A=read(old);F=read(locked/"model_b_frozen.json");sel=read(locked/"selection.json")
    assert sha(old)==A_HASH==F["original_sha"] and F["code"]==code()
    assert sha(locked/"model_b_frozen.json")==sel["model_sha256"] and sha(locked/"predictions.csv")==sel["prediction_sha256"]
    assert sha(original_lock)==F["original_lock_sha"]
    m=read(target/"checkpoint_manifest.json")
    assert m["source"].endswith("_2026-09.pgn.zst")
    assert m["compressed_sha256"]==(target/"stream.sha256").read_text().split()[0] and m["compressed_sha256"] not in SOURCES
    assert m["total"]+190542021<=1000000000
    rows,den=all_target(pd.read_csv(target/"extended_hist.csv"),F["support"])
    training=[dict(control=a["key"][0],band=a["key"][1],g=a["key"][2],n=np.array(a["n"])) for a in F["training_counts"]]
    pool={tuple(a["key"]):np.array(a["n"]) for a in F["pool"]}
    a=F["refit"];qr=grid(rows,np.array(a["coefficients"]),a["spec"])
    qa=mark_grid(rows,np.array(A["marks"]["two"]["b"]),"two",A["marks"]["two"]["taus"])
    qb=lattice_grid(rows,np.array(F["base_coefficients"]),[tuple(k) for k in F["nodes"]],np.array(F["field"]["delta"]),F["field"]["setting"])
    qc=grid(rows,np.array(F["base_coefficients"]),F["base"])
    pa=hazard_predict(rows,np.array(A["hazard"]));pr=hazard_predict(rows,np.array(F["refit_hazard"]))
    pb=tilt_predict(rows,pool,[tuple(k) for k in F["duration_nodes"]],np.array(F["duration"]["coefficients"]))
    pp=reference(pool,rows)
    models={"A":(qa,pa),"A_refit":(qr,pr),"B_clock":(qc,pb),"B":(qb,pb),
            "empirical_50":(empirical_mark(training,rows,qr,50),pp),"empirical_200":(empirical_mark(training,rows,qr,200),pp)}
    pred=pd.read_csv(locked/"predictions.csv")
    original=pd.read_csv(original_lock)
    recalculated=direct(F,A,original)
    assert np.allclose(pred[["A","A_refit","B"]],recalculated[["A","A_refit","B"]],atol=1e-10,rtol=1e-10)
    assert pred[KEY].equals(recalculated[KEY])
    scores=[];ivs=[]
    for name,(q,p) in models.items():
        s=score(rows,p,q);s["common_duration_joint"]=score(rows,pb,q)["joint"];s["model"]=name;s["coverage"]=s["n"]/den
        iv=pd.DataFrame(interval_grid(rows,q)).merge(pred,on=KEY,validate="one_to_one")
        if name in ("A","A_refit","B"):
            # Affine logit slopes have exact fixed numerical predictions.
            iv["predicted"]=iv[name]
        iv["model"]=name
        s["interval_mae"]=float(np.average(abs(iv.observed-iv.predicted),weights=iv.weight))
        s["interval_sign"]=float(np.average(np.sign(iv.observed)==np.sign(iv.predicted),weights=iv.weight))
        s["interval_cells"]=len(iv)
        s["reference_weight_coverage"]=float(iv.november_reference_weight.sum()/pred.november_reference_weight.sum())
        scores.append(s);ivs.append(iv[KEY+["observed","predicted","weight","model"]])
    df=pd.DataFrame(scores);df.to_csv(out/"comparison_scores.csv",index=False);pd.concat(ivs).to_csv(out/"comparison_intervals.csv",index=False)
    print(df.to_string(index=False),flush=True)
    v=df.set_index("model");b=v.loc["B"];r=v.loc["A_refit"];t=F["thresholds"]
    cover=b.coverage>=t["coverage"] and b.interval_cells/len(pred)>=t["interval_coverage"] and b.reference_weight_coverage>=t["reference_weight_coverage"]
    values=dict(mark_gain=float(r.mark-b.mark),joint_gain=float(r.joint-b.joint),mae_gain=float(r.interval_mae-b.interval_mae),sign=float(b.interval_sign))
    tests={k:values[k]>=t[k] for k in values}
    result=dict(status="inconclusive" if not cover else ("pass" if all(tests.values()) else "fail"),metrics=values,tests=tests,
       empirical_comparison={k:dict(mark_gain=float(v.loc[k,"mark"]-b.mark),joint_gain=float(v.loc[k,"joint"]-b.joint),mae_gain=float(v.loc[k,"interval_mae"]-b.interval_mae)) for k in ("empirical_50","empirical_200")})
    # Original A acceptance test remains exactly the original gate, not new B criteria.
    pool_a={tuple(x["key"]):np.array(x["p"]) for x in A["empirical"]}
    ep=np.array([pool_a[rowkey(r)[:2]] for r in rows])
    oldscores=[];oldiv=[]
    for mode,z in A["marks"].items():
        q=mark_grid(rows,np.array(z["b"]),mode,z["taus"])
        for label,p in (("hazard",pa),("empirical",ep)):
            s=score(rows,p,q);oldscores.append(dict(mode=mode,baseline=label,coverage=s["n"]/den,**s))
        oldiv.extend(dict(mode=mode,**u) for u in interval_rows(rows,np.array(z["b"]),mode,z["taus"]))
    result["original_A_gate"]=gate_a(pd.DataFrame(oldscores),pd.DataFrame(oldiv),original)
    (out/"comparison_gate.json").write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=="__main__":
    if sys.argv[1]=="freeze":freeze(sys.argv[2:])
    elif sys.argv[1]=="evaluate":evaluate(sys.argv[2:])
    else:raise ValueError("Invalid action")
