"""Phase E extension: exact duration shapes + same-support competing-risk decomposition.
Run python phase_e2.py INPUT_ROOT OUTPUT_DIR; input monthly extracted extended_hist.csv,
checkpoint_manifest.json and stream.sha256. No changes to Parts A–C.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
import pandas as pd
from scipy.stats import wasserstein_distance

MONTHS=("nov","oct","sep")
CONTROLS=("60+0","180+0","180+2","300+0","600+0","600+5")
CAUSES=("checkmate","normal_decisive_nonmate","clock")
CATEGORIES=("checkmate","normal_decisive_nonmate","board_draw","clock_win","clock_draw")
TOTALS=dict(nov=95146393,oct=95395628,sep=89616462)
EXT_TOTAL=dict(nov=71308049,oct=71363663,sep=67439139)
SOURCE=dict(nov="6e38c29d29932374257debcf3cf8aab1c19d4aa4f5cccb798a370b9771530774",
            oct="043906ebfade1bfeb7c00087590fac505370936c028525e4722e2dbd4986ae86",
            sep="1de8eb64fed443f4be310c779e8d60a13bcfc6e3b104bcb39a018eb056edec89")
EXT_SHA=dict(nov="b30548367b9d3d663d811fab41374769b7bde2051ebb61d756d6b6fd93fe8bd6",
             oct="92f18ffbd83493c5c619f3ceef8e5d610578de41526141d6a2b65a52cea47442",
             sep="3a4cc3410f67d19f6e3ec7f8ec0cbd5821535a014d41a0a2cc56244d9de37bf2")
KEY=["control","band","gap_abs"]
TERMS=["total","within","duration_mix","gap_mix"]
WINDOWS=((16,20),(46,50))
MIN=25
SUPPORT=2400

def sha(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def aggregate(root):
    h={};d={}; provenance={}
    for m in MONTHS:
        p=root/m
        receipt=json.loads((p/"checkpoint_manifest.json").read_text())
        assert receipt["total"]==TOTALS[m] and receipt["compressed_sha256"]==SOURCE[m]
        assert (p/"stream.sha256").read_text().split()[0]==SOURCE[m]
        provenance[m]=dict(receipt=receipt,extended_hist_sha256=sha(p/"extended_hist.csv"))
        assert provenance[m]["extended_hist_sha256"]==EXT_SHA[m]
        raw=pd.read_csv(p/"extended_hist.csv",usecols=["control","rating","gap","equal","cause","result","plies","count"])
        assert int(raw["count"].sum())==EXT_TOTAL[m] and set(raw.control)==set(CONTROLS)
        raw["band"]=raw.rating//200*200
        # Exact move count, positive 1+ plies, near-equal flag from original parser.
        s=raw[(raw.equal==1)&(raw.plies>0)].copy()
        s.loc[s.cause=="clock","cause"]=np.where(s.loc[s.cause=="clock","result"]=="1/2-1/2","clock_draw","clock_win")
        assert set(s.cause)==set(CATEGORIES)
        h[m]=s.groupby(["control","band","cause","plies"],sort=True)["count"].sum().reset_index()
        provenance[m]["near_equal_positive_games"]=int(s["count"].sum())
        j=raw[(raw.gap>=-400)&(raw.gap<400)&raw.cause.isin(CAUSES)&raw.result.isin(("1-0","0-1"))].copy()
        j["moves"]=(j.plies+1)//2
        j=j[j.moves.between(16,20)|j.moves.between(46,50)].copy()
        j["time"]=(j.moves>=46).astype(int)
        j["g"]=(j.gap+np.where(j.gap.between(-200,199),12.5,25))/100
        j["y"]=(j.result=="1-0").astype(int)
        d[m]=j.groupby(["control","band","g","time","cause","y"])["count"].sum().reset_index()
        print(m,"extended",EXT_TOTAL[m],"near equal positive",provenance[m]["near_equal_positive_games"],"window decisive",j["count"].sum(),flush=True)
    return h,d,provenance

def decompose(n,g):
    # time early/late, gap negative/positive, cause, winner B/W
    N=n.sum(axis=3);w=N/N.sum(axis=2,keepdims=True);q=n[:,:,:,1]/N
    s=(q[:,1]-q[:,0])/(2*g);dw=(w[:,1]-w[:,0])/(2*g)
    wb=w.mean(axis=1);qb=q.mean(axis=1)
    direct=(np.sum(w[:,1]*q[:,1],axis=1)-np.sum(w[:,0]*q[:,0],axis=1))/(2*g)
    assert np.allclose(direct,np.sum(wb*s+qb*dw,axis=1),atol=1e-13)
    a=float(np.dot(wb.mean(axis=0),s[1]-s[0]))
    b=float(np.dot(wb[1]-wb[0],s.mean(axis=0)))
    c=float(np.dot(qb[1],dw[1])-np.dot(qb[0],dw[0]))
    total=float(direct[1]-direct[0])
    assert np.isclose(total,a+b+c,atol=1e-13)
    return dict(total=total,within=a,duration_mix=b,gap_mix=c,early=direct[0],late=direct[1],
        **{k+"_change":float(s[1,i]-s[0,i]) for i,k in enumerate(CAUSES)})

def risk(d,out):
    cells=[];coverage=[]
    for m,a in d.items():
        for (ctrl,band),z in a.groupby(["control","band"]):
            gaps=sorted(set(abs(z.g)))
            cov=dict(month=m,control=ctrl,band=int(band),all_games=int(z["count"].sum()),paired=0,local_kept=0)
            for g in gaps:
                # Only actual mirrored signed bins; record all weights for coverage.
                p=z[z.g.abs()==g]
                if p.g.nunique()!=2:continue
                n=np.zeros((2,2,3,2),dtype=np.int64)
                for row in p.itertuples():
                    n[row.time,int(row.g>0),CAUSES.index(row.cause),row.y]=row.count
                w=int(n.sum());cov["paired"]+=w
                if n.min()<MIN:continue
                cov["local_kept"]+=w
                cells.append(dict(month=m,control=ctrl,band=int(band),gap_abs=g,weight=w,**decompose(n,g)))
            coverage.append(cov)
    c=pd.DataFrame(cells)
    key_counts=c.groupby(KEY).month.nunique()
    common=key_counts[key_counts==3].reset_index()[KEY]
    c["common"]=c.merge(common.assign(mark=True),on=KEY,how="left",validate="many_to_one").mark.eq(True)
    # Fixed reference weights at every month; preserve current-month eligible weights separately.
    pool=c[c.common].copy()
    nov=pool[pool.month=="nov"][KEY+["weight"]].rename(columns={"weight":"nov_weight"})
    pool=pool.merge(nov,on=KEY,validate="many_to_one")
    cov=pd.DataFrame(coverage)
    keep=pool.groupby(["month","control","band"]).weight.sum().rename("common_kept")
    cov=cov.merge(keep,on=["month","control","band"],how="left").fillna({"common_kept":0})
    cov["local_coverage"]=cov.local_kept/cov.all_games
    cov["common_coverage"]=cov.common_kept/cov.all_games
    cov.to_csv(out/"risk_coverage.csv",index=False)
    # All local estimates retained for exact reproduction of existing November results.
    c.to_csv(out/"risk_local_cells.csv",index=False)
    pool.to_csv(out/"risk_common_cells.csv",index=False)
    summaries=[]
    for (m,ctrl,b),z in c.groupby(["month","control","band"]):
        summaries.append(dict(month=m,control=ctrl,band=b,weight=int(z.weight.sum()),cells=len(z),
            **{k:np.average(z[k],weights=z.weight) for k in TERMS}))
    pd.DataFrame(summaries).to_csv(out/"risk_local_summary.csv",index=False)
    summaries=[]
    for group in [["month","control","band"],["month","control"],["month"]]:
        for idx,z in pool.groupby(group):
            keys=dict(zip(group,idx if isinstance(idx,tuple) else (idx,)))
            for wt in ["nov_weight","weight","equal"]:
                w=np.ones(len(z)) if wt=="equal" else z[wt]
                v={k:np.average(z[k],weights=w) for k in TERMS}
                assert abs(v["total"]-v["within"]-v["duration_mix"]-v["gap_mix"])<1e-12
                summaries.append(dict(level="_".join(group),weighting=wt,**keys,cells=len(z),games=int(z.weight.sum()),**v))
    summary=pd.DataFrame(summaries)
    summary.to_csv(out/"risk_common_summary.csv",index=False)
    # Repeatability on common control/rating cells using fixed November gap weights.
    a=summary[(summary.level=="month_control_band")&(summary.weighting=="nov_weight")]
    p=a.pivot(index=["control","band"],columns="month",values=TERMS)
    weights=a[a.month=="nov"].set_index(["control","band"]).games.reindex(p.index).to_numpy()
    repeat=[]
    for term in TERMS:
        v=p[term][list(MONTHS)].to_numpy()
        agree=(np.sign(v)==np.sign(v[:,[0]])).all(axis=1)
        row=dict(term=term,groups=len(p),all_sign_agreement=float(agree.mean()),weighted_all_sign_agreement=float(np.average(agree,weights=weights)))
        for m in ["oct","sep"]:
            row[m+"_mae"]=float(np.average(abs(p[term][m]-p[term]["nov"]),weights=weights))
            row[m+"_corr"]=float(np.corrcoef(p[term][m],p[term]["nov"])[0,1])
        repeat.append(row)
    rep=pd.DataFrame(repeat);rep.to_csv(out/"risk_repeatability.csv",index=False)
    # Dominance of two principal terms, not shares of a signed cancellation.
    dr=[]
    for (ctrl,b),z in a.groupby(["control","band"]):
        all_within=(abs(z.within)>abs(z.duration_mix)).all()
        all_mix=(abs(z.within)<abs(z.duration_mix)).all()
        dr.append(dict(control=ctrl,band=b,all_months_within_dominant=all_within,all_months_duration_mix_dominant=all_mix,
                       nov_games=int(z.loc[z.month=="nov","games"].iloc[0])))
    dom=pd.DataFrame(dr);dom.to_csv(out/"risk_dominance.csv",index=False)
    print("common paired gap cells",len(common),"control-rating groups",len(p), "month coverage",cov.groupby("month")[["all_games","common_kept"]].sum().to_string(),flush=True)
    print(rep.to_string(index=False),flush=True)
    print("dominance",dom[["all_months_within_dominant","all_months_duration_mix_dominant"]].sum().to_dict(),flush=True)

def moments(x,w):
    w=w/w.sum()
    mu=x@w;sd=np.sqrt((x-mu)**2@w)
    return mu,sd

def mix(entries):
    x=np.concatenate([a for a,w in entries])
    w=np.concatenate([w/w.sum() for a,w in entries])/len(entries)
    return x,w

def score(target,pred,standardized=False):
    x,w=target;u,v=pred
    w=w/w.sum();v=v/v.sum()
    w1=wasserstein_distance(x,u,w,v)
    # KS on exact union support, with right-continuous weighted CDFs.
    order=np.argsort(x);x=x[order];w=w[order]
    order=np.argsort(u);u=u[order];v=v[order]
    t=np.union1d(x,u)
    a=np.r_[0.,w.cumsum()][np.searchsorted(x,t,side="right")]
    b=np.r_[0.,v.cumsum()][np.searchsorted(u,t,side="right")]
    return float(w1),float(abs(a-b).max())

def shape(h,out):
    data={}
    stats=[]
    for month,d in h.items():
        data[month]={}
        for (ctrl,b,c),z in d.groupby(["control","band","cause"]):
            x=z.plies.to_numpy(float);w=z["count"].to_numpy(float)
            if w.sum()<SUPPORT:continue
            mu,sd=moments(x,w)
            if sd<=0:continue
            key=(ctrl,int(b),c);data[month][key]=(x,w)
            stats.append(dict(month=month,control=ctrl,band=b,cause=c,n=int(w.sum()),mu=mu,sd=sd,
                skew=np.average(((x-mu)/sd)**3,weights=w)))
    pd.DataFrame(stats).to_csv(out/"duration_moments.csv",index=False)
    nov=data["nov"];znov={k:((x-moments(x,w)[0])/moments(x,w)[1],w) for k,(x,w) in nov.items()}
    rows=[]
    # Common eligible cell across all three months. No target outcomes used to fit shape.
    for key in sorted(set(nov)&set(data["oct"])&set(data["sep"])):
        ctrl,b,c=key
        within=sorted([z for z in nov if z[0]==ctrl and z[2]==c and z[1]!=b],key=lambda z:z[1])
        across=[z for z in nov if z[0]!=ctrl and z[2]==c]
        all_across=[z for z in nov if z[0]!=ctrl]
        if len(within)<2 or not across:continue
        base=mix([znov[z] for z in within])
        outside=mix([znov[z] for z in across])
        global_shape=mix([znov[z] for z in all_across])
        lo=max((z for z in within if z[1]<b),key=lambda z:z[1],default=None)
        hi=min((z for z in within if z[1]>b),key=lambda z:z[1],default=None)
        nbr=[z for z in [lo,hi] if z is not None]
        weights=np.array([(hi[1]-b)/(hi[1]-lo[1]),(b-lo[1])/(hi[1]-lo[1])]) if len(nbr)==2 else np.array([1.])
        mu,sd=np.average(np.array([moments(*nov[z]) for z in nbr]),axis=0,weights=weights)
        interp=(np.concatenate([nov[z][0] for z in nbr]),np.concatenate([wt*nov[z][1]/nov[z][1].sum() for z,wt in zip(nbr,weights)]))
        raw=mix([nov[z] for z in within])
        for m in ("oct","sep"):
            x,w=data[m][key];tm,ts=moments(x,w)
            target=((x-tm)/ts,w)
            for name,ref in [("same_cell_oracle",znov[key]),("within_control_oracle",base),
                             ("across_control_same_cause_oracle",outside),("across_control_all_causes_oracle",global_shape)]:
                w1,ks=score(target,ref)
                rows.append(dict(month=m,control=ctrl,band=b,cause=c,n=int(w.sum()),test="shape_oracle",model=name,
                    w1_plies=w1*ts,normalized_w1=w1,ks=ks))
            for name,ref in [("raw_common",raw),("neighbor_moments_scaled",(np.maximum(1,np.rint(base[0]*sd+mu)),base[1])),
                             ("adjacent_distribution",interp),("same_cell_nov",nov[key])]:
                w1,ks=score((x,w),ref)
                rows.append(dict(month=m,control=ctrl,band=b,cause=c,n=int(w.sum()),test="prediction",model=name,
                    w1_plies=w1,normalized_w1=w1/ts,ks=ks))
    a=pd.DataFrame(rows);a.to_csv(out/"duration_shape_cells.csv",index=False)
    summ=[]
    for group in [["month","test","model"],["month","test","model","cause"],["month","test","model","control"]]:
        for k,z in a.groupby(group):
            summ.append(dict(level="_".join(group),**dict(zip(group,k)),cells=len(z),n=int(z.n.sum()),
                mean_nw1=z.normalized_w1.mean(),weighted_nw1=np.average(z.normalized_w1,weights=z.n),
                mean_w1=z.w1_plies.mean(),weighted_w1=np.average(z.w1_plies,weights=z.n),
                mean_ks=z.ks.mean(),weighted_ks=np.average(z.ks,weights=z.n)))
    r=pd.DataFrame(summ);r.to_csv(out/"duration_shape_summary.csv",index=False)
    print(r[r.level=="month_test_model"][["month","test","model","cells","n","mean_nw1","weighted_nw1","weighted_w1","weighted_ks"]].to_string(index=False),flush=True)

def main():
    inp,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
    h,d,p=aggregate(inp)
    (out/"provenance.json").write_text(json.dumps(p,indent=2))
    risk(d,out)
    shape(h,out)
    # Sensitivity to sparse-cell threshold; retain complete default (25) outputs.
    global MIN
    sens=[]
    for threshold in (10,25,50):
        if threshold==25:
            dest=out
        else:
            MIN=threshold
            dest=out.parent/("threshold_"+str(threshold))
            dest.mkdir(exist_ok=True)
            risk(d,dest)
        rep=pd.read_csv(dest/"risk_repeatability.csv")
        cv=pd.read_csv(dest/"risk_coverage.csv")
        dom=pd.read_csv(dest/"risk_dominance.csv")
        cov=cv.groupby("month")[["common_kept","all_games"]].sum()
        for row in rep.itertuples():
            sens.append(dict(threshold=threshold,term=row.term,groups=row.groups,
                sign_agreement=row.all_sign_agreement,weighted_sign_agreement=row.weighted_all_sign_agreement,
                oct_mae=row.oct_mae,sep_mae=row.sep_mae,oct_corr=row.oct_corr,sep_corr=row.sep_corr,
                nov_coverage=cov.loc["nov","common_kept"]/cov.loc["nov","all_games"],
                oct_coverage=cov.loc["oct","common_kept"]/cov.loc["oct","all_games"],
                sep_coverage=cov.loc["sep","common_kept"]/cov.loc["sep","all_games"],
                within_dominant=int(dom.all_months_within_dominant.sum()),
                duration_mix_dominant=int(dom.all_months_duration_mix_dominant.sum())))
    pd.DataFrame(sens).to_csv(out/"risk_threshold_sensitivity.csv",index=False)
    MIN=25
if __name__=="__main__":main()
