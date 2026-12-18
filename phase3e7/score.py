"""CPU design sensitivity. Aggregate counts only, no document labels or model outputs."""
from pathlib import Path
import numpy as np,pandas as pd
out=Path('results/phase3e7')
B=10000
def simulate(n,p,rho,delta,rng):
 # A shared family shock affects presence of evidence, preserving marginal p.
 common=rng.binomial(n,rho,(B,1))
 ng=rng.binomial(common,p)+rng.binomial(n-common,p,(B,5))
 ok=(ng.min(1)>0)&(ng.max(1)<n)
 # The 10 conditional rates receive equal weight. Support review assumed complete.
 den=np.column_stack((ng[ok],n-ng[ok]))
 discord=rng.binomial(den,.40)
 wins=rng.binomial(discord,(.40+delta)/.80)
 diff=((2*wins-discord)/den).mean(1)
 return diff
def run():
 rng=np.random.default_rng(1701);rows=[]
 for n in [50,75,100,125,150,175,200,250,300]:
  for p in [.01,.025,.05,.10,.15,.20,.25,.30,.40,.50]:
   for rho in [0,.5]:
    null=simulate(n,p,rho,0,rng)
    for delta in [0,.05,.10,.15]:
     y=simulate(n,p,rho,delta,rng)
     for alpha in [.05,.05/3]:
      # Flag sparse null calibration. Count undefined samples as no rejection.
      c=np.quantile(abs(null),1-alpha,method='higher') if len(null)>=1000 else np.nan
      reject=(abs(y)>c).sum() if np.isfinite(c) else np.nan
      rows.append([n,p,rho,delta,alpha,len(null),len(y),c,y.mean(),y.std(ddof=1),reject/len(y),reject/B])
 a=pd.DataFrame(rows,columns='n p rho gain alpha null_defined defined critical mean sd conditional_reject unconditional_reject'.split())
 assert np.all(a.defined<=B) and (a.unconditional_reject.dropna()<=1).all()
 a.to_csv(out/'paired_S.csv',index=False,float_format='%.7g')
 print(a.query('n==100 and rho==0.5 and gain==0.10 and alpha==0.05')[['p','defined','conditional_reject','unconditional_reject']].to_string(index=False))
if __name__=='__main__':run()
