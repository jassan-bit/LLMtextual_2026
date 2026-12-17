"""Paired family bootstrap. Fit no model and read no experimental records."""
import numpy as np
from itertools import combinations
from sklearn.metrics import cohen_kappa_score
from replication.verifier import balanced_score

def holm(p):
    p=np.asarray(p,float)
    idx=np.argsort(p)
    out=np.empty_like(p)
    out[idx]=np.minimum(1,np.maximum.accumulate(p[idx]*np.arange(len(p),0,-1)))
    return out

def compare(y,models,families,block=1,reps=10000,seed=1701):
    y=np.asarray(y,str)
    n=len(y)
    ids=[f'M{i}' for i in range(1,11)]
    if set(models)!=set(ids) or len(families)!=n or not n:raise ValueError('paired design')
    keys=list(dict.fromkeys(families))
    m=len(keys)
    if not 1<=block<=m or reps<1:raise ValueError('block size')
    loc={k:i for i,k in enumerate(keys)}
    groups=np.array([loc[g] for g in families])
    obs=[];hits=[]
    for key in ids:
        p,v,s=map(np.asarray,models[key])
        obs.append(balanced_score(y,p,v,s)[0])
        hits.append((p.astype(str)==y)&v&((y=='NE')|s))
    strata=np.concatenate([y=='NE',y!='NE'],axis=1)
    X=np.concatenate([strata]+[strata & np.tile(h,(1,2)) for h in hits],axis=1)
    sums=np.zeros((m,110))
    np.add.at(sums,groups,X)
    rng=np.random.default_rng(seed)
    samples=[]
    for start in range(0,reps,256):
        batch=min(reps-start,256)
        starts=rng.integers(m,size=(batch,(m+block-1)//block))
        draw=((starts[:,:,None]+np.arange(block))%m).reshape(batch,-1)[:,:m]
        w=np.zeros((batch,m))
        np.add.at(w,(np.arange(batch)[:,None],draw),1)
        counts=(w@sums).reshape(batch,11,10)
        ok=(counts[:,0]>0).all(axis=1)
        samples.append((counts[ok,1:]/counts[ok,:1]).mean(2))
    scores=np.concatenate(samples)
    bad=reps-len(scores)
    table=[]
    for i,j in combinations(range(10),2):
        d=obs[i]-obs[j]
        boot=scores[:,i]-scores[:,j]
        table.append(dict(pair=[ids[i],ids[j]],delta_S=d,undefined=bad,
            ci95=None if bad else np.quantile(boot,[.025,.975]).tolist(),
            p=None if bad else float((1+(abs(boot-d)>=abs(d)).sum())/(reps+1))))
    for row,p in zip(table,holm([r['p'] for r in table]) if not bad else [None]*45):row['holm']=p
    return table

def diagnostic(y,p,prob,verified,reviewed,hallucinated,seconds,cost):
    """Aligned cells, 5 per document. Two explicit failure states. Probabilities optional."""
    labels=['NE','0','1','2','3']
    y,p=np.asarray(y,str),np.asarray(p,str)
    if y.ndim!=1 or p.shape!=y.shape or not len(y) or not np.isin(y,labels).all() or not np.isin(p,labels+['review','invalid']).all():raise ValueError('labels')
    v,r,h=map(np.asarray,(verified,reviewed,hallucinated))
    if any(x.shape!=y.shape or x.dtype!=bool for x in (v,r,h)) or ((v|h)&~r).any() or (v&h).any():raise ValueError('review flags')
    ratio=lambda a,b:float(a/b) if b else None
    valid=np.isin(p,labels)
    hit=y==p
    numeric=(y!='NE')&valid&(p!='NE')
    a,b=y[numeric].astype(int),p[numeric].astype(int)
    cls=[x for x in labels if (y==x).any()]
    recall=[hit[y==x].mean() for x in cls]
    f1=[2*(hit&(y==x)).sum()/((y==x).sum()+(p==x).sum()) for x in cls]
    out=dict(classes=cls,balanced_accuracy=float(np.mean(recall)),macro_F1=float(np.mean(f1)),
       ordinal_n=len(a),mae=float(abs(a-b).mean()) if len(a) else None,
       kappa=cohen_kappa_score(a,b,labels=range(4),weights='quadratic') if len(set(a)|set(b))>1 else None,
       coverage=float(valid.mean()),reviewed=int(r.sum()),fidelity=ratio(v.sum(),r.sum()),
       hallucination=ratio(h.sum(),r.sum()),cost_1000_docs=ratio(1000*cost,len(seconds)),
       p95_seconds=float(np.quantile(seconds,.95)) if len(seconds) else None)
    if prob is None:return out
    z=np.asarray(prob,float)
    if z.shape!=(len(y),5) or (z<0).any() or not np.allclose(z.sum(1),1):raise ValueError('probabilities')
    truth=y[:,None]==labels
    conf=z.max(1)
    # top-label calibration and risk on probability-argmax decisions
    err=(np.asarray(labels)[z.argmax(1)]!=y)
    bins=np.minimum((10*conf).astype(int),9)
    order=np.argsort(-conf)
    ends=np.flatnonzero(np.r_[np.diff(conf[order])!=0,True])
    out.update(brier=float(((z-truth)**2).sum(1).mean()),
        ece=float(sum(abs((conf-(~err))[bins==i].sum()) for i in range(10))/len(y)),
        risk_coverage=[[(int(j)+1)/len(y),float(e/(j+1))] for j,e in zip(ends,err[order].cumsum()[ends])])
    return out
