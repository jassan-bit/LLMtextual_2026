"""Source-use audit. Run from repository root."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
p=Path('results/phase3e6')
a=pd.read_csv(p/'permissions.csv')
x=a.iloc[:,11:]
codes='PBA RU'.replace(' ','')
fig,ax=plt.subplots(figsize=(11,10))
fig.subplots_adjust(left=.165,right=.98,bottom=.21,top=.89)
ax.imshow([[codes.index(v) for v in r] for r in x.values],cmap=ListedColormap(['#a9dfce','#ffe5ad','#f4c6db','#efaaa3','#e5ecf5']),aspect='auto')
for i,r in enumerate(x.values):
 for j,v in enumerate(r):ax.text(j,i,v,color='#1a354d',ha='center',va='center',fontsize=9)
ax.set_xticks(range(20),[s.replace('_',' ') for s in x.columns],rotation=52,ha='right')
ax.set_yticks(range(len(x)),a.source+'   ·   '+a.compatibility)
ax.tick_params(length=0,pad=7,colors='#193a51')
for i in range(len(x)):ax.axhline(i+.5,color='white',lw=2 if i==16 else .6)
for i in range(20):ax.axvline(i+.5,color='white',lw=.6)
for s in ax.spines.values():s.set_visible(False)
for y,t,size in [(.952,'Bitcoin research  /  Reuse by activity',19),(.918,'17 existing sources and 11 additional reviews   •   17 December 2026',12),(.051,'Cells     P  within scope      B  conditional      A  permission required      R  restricted      U  unknown',11),(.023,'Row suffix     A  compatible     B  conditional     C  unclear     D  incompatible with full workflow. See scope notes.',10)]:
 fig.text(.045,y,t,fontsize=size,color='#193a51')
for ext in ['png','pdf','svg']:fig.savefig(p/('permissions.'+ext),dpi=600)

plt.close()
