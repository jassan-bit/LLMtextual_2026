"""Pure CPU functions for future aligned development data, no automatic fit."""
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import binomtest
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import roc_auc_score,average_precision_score,precision_recall_curve,roc_curve,auc,cohen_kappa_score
from sklearn.model_selection import GroupKFold,LeaveOneGroupOut
from pipeline import check
def data(x,y):
    x=np.asarray(x,float);y=np.asarray(y)
    check(x.ndim==1 and x.shape==y.shape and np.isfinite(x).all() and set(y)=={0,1},'two classes and aligned finite inputs required')
    return x,y.astype(int)
def fit(s,y,method='temperature',penalty=0.):
    s,y=data(s,y)
    check(len(np.unique(s))>2 and penalty>=0,'insufficient scores')
    if method=='isotonic':
        obj=IsotonicRegression(out_of_bounds='clip').fit(s,y)
        return obj.predict,None
    if method in ('temperature','regularized'):
        check(method!='regularized' or penalty>0)
        fn=lambda z,x:x*np.exp(-z[0]);start=[0.];bounds=[(-4,4)]
    elif method=='platt':
        fn=lambda z,x:z[0]*x+z[1];start=[1.,0.];bounds=[(0,100),(-100,100)]
    elif method=='beta':
        fn=lambda z,x:-z[0]*np.logaddexp(0,-x)+z[1]*np.logaddexp(0,x)+z[2]
        start=[1.,1.,0.];bounds=[(0,100),(0,100),(-100,100)]
    else:raise ValueError('unknown calibrator')
    def loss(z):
        v=fn(z,s)
        return np.mean(np.logaddexp(0,v)-v*y)+penalty*sum((z-start)**2)
    obj=minimize(loss,start,method='L-BFGS-B',bounds=bounds)
    check(obj.success and all(l+1e-6<v<h-1e-6 for v,(l,h) in zip(obj.x,bounds)),'boundary or fit failure')
    return lambda x:expit(fn(obj.x,np.asarray(x,float))),obj.x
def checkprob(q,y):
    q,y=data(q,y);check(np.all((q>=0)&(q<=1)))
    return q,y
def discrimination(q,y,bins=10):
    q,y=checkprob(q,y);check(bins>0 and len(np.unique(q))>2)
    flags=np.minimum((q*bins).astype(int),bins-1)
    table=[]
    for j in np.unique(flags):
        z=flags==j
        table.append([int(j),int(z.sum()),float(q[z].mean()),float(y[z].mean())])
    e=np.array([abs(a-b) for _,_,a,b in table])
    pr,re,_=precision_recall_curve(y,q)
    with np.errstate(divide='ignore'):
        nll=-np.log(np.where(y==1,q,1-q)).mean()
    a=b=None
    if min(q)>0 and max(q)<1:
        s=np.log(q)-np.log1p(-q)
        res=minimize(lambda v:np.mean(np.logaddexp(0,v[0]+v[1]*s)-y*(v[0]+v[1]*s)),[0.,1.])
        if res.success and max(abs(res.x))<40 and not (s[y==1].min()>=s[y==0].max() or s[y==1].max()<=s[y==0].min()):
            a,b=res.x
    return dict(AUROC=roc_auc_score(y,q),AP=average_precision_score(y,q),AUPRC=auc(re,pr),Brier=np.mean((q-y)**2),
        NLL=nll,ECE=np.average(e,weights=[t[1] for t in table]),MCE=e.max(),intercept=a,slope=b,reliability=table)
def binary(y,d):
    d,y=data(d,y);check(set(d)<={0,1})
    t=int(d[y==1].sum());f=int(d[y==0].sum());n=sum(y==0)-f;m=sum(y==1)-t
    se=t/(t+m);sp=n/(n+f)
    den=float((t+f)*(t+m)*(n+f)*(n+m))**.5
    return dict(TP=t,FP=f,TN=n,FN=m,accuracy=(n+t)/len(y),BA=(se+sp)/2,sensitivity=se,specificity=sp,
       precision=t/(t+f) if t+f else np.nan,FPR=1-sp,FNR=1-se,J=se+sp-1,
       F1=2*t/(2*t+f+m),F2=5*t/(5*t+f+4*m),MCC=(t*n-f*m)/den if den else np.nan,kappa=cohen_kappa_score(y,d))
def search(q,y,objective='BA',minima=(.75,.75,.75),cost=None):
    q,y=checkprob(q,y);check(len(np.unique(q))>2 and len(minima)==3)
    check(objective in ['BA','J','F1','F2','MCC','utility'])
    if objective=='utility':check(cost is not None and len(cost)==2 and min(cost)>0)
    rows=[]
    for t in np.unique(np.r_[0,q,1]):
        v=binary(y,q>=t)
        if cost is not None:v['utility']=-cost[0]*v['FP']-cost[1]*v['FN']
        failures=[k for k,lo in zip(['sensitivity','specificity','precision'],minima) if not v[k]>=lo]
        rows.append(dict(tau=t,failed=failures,**v))
    eligible=[r for r in rows if not r['failed'] and np.isfinite(r[objective])]
    return (max(eligible,key=lambda r:(r[objective],r['specificity'],r['tau'])) if eligible else None),rows
