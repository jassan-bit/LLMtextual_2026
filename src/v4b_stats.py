"""Public aggregate replay and paired analyses on private document arrays."""
import numpy as np
import pandas as pd
from .v4b import ROOT,CODES,grade
from .v31_contrasts import family_weights,paired_ratio

OUT=ROOT/'results/diagnostics/v4b'
OLD=OUT.parent/'v31'

def div(a,b):
    return float(a/b) if b else None

def kappa(c,weighted=False):
    if not c.sum() or (weighted and np.count_nonzero(c.sum(1))<2): return None
    i,j=np.indices(c.shape)
    w=abs(i-j) if weighted else (i!=j)
    expected=(w*np.outer(c.sum(1),c.sum(0))).sum()/c.sum()
    return float(1-(w*c).sum()/expected) if expected else None

def metrics(matrix):
    # Rows = true codes. Last column = failed decisions.
    m=np.asarray(matrix)
    if m.shape!=(5,6) or m.dtype.kind not in 'iu' or m.min()<0 or not m.sum(): raise ValueError('counts')
    c=m[:,:5]
    n=m.sum()
    a=c[0,0]
    b=c[1:,0].sum()
    f=c[0,1:].sum()
    z=c[1:,1:].sum()
    r=div(a,a+f)
    s=div(z,z+b)
    den=c.sum(0)+c.sum(1)
    support=c.sum(1)>0
    f1=2*c.diagonal()/np.maximum(1,den)
    g=c[1:,1:]
    i,j=np.indices(g.shape)
    mse=div((g*(j-i)**2).sum(),z)
    return dict(n=int(n),invalid=int(m[:,5].sum()),penalized_accuracy=div(c.trace(),n),
        micro_f1=div(c.trace(),c.sum()),macro_supported=float(f1[support].mean()) if support.any() else None,
        macro_all=float(f1.mean()) if support.all() else None,kappa=kappa(c),
        precision_minus1=div(a,a+b),recall_minus1=r,f1_minus1=div(2*a,2*a+b+f),
        sensitivity=r,specificity=s,balanced_accuracy=(r+s)/2 if r!=None and s!=None else None,
        abstention=div(a+b,n),coverage=div(f+z,n),pairs=int(z),pair_fraction=div(z,n),
        mae=div((g*abs(j-i)).sum(),z),rmse=mse**.5 if z else None,weighted_kappa=kappa(g,True),
        over=div(g[j>i].sum(),z),under=div(g[j<i].sum(),z))

def matrix(y,p):
    m=np.zeros((5,6),int)
    for a,b in zip(y,p,strict=True): m[grade(a)+1,5 if b is None else grade(b)+1]+=1
    return m

def historical():
    data=pd.read_csv(OLD/'confusion.csv',dtype={'reference':str})
    rows=[]
    for (model,version,reading,d),sub in data.groupby(['model','version','reading','dimension']):
        m=sub.set_index('reference').loc[['NE','0','1','2','3'],'pred_NE':'invalid'].to_numpy()
        def emit(name,v,mat):
            rows.append(dict(model=name,version=v,reading=reading,dimension=d,**metrics(mat)))
        emit(model,version,m)
        if model=='B1' and version=='V3.1':
            base=np.zeros_like(m)
            base[:,0]=m.sum(1)
            emit('Always -1','Control',base)
    return pd.DataFrame(rows)

def paired(y,before,after,h,block=1,margin=.25):
    """17 chronologically aligned documents x five dimensions. None = failure."""
    if h not in (1,2,3,4): raise ValueError('hypothesis')
    for k,arr in enumerate([y,before,after]):
        if np.shape(arr)!=(17,5): raise ValueError('panel')
        for row in arr:
            for v in row:
                if v is not None or k==0: grade(v)
    y,a,b=[np.array(x,float) for x in (y,before,after)]
    def counts(p):
        if h==1: return (p==-1)&(y==-1),y==-1
        if h==2: return (p==y)&(y==0),y==0
        if h==3: return (p>=0)&(y==-1),y==-1
        ok=(y>=0)&(a>=0)&(b>=0)
        return np.where(ok,abs(p-y),0),ok
    t=np.column_stack([x.sum(1) for p in (a,b) for x in counts(p)])
    out=paired_ratio(t,family_weights(block))
    out['before']=out.pop('v2')
    out['after']=out.pop('v31')
    out['support']=int(t[:,1].sum())
    # One-sided cluster sign randomization under symmetry at the null boundary.
    if out['support']:
        contrast=(t[:,2]-t[:,0])*(1 if h<=2 else -1)
        if h==4: contrast=contrast+margin*t[:,1]
        active=contrast[contrast!=0]
        values=np.array([0.])
        for x in active: values=np.r_[values+x,values-x]
        out['p']=float(np.mean(values>=contrast.sum()-1e-10))
    else: out['p']=None
    return out

