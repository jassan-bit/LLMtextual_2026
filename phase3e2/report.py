from .audit import *
def cost(sets,b):
 h=pd.read_csv('results/diagnostics/v4b/closed/performance.csv',usecols=['model','version','seconds','input_tokens']).set_index(['model','version'])
 tok=pd.read_csv(P/'token_proxy.csv');cols=['V4-B1','V4-B2']
 a=tok.groupby('id')[cols].sum();a['w']=tok.groupby('id').size()
 rng=np.random.default_rng(1701);rows=[]
 def draw(frame,n):
  x=frame.set_index('id');pool=a.loc[x.index].copy();pool['words']=x.words
  return rng.multinomial(n,np.ones(len(pool))/len(pool),size=10000)@pool.to_numpy()
 r=draw(sets['units'],100);d=draw(b[(b.series=='directed')&(b.status=='screen')],50)
 for name,n,x in [('main',100,r),('directed',50,d),('combined',150,r+d)]:
  sec=0
  for m in ['B1','B2','B3']:
   for i,v in enumerate(cols):sec+=h.loc[(m,v)].seconds*np.maximum(x[:,2]/29,x[:,i]/h.loc[('B1',v)].input_tokens)
  for k,v in dict(hours=(x[:,3]/160+10*n)*1.4/60,windows=x[:,2],calls=x[:,2]*6,A100=(900+sec)*1.25*9.59/3600,L4=(900+2.5*sec)*1.25*2.73/3600).items():
   rows.append([name,k,v.mean(),*np.quantile(v,[.05,.95])])
 pd.DataFrame(rows,columns=['scenario','quantity','mean','p05','p95']).to_csv(O/'planning.csv',index=False,float_format='%.2f')
def plot():
 import matplotlib.pyplot as plt
 from matplotlib.ticker import PercentFormatter
 plt.rcParams.update({'font.size':9,'text.color':'#19354b','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.titlelocation':'left','axes.titleweight':'bold','axes.titlecolor':'#19354b','axes.axisbelow':True,'xtick.color':'#31465b','ytick.color':'#31465b','xtick.major.size':0,'ytick.major.size':0,'pdf.fonttype':42})
 a=pd.read_csv(O/'sources.csv',index_col=0).sort_values('expanded')
 y=pd.read_csv(O/'years.csv',index_col=0)
 z=pd.read_csv(O/'diversity.csv',index_col=0).loc[['prior','expanded','prior_groups','units']]
 fig,ax=plt.subplots(2,2,figsize=(10,6.7));fig.subplots_adjust(left=.11,right=.96,bottom=.11,top=.85,hspace=.48,wspace=.4)
 fig.text(.055,.937,'Source concentration in the Bitcoin screening inventory',fontsize=16,weight='bold')
 fig.text(.055,.892,'2015–2024     /     Directed searches excluded     /     Groups are provisional review units')
 c=['#a4bfe8','#8bd4c2'];a1,a2,a3,a4=ax.flat
 a1.barh(a.index,a.expanded,color=c[1]);a1.barh(a.index,a.prior,color=c[0]);a1.set_xlim(0,190)
 for i,n in enumerate(a.expanded):a1.text(n+2,i,str(n),va='center',fontsize=8)
 a1.set_title('A    Documents by publisher');a1.set_xticks([])
 a2.bar(y.index,y.expanded,color=c[1],label='Added');a2.bar(y.index,y.prior,color=c[0],label='Earlier');a2.legend(frameon=False,loc='upper left')
 a2.set_xticks(y.index,y.index,rotation=45);a2.set_title('B    Publication year');a2.grid(axis='y',alpha=.22)
 for g,field,label in [(a3,'HHI','C    Concentration (HHI)'),(a4,'expH','D    Effective sources (exp H)')]:
  g.bar(range(4),z[field],color=c*2);g.set_xticks(range(4),['Earlier\n172 docs','Expanded\n345 docs','Earlier\n99 groups','Expanded\n144 groups'])
  g.set_ylim(0,z[field].max()*1.19);g.grid(axis='y',alpha=.22);g.set_title(label)
  for i,v in enumerate(z[field]):g.text(i,v+z[field].max()*.03,f'{v:.3f}',ha='center')
 fig.text(.055,.024,'New groups use publisher and publication year. Repeated reports and common shocks may still link groups.',fontsize=9)
 for ext in ['pdf','svg','png']:fig.savefig(O/('sources.'+ext),dpi=600,facecolor='white')
if __name__=='__main__':
 cost(*audit());plot()
