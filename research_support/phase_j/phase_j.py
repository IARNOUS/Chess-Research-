"""Full-stream player-dependence / activity robustness on fixed Phase I pair support.
Player rows are transient within the runner; only group-level summaries leave it.
"""
import argparse,gzip,hashlib,json,sys
from pathlib import Path
import numpy as np,pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'phase_i'))
from evaluate_forward import read_counts
HASH='33722c20fbc346033b2c7cf50ea4d746958e558694931bff6b14e0a365e40a02'
KEY=['control','band','gap8']
CELL=['gap8','window','sign','cause','y']
CAUSE=['checkmate','normal_decisive_nonmate','clock']
def support(pred):
    op=gzip.open if str(pred).endswith('.gz') else open
    with op(pred,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==HASH
    p=pd.read_csv(pred);p=p[p.dataset=='pair_nov25'].copy();p['gap8']=(p.gap_abs*8).round().astype(int)
    assert np.allclose(p.gap8,p.gap_abs*8)
    s=p[KEY+['nov_weight']].drop_duplicates().sort_values(KEY).reset_index(drop=True)
    assert len(s)==251 and not s.duplicated(KEY).any()
    groups=s[['control','band']].drop_duplicates().reset_index(drop=True).assign(group=lambda x:x.index)
    assert len(groups)==49
    return s.merge(groups,on=['control','band'],validate='many_to_one'),p

def prepare(pred,out):
    s,_=support(pred);s[KEY+['group']].to_csv(out,sep='\t',index=False,header=False)

def calc(data,ref,weights,minimum=25,variance=False):
    ks=['gap8','window','sign']; v=data.copy()
    v['w']=weights;v['wy']=weights*v.y
    g=v.groupby(ks).agg(n=('y','size'),den=('w','sum'),wins=('wy','sum')).reset_index()
    nmin=int(g.n.min()) if len(g) else 0
    if len(g)!=4*len(ref) or nmin<minimum or (g.den<=0).any():
        return dict(status='insufficient_support',games=len(v),min_cell=nmin,found_cells=len(g),required_cells=4*len(ref))
    g['q']=g.wins/g.den
    r=ref[['gap8','nov_weight']].copy();r['a']=r.nov_weight/r.nov_weight.sum()
    g=g.merge(r,on='gap8',validate='many_to_one')
    g['c']=g.a*g.sign*np.where(g.window==6,1,-1)/(g.gap8/4)
    R=float((g.c*g.q).sum())
    out=dict(status='ok',estimate=R,games=len(v),min_cell=nmin)
    # For conditional composition TV use the same fixed gap weights and equal signs.
    a=v.groupby(ks+['cause']).w.sum().unstack(fill_value=0).reindex(columns=range(3),fill_value=0)
    a=a.div(a.sum(axis=1),axis=0)
    tv=0.5*(a.xs(6,level='window')-a.xs(0,level='window')).abs().sum(axis=1)
    out['within_pair_tv']=float(np.average(tv,weights=tv.index.get_level_values('gap8').map(r.set_index('gap8').a)))
    if variance:
        z=v.merge(g[ks+['q','c','den']],on=ks,validate='many_to_one')
        psi=(z.c*z.w*(z.y-z.q)/z.den).to_numpy()
        w=z.white_id.to_numpy(np.uint64);b=z.black_id.to_numpy(np.uint64)
        assert (w!=b).all() and max(w.max(),b.max())<2**32
        _,ix=np.unique(np.concatenate([w,b]),return_inverse=True)
        player=np.bincount(ix,weights=np.tile(psi,2))
        dyadkey=(np.minimum(w,b)<<np.uint64(32))|np.maximum(w,b)
        _,di=np.unique(dyadkey,return_inverse=True)
        dyad=np.bincount(di,weights=psi)
        vv=float(player@player-dyad@dyad);iid=float(psi@psi)
        out.update(dyadic_variance=vv,iid_variance=iid,variance_ratio=vv/iid if iid>0 else None,dyadic_se=float(np.sqrt(vv)) if vv>=0 else None,iid_se=float(np.sqrt(iid)),dyads=len(dyad))
        if vv>=0:out['normal_95_low']=R-1.95996398454*np.sqrt(vv);out['normal_95_high']=R+1.95996398454*np.sqrt(vv)
        else:out['status']='negative_dyadic_variance_estimate'
    return out

def split(ids):
    # Integer player codes are unique within the run; fixed, seed-mixed assignment.
    x=ids.astype(np.uint64)+np.uint64(0x9e3779b97f4a7c15)
    x=(x^(x>>np.uint64(30)))*np.uint64(0xbf58476d1ce4e5b9)
    x=(x^(x>>np.uint64(27)))*np.uint64(0x94d049bb133111eb)
    return (x^(x>>np.uint64(31)))&np.uint64(1)

def evaluate(pred,hist,ephemeral,out,receipt):
    s,p=support(pred);out.mkdir(parents=True,exist_ok=True)
    counts=read_counts(hist);counts['gap8']=(counts.gap_abs*8).round().astype(int)
    counts=counts[counts.window.isin([0,6])].merge(s[KEY],on=KEY,validate='many_to_one')
    counts['cause']=counts.cause.map({v:i for i,v in enumerate(CAUSE)})
    rec=json.loads(receipt.read_text());rows=[];degs=[];comp=[];total=0
    for (ctrl,band,group),ref in s.groupby(['control','band','group']):
        data=pd.read_csv(ephemeral/f'group-{group}.csv',dtype={'gap8':'int16','sign':'int8','window':'int8','cause':'int8','y':'int8','white_id':'uint32','black_id':'uint32'})
        assert data.y.isin([0,1]).all() and data.cause.isin([0,1,2]).all() and data.sign.isin([-1,1]).all() and data.window.isin([0,6]).all()
        expected=counts[(counts.control==ctrl)&(counts.band==band)].set_index(CELL)['count']
        got=data.groupby(CELL).size()
        pd.testing.assert_series_equal(got.sort_index().astype('int64'),expected.sort_index().astype('int64'),check_names=False,check_index_type=False)
        total+=len(data)
        ids,ix,n=np.unique(np.concatenate([data.white_id.to_numpy(),data.black_id.to_numpy()]),return_inverse=True,return_counts=True)
        degree_w=n[ix[:len(data)]];degree_b=n[ix[len(data):]]
        base=calc(data,ref,np.ones(len(data)),variance=True)
        predobs=p[(p.control==ctrl)&(p.band==band)]
        # Direct target-vs-November termination TV, exact audited cell counts, equal signs/windows.
        a=data.groupby(['gap8','window','sign','cause']).size().rename('n').reset_index()
        a=a.merge(predobs[['gap8','window','sign','cause','nov_category_share']].assign(cause=lambda x:x.cause.map({v:i for i,v in enumerate(CAUSE)})),on=['gap8','window','sign','cause'],how='outer',validate='one_to_one').fillna({'n':0})
        a['q']=a.n/a.groupby(['gap8','window','sign']).n.transform('sum')
        a['absdiff']=(a.q-a.nov_category_share).abs()
        vv=a.groupby(['gap8','window','sign']).absdiff.sum()/2
        tv=float(np.average(vv,weights=vv.index.get_level_values('gap8').map(ref.set_index('gap8').nov_weight)))
        comp.append(dict(control=ctrl,band=int(band),nov_weight=int(ref.nov_weight.sum()),same_window_tv_vs_nov=tv,within_pair_tv=base.get('within_pair_tv')))
        label=dict(control=ctrl,band=int(band),nov_weight=int(ref.nov_weight.sum()))
        rows.append(dict(**label,analysis='all_games',**base))
        deg=dict(**label,games=len(data),players=len(ids),repeat_incidence=float(n[n>1].sum()/n.sum()),median_degree=float(np.median(n)),max_degree=int(n.max()))
        for frac,name in [(.01,'exclude_top_1pct'),(.05,'exclude_top_5pct')]:
            # Include every tie at the activity threshold; report actual removed player share.
            top=max(1,int(np.ceil(frac*len(n))));cut=int(np.sort(n)[-top])
            keep=(degree_w<cut)&(degree_b<cut)
            deg[name+'_threshold']=cut;deg[name+'_player_share']=float(np.mean(n>=cut));deg[name+'_incidence_share']=float(n[n>=cut].sum()/n.sum());deg[name+'_game_share']=float((~keep).mean())
            rows.append(dict(**label,analysis=name,**calc(data[keep],ref,np.ones(int(keep.sum())))))
        degs.append(deg)
        rows.append(dict(**label,analysis='inverse_incidence',**calc(data,ref,.5*(1./degree_w+1./degree_b))))
        for k in [0,1]:
            keep=(split(data.white_id.to_numpy())==k)&(split(data.black_id.to_numpy())==k)
            rows.append(dict(**label,analysis=f'disjoint_half_{k}',**calc(data[keep],ref,np.ones(int(keep.sum())))))
    assert total==rec['selected'] and rec['groups']==49
    R=pd.DataFrame(rows);R.to_csv(out/'group_results.csv',index=False);pd.DataFrame(degs).to_csv(out/'activity.csv',index=False);pd.DataFrame(comp).to_csv(out/'composition.csv',index=False)
    base=R[R.analysis=='all_games'][['control','band','estimate','within_pair_tv','nov_weight']].rename(columns={'estimate':'base','within_pair_tv':'base_tv'})
    summary=[]
    for name,q in R.groupby('analysis'):
        j=q.merge(base,on=['control','band','nov_weight'],validate='one_to_one')
        j=j[j.estimate.notna()&j.base.notna()]
        if len(j):
            summary.append(dict(analysis=name,groups=len(j),coverage=float(j.nov_weight.sum()/base.nov_weight.sum()),weighted_mae_vs_all=float(np.average(abs(j.estimate-j.base),weights=j.nov_weight)),weighted_sign_agreement=float(np.average(np.sign(j.estimate)==np.sign(j.base),weights=j.nov_weight)),weighted_tv_mae_vs_all=float(np.average(abs(j.within_pair_tv-j.base_tv),weights=j.nov_weight))))
        else:summary.append(dict(analysis=name,groups=0,coverage=0))
    pd.DataFrame(summary).to_csv(out/'sensitivity_summary.csv',index=False)
    (out/'receipt.json').write_text(json.dumps(dict(**rec,histogram_sha256=hashlib.sha256(hist.read_bytes()).hexdigest(),predictions_content_sha256=HASH,matched_to_exact_histogram=True),indent=2)+'\n')

def test():
    # Known exact dyadic covariance: compute same result via direct double sum.
    ref=pd.DataFrame({'gap8':[1,3],'nov_weight':[20,30]});r=[]
    for g in [1,3]:
        for win in [0,6]:
            for sign in [-1,1]:
                for j in range(32):
                    r.append(dict(gap8=g,window=win,sign=sign,cause=j%3,y=int((j+sign+int(win>0))%4<2),white_id=j%7+1,black_id=j%5+100))
    d=pd.DataFrame(r);a=calc(d,ref,np.ones(len(d)),variance=True)
    assert a['games']==len(d) and a['min_cell']==32
    ref=ref.assign(a=ref.nov_weight/ref.nov_weight.sum())
    z=d.merge(ref,on='gap8');q=z.groupby(['gap8','window','sign']).y.transform('mean')
    n=z.groupby(['gap8','window','sign']).y.transform('size')
    psi=(z.a*z.sign*np.where(z.window==6,1,-1)/(z.gap8/4)*(z.y-q)/n).to_numpy()
    w=z.white_id.to_numpy();b=z.black_id.to_numpy();shared=(w[:,None]==w)|(w[:,None]==b)|(b[:,None]==w)|(b[:,None]==b)
    exact=float((np.outer(psi,psi)*shared).sum())
    assert abs(exact-a['dyadic_variance'])<1e-12
    assert calc(d[d.window==0],ref,np.ones(len(d)//2))['status']=='insufficient_support'
    print('Phase J synthetic exact dyadic, support, and weighting tests passed')

if __name__=='__main__':
    ap=argparse.ArgumentParser();sp=ap.add_subparsers(dest='action',required=True)
    p=sp.add_parser('prepare');p.add_argument('pred',type=Path);p.add_argument('out',type=Path)
    p=sp.add_parser('evaluate')
    for key in ['pred','hist','ephemeral','out','receipt']:p.add_argument(key,type=Path)
    sp.add_parser('test')
    a=ap.parse_args()
    if a.action=='prepare':prepare(a.pred,a.out)
    elif a.action=='evaluate':evaluate(a.pred,a.hist,a.ephemeral,a.out,a.receipt)
    else:test()
