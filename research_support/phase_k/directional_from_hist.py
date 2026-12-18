"""Exact histogram-only reference for the K2 directional estimand, all four months."""
import argparse,sys
from pathlib import Path
import numpy as np,pandas as pd
from composition_baselines import HASHES,sha,read_pred,cells,CAUSES
from composition_uncertainty import coefficients,points,NAMES
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'phase_j'))
from phase_j import support

def main(paths,pred,out):
    s,P=support(pred);B=read_pred(pred);B=B[B.dataset=='pair_nov25']
    rows=[];summary=[]
    for month,path in paths.items():
        assert sha(path)==HASHES[month]
        a=cells(B,path);a['gap8']=(a.gap_abs*8).round().astype(int)
        total=np.zeros(4);tv=0.
        for (ctrl,band,group),ref in s.groupby(['control','band','group']):
            ref=ref.sort_values('gap8')
            g,w,coef=coefficients(ref,P[(P.control==ctrl)&(P.band==band)],s.nov_weight.sum())
            q=a[(a.control==ctrl)&(a.band==band)].sort_values(['gap8','window','sign'])
            n=q[CAUSES].to_numpy();assert len(n)==len(g)*4
            p,_,v=points(n,coef)
            v=v.reshape(-1,2,2,3)
            gt=float((w[:,None,None]*abs(v[:,1]-v[:,0])).sum()/4)
            assert p[0]<=gt+1e-12
            rows.append(dict(month=month,control=ctrl,band=int(band),nov_weight=int(ref.nov_weight.sum()),games=int(n.sum()),within_pair_tv=gt/w.sum(),**{k:p[i]/w.sum() for i,k in enumerate(NAMES)}))
            total+=p;tv+=gt
        if month=='nov':assert abs(tv-total[0])<1e-12
        summary.append(dict(month=month,within_pair_tv=tv,tv_minus_fixed_direction=tv-total[0],**dict(zip(NAMES,total))))
    out.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(rows).to_csv(out/'directional_groups.csv',index=False)
    pd.DataFrame(summary).to_csv(out/'directional_summary.csv',index=False)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for m in HASHES:a.add_argument('--'+m,type=Path,required=True)
    a.add_argument('--pred',type=Path,required=True);a.add_argument('--out',type=Path,required=True)
    x=a.parse_args();main({m:getattr(x,m) for m in HASHES},x.pred,x.out)
