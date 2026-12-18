"""Retrospective diagnostic of opposing rating gradients of near-equal winner gap response.
Append-only after initial Phase N pattern identified. All alternative windows listed in output;
not a new independent test. Both floor and ceil grouping, three window pairs, min 25 decisive
per signed stage, common ±100-point support and 7 rating bands (800–2200).
"""
import sys,hashlib,itertools,json
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import spearmanr
ROOT=Path(__file__).resolve().parent;path=Path(sys.argv[1]);EXPECTED=sys.argv[2];OUT=Path(sys.argv[3]);OUT.mkdir(parents=True,exist_ok=True)
months=['2025-09']; ctrls=['60+0','180+0','180+2','300+0','600+0','600+5']; bands=np.arange(800,2200,200); gs=np.array([-.875,-.625,-.375,-.125,.125,.375,.625,.875])
specs=[('earlier',6,15,36,45),('primary',11,20,41,50),('later',16,25,46,55)]
out=[];sign=[];coeff=[];computed=[]
for m in months:
 with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==EXPECTED
 d=pd.read_csv(path,usecols=['control','rating','gap','cause','result','plies','count'])
 d=d[(d.plies>0)&d.gap.between(-100,99)&d.control.isin(ctrls)&d.result.isin(['1-0','0-1'])&d.cause.isin(['checkmate','normal_decisive_nonmate','clock'])].copy();d['band']=d.rating//200*200;d=d[d.band.isin(bands)]
 d['g']=(d.gap+12.5)/100;d['y']=(d.result=='1-0').astype(int)
 d['tceil']=(d.plies+1)//2;d['tfloor']=d.plies//2
 for pairing in ['ceil','floor']:
  H=d.groupby(['control','band','g','cause','y','t'+pairing])['count'].sum().reset_index().rename(columns={'t'+pairing:'t'})
  for spec,a,b,c,e in specs:
   A=H[H.t.between(a,b)|H.t.between(c,e)].copy();A['stage']=np.where(A.t<=b,0,1)
   for cat,causes in [('board_decisive',['checkmate','normal_decisive_nonmate']),('clock_win',['clock']),('checkmate',['checkmate']),('nonmate',['normal_decisive_nonmate']),('all_decisive',['checkmate','normal_decisive_nonmate','clock'])]:
    Z=A[A.cause.isin(causes)].groupby(['control','band','g','stage','y'])['count'].sum().unstack('y',fill_value=0).reindex(columns=[0,1],fill_value=0).reset_index()
    Z['total']=Z[0]+Z[1];Z['q']=Z[1]/Z.total
    for ctrl in ctrls:
     gg=Z[Z.control==ctrl];valid=[];est=[];mincount=[]
     for r in bands:
      j=gg[gg.band==r];D=j.pivot(index='g',columns='stage',values='q').reindex(index=gs,columns=[0,1]);n=j.pivot(index='g',columns='stage',values='total').reindex(index=gs,columns=[0,1])
      if n.min().min()<25 or not np.isfinite(D).all().all() or not np.isfinite(n).all().all():continue
      v=np.dot(gs,D.values)/np.dot(gs,gs);gdelta=v[1]-v[0]
      out.append(dict(month=m,control=ctrl,band=r,pairing=pairing,spec=spec,cause=cat,early=v[0],late=v[1],delta=gdelta,min_cell=int(n.min().min()),games=int(n.sum().sum())))
      valid.append(r);est.append(gdelta);mincount.append(int(n.min().min()))
     if len(valid)!=len(bands):
      sign.append(dict(month=m,control=ctrl,pairing=pairing,spec=spec,cause=cat,groups=len(valid),status='incomplete',gradient=np.nan,rho=np.nan))
      continue
     rr=(np.array(valid)+100)/100;z=rr-rr.mean();w=z/np.dot(z,z);grad=np.dot(w,est)
     sign.append(dict(month=m,control=ctrl,pairing=pairing,spec=spec,cause=cat,groups=len(valid),status='complete',gradient=grad,rho=spearmanr(valid,est).statistic))
     # Stage-specific linear coefficient on sample mean of a white-win indicator
     # gradient = sum_r w_r sum_g (g/sum_g g^2) [q_late - q_early].
     if pairing=='ceil' and spec=='primary' and cat in ('board_decisive','clock_win'):
      for r,wr in zip(valid,w):
       for g in gs:
        for stage in [0,1]:
         coeff.append(dict(month=m,control=ctrl,band=r,g=g,stage=stage,cause=cat,coefficient=wr*g/np.dot(gs,gs)*(2*stage-1)))
 print(m,'done',flush=True)
pd.DataFrame(out).to_csv(OUT/'response_sensitivity_groups.csv',index=False)
G=pd.DataFrame(sign);G.to_csv(OUT/'response_gradients.csv',index=False)
# Compare target only with the originally recorded primary development points.
prior=pd.read_csv(ROOT/'historical_primary_gradients.csv')
target=G[(G.pairing=='ceil')&(G.spec=='primary')&G.cause.isin(['board_decisive','clock_win'])]
delta=target[['control','cause','gradient']].rename(columns={'gradient':'target_gradient'}).merge(prior[['month','control','cause','gradient']].rename(columns={'month':'development_month','gradient':'development_gradient'}),on=['control','cause'],validate='one_to_many')
assert len(delta)==48
delta['difference']=delta.target_gradient-delta.development_gradient
delta.to_csv(OUT/'gradient_deviations.csv',index=False)
res=G[G.status=='complete'].groupby(['pairing','spec','cause']).gradient.agg(n='size',positive=lambda x:(x>0).sum(),negative=lambda x:(x<0).sum(),median='median',min='min',max='max').reset_index()
res.to_csv(OUT/'response_sensitivity_summary.csv',index=False)
print(res.to_string(index=False),flush=True)
