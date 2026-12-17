from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import binom,binomtest,norm
from scipy.special import logsumexp
from src.financial_corpus.d1_metrics import measures
O=Path('results/phase3d');P=Path('../private/phase3d');O.mkdir(exist_ok=True);P.mkdir(exist_ok=True)
N=[25,50,75,100,150,200,300,400,500,700,1000,1500,2000]
pvalues=[.01,.02,.05,.1,.15,.2,.3,.4,.5]
def save(rows,name):pd.DataFrame(rows).to_csv(O/(name+'.csv'),index=False)
def joint(n,p,k):
 return max(0.,binom.sf(k-1,n,p)-binom.sf(n-k,n,p)) if n>=2*k else 0
def size(p,k,d=5):
 a,b=1,2
 while joint(b,p,k)<1-.05/d:b*=2
 while b-a>1:
  mid=(a+b)//2
  if joint(mid,p,k)>=1-.05/d:b=mid
  else:a=mid
 return b
def survive(p,n):
 k=np.arange(n+1);q=np.clip(1-(k/n)**n-(1-k/n)**n,0,1)
 return binom.pmf(k,n,p)@q**10000
def coverage():
 if (O/"T01_D1.csv").exists():summary0=pd.read_csv(O/"T01_D1.csv").set_index("dim").T.to_dict("list")
 else:
  from phase3.close_reference import prepare,summary
  summary0=summary(prepare())
 t=[];e=[]
 for d,v in summary0.items():
  x=sum(v[1:]);test=binomtest(x,50)
  t.append(dict(dim=d,NE=v[0],g0=v[1],g1=v[2],g2=v[3],g3=v[4]))
  cp=test.proportion_ci();w=test.proportion_ci(method='wilson')
  e.append(dict(dim=d,NE=50-x,graded=x,identifiable=0<x<50,cp_lo=cp.low,cp_hi=cp.high,wilson_lo=w.low,wilson_hi=w.high))
 save(t,'T01_D1');save(e,'T02_support')
 tab=[];sizes=[]
 for p in pvalues:
  for k in [1,5,10,20,30,50]:
   nmin=size(p,k)
   sizes.append(dict(p=p,k=k,one_dim95=size(p,k,1),all5_bound95=nmin))
   assert joint(nmin,p,k)>=.99 and joint(nmin-1,p,k)<.99
  for n in N:
   q=joint(n,p,1);s=survive(p,n)
   r=dict(n=n,p=p,expected=n*p,S_independent=q**5,S_lower=max(0,5*q-4),boot_lower=max(0,5*s-4),boot_upper=s,halfwidth=1.96*np.sqrt(p*(1-p)/n))
   for k in [5,10,20,30,50]:
    r[f'ge{k}']=binom.sf(k-1,n,p);r[f'both{k}_5ind']=joint(n,p,k)**5;r[f'both{k}_5lower']=max(0,5*joint(n,p,k)-4)
   tab.append(r)
 save(tab,'T03_coverage');save(sizes,'T04_minima')
 dim=[]
 for d,v in summary0.items():
  for p in sorted(set([1-v[0]/50,.01,.02,.05,.1,.2,.3])):
   for k in [1,10,20,30,50]:
    dim.append(dict(dimension=d,p=p,empirical=abs(p-(1-v[0]/50))<1e-9,k=k,n99=size(p,k) if p else None))
 save(dim,'T04_dimension')
 tab=[]
 for label,ps in [('rare01',[.02,.42,.01,.88,.3]),('rare05',[.02,.42,.05,.88,.3]),('balanced',[.3]*5)]:
  for n in N:
   for k in [1,5,10,20,30,50]:
    q=np.array([joint(n,p,k) for p in ps])
    tab.append(dict(scenario=label,n=n,k=k,independent=np.prod(q),lower=max(0,q.sum()-4),upper=min(q)))
 save(tab,'joint')
def reliability():
 rng=np.random.default_rng(1701);out=[]
 for label,p in [('balanced',.3),('rare',.02)]:
  marginal=np.array([1-p,p*.05,p*.60,p*.25,p*.10])
  # Two exchangeable synthetic ratings. 70% identical, else independent.
  prob=.70*np.diag(marginal)+.30*np.outer(marginal,marginal)
  for n in N:
   c=rng.multinomial(n,prob.ravel(),size=10000).reshape(-1,5,5)
   for kind,tt in [('nominal',c),('ordinal',c[:,1:,1:])]:
    for metric,x in measures(tt,kind=='ordinal').items():
     if metric not in ('kappa','kappa_quadratic','AC1','AC2'):continue
     ok=np.isfinite(x)
     out.append(dict(n=n,scenario=label,kind=kind,metric=metric,valid=ok.sum(),conditional_sd=x[ok].std(),q025=np.quantile(x[ok],.025),q975=np.quantile(x[ok],.975)))
   for g,pg in enumerate(marginal):
    out.append(dict(n=n,scenario=label,kind='grade_support',metric='NE' if g==0 else str(g-1),expected=n*pg,prob_missing=(1-pg)**n))
 save(out,'reliability')
def power():
 cols='scenario effect families docs model H estimable testable reject negative bias sd coverage half FWER positive_any all_H1 bootlo boothi assured'.split()
 files=list((P/'sim').glob('*.csv'));assert len(files)==25
 a=pd.concat(pd.read_csv(f,header=None,names=cols) for f in sorted(files))
 assert len(a)==(13*3+2*5)*5*9
 a['undefined']=10000-a.estimable;a['mcse']=np.sqrt(a.reject*(1-a.reject)/10000);a['S_mean']=np.where(a.H==1,.5+a.effect+a.bias,np.nan)
 save(a,'T05_power')
 z=a[a.H==1].groupby(['scenario','effect','families']).agg(min_H1=('reject','min'),all_three=('all_H1','first'),FWER=('FWER','first'),coverage=('coverage','mean'),sd=('sd','mean'),estimable=('estimable','min'),lo=('bootlo','first'),hi=('boothi','first'),assured=('assured','first')).reset_index()
 save(z,'power_summary')
 if __name__=='__main__':print(z[(z.scenario<3)&(z.effect.isin([0,.05]))&(z.families.isin([100,200,400,700,1000,1500,2000]))].round(4).to_string(index=False))
if __name__=='__main__':coverage();power();reliability()
