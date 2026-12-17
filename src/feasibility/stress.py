"""Synthetic single-episode stress experiments. No documents or LLM predictions."""
import numpy as np,pandas as pd
from scipy.special import expit,ndtr
from scipy.optimize import minimize
from sklearn.linear_model import LogisticRegression
from replication.verifier import _loss,_unpack,predict_heads
from src.oev.core import temperature,calibrated
from pathlib import Path

def synth(rng,n,mode):
    x=rng.normal(size=(n,4))
    if mode=='shift':x[:,0]+=1.2
    latent=x[:,1]+.65*x[:,2]+.45*np.sin(x[:,0]*2)+rng.logistic(size=n)
    support=rng.random(n)<expit(x[:,0]-.4*x[:,3]+(-1.8 if mode=='imbalance' else .2))
    grade=np.digitize(latent,[-.9,.25,1.25])
    if mode=='shift':grade=np.digitize(latent,[.1,1.2,2.5])
    y=np.where(support,grade,-1)
    conflict=np.zeros(n,bool);invalid=np.zeros(n,bool)
    if mode=='conflict':
        conflict=rng.random(n)<.25
        y[conflict]=-1
    if mode=='extraction':
        invalid=rng.random(n)<.15
        noisy=rng.random(n)<.15
        x[noisy]=rng.normal(size=(noisy.sum(),4))
    return x,y,conflict,invalid

def ordinal(x,y,kind):
    # Support is separate. The ordered-logit model is itself a CLM.
    keep=y>=0
    if set(y)!=set(range(-1,4)):raise ValueError('missing grade')
    gate=LogisticRegression().fit(x,keep)
    a=x[keep];b=y[keep]
    def score(w,X):
        t=w[-3:]
        cut=t[0]+np.r_[0,np.cumsum(np.logaddexp(0,t[1:]))]
        eta=(X@w[:-3])[:,None]-cut
        return ndtr(eta) if kind=='CLM-probit' else expit(eta)
    def loss(w):
        q=score(w,a)
        if kind=='CORAL':
            prob=np.where(b[:,None]>np.arange(3),q,1-q)
        else:
            prob=(-np.diff(np.column_stack((np.ones(len(b)),q,np.zeros(len(b))))))[np.arange(len(b)),b]
        return -np.log(np.clip(prob,1e-14,1)).mean()+1e-4*(w[:-3]@w[:-3])
    opt=minimize(loss,np.zeros(x.shape[1]+3),method='L-BFGS-B')
    if not opt.success:raise RuntimeError(opt.message)
    def predict(z):
        return gate.predict_proba(z)[:,1,None]*np.column_stack((np.ones(len(z)),score(opt.x,z)))
    return predict

def assess(y,q,missing,margin):
    assert np.isfinite(q).all() and np.all(np.diff(q,axis=1)<=1e-10)
    mass=-np.diff(np.column_stack((np.ones(len(q)),q,np.zeros(len(q)))))
    predicted=(q>=.5).sum(1)-1
    accepted=(~missing)&(abs(q-.5).min(1)>=margin)
    numeric=accepted&(y>=0)&(predicted>=0)
    # Abstentions/failures do not earn exact credit. No ordinal distance to NE.
    valid=~missing
    prob=mass[valid]
    target=np.eye(5)[y[valid]+1]
    c=prob.max(1)
    correct=(prob.argmax(1)==target.argmax(1))
    bins=np.minimum((c*10).astype(int),9)
    return dict(n=len(y),monotone=bool(np.all(mass>=-1e-12)),coverage=accepted.mean(),
        exact=((predicted==y)&accepted).mean(),ordinal_n=int(numeric.sum()),
        ordinal_mae=np.abs(predicted[numeric]-y[numeric]).mean() if numeric.any() else np.nan,
        ne_recall=((predicted==-1)&accepted)[y==-1].mean(),
        brier=((prob-target)**2).sum(1).mean(),
        ece=sum(abs((c-correct)[bins==k].sum()) for k in range(10))/len(c),
        invalid=missing.mean(),review=(~missing&~accepted).mean())

def stable_fit(x,y,seed,width=32,penalty=.001):
    # Development-only sensitivity after unconstrained L-BFGS reached the iteration cap.
    y=np.asarray(y)
    if set(y)!=set(range(-1,4)):raise ValueError('missing grade')
    mask=y[:,None]>=np.arange(-1,3)
    target=y[:,None]>=np.arange(4)
    def loss(w):
        a,grad=_loss(w,x,target,mask,width)
        return a+.5*penalty*(w@w),grad+penalty*w
    start=np.random.default_rng(seed).normal(0,.08,(x.shape[1]+1)*width+4*(width+1))
    opt=minimize(loss,start,method='L-BFGS-B',jac=True,options={'maxiter':3000})
    if not opt.success:raise RuntimeError(opt.message)
    return _unpack(opt.x,x.shape[1],width)

def run():
    rows=[]
    for seed in range(1701,1706):
        rng=np.random.default_rng(seed)
        x,y,*_=synth(rng,800,'base')
        cal,t,*_=synth(rng,200,'base')
        basic={k:ordinal(x,y,k) for k in ['CLM-logit','CLM-probit','CORAL']}
        w=stable_fit(x,y,seed)
        T=temperature(predict_heads(cal,w),t)
        for mode in ['base','imbalance','shift','conflict','extraction']:
            z,g,flag,fail=synth(rng,1000,mode)
            raw=predict_heads(z,w)
            scores={k:f(z) for k,f in basic.items()}
            scores['CORN']=np.cumprod(raw,axis=1)
            scores['OEV']=np.cumprod(calibrated(raw,T),axis=1)
            # Optional oracle sensitivity, clearly separated from the five comparators.
            if mode=='conflict':scores['OEV-oracle']=scores['OEV']*np.exp(-flag[:,None].astype(float))
            for k,q in scores.items():
                rows.append(dict(seed=seed,mode=mode,method=k,T=T if k.startswith('OEV') else 1,
                              **assess(g,q,fail,.1 if k.startswith('OEV') else 0)))
    pd.DataFrame(rows).to_csv(Path('results/feasibility/stress.csv'),index=False)
if __name__=='__main__':run()
