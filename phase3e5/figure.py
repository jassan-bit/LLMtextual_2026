"""Source-use audit. Run from repository root."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
p=Path('results/phase3e5')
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
for y,t,size in [(.952,'Bitcoin research  /  Reuse by activity',19),(.918,'17 existing sources and 8 additional reviews   •   17 December 2026',12),(.051,'Cells     P  within scope      B  conditional      A  permission required      R  restricted      U  unknown',11),(.023,'Row suffix     A  compatible     B  conditional     C  unclear     D  incompatible with full workflow. See scope notes.',10)]:
 fig.text(.045,y,t,fontsize=size,color='#193a51')
for ext in ['png','pdf','svg']:fig.savefig(p/('permissions.'+ext),dpi=600)

plt.close()
ink='#203b56'
plt.rcParams.update({'text.color':ink,'axes.edgecolor':'white','xtick.color':ink,'ytick.color':ink})
fig,axes=plt.subplots(2,2,figsize=(10,7))
fig.subplots_adjust(top=.81,left=.12,right=.96,bottom=.13,hspace=.52,wspace=.37)
fig.text(.055,.93,'Bitcoin research  /  Eligibility before sampling',fontsize=19)
fig.text(.055,.875,'415 historical records + 3 index matches     •     37 eligible families     •     target 100',fontsize=12)
c=pd.read_csv(p/'coverage.csv')
a=c[(c.frame=='certified')&(c.unit=='source')].set_index('stratum')
for ax,lab,vals,title in [(axes[0,0],['Eligible','Pending','Held','Excluded'],[37,256,63,62],'A    Review of 418 records'),(axes[0,1],a.index,a.n,'B    Eligible families by source'),(axes[1,0],list('MCLRU'),a[list('MCLRU')].sum(),'C    Keyword matches among 37')]:
 b=ax.barh(lab,vals,color='#9dd8d0',height=.66)
 ax.bar_label(b,padding=5,color=ink)
 ax.set_xlim(0,max(vals)*1.2)
 ax.set_xticks([])
 ax.invert_yaxis()
 ax.set_title(title,loc='left',pad=10,color=ink)
ax=axes[1,1]
d=pd.read_csv(p/'capacity.csv')
for f,color,label in [('open_groups','#c89d60','Provisional'),('certified','#4479aa','Eligible')]:
 e=d[d.frame==f]
 ax.plot(e.cap,e.available,'o-',color=color,label=label)
ax.set_ylim(0,105)
ax.set_xticks(e.cap)
ax.axhline(100,ls=':',color=ink)
ax.set_title('D    Capacity by source cap',loc='left',pad=10,color=ink)
ax.legend(frameon=False,loc='center right',fontsize=9)
for ax in axes.flat:ax.tick_params(length=0)
fig.text(.055,.035,'Matches may overlap and do not establish severity. Provisional capacity assumes all 130 open groups qualify.',fontsize=10)
for ext in ['png','pdf','svg']:fig.savefig(p/('selection.'+ext),dpi=600)
