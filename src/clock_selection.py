"""Exact observed log-odds selection identity, matched duration and rating-gap cells."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from joint_tilt import midpoint
BOARD=["checkmate","normal_decisive_nonmate"]
def components(n):
    # axis: duration (early,late), gap, ending (board,clock), winner (black,white)
    b=n[:,:,0,:];a=n.sum(axis=2)
    if np.any(b<=0):raise ValueError("Positive board counts required")
    odds_b=np.log(b[:,:,1]/b[:,:,0]);odds_a=np.log(a[:,:,1]/a[:,:,0])
    selection=np.log((b[:,:,1]/a[:,:,1])/(b[:,:,0]/a[:,:,0]))
    assert np.allclose(odds_b,odds_a+selection)
    return odds_b,odds_a,selection
def contrast(g,n):
    # Same gap support and weights across both duration windows and all three quantities.
    weights=n[:,:,0,:].sum(axis=2).min(axis=0)
    centered=g-np.average(g,weights=weights)
    slope_weight=weights*centered/np.dot(weights,centered**2)
    slopes=[v@slope_weight for v in components(n)]
    d=[float(v[1]-v[0]) for v in slopes]
    assert np.isclose(d[0],d[1]+d[2])
    return dict(board=d[0],all_decisive=d[1],selection=d[2])
def main():
    h=pd.read_csv(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
    d=h[h.cause.isin(BOARD+["clock"])&h.result.isin(["1-0","0-1"])&(h.gap>=-400)&(h.gap<400)].copy()
    d["moves"]=(d.plies+1)//2;d["band"]=d.rating//200*200
    d=d[((d.moves>=16)&(d.moves<=20))|((d.moves>=46)&(d.moves<=50))].copy()
    d["window"]=(d.moves>=46).astype(int)
    d["ending"]=(d.cause=="clock").astype(int)
    rows=[]
    for (control,band),a in d.groupby(["control","band"]):
        gaps=np.array(sorted(a.gap.unique()));g=midpoint(gaps)
        n=np.zeros((2,len(gaps),2,2))
        np.add.at(n,(a.window.to_numpy(),np.searchsorted(gaps,a.gap),a.ending.to_numpy(),(a.result=="1-0").to_numpy(dtype=int)),a["count"].to_numpy())
        ok=(n[:,:,0,:]>=50).all(axis=(0,2))
        keep=np.array([ok[i] and np.any(ok&np.isclose(g,-v)) for i,v in enumerate(g)])
        if keep.sum()<8:continue
        x=n[:,keep,:,:];v=contrast(g[keep],x)
        rows.append(dict(control=control,band=int(band),gaps=int(keep.sum()),n_board=int(x[:,:,0,:].sum()),n_all=int(x.sum()),coverage=float(x.sum()/n.sum()),**v))
    r=pd.DataFrame(rows)
    if r.empty:raise ValueError("No supported strata")
    r.to_csv(out/"clock_selection.csv",index=False)
    print(r.to_string(index=False))
if __name__=="__main__":main()
