import sys
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
p=Path(sys.argv[1])
i=pd.read_csv(p/'information_summary.csv').query('level==2')
a=pd.read_csv(p/'mean_calibration_summary.csv')
fig,ax=plt.subplots(1,2,figsize=(9.8,3.9),layout='constrained')
controls=['60+0','180+0','180+2','300+0','600+0','600+5']
labels=['1+0','3+0','3+2','5+0','10+0','10+5']
for month,marker in [('oct','o'),('sep','s')]:
 z=i[i.month==month].set_index('control').loc[controls]
 dx=-.07 if month=='oct' else .07
 ax[0].scatter(np.arange(6)+dx,1e3*z.unconditional_time_gain,color='#4175a6',marker=marker,label=f'{month.title()}: pooled')
 ax[0].scatter(np.arange(6)+dx,1e3*z.within_cause_time_gain,color='#b65239',marker=marker,label=f'{month.title()}: within cause')
ax[0].set(xticks=np.arange(6),xticklabels=labels,ylabel='Held-month log loss gain (millinats/game)',xlabel='Time control',title='A. Duration gains by termination conditioning')
ax[0].legend(fontsize=8,frameon=False,ncol=2)
for month,marker in [('oct','o'),('sep','s')]:
 z=a[a.month==month]
 ax[1].plot(np.arange(4),z.actual_change_from_near,marker=marker,color='#4175a6',label=f'{month.title()}: observed',linestyle='-' if month=='oct' else '--')
 ax[1].plot(np.arange(4),z.predicted_fixed_change_from_near,marker=marker,color='#b65239',label=f'{month.title()}: Brownian',linestyle='-' if month=='oct' else '--')
ax[1].axhline(0,color='0.7',lw=.8)
ax[1].set(xticks=np.arange(4),xticklabels=['0–50','50–100','100–200','200–400'],xlabel='Absolute rating-gap midpoint',ylabel='Mean length change from Nov near-equal (plies)',title='B. Drift-linked duration calibration, 3+0')
ax[1].legend(fontsize=8,frameon=False)
fig.savefig(p/'joint_diagnostics.svg');plt.close(fig)
