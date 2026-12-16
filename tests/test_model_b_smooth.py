import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from model_b_smooth import *
rng=np.random.default_rng(1)
support=[["180+0",b,g] for b in (800,1000,1200) for g in (-2.,-1.,-.5,.5,1.,2.)]
nodes=make_nodes(support)
rows=[dict(control=c,band=b,g=g,n=rng.integers(20,100,(J,5,2)).astype(float)) for c,b,g in support]
x,w,n=mark_data(rows)
for setting in SETTINGS.values():
    d=setting[0];P=laplacian(nodes,*setting[1:],d)
    z=rng.normal(size=len(nodes)*d);assert z@(P@z)>0
    delta=residual_fit(x,w,n,np.zeros(len(x)),nodes,setting)
    X=design(x,nodes,d);assert np.isfinite(delta).all()
    assert np.all((expit(X@delta)>0)&(expit(X@delta)<1))
    # With strong regularization a zero residual is always a feasible baseline.
    val=lambda z:np.sum(w*np.logaddexp(0,-X@z)+(n-w)*np.logaddexp(0,X@z))+.5*z@(P@z)
    assert val(delta)<=val(np.zeros_like(delta))+1e-6
print("Positive-definite graph penalty, convex loss reduction and probability checks passed")
