"""No project data loaded. Inputs must be independently adjudicated before analysis."""
import numpy as np,pandas as pd
from scipy.stats import binomtest,fisher_exact
from src.v4b_stats import metrics,matrix
from . import OUT
DIMS=list('MCLRU')
def ratio(a,b):return float(a/b) if b else None
def describe(y,p):
    y=list(map(int,y));p=[None if pd.isna(j) else int(j) for j in p]
    m=matrix(y,p);r=metrics(m)
    a=m[:,:5];tp=a.diagonal();t=a.sum(1);q=a.sum(0);n=a.sum()
    denom=float(n*n-t@t)*float(n*n-q@q)
    r.update(matrix=m.tolist(),accuracy=ratio(tp.sum(),n),mcc=ratio(n*tp.sum()-t@q,denom**.5),
        class_recall=[ratio(i,j) for i,j in zip(tp,t)],class_precision=[ratio(i,j) for i,j in zip(tp,q)],
        fp_NE=int(q[0]-tp[0]),fn_NE=int(t[0]-tp[0]),balanced_multiclass=float((tp/t).mean()) if all(t) else None)
    return r
def fidelity(doc,episode,reference,verdict):
    ids=episode['sentence_ids'];quotes=episode['quotes']
    literal=bool(ids) and len(ids)==len(quotes) and all(k in doc and doc[k]==s for k,s in zip(ids,quotes))
    if verdict not in (None,'supported','contradicted','insufficient'):raise ValueError('verdict')
    return dict(literal=literal,segment_exact=set(ids)==set(reference) if reference is not None else None,
        verdict=verdict,unsupported=None if verdict is None else verdict!='supported' or not literal)
def summaries(frame):
    cols=['model','arm','reading']
    for keys in [[],['dim'],['source'],['source','dim'],['period']]:
        for identity,v in frame.groupby(cols+keys,dropna=False):
            result=describe(v.truth,v.pred)
            for name in ['literal','segment_exact','unsupported','review']:
                if name in v:result[name]=v[name].mean()
            if 'verdict' in v:result['verdict_counts']=v.verdict.value_counts().to_dict()
            yield dict(zip(cols+keys,identity),**result)
def structural(rows):
    a=pd.DataFrame(rows)
    if a.duplicated(['doc','w']).any():raise ValueError('one model and arm at a time')
    return dict(windows=len(a),syntax=a.syntax.mean(),schema=a.schema.mean(),valid=a.complete.mean(),
                truncation=(a.stop=='limit').mean(),errors=(a.stop=='exception').mean(),
                documents=a.doc.nunique(),complete_documents=int(a.groupby('doc').complete.all().sum()))
def counts(frame):
    # Chronological family order supplied by the caller. One row per document and dimension.
    if frame.duplicated(['doc','dim']).any() or not frame.groupby('doc').dim.apply(lambda s:set(s)==set(DIMS)).all():raise ValueError('panel')
    if frame.family.isna().any() or (frame.groupby('doc').family.nunique()!=1).any():raise ValueError('family')
    if not frame.truth.isin(range(-1,4)).all() or not frame.pred.dropna().isin(range(-1,4)).all():raise ValueError('scale')
    a=frame.copy();a['cell']=a.dim.map(dict(zip(DIMS,range(5))))+5*(a.truth>=0)
    if a.loc[(a.pred==a.truth)&(a.truth>=0)&a.valid,'supported'].isna().any():raise ValueError('await adjudication')
    a['hit']=((a.pred==a.truth)&a.valid&((a.truth==-1)|a.supported.eq(True))).astype(int)
    groups=pd.unique(a.family)
    def table(column):
        return a.pivot_table(index='family',columns='cell',values=column,aggfunc='sum').reindex(index=groups,columns=range(10)).fillna(0).to_numpy()
    a['one']=1
    return np.stack([table('hit'),table('one')],axis=1)
