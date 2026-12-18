"""December gate A: exact frozen evaluation; only aggregate histograms are read."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np,pandas as pd
from scipy.special import xlogy
P=Path(__file__).resolve().parent/'frozen'
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def evaluate(hist,expected,out):
    assert sha(hist)==expected
    f=P/'board_odds_forward_predictions.csv';l=P/'control_specific_comparator.csv'
    assert sha(f)=='57e6440c10036434095d1d24ec11c2aad0a9834c7f56f73bc0b49542d329f107'
    assert sha(l)=='a65a91d4b4b2bfbd87fe3d62897c39acf56f9c050340b4042a6477170f7beb60'
    pred=pd.read_csv(f).merge(pd.read_csv(l),on=['control','band','window'],validate='one_to_one')
    ctrls=sorted(pred.control.unique())
    # Exact 480 pregame strata. Counts include all positive-length eligible outcomes.
    n=np.zeros((6,8,8),dtype=np.int64);b=np.zeros((6,8,8,10,2),dtype=np.int64)
    for h in pd.read_csv(hist,usecols=['control','rating','gap','cause','result','plies','count'],chunksize=2000000):
        h=h[h.plies.gt(0)&h.rating.between(600,2199)&h.gap.between(-100,99)&h.control.isin(ctrls)]
        c=pd.Categorical(h.control,categories=ctrls).codes;r=(h.rating.to_numpy()-600)//200;g=(h.gap.to_numpy()+100)//25
        np.add.at(n,(c,r,g),h['count'].values)
        w=((h.plies.values+1)//2-1)//5
        keep=(w>=1)&(w<=10)&h.cause.isin(['checkmate','normal_decisive_nonmate']).values
        k=(h.cause.values=='normal_decisive_nonmate').astype(int)
        np.add.at(b,(c[keep],r[keep],g[keep],w[keep]-1,k[keep]),h['count'].values[keep])
    if (n<=0).any():raise ValueError('Unresolved: missing pregame stratum')
    q=(b/n[:,:,:,None,None]).mean(axis=2)
    rows=[]
    for i,c in enumerate(ctrls):
        for j,r in enumerate(range(600,2200,200)):
            if r==1600:continue
            w=q[i,j].sum(axis=1)
            if (w<=0).any():raise ValueError('Unresolved: missing board-decisive stage')
            p=q[i,j,:,1]/w
            z=pred[(pred.control==c)&(pred.band==r)].sort_values('window')
            assert z.window.tolist()==list(range(1,11))
            for model in ['anchor_only','scalar_linear','local_scalar_linear','scalar_quadratic','stage_linear','stage_quadratic','nov_lookup']:
                v=z[model].values
                rows.append(dict(control=c,band=r,model=model,tv=np.average(abs(p-v),weights=w),kl=np.average(xlogy(p,p/v)+xlogy(1-p,(1-p)/(1-v)),weights=w)))
    a=pd.DataFrame(rows);assert len(a)==42*7
    c=a.groupby(['control','model']).tv.mean().unstack()
    c['sharing_cost']=c.scalar_linear-c.local_scalar_linear
    mean=c.mean();gate=bool(mean.scalar_linear<=.040 and mean.sharing_cost<=.010 and c.scalar_linear.lt(c.anchor_only).all())
    out.mkdir(parents=True,exist_ok=True);a.to_csv(out/'board_scores.csv',index=False);c.to_csv(out/'board_by_control.csv')
    (out/'board_receipt.json').write_text(json.dumps(dict(hist_sha256=expected,shared_sha256=sha(f),local_sha256=sha(l),group_count=42,all_control_count=6,shared_tv=float(mean.scalar_linear),local_tv=float(mean.local_scalar_linear),sharing_cost=float(mean.sharing_cost),controls_improved=int(c.scalar_linear.lt(c.anchor_only).sum()),board_gate=gate),indent=2)+'\n')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('hist',type=Path);a.add_argument('sha256');a.add_argument('out',type=Path);x=a.parse_args();evaluate(x.hist,x.sha256,x.out)
