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
m=mc[mc.target.between('2024-04-23','2025-12-31')].copy()
assert len(m)==5922 and m.id.is_unique
cal=pd.read_csv(base/'var_btc_cpu/gdelt/mc_calendario_mc.csv',index_col=0).loc['2024-04-22':'2025-12-30']
assert np.array_equal(m.groupby(m.day.dt.strftime('%Y-%m-%d')).size().reindex(cal.index,fill_value=0),cal.mc_unicos_30)
tok=Tok()
raw=serialize_ids({k:['S001'] for k in p.KEYS})
class Offline:
    chat=tok.chat
    def verify(self,prefix,output=0):return 0
stub=Offline()
sizes=[]
for i in range(0,len(m),64):
    msgs=[]
    for row in m.iloc[i:i+64].itertuples():
        doc={'S001':row.title}
        assert check_bound(doc)<1536
        assert not any(x>=151643 for x in tok.ids(row.title))
        for task,ev in [('extract',None)]+[(d,case) for case in [EMPTY_IDS,raw] for d in p.KEYS]:
            prefix,_=prompt(stub,doc,row.publish_date,task,ev)
            msgs.append(prefix)
    enc=tok.t.encode_batch(msgs,add_special_tokens=False)
    assert all(0<len(e.ids)<=6144 and e.ids[-1]==198 for e in enc)
    sizes.extend(len(e.ids) for e in enc)
    for j in range(11):
        assert tok.verify(msgs[j],1536 if j==0 else 0)==len(enc[j].ids)
v=np.array(sizes).reshape(len(m),11)
rows=[]
for name,a in [('extract',v[:,0]),('P3_empty',v[:,1:6].flatten()),('P3_cited',v[:,6:].flatten())]:
    rows.append([name,len(a),a.sum(),a.min(),np.median(a),np.percentile(a,95),a.max()])
result=pd.DataFrame(rows,columns='caso prefijos tokens minimo mediana p95 maximo'.split())
print(result.to_string(index=False))
print('total_min_max',v[:,0].sum()+np.minimum(v[:,1:6],v[:,6:]).sum(),v[:,0].sum()+np.maximum(v[:,1:6],v[:,6:]).sum())
result.to_csv('tokens_m2.csv',index=False)
