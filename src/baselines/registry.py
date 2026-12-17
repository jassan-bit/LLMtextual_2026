"""Published metadata only. Never download weights or pass credentials."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests,pandas as pd
def inventory(row):
    model,revision=row
    try:
        s=requests.Session()
        r=s.get(f'https://huggingface.co/api/models/{model}/revision/{revision}',timeout=9)
        r.raise_for_status()
        meta=r.json();assert meta['sha']==revision
        files={a['rfilename'] for a in meta['siblings']}
        return [model,revision,'matched',meta.get('gated'),meta.get('cardData',{}).get('license'),meta.get('safetensors',{}).get('total'),'tokenizer.json' in files,sum(f.endswith('.safetensors') for f in files)]
    except Exception as e:
        return [model,revision,type(e).__name__,None,None,None,None,None]
if __name__=='__main__':
    a=pd.read_csv('protocol/tokenizers.csv').iloc[:3]
    b=pd.read_csv('protocol/route63/candidate_screen.csv')
    items=list(zip(a.modelo,a.revision))+list(zip(b.model,b.proposed_revision))
    assert len(set(x for x,_ in items))==13
    with ThreadPoolExecutor(4) as pool:rows=list(pool.map(inventory,items))
    pd.DataFrame(rows,columns='model revision status gated license parameters tokenizer_json listed_safetensors'.split()).to_csv('results/baselines/metadata.csv',index=False)
