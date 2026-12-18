"""Auditoría CPU de metadatos GDELT GAL. No exporta titulares ni URL de medios."""
import datetime as dt, json, re, gzip, hashlib, html, unicodedata, sys
import concurrent.futures as cf
from pathlib import Path
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit, parse_qsl, urlencode
import pandas as pd
import requests
root=Path(sys.argv[1])
root.mkdir(exist_ok=True,parents=True)
cache=root/'privado'
cache.mkdir(exist_ok=True)
pattern=r'\b(?:bitcoin|btc|xbt)\b'
exclude=r'\bbitcoin (?:cash|sv|gold)\b'
def title(t):
    return ' '.join(re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',html.unescape(str(t))).casefold()))
def canon(u):
    a=urlsplit(str(u))
    if not a.hostname:return ''
    q=sorted((k,v) for k,v in parse_qsl(a.query) if not k.lower().startswith('utm_') and k not in ['fbclid','gclid'])
    return a.hostname.removeprefix('www.')+a.path.rstrip('/')+('?' + urlencode(q) if q else '')
def fetch(t):
    url='https://data.gdeltproject.org/gdeltv3/gal/'+t+'.gal.json.gz'
    path=cache/(t+'.json')
    if path.exists():return json.loads(path.read_text())
    out=dict(batch=t,status='error',modified='',sha256='',rows=0,bad=0,items=[])
    try:
        r=requests.get(url,timeout=(8,28))
        out['status']=str(r.status_code)
        if r.status_code==200:
            out['sha256']=hashlib.sha256(r.content).hexdigest()
            out['modified']=parsedate_to_datetime(r.headers['last-modified']).isoformat()
            for row in gzip.decompress(r.content).splitlines():
                if not row.strip():continue
                out['rows']+=1
                if not re.search(rb'bitcoin|btc|xbt',row,re.I):continue
                try:
                    item=json.loads(row)
                    txt=item.get('title') or ''
                    if re.search(pattern,txt,re.I) and not re.search(exclude,txt,re.I):
                        link=canon(item.get('url',''))
                        if link:out['items'].append([link,title(txt)])
                except (ValueError,TypeError,AttributeError):out['bad']+=1
        if r.status_code in [200,404]:path.write_text(json.dumps(out))
    except Exception as e:
        out['status']=type(e).__name__
        out['items']=[]
    return out

def run():
    path=Path('corpus_btc_v1.csv')
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='5a2e4200ac4548329693d65cdfa608e9d8ff57b22b17a21d013c5e77d6298b9b'
    c=pd.read_csv(path,usecols='id_noticia fuente_id idioma titular dia_publicacion_reportado url_original url_registro'.split(),low_memory=False)
    c=c[c.fuente_id.isin(['CDA','CP','YAH']) & c.idioma.eq('en') & c.titular.str.contains(pattern,case=False,na=False)&~c.titular.str.contains(exclude,case=False,na=False)].copy()
    c['day']=pd.to_datetime(c.dia_publicacion_reportado,errors='coerce',utc=True).dt.floor('D')
    first=c.sort_values('day').drop_duplicates('id_noticia')
    first=first[first.day.dt.year.between(2023,2025)]
    gaps=pd.date_range('2023-01-01','2025-12-31',tz='UTC').difference(first.day)
    pd.DataFrame({"date":gaps.strftime("%Y%m%d")}).to_csv(root/"gaps.csv",index=False)
    print('families',len(first),'gaps',len(gaps),flush=True)
    regular=pd.date_range('2023-01-01','2026-08-31',tz='UTC')
    regular=regular[regular.day.isin([1,15])]
    dates=regular.union(gaps)
    times=[d.strftime('%Y%m%d')+'120100' for d in dates]
    with cf.ThreadPoolExecutor(max_workers=5) as pool:
        logs=list(pool.map(fetch,times))
    print(pd.Series([x['status'] for x in logs]).value_counts(),flush=True)
    return first,c,logs,gaps,regular
if __name__=='__main__':run()
