"""Post-lock reviewer response; no new archive or frozen-model updates.
Usage: python response_audit.py HIST_ROOT FROZEN_JSON SEPT_INTERVALS PHASE_F_TIME_CELLS OUT
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
import pandas as pd
from scipy.special import expit,logit
from scipy.optimize import brentq

MONTHS=('nov','oct','sep')
HASHES=dict(nov="b30548367b9d3d663d811fab41374769b7bde2051ebb61d756d6b6fd93fe8bd6",
oct="92f18ffbd83493c5c619f3ceef8e5d610578de41526141d6a2b65a52cea47442",
sep="3a4cc3410f67d19f6e3ec7f8ec0cbd5821535a014d41a0a2cc56244d9de37bf2")
CAUSES=('checkmate','normal_decisive_nonmate','clock')
KEY=['control','band','gap_abs']
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def slope(p,t):
    g=p.index.to_numpy(); y=p[('1-0',t)].to_numpy(); n=y+p[('0-1',t)].to_numpy()
    X=np.column_stack((np.ones(len(g)),g)); b=np.zeros(2)
    for _ in range(100):
        q=expit(X@b); step=np.linalg.solve(X.T@((n*q*(1-q))[:,None]*X),X.T@(y-n*q));b+=step
        if max(abs(step))<1e-11:return b[1]
    raise RuntimeError('nonconvergence')
def paired(a,t1,t2):
    p=a[a.t.isin([t1,t2])].pivot(index='g',columns='t',values=['0-1','1-0']).fillna(0)
    if not all((c,t) in p for c in ['0-1','1-0'] for t in [t1,t2]):return p.iloc[:0]
    p=p[(p['0-1']+p['1-0']).min(axis=1)>=100]
    return p.loc[[g for g in p.index if -g in p.index]]
def calc(p,t1,t2):return slope(p,t2)-slope(p,t1),int(p.to_numpy().sum())
def avg(x,w):return np.average(x,weights=w)
def delta(q,w,g):
    z=(q*w).sum(axis=2)
    return ((z[1,1]-z[1,0])-(z[0,1]-z[0,0]))/(2*g)
def main(root,frozen,interval,phase_f,out):
    out.mkdir(parents=True,exist_ok=True)
    F=json.load(open(frozen)); S=set(tuple(x) for x in F['support'])
    I=pd.read_csv(interval); Ia=I[I.model=='A']; assert len(Ia)==444
    scores=[]
    for model,x in I.groupby('model'):
        err=abs(x.predicted-x.observed)
        scores.append(dict(model=model,cells=len(x),weighted_mae=avg(err,x.weight),equal_mae=err.mean()))
    scores.append(dict(model='zero_change',cells=len(Ia),weighted_mae=avg(abs(Ia.observed),Ia.weight),equal_mae=abs(Ia.observed).mean()))
    pd.DataFrame(scores).to_csv(out/'locked_interval_baselines.csv',index=False)
    phase=pd.read_csv(phase_f); phase=phase[phase.spec=='baseline'].copy()
    assert len(phase)>0
    D={}; C={}; skew=[]
    for m in MONTHS:
        path=root/m/'extended_hist.csv'; assert sha(path)==HASHES[m]
        d=pd.read_csv(path,usecols=['control','rating','gap','equal','cause','result','plies','count'])
        d=d[d.plies>0].copy(); d['band']=d.rating//200*200
        # exact plies; exclude both draws and clock endings for board-decisive skew.
        for ctrl in ('60+0','180+0','180+2','300+0','600+0','600+5'):
            a=d[(d.control==ctrl)&(d.equal==1)]
            board=a[a.cause.isin(CAUSES[:2])&a.result.isin(['1-0','0-1'])]
            for band,b in board.groupby('band'):
                w=b['count'].to_numpy();x=b.plies.to_numpy()
                if w.sum()<2400:continue
                mu=avg(x,w);v=avg((x-mu)**2,w);sk=avg((x-mu)**3,w)/v**1.5
                ab=a[a.band==band]
                skew.append(dict(month=m,control=ctrl,band=band,board_games=int(w.sum()),skew=sk,near_equal_all=int(ab['count'].sum()),clock_games=int(ab.loc[ab.cause=='clock','count'].sum())))
        d=d[d.gap.between(-400,399)&d.result.isin(['1-0','0-1'])&d.cause.isin(CAUSES)].copy()
        d['g']=(d.gap+np.where(d.gap.between(-200,199),12.5,25))/100
        d['moves']=(d.plies+1)//2;d['t']=np.minimum((d.plies-1)//10,24)*5+3
        j=d[d.moves.between(16,20)|d.moves.between(46,50)].copy()
        j['window']=(j.moves>=46).astype(int);j['y']=(j.result=='1-0').astype(int)
        z=j.groupby(['control','band','g','window','cause','y'])['count'].sum().reset_index()
        C[m]={}
        for (ctrl,band),x in z.groupby(['control','band']):
            for gap,sub in x.groupby(x.g.abs()):
                n=np.zeros((2,2,3,2),dtype=np.int64)
                for row in sub.itertuples():n[row.window,int(row.g>0),CAUSES.index(row.cause),row.y]=row.count
                if n.min()>=25:C[m][(ctrl,band,gap)]=n
        if m!='nov':
            d['cause']=d.cause.replace({'clock':'clock_win'})
            z=d.groupby(['control','band','g','t','cause','result'])['count'].sum().unstack(fill_value=0).reset_index()
            z=z[z.apply(lambda x:(x.control,x.band,x.g) in S,axis=1)]
            D[m]={k:v for k,v in z.groupby(['control','band','cause'])}
        print('loaded',m,flush=True)
    sk=pd.DataFrame(skew);sk.to_csv(out/'skew_by_band.csv',index=False)
    # common bands among all three months for each control
    common=sk.groupby(['control','band']).month.nunique().reset_index(name='n');common=common[common.n==3][['control','band']]
    sk=sk.merge(common,on=['control','band'])
    sums=[]
    for (m,c),x in sk.groupby(['month','control']):
        sums.append(dict(month=m,control=c,bands=len(x),board_games=x.board_games.sum(),weighted_skew=avg(x['skew'],x.board_games),clock_share=x.clock_games.sum()/x.near_equal_all.sum()))
    pd.DataFrame(sums).to_csv(out/'skew_summary.csv',index=False)
    # reconstruct archived slopes and weights then compare Oct/Sep on intersection of mirrored gap cells.
    rep=[]
    for row in Ia.itertuples():
        k=(row.control,row.band,row.cause); t1,t2=row.t1,row.t2
        p=paired(D['sep'][k],t1,t2); assert len(p)>=6
        v,w=calc(p,t1,t2);assert abs(v-row.observed)<1e-6 and w==row.weight
        if k not in D['oct']:continue
        q=paired(D['oct'][k],t1,t2); both=p.index.intersection(q.index)
        if len(both)<6:continue
        vs,ws=calc(p.loc[both],t1,t2);vo,wo=calc(q.loc[both],t1,t2)
        rep.append(dict(control=row.control,band=row.band,cause=row.cause,t1=t1,t2=t2,sep=vs,oct=vo,sep_weight=ws,oct_weight=wo,matched_signed_gaps=len(both)))
    r=pd.DataFrame(rep);r.to_csv(out/'interval_reproducibility_cells.csv',index=False)
    err=abs(r.sep-r.oct)
    pd.DataFrame([dict(cells=len(r),weighted_mae=avg(err,r.sep_weight),equal_mae=err.mean(),zero_weighted=avg(abs(r.sep),r.sep_weight))]).to_csv(out/'interval_reproducibility_summary.csv',index=False)
    # conditional null: target cause mixture, Nov category/sign outcome rate pooled over two windows.
    # alternative allows target time-specific center but fixes November cause logit gap contrast.
    rows=[]
    for row in phase.itertuples():
        k=(row.control,row.band,row.gap_abs); g=row.gap_abs; m=row.month
        n=C[m][k]; nn=n.sum(axis=3); w=nn/nn.sum(axis=2,keepdims=True); q=n[:,:,:,1]/nn
        assert abs(delta(q,w,g)-row.total)<1e-12 and n.sum()==row.weight
        tr=C['nov'][k].sum(axis=0); q0=(tr[:,:,1]+.5)/(tr.sum(axis=2)+1)
        strict=delta(np.broadcast_to(q0,(2,2,3)),w,g)
        a0=logit(q0); bet=(a0[1]-a0[0])/2; q1=np.zeros_like(q)
        for t in range(2):
            for c in range(3):
                sign=np.array([-1.,1.]); counts=nn[t,:,c]; wins=n[t,:,c,1].sum()
                center=brentq(lambda a: (counts*expit(a+bet[c]*sign)).sum()-wins,-40,40)
                q1[t,:,c]=expit(center+bet[c]*sign)
        relaxed=delta(q1,w,g)
        rows.append(dict(month=m,control=k[0],band=k[1],gap_abs=g,weight=row.weight,nov_weight=row.baseline_weight,observed=row.total,composition_only=strict,composition_plus_color=relaxed,residual_strict=row.total-strict,residual_color=row.total-relaxed))
    N=pd.DataFrame(rows);N.to_csv(out/'selection_null_cells.csv',index=False)
    rr=[]
    for (m,c,b),x in N.groupby(['month','control','band']):
        rr.append(dict(month=m,control=c,band=b,cells=len(x),games=x.weight.sum(),nov_weight=x.nov_weight.sum(),**{name:avg(x[name],x.nov_weight) for name in ['observed','composition_only','composition_plus_color','residual_strict','residual_color']}))
    U=pd.DataFrame(rr);U.to_csv(out/'selection_null_summary.csv',index=False)
    print(U[(U.control=='180+0')&U.band.isin([1000,2200])].to_string(index=False),flush=True)
    print(pd.DataFrame(sums).to_string(index=False),flush=True);print('interval reproducibility',len(r),avg(err,r.sep_weight),err.mean(),flush=True)
    (out/'input_sha256.json').write_text(json.dumps(dict(histograms=HASHES,**{str(p.name):sha(p) for p in [frozen,interval,phase_f]}),indent=2)+'\n')
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
