"""Reporting only: do not refit or recompute acceptance decisions."""
import argparse, csv, gzip, hashlib, json, shutil
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
DEV = HERE.parent / "phase_o" / "development"
FROZEN = "8d3cb7e3e00b9a4bba58abb3a751979fc91b2140"
CTRLS = ["60+0","180+0","180+2","300+0","600+0","600+5"]
MONTHS = ["jan","sep","oct","nov","holdout"]
LABELS = ["Jan 2026","Sep 2026","Oct 2026","Nov 2026","Sep 2025\nholdout"]
CAUSES = ["board_decisive","clock_win"]
NAMES = ["Board decisive","Clock win"]
COLORS = ["#2364a3","#b65328"]
ALLOWED = {
 "phase_p_receipt.json", "board/board_receipt.json","board/board_scores.csv","board/board_by_control.csv",
 "gradient/receipt.json","gradient/dyadic_gradient_intervals.csv","gradient/pooled_covariance.csv",
 "gradient/pooled_iid_covariance.csv","gradient/player_half_betas.csv",
 "sensitivity/response_sensitivity_groups.csv","sensitivity/response_gradients.csv",
 "sensitivity/gradient_deviations.csv","sensitivity/response_sensitivity_summary.csv",
 "provenance/sample_check.json","provenance/stream.sha256","provenance/archive_plan.json",
 "provenance/range_manifest.json","provenance/counts.csv","provenance/control_counts.csv",
 "provenance/code_commit.txt","provenance/histogram.sha256","provenance/extended_hist.csv.gz",
}
REQUIRED = {x for x in ALLOWED if x.startswith("provenance/")} | {"phase_p_receipt.json"}

def loadjson(p):
    return json.loads(p.read_text())

def save(fig, out, name):
    fig.savefig(out / (name + ".pdf"), bbox_inches="tight")
    fig.savefig(out / (name + ".png"), dpi=220, bbox_inches="tight")
    plt.close(fig)

def verify(src):
    for p in src.rglob("*"):
        assert not p.is_symlink(),p
    names={p.relative_to(src).as_posix() for p in src.rglob("*") if p.is_file()}
    assert REQUIRED <= names <= ALLOWED,(REQUIRED-names,names-ALLOWED)
    r=loadjson(src/"phase_p_receipt.json")
    assert r["archive"]=="2025-09" and r["raw_games"]==87049890
    assert r["raw_count_reconciled"] is True and r["target_refitting"] is False
    assert (src/"provenance/code_commit.txt").read_text().strip()==FROZEN
    with gzip.open(src/"provenance/extended_hist.csv.gz","rb") as f:
        h=hashlib.file_digest(f,"sha256").hexdigest()
    assert h==(src/"provenance/histogram.sha256").read_text().strip()
    with (src/"provenance/counts.csv").open() as f:
        counts={i["stage"]:int(i["count"]) for i in csv.DictReader(f)}
    assert counts["all"]==r["raw_games"]
    assert all(r[k] in ("pass","fail","unresolved") for k in ("board_status","gradient_status"))
    assert r["joint_gate"] == (r["board_status"]==r["gradient_status"]=="pass")
    if r["board_status"]!="unresolved":
        b=loadjson(src/"board/board_receipt.json")
        assert b["board_gate"] == (r["board_status"]=="pass") and b["hist_sha256"]==h
        assert b==r["board"]
    if r["gradient_status"]!="unresolved":
        g=loadjson(src/"gradient/receipt.json")
        assert g["gradient_gate"] == (r["gradient_status"]=="pass") and g["matched_exact_histogram"] and g["hist_sha256"]==h
        assert g["raw"]==r["raw_games"]
    # Copy only explicit aggregate allowlist; reject unexpected output rather than silently publishing it.
    return r,names

