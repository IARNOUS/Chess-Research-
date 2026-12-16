import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import numpy as np
from joint_tilt import J,B,features,fit_joint,logp,losses
g=np.array([-2.,-1.,-.5,.5,1.,2.])
x=features(g,"linear")
b=np.zeros(x.shape[-1]);b[:J-1]=np.linspace(2,-2,J-1);b[J-1+len(B[0])]=.2
b[-1]=.15
lp=logp(x,b);n=np.exp(lp)*100000
f=fit_joint(g,n,"linear");lp2=logp(x,f)
assert np.max(abs(lp-lp2))<.04
assert abs(f[-1]-.15)<.005
# Exact geometric-mean identity in the discrete relaxed family:
# time differences across g cancel mark terms; remaining tilt is linear in time.
v=(lp[:,:,0]+lp[:,:,1])/2
from joint_tilt import Z
assert np.max(abs((v[0]-v[2])-(v[0,0]-v[2,0])+.15*(g[0]**2-g[2]**2)*(Z-Z[0])))<1e-10
assert abs(sum(losses(lp,n))+np.sum(n*lp))<1e-7
print("Joint tilt recovery, geometric-mean cancellation and joint score decomposition passed")
