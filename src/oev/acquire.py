"""Candidate frame only. Never read annotation vaults. English federal HTML, private storage."""
from pathlib import Path
import requests, re, time, csv, json, hashlib, concurrent.futures
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from datetime import datetime,timezone
from dateutil.parser import parse
from itertools import groupby
from src.financial_corpus.extension import POLICY,clean,outside
ROOT=Path('protocol/oev')
def sha(b):return hashlib.sha256(b).hexdigest()
def get(url,dest):
    tag=sha(url.encode())[:20]
    host=urlparse(url).hostname
    org=host.split('.')[-2].upper().replace('JUSTICE','DOJ')
    result=dict(id=tag,url=url,agency=org,permission=POLICY.get(org,'review required'))
    path=dest/tag
    try:
        if not path.exists():
            time.sleep(1)
            r=requests.get(url,timeout=20)
            r.raise_for_status()
            if urlparse(r.url).hostname!=host or 'text/html' not in r.headers.get('Content-Type',''):raise ValueError('redirect or type')
            path.write_bytes(r.content)
        b=BeautifulSoup(path.read_bytes().decode('utf8'),'html.parser')
        head=b.select('h1')[-1 if org=='CFTC' else 0]
        main=b.find('main') or b
        day=re.search(r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z.]* \d+, 20\d\d',main.get_text(' ',strip=True))
        if not day:raise ValueError('date')
        node=max(b.select('.field--name-body,.field_body,.article-body,.field--name-field-news-body,.col-xs-12.col-sm-8.col-md-8') or [main],key=lambda x:len(x.text))
        for t in node.select('script,style,nav,footer,.visually-hidden'):t.decompose()
        body=node.get_text(' ',strip=True)
        if org=='FTC' and b.select_one('[property="article:published_time"]'):
            day=parse(b.select_one('[property="article:published_time"]')['content']).date()
        else:day=parse(day.group()).date()
        if org=='FEDERALRESERVE':
            inner=b.select_one('#article, #content .col-xs-12.col-md-8.col-sm-12')
            if inner is not None:body=inner.get_text(' ',strip=True)
        lang=b.html.get('lang','unknown')
        result.update(day=str(day),lang=lang,title=clean((b.title if org=="FEDERALRESERVE" else head).get_text(' ',strip=True)),words=len(body.split()),btc=len(re.findall(r'\b(?:bitcoins?|BTC)\b',body,re.I)),sha256=sha(body.encode()),html=sha(path.read_bytes()),captured=datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat())
        (dest/(tag+'.txt')).write_text(body)
    except Exception as e:result.update(error=str(e)[:60])
    return result
def collect(dest):
    outside(dest);dest.mkdir(mode=0o700,parents=True,exist_ok=True)
    links=sorted(set(ROOT.joinpath('urls.txt').read_text().splitlines()))
    known={r['url'] for r in csv.DictReader(open('protocol/c3/sources.csv'))}
    batches=[list(g) for _,g in groupby([x for x in links if x not in known],key=lambda x:urlparse(x).hostname)]
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        rows=sum(pool.map(lambda batch:[get(u,dest) for u in batch],batches),[])
    (dest/'inventory.json').write_text(json.dumps(rows,indent=2))
    print(len(rows),sum(bool(x.get('btc')) for x in rows))
if __name__=='__main__':
    import sys
    collect(Path(sys.argv[1]))
