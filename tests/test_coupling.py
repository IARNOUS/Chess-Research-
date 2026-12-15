import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from outcome_coupling import design,fit,score
from scipy.special import expit
import numpy as np
g,z=np.meshgrid(np.arange(-1.5,1.6,.25),np.linspace(-2,2,25))
g=g.ravel();z=z.ravel();n=np.full(g.size,100000.)
for eta in [-.4,0,.4]:
    truth=np.array([.1,.45,.05,eta])
    X=design(g,z,2);w=np.round(n*expit(X@truth))
    b,se=fit(X,w,n)
    assert np.max(np.abs(b-truth))<1e-4,(b,truth)
    X0=design(g,z,1);b0,_=fit(X0,w,n)
    assert score(X,b,w,n)<=score(X0,b0,w,n)+1e-4
print("Synthetic positive, zero and negative coupling recovery passed")
