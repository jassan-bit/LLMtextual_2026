"""Prospective CPU diagnostics. No input observations or generated references."""
import numpy as np,pandas as pd
from scipy.stats import binom,hypergeom
from pathlib import Path
out=Path('results/phase3e6')
N=[50,75,100,125,150,175,200,250,300]
P=[.01,.025,.05,.1,.15,.2,.25,.3,.4,.5]
T=10000
rng=np.random.default_rng(1701)
def write(name,data,cols):
 pd.DataFrame(data,columns=cols.split()).to_csv(out/(name+'.csv'),index=False,float_format='%.8g')
def width(n,x):
 z=1.95996398454
 return 2*z*np.sqrt(x*(1-x/n)+z*z/4)/(n+z*z)
def coverage():
 rows=[];stress=[]
 for n in N:
  for p in P:
   x=np.arange(n+1);pm=binom.pmf(x,n,p)
   # Two equal strata, fixed allocation. Population of 2000 for sensitivity only.
   y=hypergeom.rvs(1000,round(500*p),n//2,size=T,random_state=rng)+hypergeom.rvs(1000,round(1500*p),n-n//2,size=T,random_state=rng)
   b=rng.binomial(n,p,T)
   for k in [1,5,10,15,20,30]:
    rows.append([n,p,k,n*p,(1-p)**n,pm@width(n,x),binom.sf(k-1,n,p),(b>=k).mean(),hypergeom.sf(k-1,2000,round(2000*p),n),(y>=k).mean()])
   for rho in [0,.5]:
    # shared Bernoulli family shock, otherwise independent within family
    shared=rng.binomial(n,rho,T)[:,None]
    cnt=rng.binomial(shared,p)+rng.binomial(n-shared,p,size=(T,5))
    valid=(cnt.min(1)>0)&(cnt.max(1)<n)
    if rho==0:assert abs(valid.mean()-(1-p**n-(1-p)**n)**5)<.025
    for zero,grade,support in [(0,.4,1),(.1,.4,1),(.1,.3,1),(.1,.4,.8)]:
     # Marginal success of 0 fixed at .2. Failures include unsupported correct grades.
     ne=rng.binomial(n-cnt,.70)
     exact=rng.binomial(cnt,((1-zero)*grade+zero*.2)*support)
     with np.errstate(invalid='ignore'):
      sd=.5*(ne/(n-cnt)+exact/cnt)
     s=sd.mean(1)[valid]
     assert len(s)==np.isfinite(sd.mean(1)).sum()
     stress.append([n,p,rho,zero,grade,support,len(s),1-valid.mean(),s.mean(),s.std(ddof=1),*np.quantile(s,[.025,.975]),(1-p*zero)**n])
 write('coverage_probability',rows,'n p k expected absent Wilson_width iid iid_MC finite stratified_MC')
 write('S_sensitivity',stress,'n p common_shock zero_share other_grade_hit support defined missing conditional_mean conditional_sd p025 p975 no_zero_one_dim')
def power():
 rows=[];mins=[]
 for n in N:
  m=np.arange(n+1)
  for alpha in [.05,.05/3,.05/15,.05/45]:
   lower=binom.ppf(alpha/2,m,.5)-1
   lower+=binom.cdf(lower+1,m,.5)<=alpha/2
   for d in [.2,.4,.6]:
    pm=binom.pmf(m,n,d)
    def exact(g):
     q=(1+g/d)/2
     return pm@(binom.cdf(lower,m,q)+binom.sf(m-lower-1,m,q))
    assert exact(0)<=alpha+1e-10
    for g in [0,.05,.10,.15,.2]:
     r=rng.binomial(n,d,T);w=rng.binomial(r,(1+g/d)/2)
     mc=(np.minimum(w,r-w)<=lower[r]).mean()
     assert abs(mc-exact(g))<.025
     rows.append([n,alpha,d,g,exact(g),mc])
    for target in [.8,.9]:
     a,b=0,d
     for _ in range(20):
      z=(a+b)/2
      if exact(z)>=target:b=z
      else:a=z
     mins.append([n,alpha,d,target,b if exact(b)>=target else np.nan])
 write('paired_power',rows,'n alpha discordance difference exact MC')
 write('MDE',mins,'n alpha discordance power min_difference')
if __name__=='__main__':
 coverage();power()

