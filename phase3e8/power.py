"""Prospective contrasts. Simulates support and paired differences only."""
import numpy as np,pandas as pd
from scipy.special import ndtr,ndtri
from scipy.stats import binom
from pathlib import Path
O=Path('results/phase3e8')
def draw(n,p,stress,delta,rng):
 out=[]
 for _ in range(100):
  sh=(100,n,5)
  # Shared family, publisher, period, genre effects
  def group(k):
   return rng.normal(size=(100,k,1))[:,np.arange(n)%k,:]
  z=group(n)*.45+rng.normal(size=sh)*np.sqrt(1-.45**2)
  shared=(.27*group(4)+.22*group(8)+.14*group(3)) if stress else 0
  if stress:z=z*np.sqrt(1-.27**2-.22**2-.14**2)+shared
  num=z<ndtri(p)
  count=num.sum(1)
  ok=((count>0)&(count<n)).all(1)
  # symmetric discordance with paired mean delta reduced by reference and support errors
  independent=(.27*group(4)+.22*group(8)+.14*group(3)) if stress else 0
  u=ndtr(.4*group(n)+independent+np.sqrt(.84-(.27**2+.22**2+.14**2 if stress else 0))*rng.normal(size=sh))
  d=.38 if stress else .26
  diff=(u<(d+delta)/2).astype(int)-(u>1-(d-delta)/2).astype(int)
  if stress:
   lost=(rng.random(sh)<.06)|((np.arange(n)[None,:,None]%4==0)&(rng.random(sh)<.20))
   diff*=~lost
  x=np.zeros(100)*np.nan
  x[ok]=sum(((diff*t).sum(1)[ok]/t.sum(1)[ok]).mean(1)/2 for t in (num,~num))
  out.extend(x)
 return np.array(out)
def run():
 rng=np.random.default_rng(1701);rows=[];cat=[]
 for name,n,p in [('A',100,[.25,.12,.05,.55,.06]),('A_sparse',100,[.18,.08,.02,.4,.04]),('B',50,[.3,.25,.25,.2,.25]),('B',35,[.3,.25,.25,.2,.25]),('C',15,[.65,.05,.15,.22,.23]),('C',25,[.65,.05,.15,.22,.23]),('C',35,[.65,.05,.15,.22,.23])]:
  p=np.array(p)
  for k,v in zip('MCLRU',p):
   cat.append([name,n,k,v,(1-v)**n,binom.sf(9,n,v),(1-.05*v)**n,(1-.1*v)**n])
  for stress in [False,True]:
   base=draw(n,p,stress,0,rng)
   crit,strict=np.nanquantile(abs(base),[.95,1-.05/3])
   for delta in [0,.05,.10,.15,.20,.25,.30]:
    if delta>(.38 if stress else .26):continue
    x=draw(n,p,stress,delta,rng);y=x[np.isfinite(x)]
    target=delta*(.94*(1-.2*((n+3)//4)/n) if stress else 1)
    power=(abs(y)>crit).mean()
    rows.append([name,n,stress,delta,target,len(y),1-len(y)/10000,y.mean(),y.std(),crit,(abs(y-target)<=crit).mean(),power,1-power if delta else None,(abs(x)>crit).mean(),(abs(y)>strict).mean()])
 pd.DataFrame(rows,columns='pool n dependence gain target defined undefined mean sd width95 coverage reject_conditional beta reject_all reject_Holm_first'.split()).to_csv(O/'power.csv',index=False,float_format='%.6f')
 pd.DataFrame(cat,columns='pool n dimension p absent at_least10 zero_absent_if5pct rare_absent_if10pct'.split()).to_csv(O/'support.csv',index=False)
if __name__=='__main__':run()
