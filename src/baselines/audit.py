"""Reconstruct development metrics only from released E1 aggregate tables."""
from pathlib import Path
import json,zipfile,hashlib
import numpy as np,pandas as pd
from src.baselines.evaluation import diagnostic
from src.e2.session import verify_release,read_bundle,validate_windows
from src.v4b_session import fingerprint,CFG
from src.e2.panel import comparisons
OUT=Path('results/baselines')
def run(folder):
    verify_release()
    assert fingerprint()=='868731f6b6197bf66a32ac83387c9a6286f634f3500af6ce68499f33f4eafaf6'
    docs,tasks=read_bundle((folder/'bundle.json').read_bytes());validate_windows(docs,tasks)
    assert set(docs)=={f'D1-{i:03}' for i in range(1,51)}
    assert all(len(docs[x])>1 for x in ('D1-011','D1-034'))
    pairs=comparisons(list(json.load(open(folder/'validation_17.json')).values()),list(docs.values()))
    assert len(pairs)==2075 and not pairs.exact.any()
    rel=pd.read_csv('results/e21/relations.csv')
    ids={(r.doc,r.other) for r in rel.query('original').itertuples()}
    assert ids=={(f'D1-{r.doc:03}',f'OP-{r.other+309}' if r.panel=='E1' else f'D1-{r.other:03}') for r in pairs.query('flag').itertuples()}
    root=Path('results/d1')
    for line in (root/'SHA256SUMS').read_text().splitlines():
        expected,f=line.split();assert hashlib.sha256((root/f).read_bytes()).hexdigest()==expected
    with zipfile.ZipFile(root/'forms.zip') as z:
        assert z.namelist()==[f'D1-B-{i:03}.enc' for i in range(1,51)] and z.testzip() is None
    base=Path('results/diagnostics/v4b/closed')
    perf=pd.read_csv(base/'performance.csv')
    assert len(perf)==18 and (perf.attempts==29).all() and perf.attempts.sum()==522
    raw=pd.read_csv(base/'matrices.csv');scores=pd.read_csv(base/'scores.csv')
    ci=pd.read_csv(base/'intervals.csv').query("metric=='penalized_accuracy'")
    reg=pd.read_csv('protocol/tokenizers.csv').iloc[:3]
    tok=pd.read_csv(base.parent/'tokenizers.csv')
    for m,r in zip(reg.itertuples(),tok.itertuples()):
        assert m.revision==r.revision==CFG['assets'][m.id]['revision']
        assert m.modelo==CFG['assets'][m.id]['model_id']
    out=[]
    for row in scores[scores.version.str.startswith('V4-')].itertuples():
        model,arm,reading,dim=row.model,row.version,row.reading,row.dimension
        mat=raw.query('model==@model and version==@arm and reading==@reading and dimension==@dim').sort_values('reference')
        cells=mat.iloc[:,5:].to_numpy();assert cells.shape==(5,6) and cells[:,5].sum()==0
        a,b=np.indices((5,5));freq=cells[:,:5].ravel()
        # Aggregate counts cannot recover document identities or paired tests
        v=diagnostic(np.repeat(a.ravel()-1,freq),np.repeat(b.ravel()-1,freq))
        for k in ['penalized_accuracy','micro_f1','macro_supported','precision_minus1','recall_minus1','mae','rmse','balanced_accuracy']:
            z=getattr(row,k);assert pd.isna(z) if v[k] is None else np.isclose(z,v[k])
        out.append(dict(model=model,version=arm,reading=reading,dimension=dim,always_NE=cells[0].sum()/cells.sum(),
                        numeric_denominator=cells[1:].sum(),**{k:t for k,t in v.items() if not isinstance(t,list)}))
    d=pd.DataFrame(out)
    d.to_csv(OUT/'development.csv',index=False,float_format='%.8g')
    d.query("dimension=='all'").merge(ci[['model','reading','version','lower95','upper95']]).merge(perf[['model','version','attempts','valid_documents','seconds','peak_GiB','reference_units']]).to_csv(OUT/'summary.csv',index=False,float_format='%.8g')
    membership=pd.read_csv('results/e21/membership.csv')
    assert len(membership.query("panel=='CLEAN'"))==41
    membership.groupby(['panel','source']).agg(n=('doc','size'),start=('day','min'),end=('day','max')).to_csv(OUT/'sources.csv')
    print('E1 aggregates, E2 boundaries, D1 container hashes, 84 alert identities verified')
if __name__=='__main__':
    import sys
    run(Path(sys.argv[1]))
