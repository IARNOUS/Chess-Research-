import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from stage_model import gamma_mass,mixture,prob,fit_mark,fit_duration,duration_loss
import numpy as np
t=np.arange(1,301,dtype=float)
p,r=mixture(t,6,2,5,.3)
assert abs(p.sum()-1)<1e-12
assert np.all(np.diff(r)>=-1e-10)
g,tt=np.meshgrid(np.arange(-1.5,1.6,.25),np.arange(1,101,dtype=float))
g=g.ravel();tt=tt.ravel()
p,r=mixture(tt,6,2,5,.3)
n=1e6*p
for b in [np.array([.1,.3,.15,1.]),np.array([.1,1.,.15,.3])]:
    w=n*prob(g,r,b)
    fit=fit_mark(g,r,w,n)
    assert np.max(np.abs(prob(g,r,fit)-prob(g,r,b)))<.003,(fit,b)
# Duration model must recover near-optimal predictive mass on exact synthetic mixture.
p,r=mixture(t,6,2,5,.3);n=1e6*p
gamma,stage=fit_duration(t,n)
assert duration_loss(mixture(t,*stage)[0],n)/n.sum() <= duration_loss(p,n)/n.sum()+1e-5,(stage,gamma)
print("Mixture normalization, monotone posterior, synthetic outcome and duration recovery passed")
