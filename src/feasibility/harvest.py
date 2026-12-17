"""Private capture of two permitted collections. English original only."""
import csv,json,sys,re,time,hashlib,requests,threading
from datetime import datetime, timezone
from pathlib import Path
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin
ROOT=Path(__file__).resolve().parents[2]

FR='https://www.federalregister.gov/api/v1/documents.json?conditions[term]=Bitcoin&per_page=1000'
OP='https://bitcoinops.org/en/newsletters/'
def sha(b):return hashlib.sha256(b).hexdigest()
def discover(plan):
    d=requests.get(FR,timeout=50).json()
    if len(d['results'])!=d['count']:raise ValueError('pagination changed')
    out=[]
    for x in d['results']:
        day=x['publication_date']
        if not '2015-01-01'<=day<='2026-12-16':continue
        no=x['document_number']
        if not re.fullmatch('[0-9A-Za-z-]+',no):raise ValueError(no)
        out.append(dict(uid='FR'+no,day=day,collection='FR',publisher=' / '.join(a['raw_name'] for a in x['agencies']),title=x['title'],url=x['html_url'],body_url='https://www.govinfo.gov/content/pkg/FR-'+day+'/html/'+no+'.htm',permission='1 CFR 2.6'))
    b=BeautifulSoup(requests.get(OP,timeout=40).content,'html.parser')
    for a in b.select('a.post-link[href]'):
        u=urljoin(OP,a['href'])
        if not re.fullmatch(OP+r'20\d\d/\d\d/\d\d/',u):continue
        day=u[-11:-1].replace('/','-')
        if day>='2023':continue
        out.append(dict(uid='OP'+day,day=day,collection='OP',publisher='Bitcoin Optech',title=a.get_text(strip=True),url=u,body_url=u,permission='MIT, notice in protocol/sources.csv'))
    if len(out)!=len(set(x['uid'] for x in out)):raise ValueError('duplicate')
    with plan.open('x') as f:
        w=csv.DictWriter(f,out[0],lineterminator='\n');w.writeheader();w.writerows(out)
    return out

def main(p):
    if ROOT==p.resolve() or ROOT in p.resolve().parents:raise ValueError('outside repository')
    p.mkdir(mode=0o700,exist_ok=True)
    plan=p/'frame.csv'
    rows=list(csv.DictReader(plan.open())) if plan.exists() else discover(plan)
    print('frame',len(rows),flush=True)
    sessions=threading.local()
    def grab(x):
        if not hasattr(sessions,'s'):sessions.s=requests.Session()
        dest=p/(x['uid']+'.html')
        if dest.is_file():return True
        urls=[x['body_url']]
        if x['collection']=='FR':urls+=['https://www.federalregister.gov/documents/full_text/html/'+x['day'].replace('-','/')+'/'+x['uid'][2:]+'.html']
        for url in urls:
            try:
                time.sleep(.8)
                r=sessions.s.get(url,timeout=(6,15))
                if r.status_code==429:time.sleep(15);return False
                if not r.ok or b'<html' not in r.content.lower() and b'preamble' not in r.content:continue
                if x['collection']=='FR' and b'<pre' not in r.content.lower() and b'preamble' not in r.content:continue
                if x['collection']=='OP' and b'newsletter' not in r.content:continue
                meta=dict(source=r.url,sha256=sha(r.content),capture=datetime.now(timezone.utc).isoformat())
                dest.with_suffix('.json').write_text(json.dumps(meta))
                dest.write_bytes(r.content)
                return True
            except requests.RequestException:pass
        return False
    import random
    random.Random(1701).shuffle(rows)
    with ThreadPoolExecutor(6) as pool:print('saved',sum(pool.map(grab,rows)))
if __name__=='__main__':main(Path(sys.argv[1]))
