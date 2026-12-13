"""Synthetic family experiments. No documents, checkpoints or inference services."""
import csv
from itertools import combinations
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from statistics import NormalDist
from math import ceil, sqrt
import numpy as np
from .evaluation import holm

OUT=Path(__file__).resolve().parents[1]/'results/inference'
PAIRS=list(combinations(range(3),2))
NAMES=['AB','AC','BC']
SEED=1701
OUTER=500
B=10_000

def sizing(sd=.15,delta=.03,n=100,alpha=.05/3,power=.8):
    if not (sd>0 and delta>0 and n>=1 and 0<alpha<1 and .5<=power<1):
        raise ValueError('Invalid planning inputs')
    z=NormalDist().inv_cdf
    c=(z(1-alpha/2)+z(power))*sd
    return ceil((c/delta)**2),c/sqrt(n)

def wilcoxon_min(n):
    if not 1<=n<=16:raise ValueError(n)
    signed=np.arange(2**n)[:,None] >> np.arange(n) & 1
    totals=signed@np.arange(1,n+1)
    return np.mean((totals==0)|(totals==totals.max()))

def indices(n,block,B=B):
    if n<2*block or block<1:raise ValueError('Insufficient blocks')
    starts=np.random.default_rng(SEED).integers(n,size=(B,ceil(n/block)))
    return ((starts[:,:,None]+np.arange(block))%n).reshape(B,-1)[:,:n]

def weights(n,block,B=B):
    ix=indices(n,block,B)
    freq=np.bincount((ix+n*np.arange(B)[:,None]).ravel(),minlength=B*n)
    return np.vstack((np.ones(n,'f'),freq.reshape(B,n).astype('f')))

def trial(rng,n,d,serial=False):
    """Each row represents an entire family. One or zero key per numeric dimension/version."""
    if not 0<=d<=.05:raise ValueError(d)
    u=rng.random
    count=1+(u(n)[:,None]<np.array([.4,.1])).sum(1)
    # Mixture at family level, 5 dimensions. All versions carry the same reference.
    num=np.where(u((n,1))<.35,u((n,1)),u((n,5)))<.25
    grade=np.searchsorted([.25,.70,.95],u((n,5)))
    # 30% common difficulty, 25% family x dimension, 15% family x system, 30% independent.
    mix=u((n,1,5,1))
    draw=np.select([mix<.30,mix<.55,mix<.70],
                   [u((n,1,1,1)),u((n,1,5,1)),u((n,1,1,3))],u((n,3,5,3)))
    valid=u((n,3,1,3))>=.04
    if serial:
        # Geometric runs of the same latent environment for adjacent, distinct groups.
        fresh=u(n)>=.30
        ix=np.maximum.accumulate(np.where(fresh,np.arange(n),0))
        count,num,grade,draw,valid=(a[ix] for a in (count,num,grade,draw,valid))
    present=(np.arange(3)<count[:,None])[:,:,None,None]
    active=valid & present
    E=num[:,None,:,None]
    t=np.where(E,.68,.88)+np.array([d,0.,-d])/.96
    hit=active & (draw<t)
    correct_key=active & E & (draw<t+.06)
    fp=active & np.where(E,~correct_key,~hit)
    fn=present & E & ~correct_key
    denom=np.hstack((~num,num))*count[:,None]
    wins=hit.sum(1)
    numer=np.concatenate((wins*(~num[:,:,None]),wins*num[:,:,None]),axis=1)
    f=np.stack([v.sum((1,2)) for v in (correct_key,fp,fn)],axis=2)
    disc=np.stack([(hit[...,i]!=hit[...,j]).sum((1,2)) for i,j in PAIRS],axis=1)
    details=np.r_[count.sum(),(count[:,None]*num).sum(),(count[:,None]*(num & (grade==3))).sum(),
                  (present & ~valid).sum(),disc.sum(0)]
    return np.column_stack((denom,numer.reshape(n,30),f.reshape(n,9))).astype('f'),details

def evaluate(total):
    """10 shared denominators, 10 x 3 hits, 3 x (TP,FP,FN). Exact small integer sums."""
    z=total.astype(float)
    den=z[:,:10]
    f=z[:,40:].reshape(-1,3,3)
    with np.errstate(invalid='ignore',divide='ignore'):
        S=(z[:,10:40].reshape(-1,10,3)/den[:,:,None]).mean(axis=1)
        F=2*f[:,:,0]/(2*f[:,:,0]+f[:,:,1]+f[:,:,2])
    return S,F

