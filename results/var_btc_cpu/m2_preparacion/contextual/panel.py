"""Auditoría sin pesos. Ejecutar desde raíz con tres argumentos del cruce de Media Cloud."""
import sys, hashlib, json, contextlib, io
from pathlib import Path
import numpy as np
import pandas as pd
base=Path('results')
sys.path[:0]=[str(Path.cwd()),str(base/'e319/src'),str(base/'var_btc_cpu/gdelt')]
from panel19 import Tok, prompt, p, EMPTY_IDS,serialize_ids, check_bound
from tokenizer_audit import audit
config=json.loads((base/'e319/config/frozen.json').read_text())
for path,want in config['sha256'].items():
    assert hashlib.sha256((base/path).read_bytes()).hexdigest()==want,path
assert config['revision']==audit()['revision']
print('sha256',len(config['sha256']))
with contextlib.redirect_stdout(io.StringIO()):
    from cruce_mediacloud import mc
import re,os
m=mc[mc.target.between('2024-04-23','2024-12-31')].copy()
assert len(m)==2077 and m.id.is_unique
m['price']=m.title.str.contains(r'\bprice\b',case=False)
m['hash']=m.id.map(lambda s:hashlib.sha256(('M2-1701-'+s).encode()).hexdigest())
extra=m[m.title.str.contains(r'\b(?:stable|stability|steady|unchanged|flat|sideways|stabilizes|stabilizing)\b',case=False)].sort_values('hash').head(4)
m=m[m.media_name.isin(['newsbtc.com','yahoo.com'])].sort_values('hash')
m=m.groupby(['media_name','price']).head(3)
assert len(m)==12 and m.day.nunique()==12
m=pd.concat([m,extra])
assert len(m)==m.id.nunique()==16
raw=m[['id','title','publish_date','media_name','price']].to_json(orient='records',force_ascii=False).encode()
print(hashlib.sha256(raw).hexdigest())
with open(os.open('panel16.json',os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),'wb') as f:f.write(raw)
