"""Aggregate diagnostics, vector and 600 dpi outputs."""
from pathlib import Path
import matplotlib.pyplot as pl,numpy as np,pandas as pd
p=Path('results/phase3e6')
ink='#193654';blue='#508eb1';orange='#cc7c58';green='#389884'
pl.rcParams.update({'text.color':ink,'axes.titlecolor':ink,'axes.edgecolor':'white','xtick.color':ink,'ytick.color':ink,'font.size':9})
def canvas(title,sub):
 f,ax=pl.subplots(2,2,figsize=(10,7));f.subplots_adjust(left=.119,right=.963,bottom=.105,top=.81,hspace=.54,wspace=.36)
 f.text(.06,.925,title,fontsize=19);f.text(.06,.867,sub,fontsize=11)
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
d=pd.read_csv(p/'coverage.csv')
q=d[(d.frame=='certified')&(d.unit=='source')]
f,a,b,c,e=canvas('Bitcoin  /  From discovery to eligibility','66 index records   •   32 pages retrieved   •   18 literal matches   •   1 new eligible event from these pages')
bar(a,'A    Inventory status',['Eligible','Pending','Held','Excluded'],[57,195,99,85])
bar(b,'B    Eligible publishers',q.stratum,q.n)
lines(c,'C    Inventory and eligible count',['Inventory','Eligible'],['3E.4','3E.5','3E.6'],[[415,418,436],[14,37,57]])
lines(e,'D    Source concentration (HHI)',['Inventory','Eligible'],['3E.4','3E.5','3E.6'],[[.185623,.182986,.168410],[1,.801315,.835026]])
save(f,'review')
f,a,b,c,e=canvas('Bitcoin  /  Coverage and source limits','Term matches can overlap. A lexical match does not establish a financial grade.')
bar(a,'A    Eligible term matches',list('MCLRU'),q[list('MCLRU')].sum())
t=d[(d.frame=='certified')&(d.unit=='year')]
b.bar(t.stratum.str[-2:],t.n,color='#bfcfe8');b.set_title('B    Event count by year (2015–24)',loc='left')
m=pd.read_csv(p/'capacity.csv')
lines(c,'C    Available events by publisher cap',['Open groups','Eligible'],range(10,41,5),[m[m.frame==k].available for k in ['open_groups','certified']])
c.axhline(100,ls=':',color=ink)
o=pd.read_csv(p/'overlap.csv');x=o[(o.radius=='40')&(o.frame=='certified')].common.values.reshape(5,5)
e.imshow(x,cmap='GnBu',vmax=55,aspect='auto');e.set_xticks(range(5),list('MCLRU'));e.set_yticks(range(5),list('MCLRU'));e.set_title('D    Shared records among eligible events',loc='left')
for i,j in np.ndindex(x.shape):e.text(j,i,x[i,j],ha='center',va='center')
save(f,'mix')
f,a,b,c,e=canvas('Bitcoin  /  Prospective design sensitivity','Hypothetical family counts and rates   •   10,000 simulations per scenario   •   No model responses')
t=pd.read_csv(p/'coverage_probability.csv');ns=sorted(t.n.unique())
lines(a,'A    Probability of at least 10 cases',['5%','10%','20%'],ns,[t[(t.k==10)&(t.p==v)].iid for v in [.05,.1,.2]])
t=pd.read_csv(p/'paired_power.csv')
lines(b,'B    Paired power at 40% discordance',['5 pp','10 pp','15 pp'],ns,[t[(t.alpha==.05)&(t.discordance==.4)&(t.difference==v)].exact for v in [.05,.1,.15]])
b.axhline(.8,ls=':',color=ink)
t=pd.read_csv(p/'S_sensitivity.csv')
lines(c,'C    Probability of undefined S',['1%','2.5%','5%'],ns,[t[(t.p==v)&(t.common_shock==0)&(t.zero_share==0)].missing for v in [.01,.025,.05]])
bar(e,'D    Estimated Colab units',['100 / L4','100 / A100','150 / L4','150 / A100'],[88.03,125.49,132.79,188.39])
f.text(.06,.026,'Panels A–C use families on the horizontal axis. Panel B uses a two-sided exact test at 5%. Panel C assumes independent dimensions.')
save(f,'power')