def board_figure(src,out,r):
    d=pd.read_csv(DEV/"sharing_by_month.csv").set_index("month").reindex(MONTHS)
    if r["board_status"]!="unresolved":
        b=r["board"];z=pd.read_csv(src/"board/board_by_control.csv")
        for m in ["anchor_only","local_scalar_linear","nov_lookup","scalar_linear","sharing_cost"]:
            d.loc["holdout",m]=z[m].mean()
        d.loc["holdout","six_controls_better_than_anchor"]=b["controls_improved"]
    d.to_csv(out/"board_archive_comparison.csv")
    fig,axs=plt.subplots(1,2,figsize=(9.4,3.7),layout="constrained")
    x=np.arange(5)
    for j,(k,n,col) in enumerate([("anchor_only","Anchor only","#9e9e9e"),("scalar_linear","Shared scalar","#2364a3"),("local_scalar_linear","Control-specific scalar","#b65328"),("nov_lookup","November lookup","#337e54")]):
        axs[0].plot(x[:4],d[k].iloc[:4],marker="o",ls="none",label=n,color=col)
        axs[0].plot(x[-1],d[k].iloc[-1],marker="D",ls="none",color=col)
    axs[0].axhline(.040,color="#2364a3",lw=.9,ls="--",label="Shared TV limit")
    axs[0].set_ylabel("Mean stage-weighted TV");axs[0].legend(fontsize=7,loc="upper right")
    axs[1].plot(x[:4],d.sharing_cost.iloc[:4],marker="o",ls="none",color=COLORS[0])
    axs[1].plot(x[-1],d.sharing_cost.iloc[-1],marker="D",ls="none",color=COLORS[0])
    axs[1].axhline(.010,color="black",ls="--",lw=.9,label="Locked mean cost limit")
    axs[1].axhline(0,color="0.7",lw=.7)
    axs[1].set_ylabel("Shared TV − local TV");axs[1].legend(fontsize=8)
    for ax in axs:
        ax.axvline(3.5,color="0.7",lw=1);ax.set_xticks(x,LABELS,fontsize=8,rotation=25,ha="right")
    fig.suptitle("Frozen model transfer: development archives and untouched holdout")
    save(fig,out,"board_transfer")

def gradient_figure(src,out,r):
    d=pd.read_csv(HERE/"development_dyadic_intervals.csv")
    if (src/"gradient/dyadic_gradient_intervals.csv").exists():
        h=pd.read_csv(src/"gradient/dyadic_gradient_intervals.csv");h["month"]="holdout";d=pd.concat([d,h],ignore_index=True)
    d.to_csv(out/"gradient_archive_comparison.csv",index=False)
    fig,ax=plt.subplots(figsize=(7.6,4.1),layout="constrained")
    for j,k in enumerate(CAUSES):
        z=d[(d.control=="pooled_equal_control")&(d.cause==k)].set_index("month").reindex(MONTHS)
        x=np.arange(5)+(j-.5)*.18
        for i,row in enumerate(z.itertuples()):
            if np.isfinite(row.gradient) and np.isfinite(row.lower_97_5) and np.isfinite(row.upper_97_5):
                ax.errorbar(x[i],row.gradient,yerr=[[row.gradient-row.lower_97_5],[row.upper_97_5-row.gradient]],color=COLORS[j],marker="D" if i==4 else "o",capsize=3,ls="none",label=NAMES[j] if i==0 else None)
    ax.axhline(0,color="black",lw=.8);ax.axvline(3.5,color="0.7",lw=1)
    ax.axhline(-.001,color=COLORS[0],ls="--",lw=.8);ax.axhline(.001,color=COLORS[1],ls="--",lw=.8)
    ax.set_xticks(np.arange(5),LABELS);ax.set_ylabel("Rating gradient of late − early gap slope\n(per +100 mean rating points)")
    ax.set_title("Pooled winner-response gradients (97.5% dyadic intervals)");ax.legend()
    save(fig,out,"pooled_gradients")
    if not (src/"gradient/dyadic_gradient_intervals.csv").exists():return
    z=d[(d.month=="holdout")&(d.control.isin(CTRLS))]
    fig,ax=plt.subplots(figsize=(8,4.2),layout="constrained")
    for j,k in enumerate(CAUSES):
        v=z[z.cause==k].set_index("control").reindex(CTRLS)
        for i,row in enumerate(v.itertuples()):
            if np.isfinite(row.gradient):
                yy=i+(j-.5)*.2
                if np.isfinite(row.lower_97_5) and np.isfinite(row.upper_97_5):
                    ax.errorbar(row.gradient,yy,xerr=[[row.gradient-row.lower_97_5],[row.upper_97_5-row.gradient]],color=COLORS[j],marker="o",capsize=3,ls="none",label=NAMES[j] if i==0 else None)
                else:ax.plot(row.gradient,yy,marker="x",color=COLORS[j])
    ax.axvline(0,color="black",lw=.8);ax.set_yticks(np.arange(6),CTRLS);ax.invert_yaxis()
    ax.set_xlabel("Rating gradient (per +100 mean rating points)")
    ax.set_title("Holdout control-level gradients; marginal 97.5% intervals")
    ax.legend();save(fig,out,"holdout_control_gradients")

