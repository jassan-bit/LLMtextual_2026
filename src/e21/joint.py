"""Synthetic H1 diagnostic. Simultaneous exact binomial intervals with arbitrary dependence across dimensions."""
import numpy as np,pandas as pd
from scipy.stats import beta
from pathlib import Path
OUT=Path('results/e21')
def interval(n,alpha):
    m,x=np.mgrid[0:n+1,0:n+1]
    return np.where(x==0,0,beta.ppf(alpha/20,x,m-x+1)),np.where(x==m,1,beta.ppf(1-alpha/20,x+1,m-x))
def trial(n,pi,delta,shared):
    seed=int(880000+n*1000+pi*100+delta*1000+shared)
    r=np.random.default_rng(seed);N=10000
    def uniform():
        # Shared shocks for some dimensions within a family
        z=r.random((N,n,5))
        return np.where(r.random(z.shape)<.45,z[:,:,:1],z)
    ne=uniform()<pi;win=uniform()<np.where(ne,.70,.30+2*delta)
    idx=np.arange(n)//2*2 if shared else np.arange(n)
    ne=ne[:,idx];win=win[:,idx]
    m=np.c_[ne.sum(1),(~ne).sum(1)];x=np.c_[(ne&win).sum(1),(~ne&win).sum(1)]
    ok=(m>0).all(1);truth=.5+delta
    if ok.any():
        s=(x[ok]/m[ok]).mean(1)
        low,high=interval(n,.05)
        a=low[m[ok],x[ok]].mean(1);b=high[m[ok],x[ok]].mean(1)
        stats=[s.mean()-truth,s.var(),((a<=truth)&(truth<=b)).mean(),(a>.5).mean(),1-(a>.5).mean() if delta else None]
    else:stats=[None]*5
    return [seed,n,pi,delta,shared,N,ok.sum(),1-ok.mean(),*stats]
if __name__=='__main__':
    rows=[trial(int(n),p,d,t) for n in sorted(pd.read_csv(OUT/'panels.csv').groups.unique()) for p in [.4,.95] for d in [0,.10] for t in [False,True]]
    pd.DataFrame(rows,columns='seed families prevalence delta duplicated trials usable missing bias variance coverage reject beta'.split()).to_csv(OUT/'joint.csv',index=False)
