"""Anonymous, read-only checks of pinned public resources. No credentials or weights saved."""
from .common import PRO,RES,read,save,ROOT
import json, requests,datetime,concurrent.futures as cf,os,shutil
def probe(arg):
    r,file=arg
    addr=f'https://huggingface.co/{r.modelo}/resolve/{r.revision}/{file}'
    out=dict(id=r.id,revision=r.revision,asset=file,url=addr,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),http='',bytes_seen=0,bytes_expected='',status='sin comprobar')
    try:
        with requests.get(addr,headers={'Range':'bytes=0-31'},stream=True,timeout=25) as x:
            out['http']=x.status_code
            if x.status_code in (200,206):
                out['bytes_seen']=len(next(x.iter_content(32)))
                out['bytes_expected']=x.headers.get('Content-Range',x.headers.get('Content-Length',''))
            out['status']=x.headers.get('X-Error-Code',x.reason)[:50]
    except requests.RequestException as ex:out['status']=type(ex).__name__
    return out
if __name__=='__main__':
    opts=[(r,f) for r in read(PRO/'tokenizers.csv').iloc[:3].itertuples() for f in ['tokenizer.json','config.json']+(['model.safetensors'] if r.id!='B3' else [f'model-{k:05}-of-00002.safetensors' for k in (1,2)])]
    with cf.ThreadPoolExecutor(6) as pool: rows=list(pool.map(probe,opts))
    dest=RES/'pilot';dest.mkdir(parents=True,exist_ok=True)
    save(rows,dest/'access.csv')
    for item in rows:print(item['id'],item['asset'],item['http'],item['status'],item['bytes_expected'])

