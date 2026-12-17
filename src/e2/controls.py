"""Development only. Diagnostic class predictions have no certified citation."""
import numpy as np,re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
LEX=[r'price|volatility',r'default|counterparty',r'liquidity|withdrawals',r'court|regulat',r'uncertain|may lose']
def controls(text,dim,training=(),labels=(),seed=1701):
    n=len(text);out={str(i):np.full(n,i) for i in range(-1,4)}
    out['lexical']=np.array([1 if re.search(LEX['MCLRU'.index(dim)],t,re.I) and re.search(r'bitcoin|\bBTC\b',t,re.I) else -1 for t in text])
    out.update(majority=None,random=None,logit=None,ordinal=None)
    if not len(labels):return out
    y=np.array(labels)
    if len(y)!=len(training) or not np.isin(y,range(-1,4)).all():raise ValueError('training')
    out['majority']=np.full(n,np.bincount(y+1).argmax()-1)
    out['random']=np.random.default_rng(seed).choice(y,n)
    if len(set(y))<2:return out
    v=TfidfVectorizer(ngram_range=(1,2));x=v.fit_transform(training);z=v.transform(text)
    out['logit']=LogisticRegression(max_iter=500).fit(x,y).predict(z)
    if set(y)==set(range(-1,4)):
        gate=LogisticRegression().fit(x,y>=0).predict(z)
        keep=y>=0
        q=np.stack([LogisticRegression().fit(x[keep],y[keep]>j).predict_proba(z)[:,1] for j in range(3)],1)
        out['ordinal']=np.where(gate,(np.minimum.accumulate(q,1)>=.5).sum(1),-1)
    return out
