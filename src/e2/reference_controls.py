"""CPU-only paired binary controls. Inputs stay in memory. No individual exports."""
from pathlib import Path
import numpy as np
import pandas as pd
from src.baselines.evaluation import alternatives
from src.financial_corpus.d1_metrics import compare,ratio
from src.e2.audit_sealed import check

def evaluate(human,docs):
    dims='MCLRU'
    reg=pd.read_csv('results/e21/membership.csv')
    full=reg[reg.panel=='FULL']
    check(len(full)==50 and full.doc.is_unique and set(full.doc)==set(human)==set(docs))
    for r in full.itertuples():
        check(set(human[r.doc])==set(dims) and len(docs[r.doc])==r.segments+1)
        for g,s,a,b in human[r.doc].values():
            for y,ids in [(g,s),a,b]:
                check(type(y)==int and y in range(-1,4) and set(ids)<=set(docs[r.doc]))
    def grades(ids,i):
        return np.array([[human[u][d][0] if i==0 else human[u][d][i][0] for d in dims] for u in ids])
    tab=pd.read_csv('results/e2_postrun/reference.csv',index_col=0)
    observed=grades(full.doc,0)
    check(np.array_equal(np.stack([(observed==i).sum(0) for i in range(-1,4)],1),tab.loc[list(dims)].values))
    ab=compare(grades(full.doc,2),grades(full.doc,3),list(full.doc),list(full.cluster),10000,1701)
    results=[]
    for view in ('CLEAN','FULL','DOMAIN','ROBUST'):
        q=reg[reg.panel==view].copy()
        q['first']=q.groupby('cluster').day.transform('min')
        q=q.sort_values(['first','cluster','doc'])
        q['family']=pd.factorize(q.cluster)[0]
        n=q.family.nunique()
        weights=np.ones(len(q)) if view!='ROBUST' else 1/q.groupby('family').doc.transform('size').values
        text=[' '.join(docs[u].values()) for u in q.doc]
        y=grades(q.doc,0)>=0
        pred=[alternatives(text,d) for d in dims]
        models={'always_NE':np.zeros_like(y),'always_numeric':np.ones_like(y)}
        for k in ('dictionary_presence','rule_presence'):
            models[k]=np.column_stack([p[k] for p in pred])
        draws=np.random.default_rng(1701).integers(n,size=(10000,n))
        w=np.zeros((10001,n));w[0]=1
        np.add.at(w[1:],(np.arange(10000)[:,None],draws),1)
        def save(name,metric,v):
            missing=int((~np.isfinite(v[1:])).sum())
            ci=[np.nan,np.nan] if missing or not np.isfinite(v[0]) else np.quantile(v[1:],[.025,.975])
            results.append([view,len(q),n,name,metric,v[0],*ci,missing])
        scores={}
        for name,p in models.items():
            cm=np.zeros((n,4))
            for i,g in enumerate(q.family):
                cm[g]+=weights[i]*np.bincount(2*y[i].astype(int)+p[i],minlength=4)
            tn,fp,fn,tp=(w@cm).T
            check(np.isclose((tn+fp+fn+tp)[0],5*weights.sum()))
            se=ratio(tp,tp+fn);sp=ratio(tn,tn+fp)
            scores[name]=dict(accuracy=ratio(tp+tn,tp+tn+fp+fn),sensitivity=se,specificity=sp,
                balanced_accuracy=(se+sp)/2,precision=ratio(tp,tp+fp),F1=ratio(2*tp,2*tp+fp+fn))
            for k,v in zip(['TN','FP','FN','TP'],[tn,fp,fn,tp]):
                results.append([view,len(q),n,name,k,v[0],None,None,None])
            for k,v in scores[name].items():save(name,k,v)
        for a,b in [('dictionary_presence','rule_presence'),('dictionary_presence','always_NE'),('rule_presence','always_NE')]:
            for k in ['accuracy','balanced_accuracy','sensitivity','specificity']:
                save(a+' minus '+b,k,scores[a][k]-scores[b][k])
    return pd.DataFrame(results,columns=['panel','documents','families','control','metric','estimate','low95','high95','undefined_draws']),ab['pooled']
