"""Fixed-November directional composition contrast, global dyadic covariance.
Raw records stay in runner-local ephemeral storage. See PROTOCOL.md.
"""
import argparse,json,sys
from pathlib import Path
import numpy as np,pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'phase_j'))
from phase_j import support, CELL, KEY, CAUSE, read_counts, HASH

NAMES=['fixed_direction','checkmate_change','normal_nonmate_change','clock_change']

def aggregate(scores,white,black,players):
    p=np.stack([np.bincount(white,weights=scores[:,i],minlength=players+1)+
                np.bincount(black,weights=scores[:,i],minlength=players+1) for i in range(scores.shape[1])],axis=1)
    k=(np.minimum(white,black).astype(np.uint64)<<np.uint64(32))|np.maximum(white,black).astype(np.uint64)
    u,ix=np.unique(k,return_inverse=True)
    ds=np.stack([np.bincount(ix,weights=scores[:,i]) for i in range(scores.shape[1])],axis=1)
    return p,u,ds

def dyad_cov(p,keys,values):
    u,ix=np.unique(np.concatenate(keys),return_inverse=True)
    v=np.concatenate(values,axis=0)
    d=np.stack([np.bincount(ix,weights=v[:,i]) for i in range(v.shape[1])],axis=1)
    return p.T@p-d.T@d,len(u)

def coefficients(ref,pred,total_weight):
    gaps=ref.gap8.to_numpy(); a=ref.nov_weight.to_numpy()/total_weight
    Z=pred.pivot(index=['gap8','sign'],columns=['window','cause'],values='nov_category_share')
    Z=Z.reindex(pd.MultiIndex.from_product([gaps,[-1,1]],names=['gap8','sign']))
    early=Z.loc[:,[(0,c) for c in CAUSE]].to_numpy().reshape(len(gaps),2,3)
    late=Z.loc[:,[(6,c) for c in CAUSE]].to_numpy().reshape(len(gaps),2,3)
    assert np.isfinite(early).all() and np.isfinite(late).all()
    d=np.sign(late-early)
    coeff=np.zeros((len(gaps),2,2,4,3))
    for t,sgn in enumerate([-1,1]):
        coeff[:,t,:,0,:]=a[:,None,None]*sgn*d/4
        coeff[:,t,:,1:,:]=a[:,None,None,None]*sgn*np.eye(3)[None,None,:,:]/2
    return gaps,a,coeff.reshape(-1,4,3)

def points(counts,coef):
    n=counts.sum(axis=1)
    assert (n>0).all()
    q=counts/n[:,None]
    mu=np.einsum('imc,ic->im',coef,q)
    return mu.sum(axis=0),mu,q

