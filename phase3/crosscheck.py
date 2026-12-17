"""Cross-check against original D1 algorithm and frozen hashes."""
from .verify import *
from src.financial_corpus.d1_metrics import compare
import zipfile
def crosscheck():
 a,b,_,_=load()
 ids=sorted(a)
 with zipfile.ZipFile('phase3/estimates.zip') as z:
  frame=pd.read_csv(z.open('intervals.csv'))
  for scheme,groups in [('document',None),('family',np.maximum(7,np.arange(1,51)))]:
   ref=compare(*[[[r[u]['answer'][d][0] for d in DIMS] for u in ids] for r in [a,b]],ids,groups)
   assert len(ref['disagreements'])==25
   for dim in ['All',*DIMS]:
    for short,level in zip('NEO',['nominal','gate','ordinal']):
     for metric,s in ref['pooled' if dim=='All' else dim][level]['stats'].items():
      r=frame[(frame.scheme==scheme)&(frame.dim==dim)&(frame.level==short)&(frame.metric==metric)].iloc[0]
      assert r.invalid==s['undefined']
      assert np.allclose([r.value,r.low,r.high],[s['value'] if s['value'] is not None else np.nan,*(s['ci95'] or [np.nan,np.nan])],equal_nan=True)
 print('D1 reference implementation matched all shared family and document results.')
if __name__=='__main__':crosscheck()
