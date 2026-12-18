"""Read-only E2 diagnostic. Run at the repository root with PYTHONPATH=.
No weights, annotations, prediction archives, credentials or network access.
"""
from pathlib import Path
import json,sys
import pandas as pd
from src.e2.session import verify_release,read_bundle,validate_windows,v4,plan
from src.e2.budget import counter,fragment,split,OPTIONS
from src.e2.panel import parse,comparisons
from src.v4b import tokenizer_check
from tokenizers import Tokenizer

def check(folder):
    if not __debug__:raise RuntimeError('assertions disabled')
    verify_release()
    assert v4.fingerprint()=='868731f6b6197bf66a32ac83387c9a6286f634f3500af6ce68499f33f4eafaf6'
    cfg=json.loads(Path('protocol/baselines/policy.json').read_text())
    assert cfg['design']=='B' and cfg['arms']==OPTIONS['B'] and cfg['retries']==0
    docs,tasks=read_bundle((folder/'bundle.json').read_bytes())
    validate_windows(docs,tasks)
    members=pd.read_csv('results/e21/membership.csv')
    full=members.query("panel=='FULL'").set_index('doc')
    assert set(full.index)==set(docs)
    for i,(uid,source) in enumerate(docs.items(),1):
        day,text=parse(folder/(uid+'.pdf'),i)
        assert day==full.at[uid,'day'] and text==source
    old=json.loads((folder/'validation_17.json').read_text())
    pairs=comparisons(list(old.values()),list(docs.values()))
    rel=pd.read_csv('results/e21/relations.csv')
    assert len(pairs)==2075 and not pairs.exact.any()
    assert {(r.doc,r.other) for r in rel.query('original').itertuples()}=={(f'D1-{r.doc:03}',f'OP-{r.other+309}' if r.panel=='E1' else f'D1-{r.other:03}') for r in pairs.query('flag').itertuples()}
    t=Tokenizer.from_file(str(folder/'B1/tokenizer.json'))
    count=counter(folder/'B1')
    for arm in cfg['arms']:tokenizer_check(t,arm)
    assert tasks==[dict(doc=uid,w=j,a=a,b=b) for uid,d in docs.items() for j,(a,b) in enumerate(split(d,count),1)]
    lengths=pd.read_csv(folder/'windows.csv').set_index(['doc','w','model','arm'])
    sums={}
    for arm in cfg['arms']:
        sizes=[]
        for row in tasks:
            n=count(fragment(docs[row['doc']],row['a'],row['b']),arm)
            assert n==lengths.loc[(row['doc'],row['w'],'B1',arm),'tokens'] and n<=3200
            sizes.append(n)
        sums[arm]=[sum(sizes),max(sizes)]
    out={'documents':len(docs),'segments':sum(len(x)-1 for x in docs.values()),'windows':len(tasks),'alerts':int(pairs.flag.sum()),'duplicates':int(pairs.exact.sum()),'requests':len(tasks)*6,'B1_total_peak':sums}
    assert out['requests']==cfg['requests']
    for p in pd.read_csv('results/e21/panels.csv').itertuples():
        g=members[members.panel==p.panel]
        assert g.doc.is_unique and set(g.doc)<=set(docs)
        assert (len(g),g.cluster.nunique(),g.segments.sum(),sum(t['doc'] in set(g.doc) for t in tasks))==(p.n,p.groups,p.segments,p.windows)
    return out

def native_tokenizer_checks(raw,tokenizers):
    """For the target environment after access checks. No downloads here."""
    docs,tasks=read_bundle(raw)
    validate_windows(docs,tasks)
    if set(tokenizers)!={'B1','B2','B3'}:raise ValueError('three pinned tokenizers required')
    result={}
    for mid,tok in tokenizers.items():
        items=list(plan(tok,mid,OPTIONS['B'],docs,tasks))
        if len(items)!=118:raise ValueError('incomplete tokenization')
        result[mid]=[sum(len(t['ids']) for t in items),max(len(t['ids']) for t in items)]
    return result

if __name__=='__main__':
    print(json.dumps(check(Path(sys.argv[1])),indent=2))