def band_figure(src,out):
    p=src/"sensitivity/response_sensitivity_groups.csv"
    if not p.exists():return
    d=pd.read_csv(p);d=d[(d.pairing=="ceil")&(d.spec=="primary")]
    fig,axs=plt.subplots(2,3,figsize=(10.6,6.1),sharex=True,sharey=True,layout="constrained")
    for c,ax in zip(CTRLS,axs.flat):
        for j,k in enumerate(CAUSES):
            z=d[(d.control==c)&(d.cause==k)].set_index("band").reindex(range(800,2200,200))
            ax.plot(z.index+100,z.delta,"o-",label=NAMES[j],color=COLORS[j],ms=3)
        ax.set_title(c);ax.axhline(0,color="0.7",lw=.7)
    axs[0,0].legend(fontsize=8);fig.supxlabel("Mean rating band midpoint");fig.supylabel("Late − early signed-gap slope")
    fig.suptitle("Holdout: duration-dependent winner response by rating bracket")
    save(fig,out,"holdout_rating_response")

def report(src,out,r,run):
    a,b=r["board_status"],r["gradient_status"]
    ready=r["joint_reporting_ready"]
    lines=["# Phase P held-out archive evaluation","",f"Source: [GitHub Actions run {run}](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/{run}).",
    "",f"- Raw games independently reconciled: **{r['raw_games']:,}**.",
    f"- Combined development and holdout raw games: {r['combined_raw_games']:,} (not the eligible modeled sample).",
    f"- Gate A, shared board-odds model: **{a.upper()}**.",
    f"- Gate B, opposing pooled gradients: **{b.upper()}**.",
    f"- Fixed sensitivity complete: {r['fixed_sensitivity_complete']}.",
    f"- Joint frozen gate: {r['joint_gate']}; reporting integrity ready: {ready}.",
    "- No target refit. Previously uninspected historical archive on the same platform, not calendar-forward prediction or an independent player population.",""]
    if a!="unresolved":
        x=r["board"]
        lines += ["## A. Shared scalar transfer",f"Shared mean TV: {x['shared_tv']:.8f}; local: {x['local_tv']:.8f}; sharing cost: {x['sharing_cost']:.8f}; controls improved: {x['controls_improved']}/6.",""]
    if b!="unresolved":
        g=r["gradient"];z=pd.read_csv(src/"gradient/dyadic_gradient_intervals.csv")
        lines += ["## B. Opposing gradients",f"Selected gradient cohort: {g['selected']:,} games; distinct selected players: {g['players']:,}; unordered dyads: {g['dyads']:,}.","",
        "| Channel | Pooled gradient | 97.5% dyadic interval | Expected control signs |","|---|---:|---:|---:|"]
        for j,k in enumerate(CAUSES):
            p=z[(z.control=="pooled_equal_control")&(z.cause==k)].iloc[0];v=z[(z.control.isin(CTRLS))&(z.cause==k)]
            signs=int(((v.gradient<0) if j==0 else (v.gradient>0)).sum())
            lines.append(f"| {NAMES[j]} | {p.gradient:+.8f} | [{p.lower_97_5:+.8f}, {p.upper_97_5:+.8f}] | {signs}/6 |")
        lines += ["","The pooled intervals form the specified Bonferroni pair. Control-level intervals are marginal; they are not simultaneous tests.",""]
    verdict=("Both frozen gates passed; discuss the bounded joint claim." if r["joint_gate"] and ready else
             "Do not make a joint confirmation claim. Preserve failed or unresolved endpoints and follow the decision plan.")
    lines += ["## Interpretation",verdict,"The outcomes are conditioned on terminal duration and ending category. This is not a causal mechanism, an exact universal coefficient, or a demonstration that clock arithmetic cannot produce the associations.",
    "", "## Files","All original checked aggregate outputs are under results/, including unfavorable or incomplete diagnostics. Reporting tables and figures are under figures/. The original frozen receipt is authoritative; this report does not introduce new acceptance tests."]
    (out.parent/"REPORT.md").write_text("\n".join(lines)+"\n")

def main():
    p=argparse.ArgumentParser();p.add_argument("source",type=Path);p.add_argument("destination",type=Path);p.add_argument("run");args=p.parse_args()
    r,names=verify(args.source);out=args.destination;out.mkdir(parents=True,exist_ok=False)
    for f in sorted(names):
        dest=out/"results"/f;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(args.source/f,dest)
    figs=out/"figures";figs.mkdir()
    board_figure(args.source,figs,r);gradient_figure(args.source,figs,r);band_figure(args.source,figs)
    report(args.source,figs,r,args.run)
    print((out/"REPORT.md").read_text())
if __name__=="__main__":main()
