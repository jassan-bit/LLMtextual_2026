"""Paired synthetic support diagnostic. Each row represents one independent family."""
import numpy as np,pandas as pd
from .design import OUT
def run():
    rows=[]
    for n in [50,100,150,200,250,300]:
        for seed in range(20):
            r=np.random.default_rng(83100+seed)
            source=r.random(n)<.2
            p=np.array([.02,.05,.4,.2,.3])
            hi=np.minimum(4*p,.7)
            y=r.random((n,5))<np.where(source[:,None],hi,(p-.2*hi)/.8)
            profile=y@2**np.arange(5)
            for name,groups in [('ordinary',np.zeros(n)),('source',source),('profile',profile)]:
                ok=(y.any(0)&(~y).any(0)).all()
                idx=[np.flatnonzero(groups==a) for a in np.unique(groups)]
                counts=np.zeros((10000,5),int)
                for ids in idx:
                    if len(np.unique(profile[ids]))==1:counts+=y[ids].sum(0)
                    else:
                        profiles,freq=np.unique(profile[ids],return_counts=True)
                        counts+=r.multinomial(len(ids),freq/len(ids),10000)@((profiles[:,None]>>np.arange(5))&1)
                invalid=((counts==0)|(counts==n)).any(1).sum()
                rows.append([n,seed,name,ok,invalid,invalid==0,sum(len(i)==1 for i in idx)])
    a=pd.DataFrame(rows,columns=['n','seed','scheme','sample_support','invalid_of_10000','all_valid','singleton'])
    a.groupby(['n','scheme']).mean(numeric_only=True).drop(columns='seed').to_csv(OUT/'boot.csv')
if __name__=='__main__':run()