def evaluate(pred,hist,ephemeral,out,recpath,expected_receipt):
    from hashlib import file_digest
    s,P=support(pred);out.mkdir(parents=True,exist_ok=True)
    rec=json.loads(recpath.read_text()); expected=json.loads(expected_receipt.read_text())
    for k in ['raw','selected','players','groups']:assert rec[k]==expected[k],k
    with hist.open('rb') as f:assert file_digest(f,'sha256').hexdigest()==expected['histogram_sha256']
    assert expected['predictions_content_sha256']==HASH and expected['matched_to_exact_histogram']
    counts=read_counts(hist);counts['gap8']=(counts.gap_abs*8).round().astype(int)
    counts=counts[counts.window.isin([0,6])].merge(s[KEY],on=KEY,validate='many_to_one')
    counts['cause']=counts.cause.map({v:i for i,v in enumerate(CAUSE)})
    total_weight=s.nov_weight.sum()
    player_scores=np.zeros((rec['players']+1,4));keys=[];values=[];iid=np.zeros((4,4))
    point=np.zeros(4); tv=0.;total=0;groupout=[];drop=np.zeros((31,4));dayok=np.ones(31,dtype=bool)
    daygames=np.zeros(32,dtype=np.int64);all_date_valid=rec['missing_day']==0
    for (ctrl,band,group),ref in s.groupby(['control','band','group']):
        ref=ref.sort_values('gap8')
        x=pd.read_csv(ephemeral/f'group-{group}.csv',dtype={'gap8':'int16','sign':'int8','window':'int8','cause':'int8','y':'int8','white_id':'uint32','black_id':'uint32','utc_day':'int8'})
        expected_counts=counts[(counts.control==ctrl)&(counts.band==band)].set_index(CELL)['count']
        got=x.groupby(CELL).size()
        pd.testing.assert_series_equal(got.sort_index().astype('int64'),expected_counts.sort_index().astype('int64'),check_names=False,check_index_type=False)
        assert x.utc_day.between(0,31).all() and (x.white_id!=x.black_id).all()
        gaps,w,coef=coefficients(ref,P[(P.control==ctrl)&(P.band==band)],total_weight)
        gapidx=np.searchsorted(gaps,x.gap8.to_numpy());assert np.array_equal(gaps[gapidx],x.gap8.to_numpy())
        k=4*gapidx+2*(x.window.to_numpy()==6)+(x.sign.to_numpy()==1)
        c=x.cause.to_numpy();ncell=len(gaps)*4
        cc=np.bincount(k*3+c,minlength=ncell*3).reshape(ncell,3)
        nn=cc.sum(axis=1);assert (nn>=25).all()
        pp,mu,q=points(cc,coef)
        q4=q.reshape(-1,2,2,3);gtv=float((w[:,None,None]*abs(q4[:,1]-q4[:,0])).sum()/4)
        assert pp[0]<=gtv+1e-12
        influence=(coef.transpose(0,2,1)[k,c]-mu[k])/nn[k,None]
        a,b=x.white_id.to_numpy(),x.black_id.to_numpy()
        assert a.max()<=rec['players'] and b.max()<=rec['players']
        ps,dk,dv=aggregate(influence,a,b,rec['players'])
        player_scores+=ps;keys.append(dk);values.append(dv);iid+=influence.T@influence
        point+=pp;tv+=gtv;total+=len(x)
        groupout.append({'control':ctrl,'band':int(band),'nov_weight':int(ref.nov_weight.sum()),'games':len(x),
             'fixed_direction':pp[0]/w.sum(),'within_pair_tv':gtv/w.sum(),**{NAMES[i]:pp[i]/w.sum() for i in range(1,4)}})
        day=x.utc_day.to_numpy().astype(int);daygames+=np.bincount(day,minlength=32)
        byday=np.bincount(day*ncell*3+k*3+c,minlength=32*ncell*3).reshape(32,ncell,3)
        if all_date_valid:
            for d in range(1,32):
                c0=cc-byday[d]
                if (c0.sum(axis=1)<25).any():dayok[d-1]=False
                else:drop[d-1]+=points(c0,coef)[0]
    assert total==rec['selected'] and int(daygames[0])==rec['missing_day']
    assert point[0]<=tv+1e-12 and abs(point[1:].sum())<1e-12
    cov,ndyads=dyad_cov(player_scores,keys,values)
    rows=[]
    for i,name in enumerate(NAMES):
        v=float(cov[i,i]); se=float(np.sqrt(v)) if v>=0 else None
        rows.append(dict(metric=name,estimate=float(point[i]),variance=v,dyadic_se=se,iid_variance=float(iid[i,i]),
            iid_se=float(np.sqrt(iid[i,i])),normal95_low=float(point[i]-1.95996398454*se) if se is not None else None,
            normal95_high=float(point[i]+1.95996398454*se) if se is not None else None))
    pd.DataFrame(rows).to_csv(out/'contrasts.csv',index=False)
    pd.DataFrame(groupout).to_csv(out/'groups.csv',index=False)
    pd.DataFrame(cov,index=NAMES,columns=NAMES).to_csv(out/'dyadic_covariance.csv')
    pd.DataFrame(iid,index=NAMES,columns=NAMES).to_csv(out/'iid_covariance.csv')
    days=[]
    for d in range(1,32):
        if daygames[d]:
            ok=all_date_valid and dayok[d-1]
            days.append(dict(day=d,removed_games=int(daygames[d]),supported=bool(ok),
                             **{n:float(drop[d-1,i]) if ok else None for i,n in enumerate(NAMES)}))
    pd.DataFrame(days).to_csv(out/'leave_day_out.csv',index=False)
    (out/'receipt.json').write_text(json.dumps(dict(**rec,reference_histogram_sha256=expected['histogram_sha256'],
        prediction_content_sha256=HASH,dyads=ndyads,within_pair_tv=tv,fixed_direction=float(point[0]),
        tv_minus_fixed_direction=tv-float(point[0]),calendar_days=len(days),supported_calendar_days=sum(x['supported'] for x in days),
        estimand='fixed November directional contrast; TV descriptive; cross-group dyadic covariance'),indent=2)+'\n')

