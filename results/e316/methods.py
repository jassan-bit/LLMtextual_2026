"""Numeric tools. No tokenizer, network, model or automatic fitting on import."""
import numpy as np
from scipy.special import expit,logsumexp
from scipy.optimize import minimize_scalar
from sklearn.metrics import roc_auc_score,average_precision_score
from sklearn.model_selection import GroupKFold,LeaveOneGroupOut,StratifiedGroupKFold
def require(ok,msg='invalid input'):
    if not ok:raise ValueError(msg)
def label_score(raw_vectors,token_path):
    """Consume pre-mask vectors supplied for this exact path. Never infer alternate paths."""
    require(len(raw_vectors)==len(token_path)>0)
    value=0.
    for vec,i in zip(raw_vectors,token_path):
        a=np.asarray(vec,float)
        require(a.ndim==1 and np.isfinite(a).all() and isinstance(i,(int,np.integer)) and 0<=i<len(a))
        value+=a[i]-logsumexp(a)
    return float(value)
def capture(paths,vectors):
    """Return a private in-memory record. Each prefix-free path needs its own vectors."""
    require(len(paths)>1 and paths.keys()==vectors.keys())
    seq=[tuple(v) for v in paths.values()]
    require(all(a!=b[:len(a)] for i,a in enumerate(seq) for j,b in enumerate(seq) if i!=j),'duplicate or nested label paths')
    ll=np.array([label_score(vectors[k],paths[k]) for k in paths])
    return dict(labels=list(paths),lengths=list(map(len,seq)),log_probability=ll.tolist(),conditional=np.exp(ll-logsumexp(ll)).tolist(),mode='before_mask')
def distribution(q,tails):
    u=np.asarray(tails,float)
    require(u.shape==(3,) and 0<=q<=1 and np.all(np.diff([1,*u,0])<=0))
    return np.r_[1-q,-q*np.diff([1,*u,0])]
def ordinal_loss(tails,g):
    distribution(1,tails);require(g in range(4))
    return np.mean((np.asarray(tails)-(g>=np.arange(1,4)))**2)
def score_data(s,y):
    a=np.asarray(s,float);b=np.asarray(y)
    require(a.shape==b.shape and a.ndim==1 and np.isfinite(a).all() and set(b)=={0,1},'two classes required')
    return a,b.astype(int)
def temperature(margin,y,penalty=0.):
    """Validation-only binary logit differences. Regularization shrinks log(T) to zero."""
    s,b=score_data(margin,y);require(penalty>=0 and len(np.unique(s))>2,'continuous margins required')
    def loss(t):
        x=s*np.exp(-t)
        return np.mean(np.logaddexp(0,x)-b*x)+penalty*t*t
    r=minimize_scalar(loss,bounds=(-4,4),method='bounded')
    require(r.success and abs(r.x)<3.999,'boundary solution')
    return np.exp(r.x)
def calibration(q,y,bins=10):
    q,y=score_data(q,y);require(np.all((q>=0)&(q<=1)) and bins>0)
    buckets=np.minimum((q*bins).astype(int),bins-1)
    table=[]
    for i in range(bins):
        z=buckets==i
        if z.any():table.append((i,int(z.sum()),float(q[z].mean()),float(y[z].mean())))
    gaps=[abs(a-b) for _,n,a,b in table]
    with np.errstate(divide='ignore'):
        nll=-np.mean(np.log(np.where(y==1,q,1-q)))
    return dict(auc=roc_auc_score(y,q),average_precision=average_precision_score(y,q),brier=np.mean((q-y)**2),nll=nll,
                ece=np.average(gaps,weights=[v[1] for v in table]),mce=max(gaps),reliability=table)
def threshold(q,y,min_sens,min_spec,objective='BA',beta=1,costs=None):
    """Epsilon constraints on validation only. Ties resolved by specificity then threshold."""
    q,y=score_data(q,y)
    require(len(np.unique(q))>2 and np.all((q>=0)&(q<=1)) and 0<=min_sens<=1 and 0<=min_spec<=1 and beta>0)
    require(objective in ['BA','J','F','cost'])
    if objective=='cost':require(costs is not None and len(costs)==2 and min(costs)>0)
    feasible=[]
    for t in np.unique(np.r_[0,q,1]):
        d=q>=t;se=d[y==1].mean();sp=1-d[y==0].mean()
        if se+1e-12<min_sens or sp+1e-12<min_spec:continue
        tp=d[y==1].sum();fp=d[y==0].sum();fn=y.sum()-tp
        if objective=='cost':v=-costs[0]*fp-costs[1]*fn
        else:v={'BA':(se+sp)/2,'J':se+sp-1,'F':(1+beta**2)*tp/((1+beta**2)*tp+fp+beta**2*fn)}[objective]
        feasible.append((v,sp,t))
    return max(feasible)[2] if feasible else None
def grouped(groups,y=None,k=None):
    g=np.asarray(groups)
    if k is None:s=LeaveOneGroupOut()
    elif y is None:s=GroupKFold(k)
    else:s=StratifiedGroupKFold(k,shuffle=True,random_state=1701)
    for a,b in s.split(np.zeros(len(g)),y,g):
        require(not set(g[a])&set(g[b]))
        yield a,b
def nested(margins,truth,groups,min_sens,min_spec,penalty):
    """Future fixed-checkpoint scores only. Inner calibration, outer held-out decisions."""
    g=np.asarray(groups);s,y=score_data(margins,truth)
    require(g.shape==s.shape and len(set(g))>=4)
    out=np.full(len(y),np.nan)
    for a,b in grouped(g):
        pred=np.full(len(a),np.nan)
        for train,valid in grouped(g[a],k=3):
            t=temperature(s[a[train]],y[a[train]],penalty)
            pred[valid]=expit(s[a[valid]]/t)
        cutoff=threshold(pred,y[a],min_sens,min_spec)
        if cutoff is None:continue
        t=temperature(s[a],y[a],penalty)
        out[b]=expit(s[b]/t)>=cutoff
    return out
def frontier(values):
    """Objectives are all losses. Keep ties. Reject missing values."""
    x=np.asarray(values,float);require(x.ndim==2 and np.isfinite(x).all())
    return np.array([not np.any((x<=z).all(1)&(x<z).any(1)) for z in x])
