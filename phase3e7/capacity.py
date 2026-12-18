"""Bound lexical support and reading burden. No sample IDs or membership are returned."""
import numpy as np,pandas as pd,sys
from scipy.optimize import milp,LinearConstraint,Bounds
from pathlib import Path
p=Path('results/phase3e7')
def run(ledger,matrix):
 a=pd.read_csv(ledger);m=pd.read_csv(matrix,dtype={'mode':str})
 b=a.merge(m[m['mode']=='40'],on='id',validate='one_to_one')
 assert len(a)==len(b)==493 and a.hash.nunique()==len(a)
 dims=list('MCLRU')+['continuity']
 stats=[];rows=[];front=[]
 for name,t in [('expanded',b),('certified',b[b.eligible==1]),('open_groups',b[~b.state.isin(['CUARENTENA','EXCLUIDO'])].sort_values(['day','hash']).drop_duplicates('group'))]:
  x=t.source.value_counts(normalize=True).values
  stats.append([name,len(t),len(x),np.abs(x[:,None]-x).sum()/(2*len(x)),1-x@x,1/(x@x)])
  if name=='expanded':continue
  assert t.group.is_unique
  Z=pd.get_dummies(t.source).values.T.astype(float)
  X=t[dims].values.T.astype(float);n=len(t);w=t.words.to_numpy(float)
  for cap in range(10,41,5):
   size=min(100,int(np.minimum(Z.sum(1),cap).sum()))
   c=[LinearConstraint(Z,0,cap),LinearConstraint(np.ones(n),size,size)]
   def cost(v,extra=()):
    res=milp(v,integrality=1,bounds=Bounds(0,1),constraints=c+list(extra))
    return round(res.fun) if res.success else None
   for k,h in zip(dims,X):
    u=-cost(-h)
    for minimum in range(10,31,5):rows.append([name,cap,size,k,minimum,u,max(0,minimum-u)])
   upper=min(30,int(min(X[:5].sum(1))))
   best=-1
   for j in range(upper+1):
    val=cost(w,[LinearConstraint(X[:5],j,np.inf)])
    if val is None:break
    assert val>=best
    if val==best:front.pop()
    front.append([name,cap,size,j,val]);best=val
 for f,v,h in [('support',rows,'frame cap size term desired upper deficit'),('frontier',front,'frame cap size floor min_words'),('inequality',stats,'frame n publishers gini simpson effective')]:
  pd.DataFrame(v,columns=h.split()).to_csv(p/(f+'.csv'),index=False)
if __name__=='__main__':run(*sys.argv[1:])

