from pathlib import Path
import hashlib,json,sys,requests,re
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from src import structured_audit,v31_preflight,v4b_session
from . import OUT
def inventory(pair):
    h,plan,n=pair
    r=requests.get('https://api.github.com/repos/jassan-bit/LLMtextual_2026/git/trees/'+h,params={'recursive':1},timeout=60)
    r.raise_for_status();tree=r.json();assert not tree['truncated']
    items=[x for x in tree['tree'] if x['path'].startswith('results/sealed/'+plan+'/') and x['type']=='blob']
    assert len(items)==2*n+2 and len(set(i['sha'] for i in items))==len(items) and min(i['size'] for i in items)>0
    for kind in ('attempt','result'):
        assert sorted(int(i['path'].split('/')[-1].split('.')[0]) for i in items if i['path'].endswith('.'+kind+'.json.enc'))==list(range(n))
    return dict(commit=h,items=len(items),slots=n,check='tree only')
def run(folder):
    base=Path('results/colab')
    v1=pd.read_csv(base/'E1-COLAB-VALIDACION-01/windows.csv')
    assert len(v1)==174 and not v1.duplicated(['model','arm','version','window']).any()
    assert v1.request_sha256.str.fullmatch('[0-9a-f]{64}').all() and v1.output_sha256.str.fullmatch('[0-9a-f]{64}').all()
    v2=base/'E1-ESTRUCTURA-V2-01'
    z=v2/'evidencia_privada.zip'
    assert hashlib.sha256(z.read_bytes()).hexdigest()==json.loads((v2/'audit.json').read_text())['archive_sha256']
    structured_audit.audit(z,folder)
    v31_preflight.release()
    assert v4b_session.fingerprint()=='868731f6b6197bf66a32ac83387c9a6286f634f3500af6ce68499f33f4eafaf6'
    d=pd.read_csv('results/diagnostics/v4b/closed/performance.csv')
    assert len(d)==18 and (d.attempts==29).all() and d.attempts.sum()==522 and not d.duplicated(['model','version']).any()
    d[['model','version','attempts','documents','valid_windows','valid_documents','input_tokens','output_tokens','seconds','peak_GiB']].to_csv(OUT/'history.csv',index=False)
    with ThreadPoolExecutor(2) as pool:
        t=list(pool.map(inventory,[('526a221fbd174d577b9e523018fcf6f67488de62','E1-ESTRUCTURA-V3-01',87),('4e6081dc3b327ac03c64c9e5052161b282b441f8','E1-V4B-01',174)]))
    (OUT/'checks.json').write_text(json.dumps(dict(V1='174 index rows',V2='87 archive replay',sealed=t),indent=2)+'\n')
if __name__=='__main__':run(Path(sys.argv[1]))
