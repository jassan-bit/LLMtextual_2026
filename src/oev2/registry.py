from src.oev.models import fetch,h,Tokenizer
import json,pandas as pd
from concurrent.futures import ThreadPoolExecutor
def check(m):
    o={k:m[k] for k in ('candidate','repo','revision','license','architecture','parameters','context_registry','gated')}
    o.update(metadata='unverified',roundtrip='restricted' if m['gated'] else 'unverified',generation='not_run')
    try:
        a=fetch(m['source']).json()
        o['metadata']='match' if (a['sha'],a['cardData']['license'],a['config']['architectures'][0],a['safetensors']['total'],a['gated'])==(m['revision'],m['license'],m['architecture'],m['parameters'],m['gated']) else 'drift'
        if m['gated'] or o['metadata']!='match':return o
        for branch in [m['revision'],'main']:
            try:
                b=fetch('https://huggingface.co/'+m['repo']+'/resolve/'+branch+'/tokenizer.json').content
                if h(b)!=m['tokenizer_sha256']:continue
                t=Tokenizer.from_str(b.decode())
                synthetic=[json.dumps({k:{'grade':g,'ids':['S001'] if g>=0 else []} for k in 'MCLRU'}) for g in range(-1,4)]
                o['roundtrip']='pass' if all(json.loads(t.decode(t.encode(s,add_special_tokens=False).ids))==json.loads(s) for s in synthetic) else 'fail'
                break
            except Exception:continue
    except Exception as e:o['metadata']=type(e).__name__
    return o
if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool:
        pd.DataFrame(pool.map(check,json.load(open('protocol/oev/models.json')))).to_csv('results/oev2/registry.csv',index=False)