def score(c):
    a=np.asarray(c,float)
    return np.divide(a[...,0,:],a[...,1,:],out=np.full_like(a[...,0,:],np.nan),where=a[...,1,:]>0).mean(-1)
def compare(a,b,paired,block=1,B=10000,seed=1701):
    rng=np.random.default_rng(seed)
    if paired and (a.shape!=b.shape or not np.array_equal(a[:,1],b[:,1])):raise ValueError('align families')
    def weights(n):
        if not 1<=block<=n:raise ValueError('block')
        ix=(rng.integers(n,size=(B,(n+block-1)//block,1))+np.arange(block))%n
        return np.array([np.bincount(x,minlength=n) for x in ix.reshape(B,-1)[:,:n]])
    wa=weights(len(a));wb=wa if paired else weights(len(b))
    def boot(w,x):return score((w@x.reshape(len(x),-1)).reshape(B,2,x.shape[-1]))
    draws=boot(wa,a)-boot(wb,b)
    delta=score(a.sum(0))-score(b.sum(0))
    bad=int(np.isnan(draws).sum());p=None
    if paired and np.isfinite(delta):
        diff=((a[:,0]-b[:,0])/a[:,1].sum(0)).mean(1)
        signs=rng.choice([-1,1],(B,(len(diff)+block-1)//block)).repeat(block,1)[:,:len(diff)]
        p=(1+(abs(signs@diff)>=abs(delta)-1e-12).sum())/(B+1)
    return dict(delta=delta,invalid=bad,ci=None if bad else np.quantile(draws,[.025,.975]).tolist(),swap_p=p)
def holm(values):
    p=np.array([1 if v is None or not np.isfinite(v) else v for v in values]);ix=p.argsort()
    out=np.empty(len(p));out[ix]=np.minimum(1,np.maximum.accumulate(p[ix]*np.arange(len(p),0,-1)))
    return [None if v is None or not np.isfinite(v) else float(q) for v,q in zip(values,out)]
def mcnemar(a,b):
    a=np.asarray(a,bool);b=np.asarray(b,bool)
    if a.shape!=b.shape or a.ndim!=1:raise ValueError('one paired binary response per family')
    x=(a&~b).sum();y=(b&~a).sum()
    return binomtest(x,x+y).pvalue if x+y else 1.
def independent_proportions(a,n,b,m):
    return a/n-b/m,fisher_exact([[a,n-a],[b,m-b]]).pvalue
def gap(dev,test):return dev-test,ratio(dev-test,dev)
def standardize(by_source,weights):
    if any(v<0 for v in weights.values()) or not np.isclose(sum(weights.values()),1):raise ValueError('weights')
    if any(k not in by_source or not np.isfinite(by_source[k]) for k,v in weights.items() if v):return None
    return sum(by_source[k]*v for k,v in weights.items() if v)
def detection_counts(frame):
    a=frame.copy()
    a['pred']=np.where(a.pred.isna(),np.nan,np.where(a.pred==-1,-1,1))
    a['truth']=np.where(a.truth==-1,-1,1)
    a['supported']=True
    return counts(a)
def contrasts(hierarchical,numeric,block=1,B=10000):
    """Pass one reading and one model, sorted by family date, with final adjudications."""
    def align(a):
        if a.duplicated(['doc','dim']).any():raise ValueError('duplicate')
        return a.set_index(['doc','dim'])
    a=align(hierarchical);b=align(numeric)
    if not a[['truth','family']].equals(b[['truth','family']]):raise ValueError('panel mismatch')
    h=counts(hierarchical);n=counts(numeric)
    constant=h.copy();constant[:,0,:5]=constant[:,1,:5];constant[:,0,5:]=0
    return [compare(h,constant,True,block,B),compare(detection_counts(hierarchical),detection_counts(numeric),True,block,B),compare(h[:,:,5:],n[:,:,5:],True,block,B)]
