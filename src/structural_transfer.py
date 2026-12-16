"""Prespecified development-transfer structural test. Fixed November support and weights."""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from termination_decomposition import analyze,CAUSES
from transfer import grouped,cap_table,gap_value
from outcome_coupling import design,fit
LOW=[800,1000]
HIGH=[2200,2400]
FIELDS=["total","within","composition",*[c+"_difference" for c in CAUSES]]
def matched(train,test):
    train=train[(train.control=="180+0")&train.band.isin(LOW+HIGH)]
    merged=train.merge(test,on=["control","band","gap"],how="left",suffixes=("_train","_test"),indicator=True)
    rows=[]
    for band,g in merged.groupby("band"):
        z=g[g._merge=="both"]
        coverage=float(z.weight_train.sum()/g.weight_train.sum())
        row=dict(band=int(band),training_weight_coverage=coverage)
        if len(z):
            for k in FIELDS:
                row[k+"_train"]=float(np.average(z[k+"_train"],weights=z.weight_train))
                row[k+"_test"]=float(np.average(z[k+"_test"],weights=z.weight_train))
        rows.append(row)
    return pd.DataFrame(rows)
def main():
    target=Path(sys.argv[1]);frozen=json.loads(Path(sys.argv[2]).read_text())
    train=pd.read_csv(sys.argv[3]);out=Path(sys.argv[4])
    d,_,_=analyze(pd.read_csv(target/"extended_hist.csv"),50)
    m=matched(train,d)
    q,_=grouped(target);q=cap_table(q)
    couplings=[]
    for band in LOW+HIGH:
        model=frozen["models"][str(band)]
        a=q[(q.band==band)&q.gap.isin(model["gaps"])]
        n=a.n.to_numpy(dtype=float);w=a.w.to_numpy(dtype=float)
        if not len(a) or n.sum()==0:continue
        x=gap_value(a.gap);z=(a.moves.to_numpy()-model["mu"])/model["sd"]
        # Refitted target coefficient is a descriptive stability diagnostic only;
        # predictive scoring is entirely frozen in transfer.py.
        coef,se=fit(design(x,z,2),w,n)
        couplings.append(dict(band=band,eta_train=model["beta2"][3],eta_target=float(coef[3]),nominal_se=float(se[3]),n=int(n.sum())))
    eta=pd.DataFrame(couplings)
    report={"test_type":"development transfer; not final confirmation","termination_coverage_pass":False,"coupling_sign_pass":False}
    if set(m.band)==set(LOW+HIGH) and m.training_weight_coverage.min()>=.95:
        report["termination_coverage_pass"]=True
        lo=m[m.band.isin(LOW)];hi=m[m.band.isin(HIGH)]
        report["within_sign_pass"]=bool((lo.within_test<0).all() and (hi.within_test>0).all())
        report["both_category_sign_pass"]=bool(all((lo[c+"_difference_test"]<0).all() and (hi[c+"_difference_test"]>0).all() for c in CAUSES))
        contrast=float(hi.total_test.mean()-lo.total_test.mean())
        comp=float(hi.composition_test.mean()-lo.composition_test.mean())
        report.update(total_contrast=contrast,composition_contrast=comp,composition_less_than_half=bool(contrast>0 and abs(comp)<.5*contrast))
    if len(eta)==4:
        report["coupling_sign_pass"]=bool((eta[eta.band.isin(LOW)].eta_target>0).all() and (eta[eta.band.isin(HIGH)].eta_target<0).all())
    score=json.loads((out/"held_out_summary.json").read_text())["models"]
    report["prediction_coverage"]=score["stage"]["coverage"]
    report["stage_joint_gain_vs_gamma_interaction"]=score["gamma_interaction"]["joint_nll"]-score["stage"]["joint_nll"]
    report["interaction_outcome_gain"]=score["gamma_independent"]["outcome_nll"]-score["gamma_interaction"]["outcome_nll"]
    report["stage_joint_gain_pass"]=bool(report["prediction_coverage"]>=.95 and report["stage_joint_gain_vs_gamma_interaction"]>=.005)
    report["interaction_gain_pass"]=bool(report["prediction_coverage"]>=.95 and report["interaction_outcome_gain"]>=.0001)
    m.to_csv(out/"matched_termination_transfer.csv",index=False);eta.to_csv(out/"coupling_transfer.csv",index=False)
    (out/"structural_transfer.json").write_text(json.dumps(report,indent=2))
    print(m.to_string(index=False));print(eta.to_string(index=False));print(json.dumps(report,indent=2))
if __name__=="__main__":main()
