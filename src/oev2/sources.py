"""Public US federal prose only. Index all other leads without retrieval."""
from pathlib import Path
import hashlib,requests,sys,json,re,fitz,datetime
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
import pandas as pd
URLS=["https://www.cftc.gov/PressRoom/PressReleases/8938-24","https://www.federalreserve.gov/newsevents/pressreleases/bcreg20230223a.htm","https://www.federalreserve.gov/newsevents/pressreleases/bcreg20230103a.htm","https://www.federalreserve.gov/mediacenter/files/FOMCpresconf20241218.pdf","https://www.federalreserve.gov/econres/notes/feds-notes/crypto-etps-an-examination-of-liquidity-and-nav-premium-20250328.html","https://www.cftc.gov/PressRoom/PressReleases/8743-23","https://www.cftc.gov/PressRoom/PressReleases/8775-23","https://www.cftc.gov/PressRoom/PressReleases/9017-24","https://www.federalreserve.gov/publications/files/financial-stability-report-20261113.pdf","https://www.cftc.gov/PressRoom/PressReleases/9145-25","https://www.cftc.gov/PressRoom/PressReleases/9146-25"]
def collect(url):
    name=url.split('/')[-1]
    out=dict(host=url.split('/')[2],status='pending',mentions=0)
    try:
        r=requests.get(url,timeout=25);r.raise_for_status()
        if r.url.split('/')[2]!=out['host']:return out
        if name.endswith('.pdf'):
            with fitz.open(stream=r.content,filetype='pdf') as pdf:body=' '.join(page.get_text() for page in pdf)
        else:
            b=BeautifulSoup(r.content,'html.parser')
            node=b if 'cftc.gov' in url else (b.select_one('main, #article, #content, .field--name-body') or b)
            body=' '.join(p.get_text(' ',strip=True) for p in node.select('p'))
        if len(body.split())<100 or not re.search('crypto|bitcoin|digital assets|virtual currency',body,re.I):return out
        stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
        record=dict(source=url,capture=stamp,sha256=hashlib.sha256(r.content).hexdigest(),body=body)
        with (dest/(name+'.json')).open('x') as f:json.dump(record,f)
        (dest/name).write_bytes(r.content)
        out.update(status='screen_only',mentions=len(re.findall(r'\bbitcoin|\bbtc\b',body,re.I)))
    except Exception as err:out['status']=type(err).__name__
    return out
if __name__=='__main__':
    dest=Path(sys.argv[1]).resolve()
    if dest==Path.cwd() or Path.cwd() in dest.parents:raise ValueError('private path')
    dest.mkdir(exist_ok=False,mode=0o700)
    with ThreadPoolExecutor(3) as pool:d=pd.DataFrame(pool.map(collect,URLS))
    d['btc']=d.mentions>0
    d.groupby(['host','status']).agg(records=('mentions','size'),btc=('btc','sum')).to_csv('results/oev2/supplement.csv')
