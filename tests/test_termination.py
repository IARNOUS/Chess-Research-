import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from termination_decomposition import decompose,analyze
import numpy as np
import pandas as pd
# Both outcomes have identical within-cause durations; changing mix reverses aggregate sign.
mu=np.array([[20.,60.],[20.,60.]])
for n,sign in [(np.array([[90,10],[10,90]]),-1),(np.array([[10,90],[90,10]]),1)]:
    r=decompose(n,n*mu)
    assert abs(r["within"])<1e-12 and np.sign(r["total"])==sign
    assert abs(r["total"]-r["composition"])<1e-12
n=np.array([[50,50],[50,50]])
m=np.array([[25,65],[20,60]])
r=decompose(n,n*m)
assert abs(r["total"]-5)<1e-12 and abs(r["composition"])<1e-12
# End-to-end check: raw gap positive means White favorite; negative reverses it.
rows=[]
for gap in [-100,100]:
    for o in ["U","F"]:
        for c,ply in [("checkmate",40),("normal_decisive_nonmate",120)]:
            result="1-0" if (o=="F")== (gap>0) else "0-1"
            count=90 if (o=="U")== (c=="checkmate") else 10
            rows.append(dict(control="180+0",rating=1800,gap=gap,equal=0,cause=c,result=result,plies=ply,count=count))
detail,summary,cov=analyze(pd.DataFrame(rows),min_count=10)
assert len(detail)==2 and summary.iloc[0].coverage==1
assert abs(summary.iloc[0].total+32)<1e-12 and abs(summary.iloc[0].within)<1e-12
_,summary,_=analyze(pd.DataFrame(rows),min_count=11)
assert summary.iloc[0].coverage==0
print("Exact decomposition, synthetic composition reversal, color orientation and sparse coverage passed")
