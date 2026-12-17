"""Render Phase I results from aggregate CSVs."""
from pathlib import Path
import sys
import pandas as pd,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none'})
def save(fig,name):
    for ext in ['svg','pdf']:fig.savefig(out/f'{name}.{ext}',bbox_inches='tight')
    plt.close(fig)
m=pd.read_csv(p/'mixtures.csv');m=m[m.dataset=='curve_nov25']
a=m.groupby(['month','window','cause']).apply(lambda x:np.average(x.share,weights=x.nov_weight),include_groups=False).rename('share').reset_index()
fig,ax=plt.subplots(figsize=(8.1,3.6),layout='constrained')
colors={'checkmate':'#17677b','normal_decisive_nonmate':'#bf7446','clock':'#786d96'}
labels={'checkmate':'Checkmate','normal_decisive_nonmate':'Normal decisive nonmate','clock':'Clock win'}
for (cause,month),q in a.groupby(['cause','month']):
    ax.plot(q.window,100*q.share,color=colors[cause],lw=2 if month=='nov' else 1.1,linestyle={'nov':'-','oct':'--','sep':':'}[month],label=labels[cause] if month=='nov' else '_nolegend_')
from matplotlib.lines import Line2D
h,l=ax.get_legend_handles_labels()
for m,ls in [('November','-'),('October','--'),('September',':')]:
    h.append(Line2D([0],[0],color='#555555',linestyle=ls));l.append(m)
ax.legend(h,l,ncol=3,frameon=False,fontsize=8)
ax.set(xticks=range(7),xticklabels=[f'{16+i*5}–{20+i*5}' for i in range(7)],xlabel='Game duration (full moves)',ylabel='Standardized category share (%)')
save(fig,'termination_share_curves')
t=pd.read_csv(p/'mixture_tv_summary.csv');t=t[(t.dataset=='pair_nov25')&(t.control=='ALL')]
fig,ax=plt.subplots(figsize=(8,3.4),layout='constrained')
order=['nov','oct','sep','nov_oct','nov_sep','oct_sep']
v=t.set_index('comparison').loc[order].weighted_tv*100
bars=ax.bar(np.arange(6),v,color=['#17677b']*3+['#b9c1c6']*3)
for i,y in enumerate(v):ax.text(i,y+.55,f'{y:.2f}',ha='center',fontsize=9)
ax.set(xticks=np.arange(6),xticklabels=['Nov','Oct','Sep','Nov–Oct','Nov–Sep','Oct–Sep'],ylabel='Total variation distance (%)',ylim=(0,43))
ax.text(1,40,'Early vs late within month',ha='center',fontsize=10)
ax.text(4,40,'Same duration across months',ha='center',fontsize=10)
ax.axvline(2.5,color='.75',lw=.8)
save(fig,'mixture_stability')
r=pd.read_csv(p/'metrics.csv');r=r[(r.dataset=='pair_nov25')&(r.unit=='group')&(r.control=='ALL')&r.month.isin(['oct','sep'])]
n=pd.read_csv(p/'nll_summary.csv');n=n[(n.dataset=='curve_nov25')&n.month.isin(['oct','sep'])]
fig,axs=plt.subplots(1,2,figsize=(8.4,3.5),layout='constrained')
models=['zero_time','frozen_mix','frozen_shrink50'];names=['No duration','Composition only','Composition +\nwithin-category time']
for i,mo in enumerate(['oct','sep']):
    color=['#17677b','#bf7446'][i]
    q=r[r.month==mo].set_index('model').loc[models]
    axs[0].bar(np.arange(3)+(i-.5)*.35,100*q.weighted_mae,.33,color=color,label=mo.title())
    z=n[n.month==mo].set_index('model').nll
    axs[1].bar(np.arange(3)+(i-.5)*.35,1000*(z['zero_time']-z.loc[models]),.33,color=color,label=mo.title())
axs[0].set(ylabel='Weighted pair-response MAE (×100)',title='Aggregate contrast: lower is better')
axs[1].set(ylabel='Pooled winner log-loss gain (millinats/game)',title='Seven-bin outcomes: higher is better')
for ax in axs:
    ax.set(xticks=range(3),xticklabels=names);ax.tick_params(axis='x',labelsize=8);ax.legend(frameon=False,fontsize=8)
save(fig,'aggregate_vs_outcome')
