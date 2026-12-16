import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from model_b_duration import *
rng=np.random.default_rng(13)
support=[["180+0",b,g] for b in (800,1000,1200) for g in (-2.,-1.,-.5,.5,1.,2.)]
nodes=nodes_for(support)
rows=[dict(control=c,band=b,g=g,n=rng.integers(20,100,(J,5,2)).astype(float)) for c,b,g in support]
tr=[r for r in rows if r["band"]!=1000];te=[r for r in rows if r["band"]==1000]
pool=pool_counts(tr);p=reference(pool,te);assert np.allclose(p.sum(axis=(1,2)),1)
for setting in SETTINGS.values():
    b=tilt_fit(tr,pool,nodes,setting);q=tilt_predict(te,pool,nodes,b)
    assert np.isfinite(q).all() and (q>0).all()
    assert np.isfinite(metrics(te,q)["duration_cause"])
print("Normalized termination tilt and interpolation passed")
