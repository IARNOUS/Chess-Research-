import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import numpy as np
from marked_erlang import joint,route,diagnostics,scores,fit_routes,loss,T
from scipy.special import expit
g=np.array([-2.,-1.,1.,2.])
x=np.array([np.log(4),np.log(1.7),-.3,.1,.35,.1,.65])
p=joint(x,3,6,g)
assert np.allclose(p.sum(axis=(1,2)),1)
a,b,w=route(x,3,6)
# With ordered shape and scale, likelihood ratio is monotone over disjoint ordered bins.
r=b[:80]/a[:80]
assert np.all(np.diff(r)>=-1e-12)
n=p*100000
assert abs(sum(scores(p,n))-loss(p,n))<1e-7
v=diagnostics(x,3,6)
assert v["mu2"]>v["mu1"] and v["cov_mu_beta"]>0
# Synthetic fitted model should improve over pooled independent mark and duration.
_,k,l,y,ok=fit_routes(g,n,True)
q=joint(y,k,l,g)
kl=(loss(q,n)-loss(p,n))/n.sum()
assert kl<.003,kl
assert diagnostics(y,k,l)["cov_mu_beta"]>0
print("Exact bin mass, ordered likelihood ratios, covariance and synthetic joint recovery passed",kl)
