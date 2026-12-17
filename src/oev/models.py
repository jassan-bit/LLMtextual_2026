"""Immutable HF registry companion. Public metadata only, no weights or remote code."""
import csv,hashlib,concurrent.futures,json,requests
from pathlib import Path
from tokenizers import Tokenizer

def h(b):return hashlib.sha256(b).hexdigest()
def fetch(u):
    r=requests.get(u,timeout=45)
    r.raise_for_status()
    return r

def audit(row):
    i=row['id'];name=row['modelo'];rev=row['revision']
    url='https://huggingface.co/api/models/'+name
    m=fetch(url).json()
    assert m['sha']==rev and m['id'].lower()==name.lower()
    out=dict(candidate=i,repo=name,revision=rev,license=m['cardData']['license'],
             gated=m['gated'],family=m['config']['model_type'],architecture=m['config']['architectures'][0],
             parameters=m['safetensors']['total'],context_registry=int(row['contexto']),
             dtype_inventory=m['safetensors']['parameters'],precision_plan='BF16',device='A100 40GB analytical only',
             weights_GB_16bit=round(2*m['safetensors']['total']/1e9,3),
             nominal_TFLOP_4096=round(2*m['safetensors']['total']*4096/1e12,3),
             template_sha256=h(m['config']['tokenizer_config']['chat_template'].encode()),
             cpu_test='gated' if m['gated'] else 'pending',source=url)
    for branch in [rev,'main']:
        try:
            t=fetch(url+'/tree/'+branch).json()
            t=next(e for e in t if e['path']=='tokenizer.json')
            out.update(tokenizer_git_oid=t['oid'],tree_ref=branch,tokenizer_lfs=t.get('lfs',{}).get('oid'))
            break
        except Exception:continue
    if not m['gated']:
        for file in ('config.json','tokenizer.json','tokenizer_config.json'):
            for tag in (rev,'main'):
                try:
                    b=fetch('https://huggingface.co/'+name+'/resolve/'+tag+'/'+file).content
                    cfg=json.loads(b)
                    if file=='tokenizer.json':
                        assert h(b)==row['sha256_json']
                        tok=Tokenizer.from_str(b.decode())
                        ids=tok.encode('Synthetic example. No market data.').ids
                        assert ids
                        out.update(cpu_test='ok',synthetic_tokens=len(ids),tokenizer_sha256=h(b))
                    elif file=='config.json':
                        cfg=cfg.get('text_config',cfg)
                        out.update(context_config=cfg.get('max_position_embeddings'),config_sha256=h(b))
                    else:out['tokenizer_config_sha256']=h(b)
                    break
                except Exception as e:err=type(e).__name__
            else:out[file+'_failure']=err
    assert fetch(url).json()['sha']==rev
    return out

if __name__=='__main__':
    rows=[x for x in csv.DictReader(open('protocol/tokenizers.csv')) if x['id'].startswith('M')]
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        data=list(pool.map(audit,rows))
    Path('protocol/oev/models.json').write_text(json.dumps(data,indent=2)+'\n')
    for d in data:print(d['candidate'],d.get('tree_ref'),d['cpu_test'],d.get('context_config'))
