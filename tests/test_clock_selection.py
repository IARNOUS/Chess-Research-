import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
import numpy as np
from clock_selection import contrast
from scipy.special import expit
g=np.array([-2,-1,1,2.])
n=np.zeros((2,len(g),2,2))
for t in range(2):
    q=expit(.4*g)
    all_n=np.stack((1-q,q),axis=1)*100000
    # Winner-dependent board-selection probability changes with gap at late duration.
    board=all_n*np.stack((np.full(len(g),.5),.5*np.exp(.1*t*g)),axis=1)
    n[t,:,0,:]=board;n[t,:,1,:]=all_n-board
r=contrast(g,n)
assert abs(r["all_decisive"])<1e-12
assert abs(r["board"]-.1)<1e-12
assert abs(r["selection"]-.1)<1e-12
print("Exact log-odds and matched slope selection decomposition passed")
