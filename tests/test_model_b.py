import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from model_b import *
rng=np.random.default_rng(10)
rows=[dict(control=c,band=b,g=g,n=rng.integers(20,150,(J,5,2)).astype(float)) for c in CONTROLS[:2] for b in (800,1200,1600,2000) for g in (-2.,-1.,-.5,.5,1.,2.)]
for r in rows:r["n"][:,[2,4],1]=0
x,w,n=mark_data(rows)
assert np.allclose(features(x,SPECS["A_refit"]),mark_features(x,"two",(20.,40.)))
for spec in SPECS.values():
    b=fit_mark(x,w,n,spec);q=grid(rows,b,spec)
    assert q.shape==(len(rows),J,3) and np.isfinite(q).all()
for k in (0,1000,10000):
    p=empirical_hazard(rows,rows,k);assert np.allclose(p.sum(axis=(1,2)),1)
q2=empirical_mark(rows,rows,q,200);assert ((q2>0)&(q2<1)).all()
print("Original A design equivalence, B designs, shrinkage and normalization passed")
