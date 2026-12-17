"""Acquire only eligible public URLs. Keep bytes and crosswalks private."""
import requests,json,time,hashlib,re,datetime,threading,urllib.robotparser as rr
from urllib.parse import urlparse,urljoin
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
P=Path('../private/phase3e2');O=Path('results/phase3e2');D=P.parent/'phase3e'
for d in [P,O,P/'pages',P/'text']:d.mkdir(mode=0o700,exist_ok=True,parents=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def tag(u):return sha(u.encode())[:18]
UA='BitcoinTextResearch/1.0 (+https://github.com/jassan-bit/LLMtextual_2026)'
locks={};last={};stopped=set()
def fetch(u,mode='index'):
 base='https://'+urlparse(u).netloc
 f=P/'pages'/tag(u)
 if f.exists():
  m=json.loads(f.with_suffix('.json').read_text());b=f.read_bytes()
  assert m['url']==u and m['sha']==sha(b)
  return b if m['status']==200 else b''
 if base in stopped:return b''
 delay=1.3
 if mode!='robots':
  r=base+'/robots.txt';b=fetch(r,'robots')
  if base in stopped:return b''
  if meta(r)["status"] not in (200,404):return b""
  a=rr.RobotFileParser();a.parse(b.decode(errors='ignore').splitlines())
  if not a.can_fetch(UA,u):return b''
  delay=max(delay,a.crawl_delay(UA) or 0)
 with locks.setdefault(base,threading.Lock()):
  time.sleep(max(0,last.get(base,0)+delay-time.monotonic()))
  if base in stopped:return b''
  last[base]=time.monotonic()
 try:
  z=requests.get(u,headers={'User-Agent':UA},timeout=22);b=z.content;s=z.status_code;actual=z.url
 except requests.RequestException:b=b'';s=0;actual=u
 if s in [403,429] or (mode=='robots' and s not in [200,404]):stopped.add(base)
 m=dict(url=u,actual=actual,status=s,sha=sha(b),mode=mode,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 f.with_suffix('.json').write_text(json.dumps(m));f.write_bytes(b)
 return b if s==200 else b''
def robots(base):
 b=fetch('https://'+base+'/robots.txt','robots')
 print(base,len(b),re.findall('(?im)^sitemap: *(.*)',b.decode(errors='ignore'))[:2],flush=True)
def parallel(fn,seq,n=8):
 with ThreadPoolExecutor(n) as t:return list(t.map(fn,seq))
def soup(b):return BeautifulSoup(b.decode(errors='replace'),'html.parser')
def meta(u):return json.loads((P/'pages'/(tag(u)+'.json')).read_text())
