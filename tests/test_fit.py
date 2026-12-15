import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from fit_replication import relative_moments, shape, fit_band, fit_wins
import numpy as np
import pandas as pd
from scipy.special import expit
m,v=relative_moments(np.array([0.,1e-5,1.,3.]))
assert np.isclose(m[0],1) and np.isclose(v[0],2/3)
assert np.allclose(shape(0),[4*np.sqrt(6)/5,204/35],rtol=1e-6)
assert np.allclose(shape(.5),shape(-.5))
x=np.arange(-175,176,25,dtype=float)
m,v=relative_moments(2.3*(x+22)/1000)
N=np.full(len(x),10000000)
g=pd.DataFrame(dict(band=1800,mean_gap=x,mean=25+34*m,var=34**2*v,se_mean=.1,se_var=3.,n=N,n_white=np.round(N*expit(2*2.3*(x+22)/1000))))
a,chi=fit_band(g,22)
assert np.allclose(a,[25,34,2.3],atol=1e-5),(a,chi)
delta,c=fit_wins(g)
assert abs(delta-22)<.05 and abs(c[1800]-2.3)<.005,(delta,c)
print("Analytic moments, symmetry, and synthetic parameter recovery passed")
