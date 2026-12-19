"""Reglas fijadas antes de inferir. Referencias temáticas débiles."""
import numpy as np
from scipy.spatial.distance import cdist,pdist

def controls(base,period,pad,topics,meta):
    for a,n in [(base,64),(period,64),(pad,64),(topics,96)]:
        assert a.shape==(n,1536) and np.isfinite(a).all() and np.max(abs(np.linalg.norm(a,axis=1)-1))<1e-5
    p=cdist(period,base,'cosine')
    hit=int((p.argmin(1)==np.arange(64)).sum())
    ratio=float(np.median(p.diagonal())/np.median(pdist(base,'cosine')))
    noise=float(cdist(pad,base,'cosine').diagonal().max())
    out=dict(recovered=hit,ratio=ratio,max_padding=noise)
    # Retirar intercepto, longitud en tokens, cantidad de dígitos y presencia de price por medio.
    xs=[];ys=[]
    for src in ['newsbtc.com','yahoo.com']:
        i=np.where(meta.media_name.to_numpy()==src)[0]
        assert len(i)==48
        a=topics[i].astype(float)
        b=meta.iloc[i]
        w=np.column_stack([np.ones(len(i)),b.tokens,b.title.str.count(r'\d'),b.price.astype(float)])
        a-=w@np.linalg.lstsq(w,a,rcond=None)[0]
        xs.append(a/np.linalg.norm(a,axis=1,keepdims=True))
        ys.append(b.group.map({'ETF':0,'mineria':1,'politica':2}).to_numpy())
        assert (np.bincount(ys[-1])==16).all()
    gram=xs[0]@xs[1].T
    def predict(gram,s,y):
        v=np.eye(3)[s]
        scale=np.sqrt(np.diag(v.T@gram@v))
        return ((y@v)/scale).argmax(axis=1)
    g=[x@x.T for x in xs]
    def counts(u,v):
        return [int((predict(g[0],u,gram.T)==v).sum()),int((predict(g[1],v,gram)==u).sum())]
    hits=counts(*ys)
    rng=np.random.default_rng(1701)
    null=[sum(counts(rng.permutation(ys[0]),rng.permutation(ys[1]))) for _ in range(999)]
    prob=(1+sum(r>=sum(hits) for r in null))/1000
    out.update(newsbtc_to_yahoo=hits[0],yahoo_to_newsbtc=hits[1],permutation=prob)
    out['passed']=bool(hit>=61 and ratio<0.10 and noise<0.001 and min(hits)>16 and prob<=0.05)
    return out
