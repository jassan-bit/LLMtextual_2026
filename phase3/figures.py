from .verify import *
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
plt.rcParams.update({'font.size':10,'text.color':'#18334a','axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'axes.edgecolor':'#8aa3b0','axes.titleweight':'bold'})
colors=['#65b7b0','#748eb9','#e1a264','#b598ce','#c06d78']
F=O/'figures'; F.mkdir(exist_ok=True)
def save(i,title):
 f=plt.gcf();f.suptitle(title,fontsize=14,fontweight='bold')
 f.tight_layout(pad=1.35)
 for ext in ['pdf','svg','png']:f.savefig(F/f'F{i:02}.{ext}',dpi=600,bbox_inches='tight')
 plt.close()
def flow(i,title,labels):
 f,a=plt.subplots(figsize=(8,2.6));a.set(xlim=(0,4),ylim=(0,1));a.axis('off')
 for j,t in enumerate(labels):
  a.text(j+.5,.5,t,ha='center',va='center',fontsize=10,linespacing=1.6,bbox=dict(boxstyle='round,pad=.65',fc=colors[j]+'40',ec=colors[j]))
  if j<3:a.annotate('',xy=(j+1.14,.5),xytext=(j+.86,.5),arrowprops=dict(arrowstyle='->',color='#344969'))
 save(i,title)
flow(1,'Repeated ratings by one researcher',['50 texts\n5 dimensions','Reading A\n250 ratings','Reading B\n250 ratings','250 pairs\n44 clusters'])
dims=['All','M','C','L','R','U'];labs=['NE','0','1','2','3']
m=pd.read_csv(O/'matrices.csv')
def mat(d):return m[(m.dim==d)&(m.level=='N')]['count'].to_numpy().reshape(5,5)
c=mat('All');fig,a=plt.subplots(figsize=(7,3.7))
for j,x in enumerate([c.sum(1),c.sum(0)]):a.bar_label(a.bar(np.arange(5)+.37*(j-.5),x,.36,color=colors[j],label='AB'[j]),padding=2)
a.set(xticks=range(5),xticklabels=labs,ylabel='Decisions',ylim=(0,197));a.legend();save(2,'Marginal ratings across 250 decisions per reading')
for i,ds in [(3,['All']),(4,dims[1:])]:
 fig,axs=plt.subplots(1,len(ds),figsize=(4.6,4.3) if i==3 else (12,3.6))
 for a,d in zip(np.ravel(axs),ds):
  x=mat(d);a.imshow(np.sqrt(x),cmap=LinearSegmentedColormap.from_list('sea',['#f4f7fa','#91ccce','#38748e']))
  for (r,k),v0 in np.ndenumerate(x):a.text(k,r,str(v0),ha='center',va='center',color='white' if v0>x.max()*.45 else '#23344a')
  a.set(xticks=range(5),yticks=range(5),xticklabels=labs,yticklabels=labs,xlabel='Reading B',title=d)
  if d==ds[0]:a.set_ylabel('Reading A')
 save(i,'Nominal counts' if i==3 else 'Nominal counts by dimension   /   independent colour scales')
t=pd.read_csv(O/'intervals.csv');t=t[t.scheme=='family']
for i,level,metrics,title in [(5,'N',['exact','kappa','AC1','alpha_nominal'],'Agreement and 95% family intervals'),(6,'N',['kappa','AC1'],'Chance correction under uneven prevalence'),(7,'O',['kappa_quadratic','AC2','alpha_ordinal'],'Severity conditional on joint evidence')]:
 fig,a=plt.subplots(figsize=(7.8,4.5))
 for j,h in enumerate(metrics):
  r=t[(t.level==level)&(t.metric==h)].set_index('dim').loc[dims];y=np.arange(6)+.17*(j-(len(metrics)-1)/2)
  a.hlines(y,r.low,r.high,color=colors[j],lw=2);a.scatter(r.value,y,c=colors[j],label=h.replace('_',' '),marker=['o','s','D','^'][j])
 a.set(yticks=range(6),yticklabels=[f'{d}   ({int(r.n[d])})' for d in dims],xlim=(-.21,1.04),xlabel='Point only if interval undefined   •   blank if estimate undefined')
 a.invert_yaxis();a.grid(axis='x',alpha=.2);a.legend(loc='center left',bbox_to_anchor=(1,0.5),frameon=False)
 save(i,title)
fig,a=plt.subplots(figsize=(7,3.7));delta=np.arange(-3,4)
a.bar_label(a.bar(delta,[c[1:,1:].diagonal(j).sum() for j in delta],color=colors[0]),padding=3);a.set(xlabel='Reading B minus reading A',ylabel='Pairs',ylim=(0,80));save(8,'Signed grade differences   /   78 pairs')
fig,axs=plt.subplots(1,3,figsize=(9,3.4));b=np.load(P/'draws.npz')
for j,(a,k1) in enumerate(zip(axs,['Nexact','Nkappa','Okappa_quadratic'])):
 a.hist(b[k1],bins=26,color=colors[j]);a.set_title(['Exact','Nominal kappa','Quadratic kappa'][j],fontsize=10)
axs[0].set_ylabel('Replicates');save(9,'Family bootstrap   /   10,000 draws')
fig,a=plt.subplots(figsize=(7,3.5));a.scatter(range(1,45),np.fromfile(P/'loo.bin'),color=colors[1]);a.axhline(.9,color='#9b4141',linestyle='--');a.set(xlabel='Omitted family, ranked by estimate',ylabel='Agreement');save(10,'Leave-one-family-out nominal agreement')
e=pd.read_csv(O/'evidence.csv');e=e[e.dim=='All'];fig,a=plt.subplots(figsize=(7,3.6));a.bar_label(a.bar(['Either (93)','Both (78)','Same grade (68)'],e.exact,color=colors[:3]),fmt='%.3f',padding=3);a.set(ylim=(0,1),ylabel='Exact segment match');save(11,'Selected evidence   /   joint empty sets excluded')
flow(12,'Adjudication workflow',['250 pairs\nfrozen','54 cases\nmasked sides','Human review\npending','Final reference\npending'])

