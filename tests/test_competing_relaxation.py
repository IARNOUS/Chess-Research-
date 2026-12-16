import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from competing_relaxation import hazard_pmf,features,fit_model,predict,mark_contrast,nll,J
import numpy as np
from scipy.special import expit
rng=np.random.default_rng(42)
c=rng.integers(0,100,(J,5))
p=hazard_pmf(c)
assert np.allclose(p,(c+.5)/(c+.5).sum())
x=np.array([[ctrl,band,g,j,c] for ctrl in range(6) for band in (800,1200,1600,2000,2400) for g in (-2,-1,1,2) for j in (3,6,9) for c in (0,1,3)],float)
X=features(x,"shared",20.)
b=np.zeros(X.shape[1]);b[-4:]=[.1,-.3,-.08,-.02]
q=expit(X@b);n=np.ones(len(q))*10000;w=q*n
f=fit_model(x,w,n,"shared",20.)
assert np.max(abs(predict(x,f,"shared",20.)-q))<.01
assert mark_contrast(1,800,0,f,"shared",20.)>0
assert mark_contrast(1,2400,0,f,"shared",20.)<0
print("Competing hazard normalization and synthetic shared crossover recovery passed")
