import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from risk_response import decompose
import numpy as np
rng=np.random.default_rng(7)
for i in range(100):
    n=rng.integers(10,500,(2,2,3,2))
    d=decompose(n,1.)
    assert np.isclose(d["total"],d["within"]+d["duration_mix"]+d["gap_mix"])
# Constant per-cause gap responses; only composition changes over duration.
n=np.zeros((2,2,3,2))
for t in range(2):
    a=np.array([.7,.2,.1]) if t==0 else np.array([.1,.2,.7])
    for j,g in enumerate((-1,1)):
        q=.5+g*np.array([.1,.06,.02])
        n[t,j,:,0]=100000*a*(1-q)
        n[t,j,:,1]=100000*a*q
d=decompose(n,1)
assert abs(d["within"])<1e-12 and abs(d["gap_mix"])<1e-12
assert abs(d["total"]+.048)<1e-12
print("Exact finite-gap response decomposition and pure-composition example passed")