def paired_p(S):
    if not np.isfinite(S).all():return None
    dif=np.column_stack([S[:,i]-S[:,j] for i,j in PAIRS])
    raw=(1+(abs(dif[1:]-dif[0])>=abs(dif[0])).sum(0))/len(S)
    return raw,holm(raw)

def wilson(k,n):
    if n==0:return (None,)*3
    p=k/n
    z=NormalDist().inv_cdf(.975)
    h=z*sqrt(p*(1-p)/n+z*z/(4*n*n))
    return p,(p+z*z/(2*n)-h)/(1+z*z/n),(p+z*z/(2*n)+h)/(1+z*z/n)

def cell(n,d,block=1,R=OUTER,B=B):
    # Same populations across d and across serial sensitivities. Identical bootstrap indices by design.
    seed=250000+n+1000*int(block>1)
    rng=np.random.default_rng(seed)
    w=weights(n,block,B)
    bad=np.zeros(4,int)
    info=np.zeros(7)
    svals=[]; fvals=[]; rejs=[]; fwidth=[]
    for _ in range(R):
        x,details=trial(rng,n,d,block>1)
        info+=details
        S,F=evaluate(w@x)
        ok=np.isfinite(S).all(axis=1)
        fk=np.isfinite(F).all(axis=1)
        bad+=np.array([int(not ok[0]),(~ok[1:]).sum(),int(not fk.all()),(~fk[1:]).sum()])
        if ok[0]:svals.append(S[0])
        if fk[0].all():fvals.append(F[0])
        if fk.all():
            df=np.column_stack([F[:,i]-F[:,j] for i,j in PAIRS])
            fwidth.append(np.diff(np.quantile(df[1:],[.025,.975],axis=0),axis=0)[0])
        if ok.all():rejs.append(paired_p(S)[1]<=.05)
    docs,nevents,rare,invalid,*discord=info
    out=dict(n=n,d=d,block=block,outer=R,inner=B,seed=seed,bootstrap=SEED,
             supported=len(rejs),missing=R-len(rejs),missing_point=bad[0],bad_draws=bad[1],
             missing_F=bad[2],bad_draws_F=bad[3],docs=docs/R,prevalence=nevents/(5*docs),
             grade3=rare/nevents,invalid=invalid/(3*docs))
    for name,vals in [('S',svals),('F',fvals)]:
        for i,k in enumerate('ABC'):out[name+k]=np.mean(vals,axis=0)[i] if vals else None
        for a,((i,j),k) in enumerate(zip(PAIRS,NAMES)):
            v=np.asarray([v[i]-v[j] for v in vals])
            out[name+k]=v.mean() if len(v) else None
            out[name+k+'_se']=v.std(ddof=1)/sqrt(len(v)) if len(v)>1 else None
            out['width_F'+k]=np.mean(fwidth,axis=0)[a] if fwidth else None
            out['disc_'+k]=discord[a]/(5*docs)
    m=np.asarray(rejs,dtype=bool).reshape(-1,3)
    for key,t in zip(NAMES+['any','all'],[*m.T,m.any(1),m.all(1)]):
        out['k_'+key]=int(t.sum())
        out[key],out[key+'_lo'],out[key+'_hi']=wilson(int(t.sum()),R)
        out[key+'_conditional']=t.mean() if len(t) else None
    return out

def grid():
    return [(n,d,1) for n in (20,40,60,80,100,150,200,300) for d in (0,.01,.02,.03,.05)]+[
           (n,d,b) for n in (100,300) for d in (0,.02) for b in (2,4,8)]

def work(args):
    return cell(*args)

def save(path,rows):
    with path.open('w',newline='',encoding='utf-8') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for row in rows:w.writerow({k:round(float(v),9) if isinstance(v,(float,np.floating)) else v for k,v in row.items()})

if __name__=='__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    with ProcessPoolExecutor(max_workers=4) as pool:
        results=[]
        for row in pool.map(work,grid()):
            results.append(row)
            print(len(results),row['n'],row['d'],row['block'],row['supported'],row['any'],flush=True)
    save(OUT/'power.csv',results)