def holm(rows):
    # Retain non-estimable slots in the planned family.
    high=0
    for i,r in enumerate(sorted(rows,key=lambda r:1 if r['p'] is None else r['p'])):
        if r['p'] is None: r['holm']=None
        else:
            high=max(high,min(1,(len(rows)-i)*r['p']))
            r['holm']=high
    return rows

def contrasts(panel):
    rows=[]
    for model in ['B1','B2','B3']:
        for reader in 'AB':
            x=panel[model,reader]
            for h,old,new in [(1,'V3.1','V4-B1'),(2,'V4-B1','V4-B2'),(3,'V3.1','V4-B2'),(4,'V3.1','V4-B2')]:
                for block in (1,2,4,8):
                    rows.append(dict(model=model,reading=reader,h=h,block=block,
                        **paired(x['reference'],x[old],x[new],h,block)))
    holm([r for r in rows if r['block']==1])
    return rows

if __name__=='__main__':
    historical().to_csv(OUT/'historical.csv',index=False,float_format='%.8g')

def evaluate(records,truth):
    """Private records from the bound journal. Returns aggregate tables only."""
    from .structured_audit import schedule
    from .v4b import ARMS
    from collections import defaultdict
    from itertools import product
    refs,windows=schedule()
    ids=refs.sort_values('date').index.tolist()
    grouped=defaultdict(list)
    for (m,arm,(doc,w,span)),(k,r) in zip(product(('B1','B2','B3'),ARMS,windows),records,strict=True):
        if (k['model'],k['arm'],k['doc'],k['window'],k['span'])!=(m,arm,doc,w,span):
            raise ValueError('Unexpected identity')
        grouped[m,arm,doc].append(r)
    scores,perf,matrices=[],[],[]
    for model,arm in product(('B1','B2','B3'),ARMS):
        pred=[]
        rows=[]
        for doc in ids:
            batch=grouped[model,arm,doc]
            rows.extend(batch)
            if not all(r['complete'] for r in batch):
                pred.append([None]*5)
                continue
            pred.append([max(grade(r['verified'][j]['grade']) for r in batch) for j in range(5)])
        n=sum(p[0] is not None for p in pred)
        perf.append(dict(model=model,version=arm,attempts=len(rows),documents=len(ids),
            readable_json=sum(r['syntax'] for r in rows),schema=sum(r['schema'] for r in rows),
            truncated=sum(r['stop']=='limit' for r in rows),valid_windows=sum(r['complete'] for r in rows),
            valid_documents=n,valid_dimensions=n*5,seconds=sum(r['seconds'] for r in rows),
            output_tokens=sum(r['output_tokens'] for r in rows)))
        for reader in 'AB':
            x=truth[model,reader]
            x[arm]=pred
            for d in ['all',*'MCLRU']:
                cols=range(5) if d=='all' else ['MCLRU'.index(d)]
                flat=lambda a:[p[j] for p in a for j in cols]
                m=matrix(flat(x['reference']),flat(pred))
                meta=dict(model=model,version=arm,reading=reader,dimension=d)
                scores.append(dict(**meta,**metrics(m)))
                for label,row in zip(CODES,m):
                    matrices.append(dict(**meta,reference=label,**dict(zip(['pred_NE','pred_0','pred_1','pred_2','pred_3','invalid'],row))))
    return tuple(pd.DataFrame(a) for a in (scores,perf,matrices,contrasts(truth)))

def baseline(folder,store,pin):
    """Authenticate V3.1 and join private readings by document, never packet position."""
    from . import v31_evaluation as v
    refs,docs,_,a,b,_=v.freeze(folder)
    panel={}
    ids=sorted(docs,key=lambda d:(refs.at[d,'date'],d))
    def numeric(g):return None if g==v.BAD else -1 if g=='NE' else grade(int(g))
    for model,items in v.read_closed(store,pin,refs).items():
        with v.ZipFile(v.ARCHIVE) as z:
            windows=v.read_windows(z,model,docs)
        rows=[]
        for (key,response),w in zip(items,windows,strict=True):
            if (key['doc'],key['window'],key['text_hash'])!=(w['id'],w['window'],w['text_hash']):
                raise ValueError('Broken provenance')
            record=v.validate_response(response,w['source'])
            rows.append(dict(response,id=key['doc'],window=key['window'],source=w['source'],
                             text_hash=key['text_hash'],raw=v.canonical(record) if record else ''))
        old=v.by_document(ids,rows)
        for role,read in [('A',a),('B',b)]:
            panel[model,role]={'reference':[[numeric(read[d,k]['grade']) for k in v.DIM] for d in ids],
                'V3.1':[[numeric(g) for g in old[d]] for d in ids]}
    return panel
