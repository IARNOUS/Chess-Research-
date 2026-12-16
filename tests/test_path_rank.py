import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import numpy as np
from path_rank import estimate,masks,metric
t=np.linspace(-1,1,10);g=np.linspace(-2,2,12)
a=.5+.1*g;u=t;v=.03*g
q=a+np.outer(u,v)
n=np.full_like(q,100000.);w=q*n
f=masks(n,42)
p0,_=estimate(w,n,f!=0,0);p1,_=estimate(w,n,f!=0,1)
assert np.max(np.abs(p1-q))<1e-3
assert metric(p1,w,n,f==0)["nll"]<metric(p0,w,n,f==0)["nll"]
q2=q+.02*np.outer(t*t-t.mean()**2,np.cos(g))
p2,_=estimate(q2*n,n,f!=0,2)
assert np.max(np.abs(p2-q2))<.003
print("Rank-one and rank-two probability recovery on masked cells passed")
