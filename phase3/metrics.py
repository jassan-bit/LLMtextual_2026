import numpy as np
from src.financial_corpus.d1_metrics import measures,ratio
from sklearn.metrics import cohen_kappa_score
import krippendorff as kr
import warnings
def stats(c):
 g=np.array([[1,0]]+[[0,1]]*4)
 out={}
 for name,t in [('N',c),('E',g.T@c@g),('O',c[:,1:,1:])]:
  s=measures(t,name=='O');n=s['n'];q=len(t[0])
  s['coverage']=ratio(n,c.sum((1,2)))
  f=lambda a:ratio(a,n)
  if name!='O':
   a,b=t.sum(2),t.sum(1)
   s['pe']=ratio((a*b).sum(1),n*n)
   for i in range(q):s['agreement'+str(i)]=ratio(2*t[:,i,i],a[:,i]+b[:,i])
   if name=='E':s.update(gain=f(t[:,0,1]),loss=f(t[:,1,0]),shift=f(t[:,0,1]-t[:,1,0]))
   else:s['excluding00']=ratio(t.trace(axis1=1,axis2=2)-t[:,0,0],n-t[:,0,0])
  else:
   d=np.arange(4)[None,:]-np.arange(4)[:,None]
   mean=lambda w:f((t*w).sum((1,2)))
   hist=np.array([(t*(abs(d)==i)).sum((1,2)) for i in range(4)]).T
   cum=hist.cumsum(1)
   med=((cum<((n+1)//2)[:,None]).sum(1)+(cum<(n//2+1)[:,None]).sum(1))/2
   s.update(rmse=np.sqrt(mean(d*d)),bias=mean(d),median=np.where(n,med,np.nan),within1=mean(abs(d)<=1))
   for i in range(1,4):s['delta'+str(i)]=f(hist[:,i])
  out[name]=t,s
 return out
def verify(t,s,kind):
 q=len(t);n=int(t.sum())
 if not n:return
 x,y=np.repeat(np.indices((q,q)).reshape(2,-1),t.astype(int).ravel(),axis=1)
 def check(a,b):assert np.isclose(a,b,equal_nan=True,atol=1e-10),(a,b)
 with warnings.catch_warnings():
  warnings.simplefilter('ignore')
  for w in (['linear','quadratic'] if kind=='O' else [None]):
   check(s['kappa'+('_'+w if w else '')][0],cohen_kappa_score(x,y,labels=range(q),weights=w))
  lev='ordinal' if kind=='O' else 'nominal'
  check(s['alpha_'+lev][0],kr.alpha(reliability_data=np.array([x,y]),value_domain=np.arange(q),level_of_measurement=lev))
  weights=np.eye(q) if kind!='O' else 1-(np.subtract.outer(range(q),range(q))/3)**2
  p=np.bincount(np.r_[x,y],minlength=q)/(2*n)
  pe=sum(weights.ravel())*sum(i*(1-i) for i in p)/(q*(q-1))
  check(s['AC2' if kind=='O' else 'AC1'][0],(weights[x,y].mean()-pe)/(1-pe))
  if kind=='O':
   check(s['mae'][0],abs(x-y).mean());check(s['median'][0],np.median(abs(x-y)));check(s['rmse'][0],np.sqrt(np.mean((x-y)**2)))
def tests():
 for pairs in [[(0,0)],[(1,1)],[(0,1),(1,0)],[(1,4),(4,1)],[(0,0)]*99+[(3,1)],[(1,1),(4,4)],[(0,0),(3,3),(2,2)],[(0,1),(1,0),(2,3),(4,4)]]:
  c=np.zeros((1,5,5))
  for x,y in pairs:c[0,x,y]+=1
  for kind,(t,s) in stats(c).items():verify(t[0],s,kind)
 assert np.isnan(stats(np.zeros((1,5,5)))['O'][1]['mae'][0])

