"""Private, immutable HTTP acquisition. Run from project root."""
from pathlib import Path
import re,requests,datetime as dt,hashlib,json,time
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup as BS
P=Path('../private/phase3e');O=Path('results/phase3e')
def sha(b):return hashlib.sha256(b).hexdigest()
def get(name,url,folder='index'):
 f=P/folder/name
 if f.exists():
  b=f.read_bytes();m=json.loads(Path(str(f)+'.json').read_text());assert sha(b)==m['sha'] and m['url']==url
  return b if m['status']==200 else b''
 try:
  r=requests.get(url,timeout=27,headers={'User-Agent':'BitcoinTextResearch/1.0 (+https://github.com/jassan-bit/LLMtextual_2026)'})
  b=r.content;m=dict(status=r.status_code,actual=r.url,mime=r.headers.get('Content-Type'),modified=r.headers.get('Last-Modified'))
 except requests.RequestException as e:b=b'';m=dict(status=0,error=type(e).__name__)
 m.update(url=url,sha=sha(b),capture=dt.datetime.now(dt.timezone.utc).isoformat())
 f.write_bytes(b);Path(str(f)+'.json').write_text(json.dumps(m))
 return b if m['status']==200 else b''
def batch(pairs):
 def do(x):
  k,u=x;b=get(k,u);m=json.loads((P/'index'/(k+'.json')).read_text());print(k,m['status'],len(b),b[:45],[i[:100] for i in b.decode(errors='ignore').splitlines() if i.lower().startswith('sitemap')][:4] if k.endswith('robots') else '',flush=True)
 with ThreadPoolExecutor(6) as ex:list(ex.map(do,pairs.items()))
if __name__=='__main__':
 from src.feasibility.harvest import FR,OP
 batch(dict(fr=FR,op=OP,**{d+'robots':f'https://www.{d}.gov/robots.txt' for d in ['justice','sec','cftc','ftc','irs','fbi']}))
