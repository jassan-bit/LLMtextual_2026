"""Run only inside the private workspace after the protocol commit."""
from phase3e7.oa import root,url,tag,P,sha,pd,Path
from phase3e3.coverage import scan
from lxml import etree as et
import re,json
O=Path('results/phase3e8')
D=root.parent/'phase3e8'
F=D/'sections'
def txt(e):
 return '' if e is None else ''.join(e.itertext())
def table(t):
 if len(t.findall('.//table'))!=1 or t.xpath('.//*[@rowspan>1 or @colspan>1]|.//graphic|.//sup|.//sub|.//xref|.//inline-formula|.//permissions|.//attrib|.//alternatives'):return
 if not t.findall('.//thead/tr') or not t.findall('.//tbody/tr'):return
 rows=[[txt(c) for c in r] for r in t.findall('.//tr')]
 if len(set(map(len,rows)))!=1 or not all(rows[0]) or not all(rows):return
 z=dict(rows=rows,headers=len(t.findall('.//thead/tr')),label=txt(t.find('label')),caption=txt(t.find('caption')),notes=txt(t.find('table-wrap-foot')))
 assert json.loads(json.dumps(z,ensure_ascii=False))==z
 return z
def read(e):
 return ''.join(('' if n.text is None else n.text) if event=='start' else (('\n' if n.tag in ['p','title','sec','tr'] else '')+(n.tail or '' if n!=e else '')) for event,n in et.iterwalk(e,events=('start','end')) if isinstance(n.tag,str))
