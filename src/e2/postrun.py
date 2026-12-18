"""CPU diagnostics. No model calls. Rows are NE,0,1,2,3. Final column is invalid."""
import numpy as np
from src.financial_corpus.d1_metrics import measures,ratio
from src.e2.audit_sealed import check

def matrix(y,p):
    y=np.asarray(y,float);p=np.asarray(p,float)
    check(y.ndim==1 and y.shape==p.shape and np.isin(y,range(-1,4)).all())
    check((np.isnan(p)|np.isin(p,range(-1,4))).all())
    a=np.zeros((5,6),int)
    np.add.at(a,((y+1).astype(int),np.where(np.isnan(p),5,p+1).astype(int)),1)
    return a

def metrics(t):
    t=np.asarray(t,float)
    check(t.ndim==3 and t.shape[1:]==(5,6) and np.isfinite(t).all() and (t>=0).all())
    total=lambda x:x.sum((1,2))
    n=total(t); c=t[:,:,:5];valid=total(c);num=c[:,1:,1:]
    hit=c.diagonal(axis1=1,axis2=2);actual=t.sum(2);called=c.sum(1)
    recall=ratio(hit,actual);precision=ratio(hit,called);f1=ratio(2*hit,actual+called)
    acc=ratio(hit.sum(1),n);truth=c.sum(2)
    div=np.sqrt((valid**2-(truth**2).sum(1))*(valid**2-(called**2).sum(1)))
    tp=total(num);tn=c[:,0,0];fp=c[:,0,1:].sum(1);fn=c[:,1:,0].sum(1)
    se=ratio(tp,actual[:,1:].sum(1));sp=ratio(tn,actual[:,0])
    delta=np.arange(4)[None,:]-np.arange(4)[:,None]
    out=dict(scheduled=n,invalid=n-valid,accuracy=acc,accuracy_valid=ratio(hit.sum(1),valid),
        balanced5=recall.mean(1),macro5=np.where((actual>0).all(1),f1.mean(1),np.nan),
        micro_valid=ratio(hit.sum(1),valid),weighted=ratio((np.nan_to_num(f1)*actual).sum(1),n),
        mcc_valid=ratio(hit.sum(1)*valid-(truth*called).sum(1),div),TP=tp,TN=tn,FP=fp,FN=fn,
        sensitivity=se,NE_recall=sp,balanced_gate=(se+sp)/2,precision_gate=ratio(tp,tp+fp),
        f1_gate=ratio(2*tp,2*tp+fp+fn+t[:,1:,5].sum(1)),numeric_pairs=tp,
        rmse=ratio(total(num*delta**2),tp)**.5,bias=ratio(total(num*delta),tp),
        over=total(num*(delta>0)),under=total(num*(delta<0)))
    for i,k in enumerate(['NE','0','1','2','3']):
        out['precision_'+k]=precision[:,i];out['recall_'+k]=recall[:,i]
        out['f1_'+k]=np.where(actual[:,i]>0,f1[:,i],np.nan)
    for tag,x,ordinal in [('valid_',c,False),('ordinal_',num,True)]:
        for k,v in measures(x,ordinal).items():
            if ordinal and k in ('kappa_linear','kappa_quadratic','AC2','alpha_ordinal'):
                v=np.where((x.sum(2)>0).sum(1)>=2,v,np.nan)
            out[tag+k]=np.where(total(x)>0,v,np.nan)
    return out

def paired(a,b,block=1,B=10000,seed=1701):
    """Chronological clusters x 5 x 6. Identical family draws for both conditions."""
    a,b=np.asarray(a),np.asarray(b)
    n=len(a)
    check(a.shape==b.shape and np.array_equal(a.sum(2),b.sum(2)) and 1<=block<=n)
    rng=np.random.default_rng(seed)
    ix=(rng.integers(n,size=(B,(n+block-1)//block,1))+np.arange(block))%n
    w=np.zeros((B,n),int)
    np.add.at(w,(np.arange(B)[:,None],ix.reshape(B,-1)[:,:n]),1)
    def draws(x):return metrics((np.vstack([np.ones(n),w])@x.reshape(n,-1)).reshape(-1,5,6))
    x,y=draws(a),draws(b)
    for k in x:
        for label,v in [('A',x[k]),('B',y[k]),('A-B',x[k]-y[k])]:
            bad=int((~np.isfinite(v[1:])).sum())
            ci=None if bad or not np.isfinite(v[0]) else np.quantile(v[1:],[.025,.975]).tolist()
            yield k,label,float(v[0]),bad,ci
