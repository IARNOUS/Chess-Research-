"""Retrospective Phase K1, same frozen support, November-only categorical models."""
import argparse, hashlib, json, sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'phase_i'))
from evaluate_forward import read_counts
from aggregation_transfer import sha, CAUSES
CAUSES=list(CAUSES)

HASHES={'nov':'b30548367b9d3d663d811fab41374769b7bde2051ebb61d756d6b6fd93fe8bd6',
       'oct':'92f18ffbd83493c5c619f3ceef8e5d610578de41526141d6a2b65a52cea47442',
       'sep':'3a4cc3410f67d19f6e3ec7f8ec0cbd5821535a014d41a0a2cc56244d9de37bf2',
       'jan':'87537935e348a11d657c87d3c119e302ffe18debed4e8b81fee5618769826183'}
KEY=['control','band','gap_abs','window','sign']
MODELS={'global_const':[], 'stratum_const':['control','band','gap_abs','sign'],
        'duration_only':['window'], 'duration_control':['window','control'],
        'duration_control_rating':['window','control','band'], 'full':KEY}
PREDHASH='33722c20fbc346033b2c7cf50ea4d746958e558694931bff6b14e0a365e40a02'

def read_pred(path):
    import gzip
    op=gzip.open if str(path).endswith('.gz') else open
    with op(path,'rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()==PREDHASH
    return pd.read_csv(path)

def cells(pred,hist):
    d=read_counts(hist).groupby(KEY+['cause'])['count'].sum().unstack('cause',fill_value=0).reindex(columns=CAUSES,fill_value=0).reset_index()
    a=pred[KEY+['nov_weight']].drop_duplicates()
    assert not a.duplicated(KEY).any()
    a=a.merge(d,on=KEY,how='left',validate='one_to_one').fillna({c:0 for c in CAUSES})
    assert (a[CAUSES].sum(axis=1)>0).all()
    return a

def fit(train,target,keys):
    if keys:
        n=train.groupby(keys,as_index=False)[CAUSES].sum()
        n[CAUSES]=(n[CAUSES]+.5).div(n[CAUSES].sum(axis=1)+1.5,axis=0)
        p=target[keys].merge(n,on=keys,how='left',validate='many_to_one')[CAUSES].to_numpy()
    else:
        n=train[CAUSES].sum().to_numpy(); p=np.broadcast_to((n+.5)/(n.sum()+1.5),(len(target),3))
    assert np.all(np.isfinite(p)) and (p>0).all() and np.allclose(p.sum(axis=1),1)
    return p

def summary(t,p,month,ds,name,scope):
    n=t[CAUSES].to_numpy(); total=n.sum(axis=1); q=n/total[:,None]
    z=t[KEY+['nov_weight']].copy()
    z['games']=total; z['loss']=-(n*np.log(p)).sum(axis=1)
    z['tv']=.5*abs(q-p).sum(axis=1)
    result=[]
    for ctrl,part in [('ALL',z),*z.groupby('control')]:
        # Equal group gives each control/rating stratum equal influence; inside group use fixed gap weights.
        g=part.groupby(['control','band']).apply(lambda x:np.average(x.tv,weights=x.nov_weight),include_groups=False)
        result.append(dict(month=month,dataset=ds,scope=scope,model=name,control=ctrl,
                         games=int(part.games.sum()),groups=len(g),nll=float(part.loss.sum()/part.games.sum()),
                         weighted_tv=float(np.average(part.tv,weights=part.nov_weight)),equal_group_tv=float(g.mean())))
    return result

def main(paths,pred,out):
    out.mkdir(parents=True,exist_ok=True)
    P=read_pred(pred)
    assert P.groupby('dataset').size().to_dict()=={'curve_nov25':10542,'pair_nov25':3012}
    for m,p in paths.items():assert sha(p)==HASHES[m],m
    rows=[]; rare=[]; supports=[]
    for ds,B in P.groupby('dataset'):
        train=cells(B,paths['nov'])
        # Verify training shares before fitting; original table uses exact composition.
        targetshares=B.pivot(index=KEY,columns='cause',values='nov_category_share').reindex(columns=CAUSES)
        trainshares=train.set_index(KEY)[CAUSES]; trainshares=trainshares.div(trainshares.sum(axis=1),axis=0)
        assert np.allclose(trainshares.loc[targetshares.index],targetshares,atol=1e-12,rtol=1e-12)
        for month in ('oct','sep','jan'):
            target=cells(B,paths[month]); assert len(target)==len(train)
            supports.append(dict(month=month,dataset=ds,cells=len(target),games=int(target[CAUSES].to_numpy().sum()),minimum_signed_total=int(target[CAUSES].sum(axis=1).min())))
            for name,keys in MODELS.items():
                p=fit(train,target,keys);rows+=summary(target,p,month,ds,name,'same_support')
                n=target[CAUSES].to_numpy()
                for k,c in enumerate(CAUSES):
                    rare.append(dict(month=month,dataset=ds,model=name,cause=c,games=int(n[:,k].sum()),mean_negative_log_prob=float(-(n[:,k]*np.log(p[:,k])).sum()/n[:,k].sum())))
            # Independent train-set exclusion experiments: not new external tests.
            for axis,keys,name in [('control',['window'],'duration_only_other_controls'),('band',['window','control'],'duration_control_other_bands')]:
                p=np.empty((len(target),3))
                for value,group in target.groupby(axis):
                    p[group.index]=fit(train[train[axis]!=value],group,keys)
                rows+=summary(target,p,month,ds,name,'blocked_transfer')
    pd.DataFrame(rows).to_csv(out/'baseline_scores.csv',index=False)
    pd.DataFrame(rare).to_csv(out/'category_scores.csv',index=False)
    pd.DataFrame(supports).to_csv(out/'coverage.csv',index=False)
    (out/'receipt.json').write_text(json.dumps({'input_histograms_sha256':HASHES,'prediction_content_sha256':PREDHASH,
        'smoothing':.5,'scope':'retrospective new comparisons on previously observed months; no original gate changes'},indent=2)+'\n')

if __name__=='__main__':
    a=argparse.ArgumentParser()
    for m in HASHES:a.add_argument('--'+m,type=Path,required=True)
    a.add_argument('--pred',type=Path,required=True);a.add_argument('--out',type=Path,required=True)
    v=a.parse_args();main({m:getattr(v,m) for m in HASHES},v.pred,v.out)