def fold_indices(groups,scheme='LOGO',source=None,day=None):
    g=np.asarray(groups);idx=np.arange(len(g))
    if scheme=='LOGO':yield from LeaveOneGroupOut().split(idx,groups=g)
    elif scheme=='Group5':yield from GroupKFold(5).split(idx,groups=g)
    elif scheme in ['source','forward']:
        v=np.asarray(source if scheme=='source' else day)
        check(v.shape==g.shape)
        batches=[[i] for i in sorted(set(v))] if scheme=='source' else np.array_split(np.unique(v),5)[1:]
        for batch in batches:
            check(len(batch)>0)
            te=np.isin(v,batch);tr=~np.isin(g,g[te])
            if scheme=='forward':tr&=v<min(batch)
            check(tr.any() and te.any());yield idx[tr],idx[te]
    else:raise ValueError('scheme')
def nested(s,y,groups,method,penalty=0.,scheme='LOGO',source=None,day=None):
    s,y=data(s,y);g=np.asarray(groups);check(g.shape==s.shape)
    held=np.full((len(s),3),np.nan);issues=[]
    for i,(a,b) in enumerate(fold_indices(g,scheme,source,day)):
        check(not set(g[a])&set(g[b]))
        try:
            inner=np.full(len(a),np.nan)
            gen=fold_indices(g[a],'forward',day=np.asarray(day)[a]) if scheme=='forward' else GroupKFold(3).split(a,groups=g[a])
            for tr,va in gen:
                fn,_=fit(s[a[tr]],y[a[tr]],method,penalty)
                inner[va]=fn(s[a[va]])
            ok=np.isfinite(inner)
            best,_=search(inner[ok],y[a[ok]])
            check(best is not None,'no feasible cutoff')
            fn,_=fit(s[a],y[a],method,penalty);q=fn(s[b])
            held[b]=np.c_[q,q>=best['tau'],np.repeat(best['tau'],len(b))]
        except ValueError as err:issues.append((i,str(err)))
    return held,issues
def paired(y,d,baseline,groups,B=10000,seed=1701):
    # -1 denotes review/invalid here, NEVER the historical NE code. Input gates use 0=NE.
    d,y=data(d,y);a=np.asarray(baseline);g=np.asarray(groups)
    check(g.shape==a.shape==y.shape and set(a)<={-1,0,1} and set(d)<={-1,0,1} and len(set(g))>=2)
    groups0,ix=np.unique(g,return_inverse=True)
    contrib=(d==y).astype(int)-(a==y).astype(int)
    z=np.column_stack([np.bincount(ix,weights=x) for x in [y,1-y,contrib*y,contrib*(1-y)]])
    def stat(z):
        p,n,u,v=z.T
        with np.errstate(invalid='ignore',divide='ignore'):return .5*(u/p+v/n)
    idx=np.random.default_rng(seed).integers(len(z),size=(B,len(z)))
    draws=stat(z[idx].sum(axis=1));bad=int((~np.isfinite(draws)).sum())
    return dict(delta=float(stat(z.sum(0))),CI=None if bad else np.quantile(draws,[.025,.975]).tolist(),undefined=bad)
def holm(p):
    a=np.array([1. if x is None else x for x in p]);check(np.all((a>=0)&(a<=1)))
    i=a.argsort();r=np.empty_like(a,dtype=float)
    r[i]=np.minimum(1,np.maximum.accumulate(a[i]*np.arange(len(a),0,-1)))
    return [None if x is None else float(v) for x,v in zip(p,r)]
def mcnemar(left,right,group):
    a=np.asarray(left);b=np.asarray(right)
    check(a.shape==b.shape==(len(group),) and len(set(group))==len(group) and set(a)<={0,1} and set(b)<={0,1})
    n=int((a!=b).sum())
    return binomtest(int((a>b).sum()),n).pvalue if n else 1.

def gate_metrics(y,outcome):
    """Gate input 0=NE, 1=evidence, -1=review, -2=failure. Human truth is binary only."""
    d,y=data(outcome,y)
    check(set(d)<={-2,-1,0,1})
    emitted=d>=0
    se=(d[y==1]==1).mean();sp=(d[y==0]==0).mean()
    return dict(coverage=emitted.mean(),review=(d==-1).mean(),failure=(d==-2).mean(),
        scheduled_BA=(se+sp)/2,scheduled_accuracy=(d==y).mean(),
        valid=binary(y[emitted],d[emitted]) if len(set(y[emitted]))==2 else None)
def swap_test(a,b,families,exchangeable=False,B=10000,seed=1701):
    """Use only for a justified sharp exchangeable null, not automatically for composite H0."""
    check(exchangeable,'exchangeability not justified')
    a=np.asarray(a,float);b=np.asarray(b,float);g=np.asarray(families)
    check(a.shape==b.shape==g.shape and a.ndim==1 and np.isfinite(a-b).all())
    _,ix=np.unique(g,return_inverse=True)
    c=np.bincount(ix,weights=a-b)
    rng=np.random.default_rng(seed)
    return (1+np.sum(np.abs(rng.choice([-1,1],size=(B,len(c)))@c)>=abs(c.sum())-1e-12))/(B+1)
def sensitivity_table(q,y,t,eps,prev):
    q,y=checkprob(q,y);check(0<=t<=1 and 0<=eps<=1)
    out=[]
    for threshold in np.unique(np.clip([t-eps,t,t+eps],0,1)):
        a=binary(y,q>=threshold)
        for pi in prev:
            check(0<pi<1);num=a['sensitivity']*pi;den=num+a['FPR']*(1-pi)
            out.append(dict(tau=threshold,pi=pi,PPV=num/den if den else None,BA=a['BA']))
    return out
def pareto(rows):
    return [r for r in rows if not any((s['FPR']<=r['FPR'] and s['FNR']<=r['FNR'] and
        (s['FPR']<r['FPR'] or s['FNR']<r['FNR'])) for s in rows)]
