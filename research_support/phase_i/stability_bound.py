"""Finite-gap composition stability inequality on frozen November rates.
python stability_bound.py RESULTS
"""
import sys
from pathlib import Path
import numpy as np,pandas as pd
p=Path(sys.argv[1])
mix=pd.read_csv(p/'mixtures.csv');pred=pd.read_csv(p/'frozen_predictions.csv')
idx=['dataset','control','band','gap_abs','window','sign','cause']
q=pred[idx+['nov_pooled_category_win']].merge(mix,on=idx,validate='one_to_many')
q=q[q.dataset.str.startswith('pair')].copy()
q['product']=q.nov_pooled_category_win*q.share
a=q.pivot(index=idx,columns='month',values='share')
r=q[['dataset','control','band','gap_abs','window','sign','cause','nov_pooled_category_win']].drop_duplicates().set_index(idx).nov_pooled_category_win
assert r.index.is_unique
a=a.join(r)
keys=idx[:-1]
rec=[]
for m1,m2 in [('nov','oct'),('nov','sep'),('oct','sep')]:
    a['absdiff']=abs(a[m1]-a[m2])
    a['linear_change']=(a[m1]-a[m2])*a.nov_pooled_category_win
    b=a.groupby(level=keys).agg(tv=('absdiff','sum'),osc=('nov_pooled_category_win',lambda s:s.max()-s.min()),delta=('linear_change','sum')).reset_index()
    b.tv/=2
    b['bound']=b.tv*b.osc
    assert (abs(b.delta)<=b.bound+1e-14).all()
    b['coefficient']=b.sign*np.where(b.window==6,1,-1)/(2*b.gap_abs)
    b['signed_delta']=b.coefficient*b.delta
    b['abs_bound']=abs(b.coefficient)*b.bound
    c=b.groupby(keys[:-2]).agg(delta=('signed_delta','sum'),bound=('abs_bound','sum')).reset_index()
    assert (abs(c.delta)<=c.bound+1e-14).all()
    rec.append(c.assign(comparison=m1+'_'+m2))
c=pd.concat(rec,ignore_index=True)
w=pred[['dataset','control','band','gap_abs','nov_weight']].drop_duplicates()
c=c.merge(w,on=['dataset','control','band','gap_abs'],validate='many_to_one')
group=c.groupby(['dataset','control','band','comparison']).apply(lambda x:pd.Series(dict(nov_weight=x.nov_weight.sum(),delta=np.average(x.delta,weights=x.nov_weight),bound=np.average(x.bound,weights=x.nov_weight))),include_groups=False).reset_index()
assert (abs(group.delta)<=group.bound+1e-14).all()
sumr=[]
for (ds,comp),x in group.groupby(['dataset','comparison']):
    sumr.append(dict(dataset=ds,comparison=comp,groups=len(x),weighted_abs_change=np.average(abs(x.delta),weights=x.nov_weight),weighted_bound=np.average(x.bound,weights=x.nov_weight)))
c.to_csv(p/'mixture_stability_bound_cells.csv',index=False)
group.to_csv(p/'mixture_stability_bound_group.csv',index=False)
pd.DataFrame(sumr).to_csv(p/'mixture_stability_bound_summary.csv',index=False)
