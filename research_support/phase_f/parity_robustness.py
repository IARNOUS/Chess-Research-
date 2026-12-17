"""Phase F: post-lock robustness of the finite-gap crossover to parity, bins and color.
Run python parity_robustness.py phase_e2_inputs OUT. Uses only existing histograms.
"""
from pathlib import Path
import sys,hashlib,json
import numpy as np
import pandas as pd

MONTHS=("nov","oct","sep")
CAUSES=("checkmate","normal_decisive_nonmate","clock")
CONTROLS=("60+0","180+0","180+2","300+0","600+0","600+5")
HASHES=dict(nov="b30548367b9d3d663d811fab41374769b7bde2051ebb61d756d6b6fd93fe8bd6",
            oct="92f18ffbd83493c5c619f3ceef8e5d610578de41526141d6a2b65a52cea47442",
            sep="3a4cc3410f67d19f6e3ec7f8ec0cbd5821535a014d41a0a2cc56244d9de37bf2")
# (label, half-move pairing, two windows, rating width, gap width: 0=native)
SPECS=[
    ("baseline","ceil",16,20,46,50,200,0),
    ("floor_pair","floor",16,20,46,50,200,0),
    ("early_shift","ceil",14,18,44,48,200,0),
    ("late_shift","ceil",18,22,48,52,200,0),
    ("narrow","ceil",17,19,47,49,200,0),
    ("wide","ceil",15,21,45,51,200,0),
    ("gap50","ceil",16,20,46,50,200,50),
    ("gap100","ceil",16,20,46,50,200,100),
    ("rating100","ceil",16,20,46,50,100,0),
]
TIME_SPECS=[s[0] for s in SPECS[:6]]
TERMS=["total","within","duration_mix","gap_mix","white_fav","black_fav","color_center_change"]
KEY=["control","band","gap_abs"]
MIN=25

def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def decompose(n,g):
    N=n.sum(axis=3);w=N/N.sum(axis=2,keepdims=True);q=n[:,:,:,1]/N
    s=(q[:,1]-q[:,0])/(2*g);u=(w[:,1]-w[:,0])/(2*g)
    wb=w.mean(axis=1);qb=q.mean(axis=1)
    totalq=(w*q).sum(axis=2)
    F=(totalq[:,1]-totalq[:,0])/(2*g)
    terms=dict(total=F[1]-F[0],within=np.dot(wb.mean(axis=0),s[1]-s[0]),
        duration_mix=np.dot(wb[1]-wb[0],s.mean(axis=0)),
        gap_mix=np.dot(qb[1],u[1])-np.dot(qb[0],u[0]),
        white_fav=(totalq[1,1]-totalq[0,1])/g,
        black_fav=-(totalq[1,0]-totalq[0,0])/g,
        color_center_change=totalq[1].mean()-totalq[0].mean())
    assert np.isclose(terms["total"],terms["within"]+terms["duration_mix"]+terms["gap_mix"],atol=1e-13)
    assert np.isclose(terms["total"],(terms["white_fav"]+terms["black_fav"])/2,atol=1e-13)
    assert np.isclose(terms["color_center_change"],g*(terms["white_fav"]-terms["black_fav"])/2,atol=1e-13)
    return terms

