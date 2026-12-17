"""Prospective design sensitivity, independent artificial temporal blocks."""
import numpy as np,pandas as pd
from scipy.special import ndtr
from scipy.stats import norm
from itertools import combinations
from pathlib import Path
OUT=Path('results/oev2')
def allocation(n,option):
    dev=round(n/3) if option=='thirds' else min(60,round(.3*n))
    b=(n-dev)//2
    return dev,b,n-dev-b
def weighted(a,y,pi):
    if np.any(np.asarray(pi)<=0):raise ValueError('positivity')
    w=a/pi
    if not w.sum():raise ValueError('support')
    return (w*y).sum()/w.sum()
def trial(n,p,gain,strat,seed,B=1000):
    rng=np.random.default_rng(seed)
    a,b=np.array(list(combinations(range(10),2))).T
    records=[]
    for start in range(0,B,50):
        m=min(B-start,50);k=(n+1)//2
        # Population blocks from two sources. Members within a block share shocks.
        high=rng.random((m,k,1))<.2
        if strat:
            high[:]=False;high[:,:round(.44*k)]=True
        f=round(.44*k)/k if strat else .2
        src=high.repeat(2,axis=1)[:,:n]
        w=np.where(src,.2/f,.8/(1-f))
        hi=np.minimum(4*p,.7);lo=(p-.2*hi)/.8
        same=rng.random((m,n,1))<.45
        u=np.where(same,rng.random((m,n,1)),rng.random((m,n,5)))
        numeric=u<np.where(src,hi,lo)
        den=(w*numeric).sum(1);other=(w*~numeric).sum(1)
        good=(np.minimum(den,other)>0).all(1)
        weights=w*np.where(numeric,1/np.maximum(den[:,None],1e-10),1/np.maximum(other[:,None],1e-10))/10
        prob=np.where(numeric,.35,.65)+np.where(src,-.06,.015)+rng.choice([-.06,.06],(m,k,1)).repeat(2,1)[:,:n]
        shared=rng.random((m,n,5,1))<.6
        v=np.where(shared,rng.random((m,n,5,1)),rng.random((m,n,5,10)))
        hits=v<(prob[...,None]+np.r_[gain,np.zeros(9)])
        s=(weights[...,None]*hits).sum((1,2))
        # Family linearization of the ten weighted cell ratios, then block sandwich.
        mu1=(weights[...,None]*numeric[...,None]*hits).sum(1)*10
        mu0=(weights[...,None]*(~numeric)[...,None]*hits).sum(1)*10
        residual=hits-np.where(numeric[...,None],mu1[:,None],mu0[:,None])
        g=(weights[...,None]*residual).sum(2)
        block=np.pad(g,((0,0),(0,2*k-n),(0,0))).reshape(m,k,2,10).sum(2)
        cov=block.transpose(0,2,1)@block*k/(k-1)
        se=np.sqrt(np.maximum(0,cov[:,a,a]+cov[:,b,b]-2*cov[:,a,b]))
        diff=s[:,a]-s[:,b]
        z=np.divide(diff,se,out=np.zeros_like(diff),where=se>1e-10)
        pv=2*ndtr(-abs(z));order=pv.argsort(1)
        h=np.logical_and.accumulate(np.take_along_axis(pv,order,1)<=.05/np.arange(45,0,-1),axis=1)
        rej=np.zeros_like(h);np.put_along_axis(rej,order,h,axis=1)
        valid=good&(se[:,0]>1e-10)
        win=(rej[:,:9]&(diff[:,:9]>.02)).all(1)
        best=(s[:,0,None]>s[:,1:]).all(1)
        # Upper bound based on the least populated cell for ordinary bootstrap.
        cnt=numeric.sum(1);rare=np.minimum(cnt,n-cnt).min(1)/n
        ceiling=np.clip(1-(1-rare)**n-rare**n,0,1)**10000
        # Lower bound on profile-cell support degeneracy from singleton profiles.
        profiles=numeric@2**np.arange(5)
        single=np.array([(np.bincount(row)==1).sum() for row in profiles])
        for i in range(m):
            records.append([good[i],best[i],win[i],rej[i].any(),valid[i],diff[i,0],se[i,0],pv[i,0],ceiling[i],single[i],((s[i]==s[i].max()).sum()>1)])
    ok,top,allwin,anysig,valid,d,se,pv,ceil,single,tie=np.array(records).T
    yes=valid.astype(bool)
    power=(valid*(pv<.05)*(d>.02)).mean()
    return dict(n=n,gain=gain,reps=B,seed=seed,unavailable=1-ok.mean(),rank=(ok*top).mean() if gain else None,
        wrong=(ok*(1-top)*(1-tie)).mean() if gain else None,tied=(ok*tie).mean(),D2power=(ok*allwin).mean() if gain else None,
        FWER=(ok*anysig).mean() if not gain else None,D3typeI=(valid*(pv<.05)).mean() if not gain else None,
        D3power=power if gain else None,D3miss=1-power if gain else None,D3undefined=1-valid.mean(),
        CIcoverage=(abs(d[yes]-gain)<=1.96*se[yes]).mean(),bias=d[yes].mean()-gain,variance=d[yes].var(ddof=1),
        bootstrap_ceiling=ceil.mean(),singleton_profiles=single.mean())
def run():
    layouts=[];rows=[]
    for n in [100,150,200,250,300]:
        for plan in ['thirds','fixed']:
            a,b,c=allocation(n,plan)
            layouts.append(dict(total=n,plan=plan,development=a,D2=b,D3=c,requests=int(np.ceil((a+b*10+c)*5.34708738))))
    for scenario,p in [('uniform',np.full(5,.3)),('scarce',np.array([.02,.05,.4,.2,.3]))]:
      for strat in (False,True):
        for n in sorted(set(l[k] for l in layouts for k in ('D2','D3'))):
          for g in [0,.05,.1,.15,.2,.25]:
            rows.append(dict(scenario=scenario,scheme='enriched' if strat else 'ordinary',**trial(n,p,g,strat,9280+n)))
    pd.DataFrame(layouts).to_csv(OUT/'plans.csv',index=False)
    data=pd.DataFrame(rows)
    data.to_csv(OUT/'sensitivity.csv',index=False,float_format='%.6f')
    x=data.query('gain>0').groupby(['scenario','scheme','n'])
    x.apply(lambda a:pd.Series({col:a.loc[a[col]>=.8,'gain'].min() for col in ['D2power','D3power']}),include_groups=False).to_csv(OUT/'detectable.csv')
if __name__=='__main__':run()
