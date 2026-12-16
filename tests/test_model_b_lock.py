"""Training-only smoke test of frozen A/B prediction and scoring components."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from model_b_final import *
from model_b import empirical_mark
from part_b_final import code_hashes
old=Path("original/results/part_b_frozen.json")
locked=Path("locked/results")
A=read(old);F=read(locked/"model_b_frozen.json");sel=read(locked/"selection.json")
assert sha(old)==A_HASH==F["original_sha"]
assert F["code"]==code()
assert A["code"]==code_hashes()
assert sha(locked/"model_b_frozen.json")==sel["model_sha256"]
assert sha(locked/"predictions.csv")==sel["prediction_sha256"]
lock=pd.read_csv("predictions/part_c_intervals.csv")
assert sha("predictions/part_c_intervals.csv")==F["original_lock_sha"]
pred=pd.read_csv(locked/"predictions.csv")
calc=direct(F,A,lock)
assert pred[KEY].equals(calc[KEY])
assert len(pred)==455 and np.allclose(pred[["A","A_refit","B"]],calc[["A","A_refit","B"]],atol=1e-10,rtol=1e-10)
rows=[dict(control=a["key"][0],band=a["key"][1],g=a["key"][2],n=np.array(a["n"])) for a in F["training_counts"]]
pool={tuple(a["key"]):np.array(a["n"]) for a in F["pool"]}
a=F["refit"];qr=grid(rows,np.array(a["coefficients"]),a["spec"])
qb=lattice_grid(rows,np.array(F["base_coefficients"]),[tuple(k) for k in F["nodes"]],np.array(F["field"]["delta"]),F["field"]["setting"])
pb=tilt_predict(rows,pool,[tuple(k) for k in F["duration_nodes"]],np.array(F["duration"]["coefficients"]))
pp=reference(pool,rows)
assert np.allclose(pb.sum(axis=(1,2)),1) and np.allclose(pp.sum(axis=(1,2)),1)
assert all(np.isfinite(score(rows,pb,q)["joint"]) for q in (qr,qb,empirical_mark(rows,rows,qr,50)))
iv=pd.DataFrame(interval_grid(rows,qb)).merge(pred,on=KEY,validate="one_to_one")
assert len(iv)==455
# Fitted logistic projections approximate exact affine contrasts, but lock uses exact values.
assert np.max(abs(iv.predicted-iv.B))<.002
print("TRAINING SMOKE ONLY: 455 exact contrasts, source and code hashes, normalized probabilities, and scoring passed.")
