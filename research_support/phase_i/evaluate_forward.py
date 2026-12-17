"""Score frozen Phase I candidates on a new, verified exact extended histogram.
No fitting or target-supported replacement. See FORWARD_LOCK.md.
"""
import argparse, gzip, hashlib, json
from pathlib import Path
import numpy as np,pandas as pd
from aggregation_transfer import CAUSES, CTRLS, sha, nll, response

def read_counts(path):
    d=pd.read_csv(path,usecols=['control','rating','gap','cause','result','plies','count'])
    d=d[d.control.isin(CTRLS)&d.cause.isin(CAUSES)&d.result.isin(['1-0','0-1'])&d.gap.between(-400,399)&d.plies.between(31,100)].copy()
    d['band']=d.rating//200*200
    sg=(d.gap+np.where(d.gap.between(-200,199),12.5,25))/100
    d['gap_abs']=sg.abs();d['sign']=np.where(sg>0,1,-1)
    d['window']=((d.plies+1)//2-16)//5
    d['y']=(d.result=='1-0').astype(int)
    keys=['control','band','gap_abs','window','sign','cause','y']
    return d.groupby(keys)['count'].sum().reset_index()

def evaluate(hist,predictions,out,expected_hash,label):
    out.mkdir(parents=True,exist_ok=True)
    actual_hash=sha(hist)
    if actual_hash!=expected_hash:raise ValueError('Histogram SHA-256 mismatch')
    opener=gzip.open if str(predictions).endswith('.gz') else open
    with opener(predictions,'rb') as pf: prediction_content_hash=hashlib.file_digest(pf,'sha256').hexdigest()
    if prediction_content_hash!='33722c20fbc346033b2c7cf50ea4d746958e558694931bff6b14e0a365e40a02':
        raise ValueError('Frozen prediction content SHA-256 mismatch')
    pred=pd.read_csv(predictions)
    assert pred.groupby('dataset').size().to_dict()=={'curve_nov25':10542,'pair_nov25':3012}
    idx=['control','band','gap_abs','window','sign','cause']
    assert not pred.duplicated(['dataset']+idx).any()
    assert set(pred.dataset)=={'pair_nov25','curve_nov25'}
    assert ((pred.groupby(['dataset']+idx[:-1]).nov_category_share.sum()-1).abs()<1e-12).all()
    assert (pred.filter(regex='^nov_.*win$|nov_window_shrink50').apply(lambda x:x.between(0,1,inclusive='neither')).all()).all()
    z=read_counts(hist)
    z=z.pivot(index=idx,columns='y',values='count').fillna(0).reset_index().rename(columns={0:'losses',1:'wins'})
    a=pred.merge(z,on=idx,how='left',validate='many_to_one')
    a[['losses','wins']]=a[['losses','wins']].fillna(0)
    a['n']=a.losses+a.wins
    keys=['dataset','control','band','gap_abs','window','sign']
    check=a.groupby(keys).n.sum().reset_index()
    check.to_csv(out/'coverage.csv',index=False)
    if (check.n==0).any():raise ValueError('Frozen signed window has zero target games; full estimand unavailable, see coverage.csv')
    for name in ['frozen_mix','frozen_shrink50','frozen_full']:
        q={'frozen_mix':'nov_pooled_category_win','frozen_shrink50':'nov_window_shrink50','frozen_full':'nov_window_category_win'}[name]
        a[name]=a.nov_category_share*a[q]
    a['target_rate']=a.wins
    y=a.groupby(keys).agg(n=('n','sum'),wins=('wins','sum'),nov_weight=('nov_weight','first'),zero_time=('nov_pooled_win','first'),frozen_mix=('frozen_mix','sum'),frozen_shrink50=('frozen_shrink50','sum'),frozen_full=('frozen_full','sum')).reset_index()
    y['observed']=y.wins/y.n
    models=['zero_time','frozen_mix','frozen_shrink50','frozen_full']
    scores=[];shapes=[]
    for ds,b in y.groupby('dataset'):
        for name in models:
            scores.append(dict(dataset=ds,model=name,score='pooled_mark',games=int(b.n.sum()),nll=nll(b[name].to_numpy(),b.wins.to_numpy(),b.n.to_numpy())/b.n.sum()))
        c=a[a.dataset==ds]
        for name,col in [('category_const','nov_pooled_category_win'),('category_shrink50','nov_window_shrink50'),('category_full','nov_window_category_win')]:
            scores.append(dict(dataset=ds,model=name,score='category_conditional_mark',games=int(c.n.sum()),nll=nll(c[col].to_numpy(),c.wins.to_numpy(),c.n.to_numpy())/c.n.sum()))
        for k,q in b.groupby(['control','band','gap_abs']):
            g=k[2]
            d=q.pivot(index='window',columns='sign',values=models+['observed'])
            vals={}
            for name in models+['observed']:
                r=(d[name][1]-d[name][-1]).to_numpy()/(2*g)
                vals[name]=np.array([r[-1]-r[0]]) if ds=='pair_nov25' else (r-r[0])-(r-r[0]).mean()
            for item in range(len(vals['observed'])):
                shapes.append(dict(dataset=ds,control=k[0],band=k[1],gap_abs=g,item=item,nov_weight=q.nov_weight.iloc[0],**{name:v[item] for name,v in vals.items()}))
    s=pd.DataFrame(shapes)
    def collapse(x):
        return pd.Series({'nov_weight':x.nov_weight.sum(),**{name:np.average(x[name],weights=x.nov_weight) for name in models+['observed']}})
    groups=s.groupby(['dataset','control','band','item']).apply(collapse,include_groups=False).reset_index()
    met=[]
    for (ds,ctrl),x in list(groups.groupby(['dataset','control']))+[((ds,'ALL'),x) for ds,x in groups.groupby('dataset')]:
        for name in models:
            err=abs(x[name]-x.observed)
            met.append(dict(dataset=ds,control=ctrl,model=name,n=len(x),weighted_mae=np.average(err,weights=x.nov_weight),equal_mae=err.mean(),weighted_sign=np.average(np.sign(x[name])==np.sign(x.observed),weights=x.nov_weight)))
    S=pd.DataFrame(scores);M=pd.DataFrame(met)
    S.to_csv(out/'nll.csv',index=False);M.to_csv(out/'metrics.csv',index=False)
    groups.to_csv(out/'group_shapes.csv',index=False);s.to_csv(out/'gap_shapes.csv',index=False)
    p=M[(M.dataset=='pair_nov25')&(M.control=='ALL')].set_index('model')
    r=S[S.dataset=='curve_nov25'].set_index('model')
    tests=dict(pair_composition_mae_beats_zero=bool(p.loc['frozen_mix','weighted_mae']<p.loc['zero_time','weighted_mae']),
               curve_frozen_shrink50_pooled_nll_beats_frozen_mix=bool(r.loc['frozen_shrink50','nll']<r.loc['frozen_mix','nll']),
               curve_category_shrink50_nll_beats_category_const=bool(r.loc['category_shrink50','nll']<r.loc['category_const','nll']))
    (out/'receipt.json').write_text(json.dumps(dict(label=label,histogram_sha256=actual_hash,predictions_sha256=sha(predictions),prediction_content_sha256=prediction_content_hash,comparisons=tests),indent=2)+'\n')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('hist',type=Path);ap.add_argument('predictions',type=Path);ap.add_argument('out',type=Path)
    ap.add_argument('--expected-sha256',required=True);ap.add_argument('--label',required=True)
    a=ap.parse_args();evaluate(a.hist,a.predictions,a.out,a.expected_sha256,a.label)
