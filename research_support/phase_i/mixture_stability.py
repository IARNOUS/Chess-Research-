"""Direct category-distribution stability; no outcome-rate modeling.
python mixture_stability.py RESULTS_DIR
"""
import sys
from pathlib import Path
import numpy as np,pandas as pd
p=Path(sys.argv[1])
d=pd.read_csv(p/'mixtures.csv')
records=[];cells=[]
for ds,x in d.groupby('dataset'):
    idx=['control','band','gap_abs','sign','window','cause']
    a=x.pivot(index=idx,columns='month',values='share')
    assert a.notna().all().all()
    # TV between observed category shares at the same duration and sign across months.
    for m1,m2 in [('nov','oct'),('nov','sep'),('oct','sep')]:
        tv=(abs(a[m1]-a[m2]).groupby(level=idx[:-1]).sum()/2).rename('tv').reset_index()
        tv['statistic']='same_window_across_months';tv['comparison']=m1+'_'+m2
        cells.append(tv.assign(dataset=ds))
    # TV between earliest and latest duration in each month, within the same signed gap.
    for m in ['nov','oct','sep']:
        q=x[x.month==m].pivot(index=idx[:-2]+['cause'],columns='window',values='share')
        tv=(abs(q[0]-q[6]).groupby(level=idx[:-2]).sum()/2).rename('tv').reset_index()
        tv['window']=-1;tv['statistic']='first_last_within_month';tv['comparison']=m
        cells.append(tv.assign(dataset=ds))
c=pd.concat(cells,ignore_index=True)
w=d[['dataset','control','band','gap_abs','nov_weight']].drop_duplicates()
assert not w.duplicated(['dataset','control','band','gap_abs']).any()
c=c.merge(w,on=['dataset','control','band','gap_abs'],validate='many_to_one')
for (ds,st,comp),x in c.groupby(['dataset','statistic','comparison']):
    for control,q in [('ALL',x)]+list(x.groupby('control')):
        records.append(dict(dataset=ds,statistic=st,comparison=comp,control=control,cells=len(q),equal_tv=q.tv.mean(),weighted_tv=np.average(q.tv,weights=q.nov_weight)))
c.to_csv(p/'mixture_tv_cells.csv',index=False)
pd.DataFrame(records).to_csv(p/'mixture_tv_summary.csv',index=False)