def monthly(raw,m):
    raw=raw[(raw.plies>0)&raw.cause.isin(CAUSES)&raw.result.isin(("1-0","0-1"))].copy()
    raw["y"]=(raw.result=="1-0").astype(int)
    raw["odd"]=raw.plies%2
    par=raw.groupby(["control","cause","odd","y"])["count"].sum().reset_index()
    par["month"]=m
    d=raw[(raw.gap>=-400)&(raw.gap<400)&raw.plies.between(20,110)].copy()
    rows=[];cov=[]
    for spec,pair,a,b,c,e,rw,gw in SPECS:
        moves=(d.plies+(pair=="ceil"))//2
        j=d[moves.between(a,b)|moves.between(c,e)].copy()
        j["time"]=(moves.loc[j.index]>=c).astype(int)
        j["band"]=j.rating//rw*rw
        if gw:
            j["g"]=(j.gap//gw*gw+gw/2)/100
        else:
            j["g"]=(j.gap+np.where(j.gap.between(-200,199),12.5,25))/100
        z=j.groupby(["control","band","g","time","cause","y"],sort=True)["count"].sum().reset_index()
        for (ctrl,band),x in z.groupby(["control","band"]):
            total=int(x["count"].sum());kept=0
            for gap in sorted(set(abs(x.g))):
                sub=x[x.g.abs()==gap]
                if sub.g.nunique()!=2:continue
                n=np.zeros((2,2,3,2),dtype=np.int64)
                for row in sub.itertuples():n[row.time,int(row.g>0),CAUSES.index(row.cause),row.y]=row.count
                if n.min()<MIN:continue
                weight=int(n.sum());kept+=weight
                rows.append(dict(month=m,spec=spec,control=ctrl,band=int(band),gap_abs=gap,weight=weight,**decompose(n,gap)))
            cov.append(dict(month=m,spec=spec,control=ctrl,band=int(band),all_games=total,local_kept=kept))
    return pd.DataFrame(rows),pd.DataFrame(cov),par

def analyze(inp,out):
    out.mkdir(parents=True,exist_ok=True)
    rows=[];cov=[];pars=[]
    for m in MONTHS:
        p=inp/m/"extended_hist.csv";assert sha(p)==HASHES[m]
        raw=pd.read_csv(p,usecols=["control","rating","gap","cause","result","plies","count"])
        a,b,c=monthly(raw,m);rows.append(a);cov.append(b);pars.append(c);print("loaded",m,len(a),flush=True)
    a=pd.concat(rows,ignore_index=True);cv=pd.concat(cov,ignore_index=True);p=pd.concat(pars,ignore_index=True)
    k=["spec"]+KEY
    common=a.groupby(k).month.nunique();common=common[common==3].reset_index()[k]
    b=a.merge(common,on=k,how="inner",validate="many_to_one")
    nov=b[b.month=="nov"][k+["weight"]].rename(columns={"weight":"nov_weight"})
    b=b.merge(nov,on=k,validate="many_to_one")
    b.to_csv(out/"variant_common_cells.csv",index=False)
    z=b.groupby(["spec","month","control","band"]).weight.sum().rename("common_kept")
    cv=cv.merge(z,on=["spec","month","control","band"],how="left").fillna({"common_kept":0})
    cv.to_csv(out/"variant_coverage.csv",index=False)
    # Time specification comparison on identical support and baseline November weights.
    t=b[b.spec.isin(TIME_SPECS)]
    g=t.groupby(KEY).spec.nunique();g=g[g==len(TIME_SPECS)].reset_index()[KEY]
    t=t.merge(g,on=KEY,validate="many_to_one")
    w=t[(t.spec=="baseline")&(t.month=="nov")][KEY+["weight"]].rename(columns={"weight":"baseline_weight"})
    t=t.merge(w,on=KEY,validate="many_to_one")
    t.to_csv(out/"time_common_cells.csv",index=False)
    summary=[]
    def summarize(data,label,weight):
        for (spec,m,ctrl,band),q in data.groupby(["spec","month","control","band"]):
            summary.append(dict(support=label,spec=spec,month=m,control=ctrl,band=band,cells=len(q),
                games=int(q.weight.sum()),reference_weight=int(q[weight].sum()),**{k:np.average(q[k],weights=q[weight]) for k in TERMS}))
    summarize(b,"per_variant","nov_weight");summarize(t,"all_time_specs","baseline_weight")
    s=pd.DataFrame(summary);s.to_csv(out/"variant_summary.csv",index=False)
    # pooled sign stability and per-variant cross-month sign agreement
    diagnostic=[]
    for (support,spec),q in s.groupby(["support","spec"]):
        r=q.pivot(index=["control","band"],columns="month",values="total")
        n=q[q.month=="nov"].set_index(["control","band"]).reference_weight.reindex(r.index)
        same=(np.sign(r[list(MONTHS)])==np.sign(r["nov"]).to_numpy()[:,None]).all(axis=1)
        diagnostic.append(dict(support=support,spec=spec,groups=len(r),same_sign=float(same.mean()),weighted_same_sign=float(np.average(same,weights=n))))
    pd.DataFrame(diagnostic).to_csv(out/"variant_diagnostic.csv",index=False)
    # Parity/winner relationship directly from exact ply counts, all eligible valid rating gaps (<1000).
    q=p.groupby(["month","cause","odd","y"])["count"].sum().reset_index()
    r=[]
    for (m,c),x in q.groupby(["month","cause"]):
        n={(v.odd,v.y):int(v.count) for v in x.itertuples(index=False)}
        N=sum(n.values());odd=n.get((1,0),0)+n.get((1,1),0);even=N-odd
        r.append(dict(month=m,cause=c,games=N,white_given_odd=n.get((1,1),0)/odd,
                      white_given_even=n.get((0,1),0)/even,last_mover_wins=(n.get((1,1),0)+n.get((0,0),0))/N))
    pd.DataFrame(r).to_csv(out/"parity_summary.csv",index=False)
    p.to_csv(out/"parity_counts.csv",index=False)
    print(pd.DataFrame(r).to_string(index=False),flush=True)
    print(pd.DataFrame(diagnostic).to_string(index=False),flush=True)
    x=s[(s.support=="all_time_specs")&(s.control=="180+0")&s.band.isin([1000,2200])]
    print(x[["spec","month","band","total","white_fav","black_fav"]].to_string(index=False),flush=True)

if __name__=="__main__":analyze(Path(sys.argv[1]),Path(sys.argv[2]))
