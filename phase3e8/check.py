"""CPU-only checks. No generation backend."""
import numpy as np,pandas as pd,json,hashlib,re
from pathlib import Path
from src.e2.stats import score,counts,compare
from src.e2.budget import counter
from src.e2.session import gate
def reread(ids,seed=1701):
 ids=sorted(ids)
 if len(set(ids))!=len(ids) or len(ids)%5 or len(ids)>150:raise ValueError('frame')
 return np.random.default_rng(seed).choice(ids,len(ids)*2//5,replace=False).tolist()
def blank(code,date):
 return code+' - '+date+'\n\n'+'\n\n'.join(k+' = ___ | S___ | Justificación:' for k in 'MCLRU')
def validate(raw,code,date,segments,seen):
 if code in seen:raise ValueError('duplicate')
 header,*rows=[s for s in raw.splitlines() if s.strip()]
 if header!=code+' - '+date or len(rows)!=5:raise ValueError('identifier or fields')
 for k,row in zip('MCLRU',rows):
  m=re.fullmatch(k+r' = (NE|[0-3]) \| (S___|S\d{3}(?: *, *S\d{3})*) \| Justificación: (.+)',row)
  if not m or not m[3].strip():raise ValueError(k)
  ids=re.findall('S[0-9]{3}',m[2])
  if (not ids and m[1]!='NE') or any(j not in segments for j in ids):raise ValueError(k)
  if any(not any(q in segments[j] for j in ids) for q in re.findall(r'"([^"]+)"',m[3])):raise ValueError(k)
 return raw
def strict(frame):
 if frame.duplicated(['family','dim']).any() or not frame.groupby('family').dim.apply(lambda x:set(x)==set('MCLRU')).all():raise ValueError('incomplete')
 if frame.empty or not frame.truth.isin([-1,0,1,2,3]).all():raise ValueError('truth')
 if frame.loc[frame.valid & frame.pred.ge(0),'supported'].isna().any():return np.nan
 return score(counts(frame).sum(0))
def inspect():
 models=pd.read_csv('protocol/tokenizers.csv').iloc[:3]
 assert list(models.id)==['B1','B2','B3']
 for r in models.itertuples():
  assert re.fullmatch('[a-f0-9]{40}',r.revision)
  d=Path('../private')/r.id
  present=all((d/k).exists() for k in ['tokenizer.json','tokenizer_config.json'])
  if present:
   for k,h in [('tokenizer.json',r.sha256_json),('tokenizer_config.json',r.sha256_config)]:
    assert hashlib.sha256((d/k).read_bytes()).hexdigest()==h
  print(r.id,r.modelo,r.revision,r.contexto,'local tokenizer verified' if present else 'manifest only')
 for v in ['V4-B1','V4-B2']:
  for suffix in ['.schema.json','.txt']:
   f=Path('protocol/v4b')/(v+suffix)
   if suffix.endswith('json'):json.loads(f.read_text())
   print(f,hashlib.sha256(f.read_bytes()).hexdigest())
 try:gate('B')
 except PermissionError:print('Closed')
 else:raise RuntimeError('unsafe')
def test_contract():
 ids=list(range(100));assert len(set(reread(ids)))==40 and reread(ids)==reread(ids[::-1])
 assert len(reread(range(50)))==20
 raw=blank('TEST','date').replace('___ | S___','0 | S001').replace('Justificación:','Justificación: "unit"')
 assert validate(raw,'TEST','date',{'S001':'unit'},set())==raw
 for x in [raw.replace('S001','S777'),raw.replace('unit','wrong'),raw.replace('0 |','4 |')]:
  try:validate(x,'TEST','date',{'S001':'unit'},set())
  except ValueError:continue
  raise AssertionError
 a=pd.DataFrame([dict(doc=i,dim=d,family=i,truth=i%2-1,pred=i%2-1,supported=True,valid=True) for i in range(12) for d in 'MCLRU'])
 assert strict(a)==1 and np.isnan(strict(a[a.truth==-1]))
 a.loc[1,'valid']=False;a.loc[1,'pred']=np.nan
 assert strict(a)<1
 a['supported']=a.supported.astype(object);a.loc[5,'supported']=None
 assert np.isnan(strict(a))
 inspect()
if __name__=='__main__':inspect()
