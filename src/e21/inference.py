"""Operating characteristics for a paired binary endpoint. No inference on E2."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np,pandas as pd
from scipy.stats import binom,norm
from scipy.special import ndtri,ndtr
OUT=Path('results/e21')
def exact(n):
    j=np.arange(n+1);m=binom.pmf(j,n,.30)
    p=np.minimum(1,2*binom.cdf(np.minimum(j,n-j),n,.5))
    return p
def power(n,delta):
    return sum(binom.pmf(m,n,.30)*binom.pmf(np.arange(m+1),m,.5+delta/.6)[exact(m)<=.05].sum() for m in range(n+1))
def sim(args):
    n,mode,delta=args;seed=721000+n*100+['iid','rare','time'].index(mode)*10+int(delta*10)
    r=np.random.default_rng(seed);N=10000;B=399
    # Paired outcomes with P(discordance)=.30. Time shocks shared within adjacent pairs.
    g=(n+1)//2 if mode=='time' else n
    z=r.random((N,g));x=(z<.15+delta/2).astype(float)-(z> .85+delta/2)
    if mode=='time':x=x.repeat(2,axis=1)[:,:n]
    if mode=='rare':x[r.random(x.shape)>.05]=np.nan
    size=np.isfinite(x).sum(1);valid=size>0;x=np.nan_to_num(x)
    est=x.sum(1)/size.clip(1)
    def report(name,ok,reject,cover=None):
        v=est[ok];rate=reject[ok].mean() if len(v) else np.nan
        return [n,mode,delta,name,seed,len(v),1-len(v)/N,rate if delta==0 else None,rate if delta else None,1-rate if delta else None,
          cover[ok].mean() if cover is not None and len(v) else None,v.mean()-delta if len(v) else None,v.var() if len(v) else None]
    def test(x):
        m=abs(x).sum(1);k=(x>0).sum(1)
        return np.minimum(1,2*binom.cdf(np.minimum(k,m-k),m,.5))
    out=[];p=test(x)
    out.append(report('McNemar',valid,p<=.05))
    out.append(report('Holm_first_3',valid,p<=.05/3))
    # Exact sign-flip by family (same as McNemar here), or contiguous pairs
    pair=x[:,::2]
    out.append(report('block_sign',valid,test(pair if mode=='time' else x)<=.05))
    m=abs(x).sum(1);k=(x>0).sum(1);s=.5+delta/.6
    out.append(report('Wilson_cond',m>0,abs(k-m*.5)>1.96*np.sqrt(m*.25),abs(k-m*s)<=1.96*np.sqrt(m*s*(1-s))))
    if mode=='rare':return out
    signs=r.choice([-1.,1.],(n,B))
    reject=(1+(abs(x@signs)>=abs(x.sum(1,keepdims=True))).sum(1))<=.05*(B+1)
    out.append(report('wild_null',valid,reject))
    for style in ['family','strata','block']:
        groups=[np.arange(n)] if style=='family' else np.array_split(np.arange(n),2)
        if style=='block':
            # Resample contiguous clusters. Preserve short final block in denominator.
            design=r.multinomial((n+1)//2,np.ones((n+1)//2)/((n+1)//2),B).repeat(2,axis=1)[:,:n]
        else:design=np.hstack([r.multinomial(len(j),np.ones(len(j))/len(j),B) for j in groups])
        boot=(x@design.astype(float).T)/design.sum(1)
        boot.sort(axis=1)
        def interval(name,l,h,ok):
            out.append(report(name,ok,(l>0)|(h<0),(l<=delta)&(delta<=h)))
        interval(style,boot[:,10],boot[:,-11],valid)
        if style=='family':
            u=x-est[:,None];ss=(u*u).sum(1)
            acc=(u**3).sum(1)/(6*ss.clip(1)**1.5)
            z0=ndtri(((boot<est[:,None]).sum(1)+.5*(boot==est[:,None]).sum(1)+.5)/(B+1))
            def bound(z):
                v=z0+z;q=ndtr(z0+v/(1-acc*v))
                return boot[np.arange(N),np.rint(q*(B-1)).astype(int)]
            lo,hi=bound(-1.96),bound(1.96)
            interval('BCa',lo,hi,(ss>0)&(hi>=lo))
    return out
if __name__=='__main__':
    sizes=sorted(pd.read_csv(OUT/'panels.csv').groups.unique())
    with ProcessPoolExecutor(4) as ex:res=list(ex.map(sim,[(int(n),m,d) for n in sizes for m in ['iid','rare','time'] for d in [0,.15]]))
    pd.DataFrame(sum(res,[]),columns='families scenario effect method seed usable missing alpha power beta coverage bias variance'.split()).to_csv(OUT/'operating.csv',index=False)
    pd.DataFrame([[n,d,power(n,d)] for n in sizes for d in np.arange(31)/100],columns=['n','difference','power']).to_csv(OUT/'mde.csv',index=False)