def run():
 F.mkdir(exist_ok=True,parents=True)
 papers=[];secs=[];media=[]
 for r in pd.read_csv(root/'academic.csv').query('mention==True').itertuples(index=False):
  b=(P/'pages'/tag(url(r.pmcid))).read_bytes()
  assert sha(b)==r.hash
  x=et.fromstring(b,et.XMLParser(no_network=True,resolve_entities=False))
  m=x.find('front/article-meta');body=x.find('body')
  assert r.doi.lower() in [str(v.text).lower() for v in m.findall("article-id[@pub-id-type='doi']")] and r.day[:4] in [d.findtext('year') for d in m.findall('pub-date')]
  lic=et.tostring(m.find('permissions'),encoding='unicode')
  assert re.search(r'creativecommons.org/(licenses/by/4\.0|publicdomain/zero/1.0)|Creative Commons Attribution 4\.0',lic,re.I)
  ts=x.findall('.//table-wrap');fig=x.findall('.//fig');eq=x.xpath('.//disp-formula|.//inline-formula')
  good={}
  for i,t in enumerate(ts+fig+eq):
   tab=table(t) if t.tag=='table-wrap' else None
   if tab:
    (F/f'{r.pmcid}-tab{i}.json').write_text(json.dumps(tab,ensure_ascii=False))
    if t.get('id'):good[t.get('id')]=i
   media.append([r.pmcid,i,t.tag,t.get('id'),bool(tab),x.getroottree().getpath(t),sha(et.tostring(t)),len(x.xpath('.//xref[@rid=$rid]',rid=t.get('id','_')))])
  sections=m.findall('abstract')+body.findall('sec')
  for i,e in enumerate(sections):
   xml=et.tostring(e,with_tail=False)
   h='Abstract' if e.tag=='abstract' else txt(e.find('title'))
   s=read(e);f=F/f'{r.pmcid}-{i}'
   f.with_suffix('.xml').write_bytes(xml);f.with_suffix('.txt').write_text(s)
   assert read(et.fromstring(xml,et.XMLParser(resolve_entities=False,no_network=True)))==s
   flags=scan(s,40)
   tabs=e.findall('.//table-wrap');ref=e.findall(".//xref[@ref-type='table']")
   ids=[v.get('id') for v in tabs]+[v.get('rid') for v in ref]
   visual=bool(e.xpath('.//fig|.//graphic|.//inline-graphic|.//disp-formula|.//inline-formula|.//supplementary-material|.//xref[@ref-type="fig" or @ref-type="disp-formula"]')) or bool(re.search(r'\b(?:fig(?:ure)?s?\.?|equations?|eq\.)\s*\d',s,re.I))
   bad=not all(k in good for k in ids) or (not ids and bool(re.search(r'\btables?\s+\d',s,re.I)))
   dep=bool(e.findall('.//xref')) or bool(re.search(r'\b(?:above|below|previous|these|such|this|as shown)\b',s,re.I))
   skip=len(s.split())<60 or not any(flags.values()) or bool(re.search('acknowledg|funding|author contribution|availability|conflict of interest',h,re.I))
   t=5 if skip else 4 if visual or bad else 3 if ids else 2 if dep else 1
   order=0 if re.search('result|discussion|finding',h,re.I) else 1 if 'conclu' in h.lower() else 2 if h=='Abstract' else 3
   secs.append(dict(pmcid=r.pmcid,i=i,path=x.getroottree().getpath(e),header=h,xml=sha(xml),text=sha(s.encode()),words=len(s.split()),visual=visual,unsafe_table=bad,tables=len(ids),T=t,priority=order,**flags))
  s=' '.join(read(body).split())
  def find(p):return '|'.join(sorted(set(a.lower() for a in re.findall(r'\b(?:'+p+r')\b',s,re.I))))
  span=re.findall(r'(?i)\b(?:from|between|period|sample|data)\b[^.;]{0,65}?\b((?:19|20)\d\d)\b[^.;]{0,22}?(?:to|and|until|through|[-–—])[^.;]{0,25}?\b((?:19|20)\d\d)\b',s)
  years=sorted(set((int(a),int(b)) for a,b in span if a<=b<=r.day[:4]))
  papers.append(dict(**r._asdict(),authors='|'.join(' '.join(e.itertext()) for e in m.findall('.//contrib[@contrib-type="author"]/name')),journal=txt(x.find('front/journal-meta/journal-title-group/journal-title')),publisher=txt(x.find('front/journal-meta/publisher/publisher-name')),sections=len(sections),tables=len(ts),figures=len(fig),equations=len(eq),windows=json.dumps(years),assets=find('btc|bitcoin|eth|ethereum|tether|gold|litecoin|ripple|dogecoin'),frequency=find('daily|weekly|monthly|intraday|hourly|minute|quarterly'),provider=find('coindesk|coinmarketcap|coinmetrics|bloomberg|yahoo finance|refinitiv|cryptocompare|glassnode|kaiko|quandl'),exchange=find('bitfinex|bitstamp|binance|coinbase|kraken|huobi|okx|bitmex|gemini|ftx'),events=find(r'mt\.? gox|ftx|terra luna|covid.19|silk road|lehman|celsius|ukraine|halving|svb|bitconnect|quadriga'),variables=find('returns?|spread|depth|volume|volatility|prices?|liquidity|leverage|credit|uncertainty'),method=find('garch|dcc|ols|regression|wavelet|neural network|copula|quantile|causality|panel data|event study|machine learning'),status='screen only - exposure and independence unverified'))
 a=pd.DataFrame(papers);z=pd.DataFrame(secs);v=pd.DataFrame(media,columns='pmcid ordinal type id simple path hash references'.split())
 assert a.pmcid.nunique()==94
 z['candidate']=False
 z.loc[z[z['T']<=2].sort_values(['T','priority','i']).drop_duplicates('pmcid').index,'candidate']=True
 a['best']=a.pmcid.map(z.groupby('pmcid')['T'].min())
 a['topics']=a.apply(lambda r:'|'.join(k for k in ['M','C','L','R','U','continuity'] if r[k]) or 'review technology or methods',axis=1)
 for n,d in [('papers',a),('sections',z),('media',v)]:d.to_csv(D/(n+'.csv'),index=False)
 g=z.groupby('T').agg(sections=('i','size'),papers=('pmcid','nunique'),visual=('visual','sum'),unsafe_table=('unsafe_table','sum'),first=('candidate','sum'))
 g['best']=a.best.value_counts();g.to_csv(O/'sections.csv')
 print(g,a[['tables','figures','equations']].sum(),v.simple.sum(),a.windows.ne('[]').sum())
if __name__=='__main__':run()
