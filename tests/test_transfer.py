import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from transfer import pmf, evaluate, CAP
import numpy as np
import pandas as pd
gp,sp,r=pmf([6,5],[6,1,5,.17])
assert np.isclose(gp.sum(),1) and np.isclose(sp.sum(),1)
assert np.all((r>=0)&(r<=1))
model=dict(gaps=[0],gamma=[6,5],stage=[6,1,5,.17],mu=30,sd=10,beta0=[0,0],beta2=[0,0,0,0],mark=[0,0,0,0],emp=gp.tolist())
q=pd.DataFrame([dict(band=1800,gap=0,moves=t,n=100000*p,w=50000*p) for t,p in enumerate(gp,1) if p>0]+[dict(band=1800,gap=25,moves=20,n=10000,w=5000)])
d,s=evaluate(q,{"1800":model})
assert len(d)==4 and abs(s["gamma_independent"]["coverage"]-100000/110000)<1e-5
assert s["gamma_independent"]["weighted_cdf_max"]<1e-12
assert abs(s["gamma_independent"]["weighted_abs_win_share_error"])<1e-12
assert s["gamma_independent"]["joint_nll"]<=s["stage"]["joint_nll"]+1e-12
print("Discrete tail normalization, frozen evaluation, support coverage and calibrated synthetic baseline passed")
