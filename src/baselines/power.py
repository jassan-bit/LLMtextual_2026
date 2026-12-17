"""Prospective scenarios only. No evaluation labels or predictions."""
from pathlib import Path
import numpy as np
from scipy.stats import binom,norm
import pandas as pd
OUT=Path('results/baselines')
def exact_grid(tests,max_n=3000):
    m=np.arange(max_n+1)
    lo=binom.ppf(.025/tests,m,.5).astype(int)
    lo-=binom.cdf(lo,m,.5)>.025/tests
    pp=[]
    for d in [.05,.1,.15]:
        p=.5+d/.6
        pp.append(binom.cdf(lo,m,p)+binom.sf(m-lo-1,m,p))
    # Exact mixture over the number of discordances, including no discordance
    mass=np.zeros(max_n+1);mass[0]=1
    vals=[]
    for n in range(1,max_n+1):
        mass[1:n+1]=.7*mass[1:n+1]+.3*mass[:n]
        mass[0]*=.7
        vals.append(np.array(pp)[:,:n+1]@mass[:n+1])
    return np.array(vals)
def mc(n,pi,d,tests,seed):
    # All dimensions share the same stratum and difference inside one family.
    r=np.random.default_rng(seed)
    m=r.binomial(n,pi,10000);b=n-m;ok=(m*b)>0
    def diff(count):
        k=r.binomial(count,.3)
        return (2*r.binomial(k,.5+d/.6)-k)/np.maximum(1,count)
    delta=.5*(diff(m)+diff(b))
    se=.5*np.sqrt(.30*(1/m.clip(1)+1/b.clip(1)))
    return np.mean(ok&(delta>norm.isf(.025/tests)*se)),np.mean(~ok)
def run():
    out=[];binary=[]
    for tests in [1,9,45]:
        arr=exact_grid(tests)
        for target in [.8,.9]:
            for j,d in enumerate([.05,.10,.15]):
                ns=np.flatnonzero(arr[:,j]>=target)
                assert len(ns)
                binary.append([tests,d,target,ns[0]+1,arr[ns[0],j]])
            for pi in [.4,.8,.95]:
                for d in [.02,.05,.10,.15]:
                    # Normal approximation under a fixed paired discordance, with null SE
                    n=int(np.ceil((norm.isf(.025/tests)*np.sqrt(.3)+norm.ppf(target)*np.sqrt(.3-d*d))**2/(4*pi*(1-pi)*d*d)))
                    for N in sorted(set([n,700 if tests==45 else 400 if tests==1 else 41])):
                        seed=620000+len(out)*2
                        prob,bad=mc(N,pi,d,tests,seed)
                        alpha,_=mc(N,pi,0,tests,seed+1)
                        out.append([tests,pi,d,target,n,N,prob,alpha,bad,seed])
    pd.DataFrame(binary,columns='tests delta target first_n exact_power'.split()).to_csv(OUT/'binary.csv',index=False)
    pd.DataFrame(out,columns='tests pi delta target normal_n evaluated_n directional_power false_positive missing seed'.split()).to_csv(OUT/'S_design.csv',index=False)
if __name__=='__main__':run()