def test():
    # Include shared players & reversed dyads spanning two artificial groups.
    a=np.array([1,2,3,1,4,2],dtype=np.uint32);b=np.array([2,1,4,5,3,5],dtype=np.uint32)
    psi=np.array([[.2,.1],[-.1,.3],[.01,-.2],[.3,-.2],[.2,.4],[-.4,.1]])
    pp=[];kk=[];vv=[]
    for ix in [slice(0,3),slice(3,6)]:
        p,k,v=aggregate(psi[ix],a[ix],b[ix],5);pp.append(p);kk.append(k);vv.append(v)
    actual,_=dyad_cov(sum(pp),kk,vv)
    shared=(a[:,None]==a)|(a[:,None]==b)|(b[:,None]==a)|(b[:,None]==b)
    assert np.allclose(actual,psi.T@shared@psi)
    # Known four-cell categorical law and fixed sign direction; 300 conditional graph simulations.
    rng=np.random.default_rng(20261217);N=8000;players=600
    w=rng.integers(1,players+1,N);b=rng.integers(1,players+1,N);b[w==b]=b[w==b]%players+1
    k=np.repeat(np.arange(4),N//4);t=k//2;coef=np.where(t==1,1,-1)/2
    p0=np.where(t==1,.65,.35);nn=np.bincount(k);truth=.3;hits=0;ests=[];variances=[];neg=0
    for _ in range(300):
        u=rng.choice([-1,1],players+1);y=(rng.random(N)<p0+.10*(u[w]+u[b])).astype(float)
        q=np.bincount(k,weights=y)/nn;est=float((q[2:].sum()-q[:2].sum())/2)
        sc=(coef*(y-q[k])/nn[k])[:,None]
        p,dk,dv=aggregate(sc,w,b,players);C,_=dyad_cov(p,[dk],[dv]);v=float(C[0,0])
        ests.append(est);variances.append(v)
        if v<0:neg+=1
        else:hits+=abs(est-truth)<=1.95996398454*np.sqrt(v)
    assert abs(np.mean(ests)-truth)<.005
    print(json.dumps({'synthetic_exact_cross_group_covariance':'pass','simulations':300,'truth':truth,'mean':float(np.mean(ests)),
        'empirical_variance':float(np.var(ests,ddof=1)),'mean_dyadic_variance':float(np.mean(variances)),
        'normal_interval_coverage':hits/300,'negative_variances':neg}))
if __name__=='__main__':
    p=argparse.ArgumentParser();sp=p.add_subparsers(dest='action',required=True);sp.add_parser('test')
    e=sp.add_parser('evaluate')
    for k in ['pred','hist','ephemeral','out','recpath','expected_receipt']:e.add_argument(k,type=Path)
    a=p.parse_args()
    if a.action=='test':test()
    else:evaluate(a.pred,a.hist,a.ephemeral,a.out,a.recpath,a.expected_receipt)
