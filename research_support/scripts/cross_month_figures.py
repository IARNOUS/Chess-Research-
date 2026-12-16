"""Descriptive charts from two immutable monthly checkpoints. No fitting or raw download."""
import csv
import gzip
import hashlib
import json
import sys
from collections import defaultdict, Counter
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from checkpoint_distributions import read_counts, distribution, make_plots, save, BANDS

PINS = {"november":"175e276fcbc0aeb38c3dcd740acb1b6d8aebb3a7",
        "october":"5330558e24e6bff6bd248a0eea0732d93384d574"}
COLORS = {"november":"#176b9a","october":"#b95330"}
MIN = 2400

def verify_manifest(root):
    for row in (root/"SHA256SUMS").read_text().splitlines():
        digest, name = row.split(maxsplit=1)
        f = root/name.lstrip("*")
        if hashlib.sha256(f.read_bytes()).hexdigest()!=digest:
            raise ValueError(f"Archive checksum mismatch: {f}")

def pmf(counter, x):
    n = sum(counter.values())
    return np.array([counter.get(int(t),0)/n for t in x])

def main():
    nov, octo, na, oa, nf, of, out = map(Path, sys.argv[1:])
    out.mkdir()
    cross=out/"cross_month"; cross.mkdir()
    hist={}; receipts={}
    for month, directory in [("november",nov),("october",octo)]:
        h, complete, total=read_counts(directory)
        hist[month]=h
        receipts[month]={"checkpoint_commit":PINS[month],"receipt":complete,"verified_legacy_count":total}
        d=out/month; d.mkdir()
        make_plots(h,d,MIN)
    assert receipts["november"]["receipt"]["total"]==95146393
    assert receipts["october"]["receipt"]["total"]==95395628
    assert receipts["november"]["verified_legacy_count"]==10661834
    combined=defaultdict(Counter)
    for h in hist.values():
        for k,c in h.items(): combined[k].update(c)
    d=out/"pooled";d.mkdir();make_plots(combined,d,MIN)
    bands=sorted(set(b for cohort,b in hist["november"] if cohort=="near_equal") & set(b for cohort,b in hist["october"] if cohort=="near_equal"))
    bands=[b for b in bands if all(sum(h["near_equal",b].values())>=MIN for h in hist.values())]
    assert bands
    # Each month's PMF has its own denominator. Common exact integer grid, no tail truncation.
    stats=[]
    for b in bands:
        cn,co=[hist[m]["near_equal",b] for m in ("november","october")]
        x=np.arange(max(max(cn),max(co))+1); pn,po=pmf(cn,x),pmf(co,x)
        _,_,_,mn,sn=distribution(cn); _,_,_,mo,so=distribution(co)
        stats.append(dict(band_lower=b,november_n=sum(cn.values()),october_n=sum(co.values()),
             november_mean_plies=mn,october_mean_plies=mo,november_sd_plies=sn,october_sd_plies=so,
             total_variation=.5*np.abs(pn-po).sum(),ks_distance=np.max(np.abs(np.cumsum(pn-po)))))
    df=pd.DataFrame(stats);df.to_csv(cross/"matched_duration_statistics.csv",index=False)
    for name in ("pmf","survival","standardized_cdf"):
        fig,axs=plt.subplots(2,3,figsize=(13,8),sharey=True)
        for b,ax in zip(BANDS,axs.flat):
            ax.set_title(f"{b}–{b+200} Elo")
            if b not in bands:
                ax.text(.5,.5,"Insufficient matched support",ha="center",transform=ax.transAxes);continue
            for m,h in hist.items():
                x,count,p,mu,sd=distribution(h["near_equal",b])
                if name=="pmf": ax.plot(x,p,label=m,color=COLORS[m])
                elif name=="survival": ax.step(x,np.cumsum(p[::-1])[::-1],where="pre",label=m,color=COLORS[m]);ax.set_yscale("log")
                elif sd>0: ax.step((x-mu)/sd,np.cumsum(p),where="post",label=m,color=COLORS[m])
            ax.legend(fontsize=8)
        fig.supxlabel("Standardized duration" if name=="standardized_cdf" else "Duration (plies)")
        fig.supylabel({"pmf":"Probability mass","survival":"P(T ≥ t)","standardized_cdf":"Empirical CDF"}[name])
        fig.suptitle("October and November | near-equal 3+0 decisive board games")
        save(fig,cross,"duration_"+name)
    # Shared scale, matched rating rows, 200+ overflow.
    mats=[]
    for h in hist.values():
        mat=[]
        for b in bands:
            x,_,p,_,_=distribution(h["near_equal",b])
            mat.append(np.bincount(np.minimum(x.astype(int)//10,20),weights=p,minlength=21))
        mats.append(np.array(mat))
    fig,axs=plt.subplots(1,3,figsize=(16,6),layout="constrained",sharey=True)
    vmax=max(m.max() for m in mats)
    for i,(name,mat) in enumerate(zip(hist,mats)):
        im=axs[i].imshow(mat,origin="lower",aspect="auto",vmin=0,vmax=vmax)
        axs[i].set_title(name.title());fig.colorbar(im,ax=axs[i],label="Probability")
    diff=mats[1]-mats[0];lim=max(np.abs(diff).max(),1e-12)
    im=axs[2].imshow(diff,origin="lower",aspect="auto",cmap="RdBu_r",vmin=-lim,vmax=lim)
    axs[2].set_title("October − November");fig.colorbar(im,ax=axs[2],label="Probability difference")
    for ax in axs:
        ax.set_xticks([0,5,10,15,20],["0–9","50–59","100–109","150–159","200+"])
        ax.set_yticks(range(len(bands)),[b+100 for b in bands]);ax.set_xlabel("Duration (plies)")
    axs[0].set_ylabel("Mean Elo band center")
    save(fig,cross,"rating_duration_heatmaps")
    fig,ax=plt.subplots(figsize=(9,5))
    ax.plot(df.band_lower+100,df.total_variation,"o-",label="Total variation")
    ax.plot(df.band_lower+100,df.ks_distance,"s-",label="KS distance")
    ax.set(xlabel="Mean Elo band center",ylabel="Distance",title="Cross-month duration distribution distances (descriptive)")
    ax.legend();save(fig,cross,"duration_distances")
    fig,ax=plt.subplots(figsize=(9,5))
    for m in hist:
        ax.plot(df.band_lower+100,df[m+"_mean_plies"],"o-",label=m,color=COLORS[m])
    ax.set(xlabel="Mean Elo band center",ylabel="Mean duration (plies)",title="Near-equal duration versus rating")
    ax.legend();save(fig,cross,"mean_duration")
    # Raw favorite/upset bins; not predecessor's adjusted or matched contrast.
    favorite=[]
    for m,h in hist.items():
        for b in sorted(set(k[1] for k in h if k[0]=="favorite")):
            if all(sum(h.get((c,b),{}).values())>=MIN for c in ("favorite","upset")):
                _,fc,_,fm,_=distribution(h["favorite",b]);_,uc,_,um,_=distribution(h["upset",b])
                favorite.append(dict(month=m,band_lower=b,favorite_n=int(fc.sum()),upset_n=int(uc.sum()),difference_plies=um-fm))
    fav=pd.DataFrame(favorite);fav.to_csv(cross/"favorite_upset_mean.csv",index=False)
    fig,ax=plt.subplots(figsize=(9,5))
    common=set(fav[fav.month=="november"].band_lower)&set(fav[fav.month=="october"].band_lower)
    for m in hist:
        q=fav[(fav.month==m)&fav.band_lower.isin(common)]
        ax.plot(q.band_lower+100,q.difference_plies,"o-",label=m,color=COLORS[m])
    ax.axhline(0,color="black",lw=.8);ax.set(xlabel="Mean Elo band center",ylabel="Upset − favorite mean (plies)",title="Unmatched raw favorite/upset duration contrast")
    ax.legend();save(fig,cross,"favorite_upset_contrast")
    # Extended selected-control histogram denominator; includes draw and clock outcomes.
    composition=[]
    for m,archive in [("november",na),("october",oa)]:
        verify_manifest(archive)
        d=pd.read_csv(archive/"replication/control_counts.csv.gz")
        d=d[d.stage=="histogram"].copy();d["month"]=m
        d["share"]=d["count"]/d.groupby("control")["count"].transform("sum")
        composition.append(d)
    d=pd.concat(composition,ignore_index=True);d.to_csv(cross/"termination_composition.csv",index=False)
    controls=sorted(d.control.unique(),key=lambda s:tuple(map(int,s.split("+"))));causes=sorted(d.cause.unique())
    fig,axs=plt.subplots(1,2,figsize=(13,5),sharey=True)
    for m,ax in zip(hist,axs):
        q=d[d.month==m].pivot(index="control",columns="cause",values="share").reindex(index=controls,columns=causes).fillna(0)
        bottom=np.zeros(len(q))
        for cause in causes:
            v=q[cause].to_numpy();ax.bar(controls,v,bottom=bottom,label=cause);bottom+=v
        ax.set_title(m.title());ax.set_xlabel("Time control (seconds + increment)")
    axs[0].set_ylabel("Fraction of selected-control histogram games");axs[1].legend(fontsize=8,bbox_to_anchor=(1.02,1))
    save(fig,cross,"termination_composition")
    # Same locked interval keys; November held-rating observations vs October observations.
    key=["control","band","cause","t1","t2"]
    n=pd.read_csv(nf/"interval_cv.csv");n=n[n["mode"]=="two"]
    o=pd.read_csv(of/"target_intervals.csv");o=o[o["mode"]=="two"]
    lock=pd.read_csv(of/"part_c_intervals.csv")
    n=n.merge(lock[key],on=key,validate="one_to_one")
    o=o.merge(lock[key],on=key,validate="one_to_one")
    j=n.merge(o,on=key,suffixes=("_nov","_oct"),validate="one_to_one")
    assert len(j)==450
    j.to_csv(cross/"matched_interval_observations.csv",index=False)
    fig,ax=plt.subplots(figsize=(7,7))
    for c,q in j.groupby("cause"):
        ax.scatter(q.observed_nov,q.observed_oct,s=13,alpha=.55,label=c)
    lo=min(j.observed_nov.min(),j.observed_oct.min());hi=max(j.observed_nov.max(),j.observed_oct.max())
    ax.plot([lo,hi],[lo,hi],"k--",lw=1);ax.set(xlabel="November observed slope change",ylabel="October observed slope change",title="Matched observed interval response (450 cells)")
    ax.legend(fontsize=8);save(fig,cross,"interval_observations")
    fig,ax=plt.subplots(figsize=(9,5))
    # Different fits: November held-rating prediction versus October frozen full-November model.
    residuals=[j.predicted_nov-j.observed_nov,j.predicted_oct-j.observed_oct]
    lo=min(r.min() for r in residuals);hi=max(r.max() for r in residuals)
    edges=np.linspace(lo,hi,31)
    for m,r,w in zip(hist,residuals,[j.weight_nov,j.weight_oct]):
        ax.hist(r,bins=edges,weights=w/w.sum(),histtype="step",lw=2,label=m,color=COLORS[m])
    ax.set(xlabel="Predicted − observed slope change",ylabel="Weighted probability per bin",title="Residuals: distinct November CV and October frozen predictions")
    ax.legend();save(fig,cross,"interval_residuals")
    (out/"provenance.json").write_text(json.dumps({"months":receipts,"raw_total":190542021,
        "pooled_status":"descriptive counts summed across months, not independent validation",
        "minimum_per_group":MIN,"interval_matched_cells":len(j),"interval_locked_cells":len(lock),
        "interval_sources":{"november":"461bf82ff8bd2fcc0cff8dde7f9c80bef83a8f6d","october":"27f8c05a845a85a9ecf3ced5d8dd9f774defdbf2"},
        "merged_sources":{"november":"7a0348cccd7137e0ffeba62ed92c8de7b32fc90f","october":"f18d950370d8357e4ff4552ef19f743746c5e580"},
        "status":"post-validation descriptive comparison; no fit; no inference about independent players"},indent=2)+"\n")
    print(df.to_string(index=False))

if __name__=="__main__": main()
