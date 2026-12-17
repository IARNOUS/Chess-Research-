"""Post-lock aggregation-transfer audit. No frozen model changes.
python aggregation_transfer.py HIST_ROOT PHASE_F_TIME_CELLS OUT
All fits are November-only; the prior three-month results were known before this audit.
"""
import hashlib, json, sys
from pathlib import Path
import numpy as np
import pandas as pd
MONTHS=('nov','oct','sep')
CTRLS=('60+0','180+0','180+2','300+0','600+0','600+5')
CAUSES=('checkmate','normal_decisive_nonmate','clock')
HASHES=dict(nov="b30548367b9d3d663d811fab41374769b7bde2051ebb61d756d6b6fd93fe8bd6",oct="92f18ffbd83493c5c619f3ceef8e5d610578de41526141d6a2b65a52cea47442",sep="3a4cc3410f67d19f6e3ec7f8ec0cbd5821535a014d41a0a2cc56244d9de37bf2")
MODELS=('zero_time','frozen_mix','frozen_full','frozen_shrink50','target_mix','target_mix_full','target_mix_shrink50')
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def avg(x,w):return np.average(x,weights=w)
def hist(root):
    dct={}
    for m in MONTHS:
        fn=root/m/'extended_hist.csv'; assert sha(fn)==HASHES[m]
        d=pd.read_csv(fn,usecols=['control','rating','gap','cause','result','plies','count'])
        d=d[d.control.isin(CTRLS)&d.cause.isin(CAUSES)&d.result.isin(['1-0','0-1'])&d.gap.between(-400,399)&d.plies.between(31,100)].copy()
        d['band']=d.rating//200*200
        d['sg']=(d.gap+np.where(d.gap.between(-200,199),12.5,25))/100
        d['window']=((d.plies+1)//2-16)//5
        d['y']=(d.result=='1-0').astype(int)
        z=d.groupby(['control','band','sg','window','cause','y'])['count'].sum().reset_index()
        dct[m]={}
        for (ctrl,band),x in z.groupby(['control','band']):
            for gap,sub in x.groupby(x.sg.abs()):
                n=np.zeros((7,2,3,2),dtype=np.int64)
                for row in sub.itertuples():
                    n[row.window,int(row.sg>0),CAUSES.index(row.cause),row.y]=row.count
                dct[m][(ctrl,band,gap)]=n
        print('loaded',m,len(dct[m]),flush=True)
    return dct
def response(q,g):return (q[:,1]-q[:,0])/(2*g)
def nll(p,y,n):
    assert (p>0).all() and (p<1).all()
    return -np.sum(y*np.log(p)+(n-y)*np.log1p(-p))
def run(H,windows,support,common):
    # Primary November-only support uses every category/window/sign/outcome >=25.
    # Alternative 100 and earlier all-month/variant common support are sensitivity checks.
    rows=[];scores=[];diagn=[];coverage=[];frozen=[];mixtures=[]
    for k,a0all in H['nov'].items():
        a0=a0all[windows]
        if support=='phase_f_common':
            if k not in common:continue
        elif a0.min()<int(support.removeprefix('nov_min')):continue
        assert a0.min()>=25
        g=k[2]; size=len(windows)
        n0=a0.sum(axis=3); w0=n0/n0.sum(axis=2,keepdims=True)
        # Fixed sign-specific termination mix across the chosen duration bins.
        w_pool=n0.sum(axis=0);w_pool=w_pool/w_pool.sum(axis=1,keepdims=True)
        q0=(a0.sum(axis=0)[:,:,1]+.5)/(n0.sum(axis=0)+1)
        qt=(a0[:,:,:,1]+.5)/(n0+1)
        qs=(a0[:,:,:,1]+50*q0)/(n0+50)
        qp=(a0[:,:,:,1].sum(axis=(0,2))+.5)/(a0.sum(axis=(0,2,3))+1)
        w_nov=int(a0.sum())
        for j,t in enumerate(windows):
            for sign in range(2):
                for ci,cause in enumerate(CAUSES):
                    frozen.append(dict(control=k[0],band=k[1],gap_abs=g,window=int(t),sign=2*sign-1,cause=cause,nov_weight=w_nov,nov_category_share=w0[j,sign,ci],nov_fixed_share=w_pool[sign,ci],nov_pooled_category_win=q0[sign,ci],nov_window_category_win=qt[j,sign,ci],nov_window_shrink50=qs[j,sign,ci],nov_pooled_win=qp[sign]))
        for m in MONTHS:
            a=H[m].get(k,np.zeros_like(a0all))[windows]
            nn=a.sum(axis=3); pooled_n=nn.sum(axis=2)
            coverage.append(dict(month=m,control=k[0],band=k[1],gap_abs=g,nov_weight=w_nov,target_weight=int(a.sum()),min_outcome=int(a.min()),all_signed_window_totals_positive=bool(pooled_n.min()>0),all_category_totals_positive=bool(nn.min()>0)))
            if pooled_n.min()==0:continue
            assert nn.min()>0, (m,k,windows,'missing category; cannot standardize')
            y=a[:,:,:,1].sum(axis=2)
            w=nn/pooled_n[:,:,None]
            obs=y/pooled_n
            qobs=a[:,:,:,1]/nn
            for j,t in enumerate(windows):
                for sign in range(2):
                    for ci,cause in enumerate(CAUSES):
                        mixtures.append(dict(month=m,control=k[0],band=k[1],gap_abs=g,window=int(t),sign=2*sign-1,cause=cause,nov_weight=w_nov,share=w[j,sign,ci],counts=int(nn[j,sign,ci])))
            preds={'zero_time':np.broadcast_to(qp,obs.shape),
                   'frozen_mix':(w0*q0).sum(axis=2),
                   'frozen_full':(w0*qt).sum(axis=2),
                   'frozen_shrink50':(w0*qs).sum(axis=2),
                   'target_mix':(w*q0).sum(axis=2),
                   'target_mix_full':(w*qt).sum(axis=2),
                   'target_mix_shrink50':(w*qs).sum(axis=2)}
            pr={name:response(p,g) for name,p in preds.items()}
            pr['observed']=response(obs,g)
            pr['observed_fixed_mix']=response((w_pool*qobs).sum(axis=2),g)
            pr['residual']=pr['observed']-pr['target_mix']
            # Descriptive fixed-mixture response and observed-vs-predicted temporal response.
            for j,t in enumerate(windows):
                rows.append(dict(month=m,control=k[0],band=k[1],gap_abs=g,window=int(t),nov_weight=w_nov,target_weight=int(a[j].sum()),**{name:val[j] for name,val in pr.items()}))
            # Shape: pair = late minus early, curve = each bin minus its seven-bin mean.
            # For the pair, this preserves the original Phase H finite gap estimand exactly.
            for name,val in pr.items():
                sh=np.array([val[-1]-val[0]]) if size==2 else (val-val[0])-(val-val[0]).mean()
                for j,v in enumerate(sh):
                    diagn.append(dict(month=m,control=k[0],band=k[1],gap_abs=g,item=j,model=name,nov_weight=w_nov,value=v))
            for name,p in preds.items():
                scores.append(dict(month=m,control=k[0],band=k[1],gap_abs=g,model=name,games=int(pooled_n.sum()),loss=nll(p,y,pooled_n)))
            for name,p in [('category_const',np.broadcast_to(q0,qt.shape)),('category_full',qt),('category_shrink50',qs)]:
                scores.append(dict(month=m,control=k[0],band=k[1],gap_abs=g,model=name,games=int(nn.sum()),loss=nll(p,a[:,:,:,1],nn)))
    return [pd.DataFrame(x) for x in (rows,scores,diagn,coverage,frozen,mixtures)]
def metrics(d):
    keys=['month','control','band','item','gap_abs']
    p=d.pivot(index=keys,columns='model',values='value').reset_index()
    weights=d[d.model=='observed'][keys+['nov_weight']]
    p=p.merge(weights,on=keys,validate='one_to_one')
    # Fixed November weights across gaps; apply identical weights to all bins of each curve.
    def collapse(x):
        return pd.Series({'nov_weight':x.nov_weight.sum(),**{name:avg(x[name],x.nov_weight) for name in [*MODELS,'observed','observed_fixed_mix','residual']}})
    group=p.groupby(['month','control','band','item']).apply(collapse,include_groups=False).reset_index()
    records=[]
    for unit,data in [('gap',p),('group',group)]:
        for (m,c),x in list(data.groupby(['month','control']))+[((m,'ALL'),x) for m,x in data.groupby('month')]:
            for name in MODELS:
                err=x[name]-x.observed
                records.append(dict(unit=unit,month=m,control=c,model=name,n=len(x),nov_weight=x.nov_weight.sum(),equal_mae=np.mean(abs(err)),weighted_mae=avg(abs(err),x.nov_weight),equal_rmse=np.sqrt(np.mean(err**2)),weighted_rmse=np.sqrt(avg(err**2,x.nov_weight)),equal_sign=np.mean(np.sign(x[name])==np.sign(x.observed)),weighted_sign=avg(np.sign(x[name])==np.sign(x.observed),x.nov_weight)))
    # Across-month repeatability of actual, fixed mix and the residual after a composition-only benchmark.
    rep=[]
    for unit,data,idx in [('gap',p,['control','band','item','gap_abs']),('group',group,['control','band','item'])]:
        for name in ['observed','observed_fixed_mix','residual','target_mix']:
            z=data.pivot(index=idx,columns='month',values=name).dropna()
            w=data[data.month=='nov'].set_index(idx).loc[z.index,'nov_weight']
            for mo1,mo2 in [('nov','oct'),('nov','sep'),('oct','sep')]:
                x=z[mo1].to_numpy();y=z[mo2].to_numpy()
                den=np.sqrt(avg((x-avg(x,w))**2,w)*avg((y-avg(y,w))**2,w))
                rep.append(dict(unit=unit,statistic=name,month1=mo1,month2=mo2,n=len(z),equal_mae=np.mean(abs(x-y)),weighted_mae=avg(abs(x-y),w),equal_sign=np.mean(np.sign(x)==np.sign(y)),weighted_sign=avg(np.sign(x)==np.sign(y),w),weighted_corr=avg((x-avg(x,w))*(y-avg(y,w)),w)/den if den>0 else np.nan))
    return p,group,pd.DataFrame(records),pd.DataFrame(rep)
def main(root,phasef,out):
    out.mkdir(parents=True,exist_ok=True)
    H=hist(root)
    r=pd.read_csv(phasef);r=r[(r.spec=='baseline')&(r.month=='nov')].copy()
    common=set(zip(r.control,r.band,r.gap_abs))
    datasets=[('pair_common',[0,6],'phase_f_common'),('pair_nov25',[0,6],'nov_min25'),('pair_nov100',[0,6],'nov_min100'),('curve_nov25',list(range(7)),'nov_min25'),('curve_nov100',list(range(7)),'nov_min100')]
    totals={name:[] for name in ['responses','nll_cells','shapes','group_shapes','metrics','repeatability','coverage','nll_summary','frozen_predictions','mixtures']}
    for label,windows,support in datasets:
        a,b,c,d,f,u=run(H,windows,support,common)
        x,g,met,rep=metrics(c)
        if label=='pair_common':
            q=pd.read_csv(phasef);q=q[q.spec=='baseline']
            check=x.merge(q,on=['month','control','band','gap_abs'],validate='one_to_one')
            assert len(check)==len(x)==len(q)
            assert np.max(abs(check.observed-check.total))<1e-12
            assert (check.nov_weight_x==check.baseline_weight).all()
        k=b.groupby(['month','model']).agg(games=('games','sum'),loss=('loss','sum')).reset_index()
        k['nll']=k.loss/k.games
        for name,frame in zip(totals,[a,b,x,g,met,rep,d,k,f,u]):
            totals[name].append(frame.assign(dataset=label))
        print(label,'groups',len(g[g.month=='nov'])/(1 if len(windows)==2 else 7),'gap pairs',len(d[d.month=='nov']),'target min signed/cat',d.all_signed_window_totals_positive.all(),d.all_category_totals_positive.all(),flush=True)
    for name,frames in totals.items():pd.concat(frames,ignore_index=True).to_csv(out/(name+'.csv'),index=False)
    (out/'input_sha256.json').write_text(json.dumps(dict(histograms=HASHES,phase_f_time_common_cells=sha(phasef)),indent=2)+'\n')
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
