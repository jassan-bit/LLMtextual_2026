"""Phase 3E.7 aggregate diagnostics."""
from pathlib import Path
import matplotlib.pyplot as pl,numpy as np,pandas as pd
p=Path('results/phase3e7')
ink='#1b3755';blue='#508eb1';orange='#c87851';green='#389884'
pl.rcParams.update({'text.color':ink,'axes.titlecolor':ink,'axes.edgecolor':'white','xtick.color':ink,'ytick.color':ink,'font.size':9})
def canvas(title,sub):
 f,ax=pl.subplots(2,2,figsize=(10,7));f.subplots_adjust(left=.124,right=.962,bottom=.115,top=.81,hspace=.55,wspace=.4)
 f.text(.055,.925,title,fontsize=19);f.text(.055,.867,sub,fontsize=11)
 for b in ax.flat:b.tick_params(length=0)
 return f,*ax.flat
def save(f,name):
 for e in ['pdf','svg','png']:f.savefig(p/(name+'.'+e),dpi=600)
 pl.close(f)
def bar(ax,title,n,v):
 b=ax.barh(n,v,color='#a3d9d0',height=.65)
 ax.set_xlim(0,1.23*max(v));ax.bar_label(b,padding=5,color=ink);ax.set_xticks([]);ax.invert_yaxis();ax.set_title(title,loc='left')
def lines(ax,title,labels,x,y):
 for l,c,z in zip(labels,[green,orange,blue,'#916abd'],y):ax.plot(x,z,'o-',label=l,color=c,ms=4)
 ax.set_title(title,loc='left');ax.legend(frameon=False,fontsize=8);ax.grid(axis='y',alpha=.15)
d=pd.read_csv(p/'coverage.csv');q=d[(d.frame=='certified')&(d.unit=='source')].sort_values('n',ascending=False)
x=['3E.4','3E.5','3E.6','3E.7']
f,a,b,c,e=canvas('Bitcoin  /  Publisher concentration','131 institutional records screened    •    57 text matches    •    9 additional eligible families')
bar(a,'A    Status of 493 records',['Eligible','Pending','Held','Excluded'],[66,192,101,134])
bar(b,'B    Eligible events by publisher',q.stratum,q.n)
lines(c,'C    Size of each frame',['Inventory','Eligible'],x,[[415,418,436,493],[14,37,57,66]])
lines(e,'D    Source concentration (HHI)',['Inventory','Eligible'],x,[[.1856,.183,.1684,.1378],[1,.8013,.835,.6327]])
save(f,'review')
f,a,b,c,e=canvas('Bitcoin  /  Limits on coverage','Term matches can overlap. No financial grades were assigned.')
bar(a,'A    Eligible term matches',list('MCLRU')+['Continuity'],q[list('MCLRU')+['continuity']].sum())
t=d[(d.frame=='certified')&(d.unit=='year')]
b.bar(t.stratum.str[-2:],t.n,color='#bfcfe8');b.set_title('B    Event count by year (2015–24)',loc='left')
m=pd.read_csv(p/'capacity.csv')
lines(c,'C    Available events by publisher cap',['Open groups','Eligible'],range(10,41,5),[m[m.frame==k].available for k in ['open_groups','certified']])
c.axhline(100,ls=':',color=ink)
o=pd.read_csv(p/'overlap.csv');xx=o[(o.radius=='40')&(o.frame=='certified')].common.values.reshape(5,5)
e.imshow(xx,cmap='GnBu',vmax=70,aspect='auto');e.set_xticks(range(5),list('MCLRU'));e.set_yticks(range(5),list('MCLRU'));e.set_title('D    Shared records among eligible events',loc='left')
for i,j in np.ndindex(xx.shape):e.text(j,i,xx[i,j],ha='center',va='center')
save(f,'coverage')
f,a,b,c,e=canvas('Bitcoin  /  Paired score sensitivity','Hypothetical gain of 10 percentage points in each stratum    •    10,000 trials per scenario')
t=pd.read_csv(p/'paired_S.csv').query('rho==0.5 and gain==0.1 and alpha==0.05')
ns=sorted(t.n.unique())
lines(a,'A    Rejection probability by sample size',['5%','10%','20%'],ns,[t[t.p==v].unconditional_reject for v in [.05,.1,.2]])
a.axhline(.8,ls=':',color=ink)
lines(b,'B    Undefined score by sample size',['1%','2.5%','5%'],ns,[1-t[t.p==v].defined/10000 for v in [.01,.025,.05]])
z=pd.read_csv(p/'frontier.csv').query('frame=="certified" and cap==25')
bar(c,'C    Minimum words for 39 events',['Floor '+str(k) for k in z.floor],z.min_words)
bar(e,'D    Projected Colab units',['100 / L4','100 / A100','150 / L4','150 / A100'],[88.51,126.16,133.27,189.06])
f.text(.055,.028,'A–B: evidence prevalence per dimension, shared shock probability 0.5. C: minimum lexical matches in each of five dimensions.')
save(f,'sensitivity')

