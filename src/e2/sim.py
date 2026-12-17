"""Synthetic paired success experiment, not LLM output."""
import numpy as np,pandas as pd
from scipy.special import ndtr
from . import OUT
def simulate(n,scarce,gain,block=2,B=2000,draws=999):
    rng=np.random.default_rng(4200+n+int(scarce)+block*1000)
    p=np.array([.02,.05,.4,.2,.3]) if scarce else np.full(5,.3)
    k=(n+block-1)//block
    z=rng.random((B,n,5));u=rng.random((B,n,1))
    num=np.where(rng.random((B,n,1))<.45,u,z)<p
    count=num.sum(1)[:,None,:]
    ok=((count>0)&(count<n)).all((1,2))
    w=np.where(num,1/np.maximum(1,count),1/np.maximum(1,n-count))/10
    # Shared block perturbation is symmetric under the complete null.
    offset=rng.choice([-.08,.08],(B,k,1)).repeat(block,1)[:,:n]
    prob=np.where(num,.35,.65)
    v=rng.random(num.shape)
    r=np.where(rng.random(num.shape)<.5,v,rng.random(num.shape))
    d=(v<prob+offset+gain).astype(float)-(r<prob-offset)
    x=(d*w).sum(2)
    x=np.pad(x,((0,0),(0,k*block-n))).reshape(B,k,block).sum(2)
    delta=x.sum(1);se=x.std(1,ddof=1)*np.sqrt(k)
    normal=np.where(se>1e-12,2*ndtr(-abs(delta)/np.maximum(se,1e-12)),1.)
    rand=[]
    for i in range(0,B,100):
        a=x[i:i+100]
        signs=rng.choice([-1.,1.],(draws,k))
        rand.extend((1+(abs(a@signs.T)>=abs(delta[i:i+len(a),None])-1e-12).sum(1))/(draws+1))
    out=[]
    for method,pval in [('normal',normal),('sign_flip',np.array(rand))]:
        for alpha in [.05,.05/9]:
            reject=(pval<=alpha)&((delta>0) if gain else True)
            out.append(dict(n=n,scenario='rare' if scarce else 'uniform',gain=gain,block=block,reps=B,draws=draws,method=method,alpha=alpha,support=ok.mean(),unconditional=(reject&ok).mean(),conditional=reject[ok].mean() if ok.any() else np.nan))
    return out
if __name__=='__main__':
    rows=[]
    for n in [17,35,50,100,150]:
        for rare in [False,True]:
            for gain in [0,.05,.10,.15]:
                for block in [1,2,4,8] if n==50 else [2]:rows+=simulate(n,rare,gain,block)
    pd.DataFrame(rows).to_csv(OUT/'simulation.csv',index=False)
