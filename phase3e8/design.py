"""Cost projections per prospective unit. B1 measured, B2/B3 proxies."""
from .xmlaudit import pd,O,D,F,root,sha
from src.e2.budget import counter,fragment,ARMS
from phase3d.corpus import segments
import numpy as np
def measure():
 count=counter(D.parent/'B1');rows=[]
 a=pd.read_csv(D/'papers.csv').set_index('pmcid')
 for r in pd.read_csv(D/'sections.csv').query('candidate==True').itertuples():
  f=F/f'{r.pmcid}-{r.i}.txt';s=f.read_text();assert sha(f.read_bytes())==r.text
  d={'T000':a.loc[r.pmcid,'title'],**{f'S{i:03}':x for i,x in enumerate(segments(s),1)}}
  n=len(d)-1;lo=1;v=[]
  while lo<=n:
   def size(j):return [count(fragment(d,lo,j),arm) for arm in ARMS[1:]]
   l=lo-1;h=n+1
   while h-l>1:
    k=(l+h)//2
    if max(size(k))>3200:h=k
    else:l=k
   if l<lo or l==lo<n:raise ValueError('too long')
   v.append(size(l))
   if l==n:break
   lo=l
  if v:rows.append([r.pmcid,r.words,n,len(v),*np.sum(v,axis=0)])
 z=pd.DataFrame(rows,columns=['pmcid','words','segments','windows','V4-B1','V4-B2'])
 z.to_csv(D/'tokens.csv',index=False);z.iloc[:,1:].describe().to_csv(O/'tokens.csv')
 return z
def run():
 z=measure();t=z.mean(numeric_only=True);assert len(z)==84
 h=pd.read_csv('results/diagnostics/v4b/closed/performance.csv',usecols=['model','version','seconds','input_tokens']).set_index(['model','version'])
 sec=sum(h.loc[m,v].seconds*max(t.windows/29,t[v]/h.loc['B1',v].input_tokens) for m in ['B1','B2','B3'] for v in ARMS[1:])
 a=[]
 for c in [-1,*range(0,51,5)]:
  b=0 if c==-1 else 50-c;c=max(0,c);n=100+b+c
  w=129.54+b*66.16/50+c*t.windows
  read=37.76+19.96*b/50+c*1.4*(t.words/160+10)/60
  for case,factor,adj,retry,init,complexity in [('low',.85,.05,0,600,1),('central',1,.15,.05,900,1.25),('high',1.3,.30,.15,1800,1.6)]:
   def units(base,extra,rate,speed):
    return (init+(base*3600/(rate*1.25)-900+(extra*3600/(rate*1.25)-900)*b/50+speed*c*sec)*factor*(1+retry))*rate*1.25/3600
   j=.4*n*5*adj
   a.append([case,b,c,n,n*1.4,n*.28,w,w*6,w*6*(1+retry),read,read*factor+c*1.4*(t.words/160+10)/60*(complexity-1)+j*5/60,j,units(88.51,45.62,2.73,2.5),units(126.16,65.9,9.59,1),min(b,c),np.sqrt(.25/b+.25/c) if b*c else None])
 df=pd.DataFrame(a,columns='scenario B C documents forms blocks windows calls attempts base_hours hours adjudications L4 A100 min_stratum SEcontrast'.split())
 df['pareto']=False
 for _,g in df.query("documents==150").groupby('scenario'):
  x=g[['L4','hours','min_stratum']].values*[1,1,-1]
  df.loc[g.index,'pareto']=[not np.any((x<=y).all(1)&(x<y).any(1)) for y in x]
 df.to_csv(O/'design.csv',index=False,float_format='%.4f')
if __name__=='__main__':run()
