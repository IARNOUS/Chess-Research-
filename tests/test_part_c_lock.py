"""Smoke test the exact frozen parameters and gate on November training data.
This is not a held-out evaluation and is never interpreted as Part C evidence."""
import sys,json
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path("model/src").resolve()))
from part_b_final import all_target,code_hashes,hazard_predict,mark_grid,score,interval_rows
sys.path.insert(0,str(Path("src").resolve()))
from part_c_gate import evaluate
frozen=json.loads(Path("frozen/results/part_b_frozen.json").read_text())
assert frozen["code"]==code_hashes()
h=pd.read_csv("input/extended_hist.csv")
rows,den=all_target(h,frozen["support"])
hp=hazard_predict(rows,np.array(frozen["hazard"]))
pool={tuple(x["key"]):np.array(x["p"]) for x in frozen["empirical"]}
ep=np.array([pool[(r["control"],r["band"])] for r in rows])
scores=[];intervals=[]
for mode,par in frozen["marks"].items():
    b=np.array(par["b"]);taus=par["taus"]
    q=mark_grid(rows,b,mode,taus)
    for label,p in (("hazard",hp),("empirical",ep)):
        scores.append(dict(mode=mode,baseline=label,**score(rows,p,q)))
    intervals.extend(dict(mode=mode,**v) for v in interval_rows(rows,b,mode,taus))
s=pd.DataFrame(scores);s["coverage"]=s.n/den
r=evaluate(s,pd.DataFrame(intervals),pd.read_csv("predictions/part_c_intervals.csv"))
assert r["interval_cell_coverage"]>=.8
assert np.isfinite(r["interval_mae"])
print("NOVEMBER TRAINING SMOKE TEST ONLY: frozen numerical predictions and gate agree on actual source schema.")
print(json.dumps(r,indent=2))
