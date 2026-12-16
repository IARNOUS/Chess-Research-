"""Evaluate prespecified external-development criteria; no refit of model parameters."""
import sys,json
from pathlib import Path
import numpy as np
import pandas as pd
KEY=["control","band","cause","t1","t2"]
def evaluate(scores,iv,lock):
    s=scores.set_index(["mode","baseline"])
    def val(m,b,k):return float(s.loc[(m,b),k])
    coverage=val("two","hazard","coverage")
    gain=val("constant","hazard","mark")-val("two","hazard","mark")
    single_gain=val("single","hazard","mark")-val("two","hazard","mark")
    flex_gap=val("two","hazard","mark")-val("flexible","hazard","mark")
    hazard_gap=val("two","hazard","joint")-val("two","empirical","joint")
    a=iv[iv["mode"]=="two"].merge(lock,on=KEY,suffixes=("_fit","_lock"),validate="one_to_one")
    if not len(a):raise ValueError("No locked interval cells")
    if not np.allclose(a.predicted_fit,a.predicted_lock,atol=1e-10,rtol=1e-10):raise ValueError("Prediction lock mismatch")
    cell_coverage=len(a)/len(lock)
    weight_coverage=float(a.november_reference_weight.sum()/lock.november_reference_weight.sum())
    mae=float(np.average(abs(a.observed-a.predicted_lock),weights=a.weight))
    sign=float(np.average(np.sign(a.observed)==np.sign(a.predicted_lock),weights=a.weight))
    single=iv[iv["mode"]=="single"].merge(a[KEY],on=KEY,validate="one_to_one")
    if len(single)!=len(a):raise ValueError("Inconsistent single-mode interval support")
    single_mae=float(np.average(abs(single.observed-single.predicted),weights=single.weight))
    # Strong directional forecast: checkmate in high 3+0 bands,
    # 13->28 positive and 28->48 negative, average over specified bands.
    z=a[(a.control=="180+0")&(a.cause=="checkmate")&a.band.isin([2200,2400])]
    direction={}
    for t1,t2 in [(13,28),(28,48)]:
        zz=z[(z.t1==t1)&(z.t2==t2)]
        direction[f"{t1}_{t2}"]=dict(n_cells=len(zz),observed_mean=float(zz.observed.mean()) if len(zz)==2 else None,
          predicted_mean=float(zz.predicted_lock.mean()) if len(zz)==2 else None)
    directional=(all(v["n_cells"]==2 for v in direction.values()) and direction["13_28"]["observed_mean"]>0 and direction["28_48"]["observed_mean"]<0)
    eligible=coverage>=.95 and cell_coverage>=.80 and weight_coverage>=.90
    tests=dict(mark_gain_vs_constant=gain>=.00005,mark_gain_vs_single=single_gain>=.000025,near_flexible=flex_gap<=.00002,
      interval_mae=mae<=.08,interval_sign=sign>=.65,interval_gain_vs_single=single_mae-mae>=.005)
    hazard_test=hazard_gap<=.015
    return dict(coverage=coverage,interval_cell_coverage=cell_coverage,interval_reference_weight_coverage=weight_coverage,
      gain_vs_constant=gain,gain_vs_single=single_gain,excess_vs_flexible=flex_gap,hazard_joint_excess_vs_empirical=hazard_gap,
      interval_mae=mae,interval_sign=sign,single_interval_mae=single_mae,tests=tests,
      primary_status="inconclusive" if not eligible else ("pass" if all(tests.values()) else "fail"),
      secondary_hazard_status="inconclusive" if coverage<.95 else ("within_tolerance" if hazard_test else "fail"),
      directional_secondary_status="inconclusive" if any(v["n_cells"]!=2 for v in direction.values()) else ("pass" if directional else "fail"),
      directional_secondary=direction)
def main():
    out=Path(sys.argv[1]);lock=pd.read_csv(sys.argv[2])
    report=evaluate(pd.read_csv(out/"target_scores.csv"),pd.read_csv(out/"target_intervals.csv"),lock)
    (out/"part_c_gate.json").write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=="__main__":main()
