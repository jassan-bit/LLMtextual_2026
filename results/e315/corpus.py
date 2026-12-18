"""Existing D1 English forms only. Persist aggregate diagnostics, never source rows."""
from pathlib import Path
import sys,re,hashlib
import pandas as pd,numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from src.e2.panel import parse
from src.baselines.evaluation import alternatives
from src.e2.controls import LEX
from src.baselines.evaluation import RULES
def panels():
    m=pd.read_csv(ROOT/'results/e21/membership.csv')
    return [set(m.doc[m.panel==k]) for k in ['CLEAN','DOMAIN','FULL']]
def read_docs(folder):
    members=pd.read_csv(ROOT/'results/e21/membership.csv').query("panel=='FULL'").set_index('doc')
    docs={}
    for i in range(1,51):
        d=f'D1-{i:03}'
        day,t=parse(Path(folder)/(d+'.pdf'),i)
        if len(t)-1!=members.loc[d,'segments'] or day!=members.loc[d,'day']:raise ValueError('panel mismatch')
        docs[d]=t
    return docs
def calls(docs):
    texts=[' '.join(v.values()) for v in docs.values()]
    result=[]
    for k in 'MCLRU':
        a=alternatives(texts,k)
        result.extend((u,k,int(b),int(c)) for u,b,c in zip(docs,a['dictionary_presence'],a['rule_presence']))
    return pd.DataFrame(result,columns=['doc','dim','D','R'])
def compute(folder):
    docs=read_docs(folder)
    a=calls(docs)
    expected=pd.read_csv(ROOT/'results/e2_postrun/gate_bounds.csv')
    for r in expected.itertuples():
        if a.loc[a.dim==r.dim,'D' if r.control.startswith('dict') else 'R'].sum()!=r.calls:raise ValueError('control mismatch')
    groups=[]
    for k,ids in zip(['CLEAN','DOMAIN','FULL'],panels()):
        t=a[a.doc.isin(ids)]
        for dim,b in t.groupby('dim'):
            groups.append([k,dim,len(b),b.D.sum(),b.R.sum(),(b.D*b.R).sum()])
    pd.DataFrame(groups,columns=['panel','dim','n','D','R','both']).to_csv(HERE/'tables/control_calls.csv',index=False)
    patterns=['bitcoin','exchange','fraud','regulation','liquidity','volatility','investigation','bankruptcy','security','transaction','loss','uncertainty']
    rows=[]
    for word in patterns:
        rx=re.compile(r'\b'+word+r'\b',re.I)
        hits={d for d,v in docs.items() if rx.search(' '.join(v.values()))}
        rows.append([word,len(hits),sum(bool(rx.search(s)) for v in docs.values() for s in v.values())])
    pd.DataFrame(rows,columns=['literal','documents','spans_incl_title']).to_csv(HERE/'tables/keywords.csv',index=False)
    print('Verified date, segment count and control counts',len(docs),sum(len(t)-1 for t in docs.values()))
if __name__=='__main__':compute(sys.argv[1])
