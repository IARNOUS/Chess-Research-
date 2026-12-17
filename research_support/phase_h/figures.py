from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd,numpy as np
import sys
out=Path(sys.argv[1]); phase=Path(sys.argv[2]); old=Path(sys.argv[3])
out.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
colors=['#1e6176','#c17742','#8a98a3','#434343']
def save(fig,name):
    for ext in ['pdf','svg']:fig.savefig(out/f'{name}.{ext}',bbox_inches='tight')
    plt.close(fig)
a=pd.read_csv(phase/'selection_null_summary.csv')
fig,axs=plt.subplots(1,2,figsize=(8.0,3.25),layout='constrained',sharey=True)
for i,band in enumerate([1000,2200]):
    x=a[(a.control=='180+0')&(a.band==band)].set_index('month').loc[['nov','oct','sep']]
    for k,col in enumerate(['observed','composition_only','composition_plus_color']):
        axs[i].bar(np.arange(3)+(k-1)*.23,x[col],.23,color=colors[k],label=['Observed','Mix only','Mix + color center'][k])
    axs[i].axhline(0,color='0.45',lw=.8)
    axs[i].set(xticks=range(3),xticklabels=['Nov','Oct','Sep'],title=f'{band}–{band+200} rating')
axs[0].set_ylabel('Late minus early finite-gap response')
axs[1].legend(frameon=False,fontsize=8,loc='upper right')
save(fig,'selection_only')
s=pd.read_csv(phase/'skew_summary.csv')
fig,ax=plt.subplots(figsize=(8,3.5),layout='constrained')
order=['60+0','180+0','180+2','300+0','600+0','600+5']
labels=['1+0','3+0','3+2','5+0','10+0','10+5']
for i,m in enumerate(['nov','oct','sep']):
    v=s[s.month==m].set_index('control').loc[order]
    ax.bar(np.arange(6)+(i-1)*.23,v.weighted_skew,.23,label=m.title(),color=colors[i])
ax.axhline(1.854169,ls='--',color='#333333',lw=1.25,label='Restricted scale-mixture bound')
ax.set(xticks=np.arange(6),xticklabels=labels,ylabel='Weighted within-band skewness',xlabel='Time control (minutes + increment seconds)',ylim=(0,2.04))
ax.legend(frameon=False,ncol=4,fontsize=8,loc='upper center')
save(fig,'skew_exact')
z=pd.read_csv(old/'information_summary.csv')
fig,ax=plt.subplots(figsize=(8,3.25),layout='constrained')
for i,m in enumerate(['oct','sep']):
    a=z[(z.month==m)&(z.level==2)].set_index('control').loc[order]
    ax.bar(np.arange(6)+(i*2-1.5)*.19,1000*a.unconditional_time_gain,.19,color=colors[i],alpha=.5,label=f'{m.title()}: pooled')
    ax.bar(np.arange(6)+(i*2-.5)*.19,1000*a.within_cause_time_gain,.19,color=colors[i],label=f'{m.title()}: within category')
ax.set(xticks=np.arange(6),xticklabels=labels,ylabel='Held-month gain (millinats/decisive game)',xlabel='Time control')
ax.legend(ncol=2,fontsize=8,frameon=False)
save(fig,'duration_information')
s=pd.read_csv(phase/'locked_interval_baselines.csv').set_index('model')
order2=['zero_change','A','A_refit','B_clock','B','empirical_50','empirical_200']
labels2=['Zero change','A','A-refit','B-clock','B','Empirical 50','Empirical 200']
fig,ax=plt.subplots(figsize=(8,3.2),layout='constrained')
vals=s.loc[order2].weighted_mae
ax.barh(np.arange(len(vals)),vals,color=['#a0a0a0','#9ba8b0','#9ba8b0','#789aad',colors[0],colors[1],colors[1]])
ax.set(yticks=np.arange(len(vals)),yticklabels=labels2,xlabel='Weighted interval MAE (log-odds slope)',xlim=(0,.081))
ax.invert_yaxis()
for i,v in enumerate(vals):ax.text(v+.00065,i,f'{v:.4f}',va='center',fontsize=8)
save(fig,'interval_baselines')
