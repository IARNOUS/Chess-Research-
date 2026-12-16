import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from discrete_diffusion import *
from scipy.integrate import trapezoid
g=np.array([-3.,0.,3.])
p=duration(g,0.,20.,.2,0.)
assert np.allclose(p.sum(axis=1),1) and (p>=0).all()
assert np.allclose(p[0],p[2])
# Symmetric zero-drift expected dimensionless first exit time is 1.
x=np.linspace(0,20,4001)[None,:]
s=exit_survival(x,np.array([0.]))[0]
assert np.all(np.diff(s)<=1e-10)
assert abs(trapezoid(s,x[0])-1)<1e-5
q=diffusion(g,[4.,20.,.2,.22],.001,False)
assert np.allclose(q.sum(axis=(1,2)),1)
print("Diffusion bin normalization, symmetry, exit mean and explicit contamination passed")
