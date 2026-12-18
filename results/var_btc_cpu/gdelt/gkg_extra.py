import io,zipfile
from gal_btc import *
def gkg(t):
    path=cache/(t+'.gkg.json')
    if path.exists():return json.loads(path.read_text())
    out=dict(batch=t,status='error',modified='',sha256='',rows=0,bad=0,items=[])
    try:
        r=requests.get('https://data.gdeltproject.org/gdeltv2/'+t+'.gkg.csv.zip',timeout=(8,35))
        out['status']=str(r.status_code)
        if r.status_code==200:
            out['sha256']=hashlib.sha256(r.content).hexdigest()
            out['modified']=parsedate_to_datetime(r.headers['last-modified']).isoformat()
            with zipfile.ZipFile(io.BytesIO(r.content)) as z:
                for line in z.open(z.namelist()[0]):
                    out['rows']+=1
                    row=line.split(b'\t')
                    if len(row)<27:out['bad']+=1;continue
                    m=re.search(rb'<PAGE_TITLE>(.*?)</PAGE_TITLE>',row[-1],re.I)
                    if not m:continue
                    s=html.unescape(m[1].decode('utf8','replace'))
                    if re.search(pattern,s,re.I) and not re.search(exclude,s,re.I):
                        u=canon(row[4].decode('utf8','replace'))
                        if u:out['items'].append([u,title(s)])
        if r.status_code in [200,404]:path.write_text(json.dumps(out))
    except Exception as e:
        out['status']=type(e).__name__
        out['items']=[]
    return out
if __name__=='__main__':
    gaps=pd.read_csv(root/'gaps.csv',dtype=str).date.tolist()
    for time in ['170000','150000','101500','201500','220000']:
        if not gaps:break
        with cf.ThreadPoolExecutor(max_workers=4) as pool:
            files=list(pool.map(gkg,[day+time for day in gaps]))
        print(time,len(files),[x['status'] for x in files[:5]],sum(len(x['items']) for x in files),flush=True)
        gaps=[a['batch'][:8] for a in files if not any('bitcoin' in h.split() for u,h in a['items']) or a['modified'][:10].replace('-','')!=a['batch'][:8]]
