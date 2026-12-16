"""Private C3 acquisition, cross-frame checks and blinded packets, without predictions."""
from src.financial_corpus.panel import groups
from src.reference_expansion.reader import (seal,recover,digest,norm,ROOT,SEED,read)
import pandas as pd
import numpy as np
from pathlib import Path
from bs4 import BeautifulSoup
from hashlib import sha256
from datetime import datetime,timezone
from urllib.parse import urlparse
from urllib.request import urlopen
from dateutil.parser import parse
import re,os,json,secrets,sys,time

PUBLIC=ROOT/'protocol/c3'
FRAME=PUBLIC/'sources.csv'
QUOTA=dict(M=7,C=6,L=7,R=3,U=7)
POLICY={'SEC':'https://www.sec.gov/about/webmaster-frequently-asked-questions',
'CFTC':'https://www.cftc.gov/WebPolicy/index.htm','FTC':'https://www.ftc.gov/policy-notices/website-policy',
'DOJ':'https://www.justice.gov/legalpolicies'}
def sha(s):return sha256(s.encode()).hexdigest()
def clean(s):return ' '.join(s.split())
def outside(p):
    if ROOT in p.resolve().parents or ROOT==p.resolve():raise ValueError('Private path required')
def source(url):
    site=urlparse(url).hostname
    return {'sec':'SEC','investor':'SEC','justice':'DOJ','ftc':'FTC','cftc':'CFTC','treasury':'Treasury','eia':'EIA'}[site.split('.')[-2]]
def extract(r,folder):
    p=folder/Path(urlparse(r.url).path).name
    if not p.exists():
        time.sleep(1)
        with urlopen(r.url,timeout=35) as res: data=res.read()
        with p.open('xb') as w:w.write(data)
    b=BeautifulSoup(p.read_bytes().decode('utf8'),'html.parser')
    org=source(r.url)
    main=b.select_one('main') or b.select_one('article') or b
    title=clean(b.h1.text)
    if org=='CFTC':title=clean(b.select('h1')[-1].text)
    if org=='Treasury':title=clean(b.title.text.split('|')[0])
    if org=='EIA':title=clean(b.select('h1')[-1].text)
    day=re.search(r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z.]* \d+, 20\d\d',main.get_text(' ',strip=True))
    if org=='FTC':
        day=(b.select('article.node--type-press-release .field--name-field-date time')[-1] or b.h1.find_next('time')).text.strip() if r.index==60 else (b.select_one('.field--name-field-date') or b.h1.find_next('time')).text.strip()
    elif org=='EIA':day=b.select_one('span.date').text.strip()
    else:day=day.group()
    date=str(parse(day).date())
    node=max(b.select('.field--name-body,.field_body,.article-body,.field--name-field-news-body') or [main],key=lambda x:len(x.text))
    if org=='EIA':node=b.select_one('span.date').find_next('h1').parent
    for tag in node.select('script, style, figure, .visually-hidden'):tag.decompose()
    parts=[]
    for t in node.select('p,h1,h2,h3,h4,h5,li,.igovBox-gray'):
        if t.select_one('p,li'):continue
        s=clean(t.get_text())
        if s:parts.append(s)
    text='\n'.join(parts)
    # Surface silent extraction failures, including omitted inline notes.
    residue=clean(node.get_text())
    for s in parts:residue=residue.replace(s,'',1)
    published=b.select_one('[property="article:published_time"]')
    return dict(index=r.index,url=r.url,title=title,source=org,day=published['content'][:10] if org=='FTC' and published else date,display_date=date,lang='en',
        meta_date=published['content'][:10] if published else '',
        retrieved=datetime.fromtimestamp(p.stat().st_mtime,timezone.utc).isoformat(),
        event=r.event,review=r.review,permission=POLICY.get(org,'pending'),body=text,
        original=digest(p),canonical=sha(norm(text)),sha256=sha(text),words=len(text.split()),
        residue=clean(residue))
def frame(raw,review):
    outside(raw); raw.mkdir(exist_ok=True)
    lock=json.loads((PUBLIC/'lock.json').read_text())
    if digest(FRAME)!=lock['sources'] or digest(review)!=lock['frame']:raise ValueError('private frame')
    public=read(FRAME).set_index('index')
    records=[]
    for r in read(review).itertuples(index=False):
        expected=public.loc[r.index]
        if expected.url!=r.url:raise ValueError('source')
        item=extract(r,raw)
        if item['sha256']!=expected.sha256 or item['day']!=expected.day or item['title']!=expected.title:
            raise ValueError('Source drift at '+str(r.index))
        item.update(retrieved=expected.retrieved,original=expected.original)
        records.append(item)
    return pd.DataFrame(records)

def check(x,original):
    if digest(original)!='5a2e4200ac4548329693d65cdfa608e9d8ff57b22b17a21d013c5e77d6298b9b':raise ValueError('version')
    c=read(original)
    bodies=c[(c.cuerpo_completo_verificado==1)&(c.uso_texto=='texto_academico')&c.texto_entregado.str.strip().ne('')]
    old=bodies[bodies.idioma=='en'].drop_duplicates('id_noticia')
    print(len(c),len(bodies),len(old),old.fuente_id.value_counts().to_dict())
    for k,v in [('title',old.titular),('body',old.texto_entregado)]:
        a=groups(list(x[k])+list(v));x[k+'_cluster']=a[:len(x)]
        x[k+'_cross']=np.isin(a[:len(x)],a[len(x):])
    x['previous']=x.url.isin(c.url_original)|x.canonical.isin(bodies.texto_entregado.map(lambda s:sha(norm(s))))
    x['period']=x.day.between('2015-01-01','2024-12-31')
    x['btc']=x.body.str.contains(r'(?i)\b(?:bitcoins?|btc)\b')
    x['admit']=x.review.isin(QUOTA)&x.period&x.btc&x.permission.ne('pending')&x.words.gt(0)&~x.previous&~x.title_cross&~x.body_cross
    return x
def draw(x):
    chosen=[]
    for j,(k,q) in enumerate(QUOTA.items()):
        g=x[x.admit & x.review.eq(k)].sort_values('index')
        chosen.append(g.sample(min(len(g),q),random_state=SEED+j))
    y=pd.concat(chosen)
    for col in ['event','canonical','body_cluster','title_cluster','url','sha256']:
        if not y[col].is_unique:raise ValueError(col)
    y=y.iloc[np.random.default_rng(SEED).permutation(len(y))].copy()
    y['id']=['D1-%03d'%i for i in range(21,21+len(y))]
    return y
def prepare(raw,original,out,review):
    outside(out);out.mkdir(mode=0o700,exist_ok=False)
    x=check(frame(raw,review),original);y=draw(x)
    x['selected']=x['index'].isin(y['index'])
    x.to_json(out/'audit.json',orient='records',force_ascii=False)
    y.to_json(out/'plan.json',orient='records',force_ascii=False)
    if digest(out/'plan.json')!=json.loads((PUBLIC/'lock.json').read_text())['selection']:
        raise ValueError('Selection drift')
    print(x[x.review.isin(QUOTA)&~x.admit][['index','previous','title_cross','body_cross','day','btc']])
    print(y[['id','index','source','day','words']].to_string(index=False))
    print(y.words.sum())
if __name__=='__main__':prepare(*map(Path,sys.argv[1:]))
