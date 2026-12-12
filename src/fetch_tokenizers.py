"""Fetch only public cards, tokenizer assets and configurations. Never load model code or weights."""
from pathlib import Path
import json, csv, hashlib, concurrent.futures as cf
import requests
from time import sleep

root=Path(__file__).resolve().parents[1]
cache=root/'tokcache'
files=['tokenizer.model','tokenizer.json','tokenizer_config.json','special_tokens_map.json','chat_template.jinja','config.json','README.md','generation_config.json']
def fetch(url,p):
    if p.is_file(): return 'cache'
    for k in range(2):
        try:
            r=requests.get(url,timeout=45)
            if r.status_code==200:
                if p.suffix=='.json':json.loads(r.content)
                p.write_bytes(r.content)
                return r.headers.get('x-repo-commit','200')
            if r.status_code<500: return str(r.status_code)
        except Exception as err:
            if k: return type(err).__name__
        sleep(1)
    return 'unavailable'
def obtain(row):
    code=row['id']
    out=cache/code
    out.mkdir(exist_ok=True,parents=True)
    mid=row['model_id']
    f=out/'meta.json'
    url='https://huggingface.co/api/models/'+mid
    state=fetch(url+'/revision/'+lock[code] if code in lock else url,f)
    if not f.exists() and code in lock: state=fetch(url,f)
    if not f.exists():return (code,state)
    obj=json.loads(f.read_bytes())
    rev=lock.get(code,obj['sha'])
    if obj['sha']!=rev: raise ValueError(f'{code}: revision differs from manifest')
    present={i['rfilename'] for i in obj['siblings']}
    res={}
    for name in files:
        if name not in present:continue
        if obj.get('gated') and name!='README.md':
            res[name]='gated'
            continue
        file=out/name
        for tag in [rev,'main']:
            status=fetch(f"https://huggingface.co/{mid}/resolve/{tag}/{name}",file)
            if file.exists():
                if len(status)==40 and status!=rev: status='review:'+status
                break
        res[name]=status
    (out/'status.json').write_text(json.dumps(res))
    return code,rev[:10],res
if __name__=='__main__':
    manifest=root/'protocol/tokenizers.csv'
    lock={r['id']:r['revision'] for r in csv.DictReader(manifest.open())} if manifest.exists() else {}
    with cf.ThreadPoolExecutor(6) as pool:
        for r in pool.map(obtain,csv.DictReader((root/'protocol/models.csv').open())): print(r,flush=True)

