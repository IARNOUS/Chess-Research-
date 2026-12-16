import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from part_b_final import *
rng=np.random.default_rng(4)
rows=[dict(control="180+0",band=b,g=g,n=rng.integers(10,100,(J,5,2)).astype(float)) for b in (800,1200,1600,2000) for g in (-2.,-1.,1.,2.)]
for r in rows:r["n"][:,[2,4],1]=0
H=fit_hazard(rows);p=hazard_predict(rows,H)
assert np.allclose(p.sum(axis=(1,2)),1)
x,w,n=mark_data(rows)
b=fit_mark(x,w,n,"two",(10.,60.))
q=mark_grid(rows,b,"two",(10.,60.))
s=score(rows,p,q)
assert s["n"]==sum(r["n"].sum() for r in rows)
assert np.isfinite(s["joint"])
# Exact joint score independently from terminal probabilities
N=np.array([r["n"] for r in rows]);v=N[:,:,[0,1,3],:]
direct=(-np.sum(N.sum(axis=3)*np.log(p))+nll(q,v[:,:,:,1],v.sum(axis=3)))/s["n"]
assert np.isclose(direct,s["joint"])
print("Normalized competing hazard and marked joint score passed")
