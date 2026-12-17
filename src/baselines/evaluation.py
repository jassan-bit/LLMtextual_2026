"""CPU preparation. No access to any evaluation label store or LLM."""
import re
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from scipy.stats import spearmanr
from src.e2 import stats
from src.e2.controls import controls
from src.financial_corpus.d1_metrics import compare
RULES=[
 r'\b(?:BTC|bitcoin)\b.{0,60}\b(?:price|value)\b.{0,40}\b(?:fell|rose|dropped)\b.{0,20}\d',
 r'\b(?:failed to (?:repay|return|deliver)|defaulted on)\b.{0,80}\b(?:funds|loan|bitcoin|BTC)\b',
 r'\b(?:payments?|withdrawals?)\b.{0,70}\b(?:blocked|failed|suspended)\b.{0,60}\b(?:reserves|liquidity|capacity)\b',
 r'\b(?:CFTC|SEC|FTC|court|DOJ)\b.{0,90}\b(?:charged|ordered|convicted|sentenced|filed)\b',
 r'\b(?:could|might|may)\b.{0,60}\b(?:lose funds|lose money|loss of funds)\b']
def alternatives(text,dim,training=(),labels=(),seed=1701):
    """Call only on unlabelled inputs with isolated development training. Rules are binary."""
    c=controls(text,dim,training,labels,seed)
    ans={'always_NE':c['-1'],'majority':c['majority'],'stratified':c['random'],
         'uniform':np.random.default_rng(seed).integers(-1,4,len(text)),'dictionary_presence':c['lexical']>=0,
         'rule_presence':np.array([bool(re.search(RULES['MCLRU'.index(dim)],s,re.I)) for s in text]),
         'tfidf_logit':c['logit'],'tfidf_svm':None}
    if len(set(labels))>=2:
        tf=TfidfVectorizer(ngram_range=(1,2))
        clf=LinearSVC(random_state=seed).fit(tf.fit_transform(training),labels)
        ans['tfidf_svm']=clf.predict(tf.transform(text))
    return ans
def diagnostic(y,p):
    out=stats.describe(y,p)
    a=np.array(y);b=np.asarray(p,float);keep=(a>=0)&(b>=0)
    x,z=a[keep],b[keep];defined=len(set(x))>1 and len(set(z))>1
    out.update(qwk=1-np.mean((x-z)**2)/(x.var()+z.var()+(x.mean()-z.mean())**2) if defined else None,
        spearman=float(spearmanr(x,z).statistic) if defined else None,
        extreme=int((abs(x-z)==3).sum()),numeric_exact=stats.ratio((x==z).sum(),(a>=0).sum()))
    return out
def paired_readings(a,b,ids,families):
    if len(ids)!=50 or len(set(families))==0 or any(pd.isna(f) for f in families):raise ValueError('incomplete')
    out=compare(a,b,ids,families)
    for name,t in [('A',a),('B',b)]:
        t=np.asarray(t);counts=np.stack([(t==i).sum(0) for i in range(-1,4)],1)
        p=counts/len(t)
        out[name]=dict(counts=counts.tolist(),coverage=(1-p[:,0]).tolist(),max_share=p.max(1).tolist(),
                       entropy_bits=(-np.sum(p*np.log2(np.where(p,p,1)),1)).tolist())
    for d in [*'MCLRU','pooled']:
        c=np.asarray(out[d]['ordinal']['matrix'])
        mse=stats.ratio((c*np.subtract.outer(np.arange(4),np.arange(4))**2).sum(),c.sum())
        out[d]['ordinal']['rmse']=np.sqrt(mse) if mse is not None else None
    return out
def scored_frame(frame):
    """One arm and reference. No score for unreviewed evidence or NE reasons."""
    a=frame.copy()
    if a.valid.isna().any() or a.review.isna().any():raise ValueError('unverified status')
    a['valid']=a.valid & ~a.review
    numeric=a.valid & (a.pred>=0);negative=a.valid & (a.pred==-1)
    if a.loc[negative,'reason_valid'].isna().any() or a.loc[numeric,['literal','supported']].isna().any().any():
        raise ValueError('missing blind adjudication')
    a.loc[negative,'valid']=a.loc[negative,'reason_valid'].astype(bool)
    a.loc[numeric,'supported']=a.loc[numeric,'literal'].astype(bool)&a.loc[numeric,'supported'].astype(bool)
    return a
