"""Use only inside the authorized private replay. No I/O or model imports."""
import re
import pandas as pd
TERMS='bitcoin exchange fraud regulation liquidity volatility investigation bankruptcy security transaction loss uncertainty'.split()
def summarize(frame,docs):
    if len(frame)!=1500 or len(docs)!=50:raise ValueError('incomplete panel')
    keys=['model','arm','doc','dim']
    if frame.duplicated(keys).any() or not frame.valid.all() or set(frame.doc)!=set(docs):raise ValueError('identity')
    if not frame.groupby(['doc','dim']).truth.nunique().eq(1).all():raise ValueError('reference')
    if not frame[['truth','pred']].isin(range(-1,4)).all().all():raise ValueError('grade')
    neg=frame.loc[frame.truth==-1].copy()
    neg['fp']=neg.pred.ge(0)
    if len(neg)!=1014 or neg.fp.sum()!=941:raise ValueError('margins')
    out=[]
    for term in TERMS:
        pattern=re.compile(r'\b'+re.escape(term)+r'\b',re.I)
        mask={d:bool(pattern.search(' '.join(doc.values()))) for d,doc in docs.items()}
        g=neg.assign(present=neg.doc.map(mask)).groupby(['model','arm','dim','source','present']).fp.agg(['size','sum','mean']).reset_index()
        out.append(g.assign(term=term))
    return pd.concat(out,ignore_index=True)
