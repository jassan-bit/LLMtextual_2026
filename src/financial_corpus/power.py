"""Planning proxy only. Joint success already includes validity and support."""
import numpy as np,pandas as pd
from pathlib import Path
from scipy.stats import norm
D=Path('results/financial_corpus')
def simulate(p,gain,rho,seed=1701,reps=2000):
    rng=np.random.default_rng(seed)
    grid=[100,150,200,250,300,400,500,700,900]
    out=[]
    for start in range(0,reps,50):
        # correlate adjacent family outcomes via shared two-family shocks
        n=grid[-1];b=min(50,reps-start)
        def u():
            common=rng.random((b,n//2,1)).repeat(2,axis=1)
            family=np.where(rng.random((b,n,1))<.45,common,rng.random((b,n,1)))
            return np.where(rng.random((b,n,5))<.5,family,rng.random((b,n,5)))
        grade=u()<np.asarray(p)
        left=u()
        right=np.where(rng.random(grade.shape)<rho,left,u())
        base=np.where(grade,.35,.65)
        diff=(right<base+gain).astype(float)-(left<base)
        for size in grid:
            m=grade[:,:size];v=diff[:,:size]
            influence=np.zeros((b,size));effect=np.zeros(b);ok=np.ones(b,bool)
            for mask in (m,~m):
                den=mask.sum(1);ok&=(den>0).all(1)
                mu=(v*mask).sum(1)/np.maximum(den,1)
                effect+=mu.mean(1)/2
                influence+=((v-mu[:,None,:])*mask/np.maximum(den[:,None,:],1)).sum(2)/10
            pairs=influence.reshape(b,-1,2).sum(2)
            se=pairs.std(1,ddof=1)*np.sqrt(size/2)
            for tests in (1,14,45):
                reject=(effect>.02)&(effect>norm.ppf(1-.025/tests)*se)&ok&(se>0)
                out.append([size,tests,b,ok.sum(),reject.sum()])
    z=pd.DataFrame(out,columns=['n','tests','trials','defined','passes']).groupby(['n','tests']).sum().reset_index()
    return z.assign(rate=z.passes/z.trials,conditional=z.passes/z.defined.replace(0,np.nan),gain=gain,shared=rho)
if __name__=='__main__':
    results=[]
    for name,p in [('even',[.3]*5),('rare',[.02,.05,.4,.2,.3])]:
        for gain in [0,.05,.1]:
            for rho in [.2,.6]:
                results.append(simulate(p,gain,rho).assign(scenario=name))
    z=pd.concat(results);z.to_csv(D/'power_S.csv',index=False)
    print(z.query("scenario=='rare' and gain==0.05 and shared==0.6 and tests==14")[['n','defined','rate']])
