"""Exact fixed Phase N contrast and global dyadic covariance, no player IDs exported."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np,pandas as pd
from scipy.special import logit
HERE=Path(__file__).resolve().parent
CTRLS=['60+0','180+0','180+2','300+0','600+0','600+5']
CAUSES=['board_decisive','clock_win']
COLS=['control','band','g','stage','cause']
Z=2.241402727604947
GFILE=HERE/'frozen/gradient_coefficients.csv'
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def coef():
    assert sha(GFILE)=='ba7a3cf028622f6877e16e4db0e946b93a791966f11cf11b62adee8d6bdfbc2b'
    idx=pd.MultiIndex.from_product([CTRLS,range(800,2200,200),np.arange(-7,8,2)/8,[0,1],CAUSES],names=COLS)
    c=pd.read_csv(GFILE).set_index(COLS).coefficient.reindex(idx)
    assert len(c)==1344 and c.notna().all()
    return c.to_numpy().reshape(6,224)

def hist_counts(path,expected_sha):
    assert sha(path)==expected_sha,'histogram hash mismatch'
    arr=np.zeros((6,224,2),dtype=np.int64)
    for h in pd.read_csv(path,usecols=['control','rating','gap','cause','result','plies','count'],chunksize=2000000):
        t=(h.plies+1)//2
        ii=h.control.isin(CTRLS)&h.rating.between(800,2199)&h.gap.between(-100,99)&h.result.isin(['1-0','0-1'])&h.cause.isin(['checkmate','normal_decisive_nonmate','clock'])&(t.between(11,20)|t.between(41,50))
        d=h[ii];t=t[ii]
        k=(((d.rating.to_numpy()-800)//200*8+(d.gap.to_numpy()+100)//25)*2+(t.to_numpy()>=41))*2+(d.cause.to_numpy()=='clock')
        c=pd.Categorical(d.control,categories=CTRLS).codes
        y=(d.result.to_numpy()=='1-0')
        np.add.at(arr,(c,k,y.astype(int)),d['count'].to_numpy())
    assert (arr.sum(2)>=25).all(),'unsupported cells'
    return arr

def points(counts,a):
    n=counts.sum(2);q=counts[:,:,1]/n
    mu=a*q
    return mu.reshape(6,112,2).sum(axis=1),q,n

def aggregate(sc,a,b,players):
    p=np.stack([np.bincount(a,weights=sc[:,i],minlength=players+1)+np.bincount(b,weights=sc[:,i],minlength=players+1) for i in range(2)],axis=1)
    dk=(np.minimum(a,b).astype(np.uint64)<<np.uint64(32))|np.maximum(a,b).astype(np.uint64)
    u,ix=np.unique(dk,return_inverse=True)
    d=np.stack([np.bincount(ix,weights=sc[:,i]) for i in range(2)],axis=1)
    return p,u,d
def dyad_cov(p,keys,vals):
    u,ix=np.unique(np.concatenate(keys),return_inverse=True)
    v=np.concatenate(vals)
    d=np.stack([np.bincount(ix,weights=v[:,i],minlength=len(u)) for i in range(2)],axis=1)
    return p.T@p-d.T@d,len(u)
def row(c,k,estimate,var,iid):
    se=float(np.sqrt(var)) if np.isfinite(var) and var>0 else None
    return dict(control=c,cause=k,gradient=estimate,dyadic_variance=var,dyadic_se=se,
      lower_97_5=estimate-Z*se if se is not None else None,upper_97_5=estimate+Z*se if se is not None else None,
      iid_se=float(np.sqrt(iid)),status='estimated' if se is not None else 'unresolved')
def hist_only(path,out,expected):
    a=coef();C=hist_counts(path,expected);p,q,n=points(C,a)
    vi=(a*a*q*(1-q)/n).reshape(6,112,2).sum(1)
    rows=[]
    for i,c in enumerate(CTRLS):
        for j,k in enumerate(CAUSES):
            rows.append(dict(control=c,cause=k,gradient=p[i,j],iid_se=np.sqrt(vi[i,j]),games=int(n[i,j::2].sum()),min_cell=int(n[i,j::2].min())))
    for j,k in enumerate(CAUSES):
        rows.append(dict(control='pooled_equal_control',cause=k,gradient=p[:,j].mean(),iid_se=np.sqrt(vi[:,j].sum()/36),games=int(n[:,j::2].sum()),min_cell=int(n[:,j::2].min())))
    pd.DataFrame(rows).to_csv(out,index=False)
def halves(ephemeral,out):
    h=pd.read_csv(ephemeral/'halves.csv')
    assert len(h)==6*8*8*2*10
    rows=[]
    for (c,half),d in h.groupby(['control','half']):
        if d.n.le(0).any():
            rows.append(dict(control=c,half=half,status='insufficient denominator'));continue
        # Exact original 70-bin half-count denominator smoothing, then equal signed-gap average.
        for x in ['checkmate','nonmate']:d[x]=(d[x]+.5)/(d.n+35)
        P=d.groupby(['band','window'])[['checkmate','nonmate']].mean()
        P=P.nonmate/P.sum(axis=1)
        x=(np.array([600,800,1000,1200,1400,1800,2000])-1600)/500
        A=logit(P.loc[1600].values)
        Y=np.stack([logit(P.loc[b].values)-A for b in [600,800,1000,1200,1400,1800,2000]])
        beta=float(np.linalg.lstsq(x[:,None],Y,rcond=None)[0].mean())
        rows.append(dict(control=c,half=half,beta_local=beta,multiplier_local=np.exp(beta/5),min_pregame_n=int(d.n.min()),status='descriptive'))
    df=pd.DataFrame(rows)
    # Fold-specific shared coefficient: exactly equal control contribution.
    for i,r in df.iterrows():
        z=df[(df.half==r.half)&(df.control!=r.control)]
        if len(z)==5 and z.status.eq('descriptive').all():
            df.loc[i,'beta_shared']=z.beta_local.mean();df.loc[i,'multiplier_shared']=np.exp(z.beta_local.mean()/5)
    df.to_csv(out/'player_half_betas.csv',index=False)
def evaluate(path,expected,ephemeral,receipt,out,expected_raw):
    a=coef();C=hist_counts(path,expected);p,q,n=points(C,a)
    rec=json.loads(receipt.read_text());assert rec['raw']==expected_raw,'raw game count mismatch'
    players=int(rec['players']);total=0
    ps=np.zeros((players+1,2));keys=[];vals=[];iid=np.zeros((2,2));rows=[]
    dt=np.dtype([('a','<u4'),('b','<u4'),('k','<u2'),('y','u1'),('pad','u1')])
    for i,c in enumerate(CTRLS):
        f=ephemeral/f'control-{i}.bin';assert f.stat().st_size%dt.itemsize==0
        x=np.fromfile(f,dtype=dt);k=x['k'].astype(np.int64);y=x['y'].astype(np.int64)
        assert len(x)>0 and k.max()<224 and y.max()<=1 and (x['pad']==0).all()
        assert (x['a']!=x['b']).all() and min(x['a'].min(),x['b'].min())>0 and max(x['a'].max(),x['b'].max())<=players
        count=np.bincount(k*2+y,minlength=448).reshape(224,2)
        np.testing.assert_array_equal(count,C[i],err_msg=c)
        sc=np.zeros((len(x),2));sc[np.arange(len(x)),k%2]=a[i,k]*(y-q[i,k])/n[i,k]
        P,K,V=aggregate(sc,x['a'],x['b'],players)
        local=P.T@P-V.T@V;liid=sc.T@sc
        for j,name in enumerate(CAUSES):rows.append(row(c,name,p[i,j],local[j,j],liid[j,j]))
        ps+=P/6;keys.append(K);vals.append(V/6);iid+=liid/36;total+=len(x)
        del x,k,y,sc,P,V,K
    assert total==rec['selected']==int(C.sum())
    cov,ndyads=dyad_cov(ps,keys,vals)
    point=p.mean(0)
    for j,name in enumerate(CAUSES):rows.append(row('pooled_equal_control',name,point[j],cov[j,j],iid[j,j]))
    out.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(rows).to_csv(out/'dyadic_gradient_intervals.csv',index=False)
    pd.DataFrame(cov,index=CAUSES,columns=CAUSES).to_csv(out/'pooled_covariance.csv')
    pd.DataFrame(iid,index=CAUSES,columns=CAUSES).to_csv(out/'pooled_iid_covariance.csv')
    vals_eig=np.linalg.eigvalsh(cov)
    status='unresolved' if not np.isfinite(cov).all() or np.any(vals_eig<=0) else 'computed'
    passed=bool(status=='computed' and point[0]<=-.001 and point[1]>=.001 and (p[:,0]<0).sum()>=5 and (p[:,1]>0).sum()>=5 and point[0]+Z*np.sqrt(cov[0,0])<0 and point[1]-Z*np.sqrt(cov[1,1])>0)
    halves(ephemeral,out)
    (out/'receipt.json').write_text(json.dumps(dict(raw=rec['raw'],selected=total,players=players,dyads=ndyads,same_half_games=rec['same_half_games'],matched_exact_histogram=True,hist_sha256=expected,coefficients_sha256=sha(GFILE),pooled_covariance_status=status,gradient_gate=passed if status=='computed' else None,gate_interpretation='development diagnostic only for historical archives; not independent validation'),indent=2)+'\n')
def test():
    a=np.array([1,2,3,1,4,2],dtype=np.uint32);b=np.array([2,1,4,5,3,5],dtype=np.uint32)
    s=np.array([[.2,0],[0,.3],[.01,0],[0,-.2],[.2,0],[0,.1]])
    P=[];K=[];V=[]
    for i in [slice(0,3),slice(3,6)]:
        p,k,v=aggregate(s[i],a[i],b[i],5);P.append(p);K.append(k);V.append(v)
    actual,_=dyad_cov(sum(P),K,V)
    shared=(a[:,None]==a)|(a[:,None]==b)|(b[:,None]==a)|(b[:,None]==b)
    np.testing.assert_allclose(actual,s.T@shared@s)
    print('Exact covariance test spanning reversed dyads and both channels: PASS')
if __name__=='__main__':
    p=argparse.ArgumentParser();s=p.add_subparsers(dest='action',required=True);s.add_parser('test')
    h=s.add_parser('hist');h.add_argument('hist',type=Path);h.add_argument('sha256');h.add_argument('out',type=Path)
    e=s.add_parser('evaluate');e.add_argument('hist',type=Path);e.add_argument('sha256');e.add_argument('ephemeral',type=Path);e.add_argument('receipt',type=Path);e.add_argument('out',type=Path);e.add_argument('expected_raw',type=int)
    a=p.parse_args()
    if a.action=='test':test()
    elif a.action=='hist':hist_only(a.hist,a.out,a.sha256)
    else:evaluate(a.hist,a.sha256,a.ephemeral,a.receipt,a.out,a.expected_raw)
